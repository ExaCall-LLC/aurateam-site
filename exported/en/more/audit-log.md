# Audit log

AuraTeam records security-relevant actions in an audit log: sign-ins, API keys created and revoked, users added and removed, project secrets read and changed, project files, artifacts, MCP writes, webhook endpoints switched off, voice addresses (phone numbers and SIP addresses) created, changed, turned on or off and deleted, API-key requests refused for a missing scope, and calls refused because the organization was at its [calls at once](../limits.md#calls-at-once) (`voice.call_refused`), or because [the service was busy](../limits.md#when-the-service-is-busy) (the same action, reason `busy`). Read it with `GET /v1/audit`.

## Who can read it

- People with the `owner` or `admin` role.
- API keys with the `admin` role **and** the `audit:read` scope (`all:all` includes it). Member keys can't read the log.
- An org-wide caller (a person or an org-wide key) reads the whole organization's log and may narrow it to one workspace with `workspace_id`.
- A **workspace key** reads only its own workspace's entries. It never sees org-wide entries (for example sign-ins) or another workspace's. Naming another workspace returns `403`.

## Request

```bash
curl "$AURATEAM_BASE_URL/v1/audit?action=create&resource_type=api_key&limit=50" \
  -H "Authorization: Bearer $AURATEAM_API_KEY"
```

| Query parameter | Meaning |
|---|---|
| `actor_id` | Who acted: a user id, an API key id or an agent id. |
| `actor_type` | `user`, `api_key`, `agent`, `platform_admin` or `system`. |
| `action` | For example `login`, `login_failed`, `create`, `revoke`, `delete`, `scope_denied`. |
| `resource_type` | For example `api_key`, `user`, `project_secret`, `project_file`, `artifact`. |
| `resource_id` | The affected resource's id. |
| `workspace_id` | Only this workspace's entries. |
| `since`, `until` | A time window: entries at or after `since` and before `until`. ISO 8601 with a time zone, for example `2026-11-25T10:00:00Z`. |
| `limit` | Page size. By default 50, at most 200 (platform settings `audit.default_list_limit` and `audit.max_list_limit`). |
| `cursor` | The `next_cursor` of the previous page. |

All filters combine (AND).

## Response

Entries come newest first. Each entry has `id`, `created_at`, `org_id`, `workspace_id` (empty for org-wide actions), `action`, `resource_type`, `resource_id`, `actor_type`, `actor_id` and `details` (extra facts, never a secret value).

Paging uses a cursor. `pagination` holds `limit`, `total` (entries matching the filters), `has_next` and, while more pages follow, `next_cursor`. Pass it as `cursor` to get the next page. A cursor this API didn't return is a `422`.

```json
{
  "success": true,
  "data": [
    {
      "id": "…",
      "created_at": "2026-11-25T10:02:11Z",
      "workspace_id": "…",
      "action": "create",
      "resource_type": "api_key",
      "resource_id": "…",
      "actor_type": "user",
      "actor_id": "…",
      "details": {"name": "support-backend", "role": "member", "scopes": ["agents:read", "agents:run"]}
    }
  ],
  "pagination": {"limit": 50, "total": 1, "has_next": false, "has_previous": false}
}
```

## What an entry shows

`audit:read` shows who did what, to which resource and when, for the org (or the key's workspace). `details` carries facts about the action: names, roles and scopes of API keys, project and file paths, the tool and MCP group used, the scope and path of a refused request. It never carries a secret value, a key or a password. Two fields are cut down for readers:

- `login_failed`: the typed email is masked to its first letter and domain (`j***@example.com`).
- Webhook endpoints switched off: the URL shows only scheme and host (`https://hooks.example.com`).

Refused requests (`scope_denied`) are recorded once per key, scope and path per minute (platform setting `audit.scope_denied_dedupe_seconds`), so a key retrying in a loop doesn't flood the log.

## Reading a project secret

Every read of a project secret's value writes one entry, before the value is returned: `action` `secret_read`,
`resource_type` `project_secret`, `resource_id` the project's id, and the reader as `actor_type`/`actor_id` (`user`
for an owner or admin signed in, for example revealing it in Studio; `api_key` for a key that may read values: one
with `secrets:read`, or an admin key that may also change the project). `details` always holds `project` (its slug),
`secret` (the name, never the value), `via` (`rest`, which Studio also uses, or `mcp`) and `peer_label` (the
session's label, or `null` without one). Each reveal in Studio is a new read and a new entry.

Setting or deleting a secret also writes one entry (`secret_set` or `secret_delete`) with the same `resource_type` and
`details`. The actor is the person, or the API key by its id (for example a key that holds `secrets:write`).

```bash
curl "$AURATEAM_BASE_URL/v1/audit?action=secret_read&resource_type=project_secret" \
  -H "Authorization: Bearer $AURATEAM_API_KEY"
```

## Voice addresses

`resource_type` is `voice_address`; `action` is `voice_address.created`, `voice_address.updated`, `voice_address.enabled`, `voice_address.disabled` or `voice_address.deleted`. `details` holds `kind`, `value`, `agent_id`, `enabled` and, for a change, `changed` (the fields). When a change of the agent does it, `details.reason` is `agent_archived`, `agent_restored` or `agent_deleted` (`voice_address.disabled` for an address that was on; `voice_address.deleted` for the SIP address a deleted agent loses), and `agent_id` is that agent.

## Which rules an agent is given

`action` is `agent.rules_setting`, `resource_type` `agent`, when an agent's [`rules` setting](../agents/configure-an-agent.md#settings) changes through the API (an update, a create or a template with `mandatory_only`, a share with an override). `details` holds `from` and `to` (`all` or `mandatory_only`).

`action` is `agent.workspace_remove`, `resource_type` `agent`, when a shared agent is removed from a workspace (the entry's workspace).

## Notes

- Creating and revoking API keys is recorded in the same transaction as the change: if the entry can't be written, the key isn't created or revoked.
- Entries written before workspaces were recorded have an empty `workspace_id`: only org-wide callers see them.
