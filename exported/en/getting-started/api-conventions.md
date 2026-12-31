# API conventions

## Base path and versions

- All customer routes are under `/v1`.
- Interactive API reference (Swagger UI) is served at `/api-docs`.

## Health and readiness

Both need no authentication.

- `GET /health` says whether the API is alive. `data.status` is `ok`, `degraded` or `unhealthy`, with `data.version`
  and `data.dependencies`. It answers `200` while `ok` or `degraded` and `503` (`SERVICE_UNHEALTHY`, same body) when a
  dependency is unhealthy.
- `GET /ready` says whether this server can take traffic: `200` with `data.status: "ready"` only when the database
  (and Redis, when used) answer, the database is up to date for this version and, in production, the API runs with
  its tenant-isolated database role. Otherwise `503` with
  `MIGRATIONS_PENDING`, `DB_ROLES_STRIPPED` (the platform's database roles lost rights: the operator re-runs the runtime
  roles step) or `NOT_READY`; `data.checks` says which check failed.

Use `/ready` for load balancers and deploy checks, and `/health` for liveness.

## Deprecated routes

When a route is going away, its responses (errors included) carry these headers for at least 180 days before it is
removed (30 days for routes marked beta):

| Header | Example | Meaning |
|---|---|---|
| `Deprecation` | `@1796083200` | When the route is (or will be) deprecated, in Unix seconds. |
| `Sunset` | `Tue, 01 Jun 2027 00:00:00 GMT` | When it will be removed. |
| `Link` | `<https://…>; rel="deprecation"` | Where to read about the change and what to use instead. |

Browsers can read these headers too. From now on, breaking changes ship as a new dated version, never in place. The
11-24/25 releases were the exception; they changed these in place: `memory_search` results no longer carry `body`;
API keys reach only routes their scopes allow (and new keys must name catalogue scopes); deleting a workflow is a soft
delete that answers `409` while a run is active; `GET /health` answers `503` when a dependency is down. Additive changes
(new routes, new optional fields, new response fields, new events) can arrive at any time, so ignore fields you do
not know.

## The response envelope

Every JSON response has the same shape:

```json
{
  "success": true,
  "status": 200,
  "message": "Agent retrieved",
  "data": { },
  "pagination": { },
  "capabilities": { },
  "meta": {"request_id": "req_3f2a9c1b7d4e", "timestamp": "2026-11-24T09:00:00Z", "duration_ms": 42}
}
```

- `data` holds the result.
- Fields that are empty are **left out** rather than sent as `null`. For example, a successful `DELETE` may have no `data`, and a success has no `error`.
- `meta.request_id` is also sent as the `X-Request-ID` header. Send your own `X-Request-ID` to have it echoed back. Quote it when you contact support.

Exceptions: the streaming reply of `POST /v1/agents/{agent_id}/messages` (Server-Sent Events), the voice WebSocket, and the MCP server (`POST /mcp`, JSON-RPC).

## Errors

```json
{
  "success": false,
  "status": 422,
  "message": "1 validation error(s)",
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "1 validation error(s)",
    "fields": {"config.output_schema": ["…"]}
  },
  "meta": {"request_id": "req_…", "timestamp": "…", "duration_ms": 3}
}
```

| HTTP | Code | Meaning |
|---|---|---|
| 401 | `INVALID_CREDENTIALS` | Missing, unknown or expired token or key. |
| 403 | `FORBIDDEN` | Your role or workspace does not allow this. |
| 403 | `TENANT_GOVERNS_ONLY` | A tenant-level caller (a person in the organization context, or a tenant-wide key) called a route that is work. Work inside a company: name it in `X-AuraTeam-Context` (a member, or an owner or admin of the organization), or use a key of that company. See [Companies](../more/companies.md#work-in-a-company-of-your-organization). |
| 403 | `ORGANIZATION_ACCESS_NO_KEY` | A single sign-on owner or admin asked for a computer connection (`aurateam login`) or a node key in a company they enter only through the organization role. See [Companies](../more/companies.md#who-can-do-what-where). |
| 403 | `SELF_ADD_REFUSED` | Somebody without the organization owner or admin role tried to add or change their own membership of a company. |
| 403 | `ORGANIZATION_ROLE_REQUIRED` | Only an owner or admin of the organization may make somebody a company admin from the organization level. |
| 403 | `FIRST_ADMIN_ONLY` | A tenant-wide key may only add the first admin of a company that has no admin. |
| 404 | `RESOURCE_NOT_FOUND` | Not found, or in a workspace you cannot see. |
| 409 | `CONFLICT` or a specific code | Duplicate name, limit reached, wrong state. `VERSION_CONFLICT` adds `data` (see below). |
| 422 | `VALIDATION_ERROR` | The request body or query is invalid. `fields` maps each field path to its messages. |
| 429 | `RATE_LIMIT_EXCEEDED` | Too many requests. The `Retry-After` header gives the seconds to wait. |
| 500 | `INTERNAL_ERROR` | Something went wrong on our side. |

Build your error handling on `error.code`, not on the message text.

Two more fields help a screen show the error in the user's own language, so it never has to read the English:

- `error.params`: the values the message was built from, by stable name. `Agent 'abc' not found` has `{"agent_id": "abc"}`.
- `error.i18n.ar`: the same message in Arabic, with the values filled in. A message built at run time has no `params` and no `i18n`; its `error.code` is still stable.

- `error.field_errors`: a validation answer (`422`) lists each field error again, one by one, next to the unchanged `error.fields`: `{"field", "message", "type", "params", "i18n": {"ar": "..."}}`. `type` is the stable kind of the error (`missing`, `string_too_short`, ... for the request's types and bounds); `params` has its values (`{"min_length": "2"}`); `i18n.ar` is the message in Arabic. A message nobody templated has `field` and `message` only. At most 100 field errors are listed.

Every code and its messages, in English and Arabic, are in [Error codes](../more/error-codes.md).

## Safe concurrent edits

Some resources carry a `version` (projects, project docs and project memories). Reads and writes return it in an
`ETag: "N"` header. To make sure you do not overwrite someone else's change, send the version you read, either as
`"expected_version": N` in the body or as the header `If-Match: "N"`:

- It matches: the write goes through and the version goes up by one.
- It does not: `409 VERSION_CONFLICT` with `data: {resource, name, current_version, expected_version}`. Reload,
  apply your change again, and resend with `current_version`.
- `0` means "must not exist yet"; `If-Match: *` means no check. Leaving both out works as before.

## Lists and pagination

List endpoints accept:

| Parameter | Meaning |
|---|---|
| `page` | Page number, starting at 1. |
| `limit` | Items per page (usually 20 by default). |
| `sort`, `order` | Sort field and `asc`/`desc`. |
| `search` | Free-text search on the fields the list supports. |
| other filters | Specific to each list, for example `workspace_id`, `status`, `agent_id`. |

The response includes:

```json
"pagination": {"page": 1, "limit": 20, "total": 57, "total_pages": 3, "has_next": true, "has_previous": false},
"capabilities": {
  "sortable_fields": ["name", "created_at"],
  "filterable_fields": [{"field": "status", "type": "enum", "options": [{"value": "active", "label": "Active"}]}],
  "searchable_fields": ["name", "description"]
}
```

`capabilities` tells a UI which sorts, filters and searches the list supports, so you can build filters without hard-coding them.

## Time and ids

- Times are ISO 8601 in UTC.
- Ids are opaque strings. Do not parse them.
