# Webhooks

Webhooks push events to your server as they happen, so you do not need to poll: calls, runs, approvals, schedules
and triggers. Every event is also kept in the [event log](../more/event-log.md), so you can replay what you missed.

## Events

| Event | Sent when |
|---|---|
| `call.started` | A call record was opened (`state: "in_progress"`). |
| `call.ended` | A call was stored as `completed` or `interrupted`. Includes duration, `ended_by`, `end_reason`, cost and variables. |
| `call.failed` | Sent instead of `call.ended` when the call failed (engine unavailable, voice unavailable, variables refused). Includes `error`. |
| `call.analyzed` | The post-call analysis finished (automatically or after a manual re-run). Adds the full `analysis` and a temporary `recording` link. |
| `call.message_taken` | A voice agent took a message on a call ([call actions](../voice/call-actions.md)): caller name, callback number (full by default), message, urgency, call link. |
| `run.queued`, `run.started`, `run.resumed` | A background run was accepted, started on a worker, or continued after a pause or a restart. |
| `run.paused` | A run paused because a tool needs a person ([tool approvals](../agents/tool-approvals.md)). |
| `run.completed`, `run.failed`, `run.cancelled` | A background run finished, failed after its last attempt, or was cancelled. |
| `approval.requested`, `approval.decided`, `approval.expired` | A tool call waits for approval, was answered, or expired (`reason`: expired or superseded). |
| `request.created`, `request.answered`, `request.expired`, `request.cancelled` | A [request](../agents/tool-approvals.md#everything-waiting-for-you-the-requests-list) was created, answered (`outcome`, `answered_by`), expired, or cancelled (`reason`, such as `run_ended`). Each `approval.*` event of a tool call is followed by its `request.*` twin. Ids, kinds and statuses only: read the request itself through the API. |
| `schedule.fired` | A [schedule](../more/schedules.md) started its run. |
| `trigger.received` | A signed [trigger](../more/triggers.md) request started its run. |
| `webhook.disabled` | Another endpoint in the workspace was switched off after repeated failures. Sent only to workspace-wide endpoints. |

Background runs (from schedules and triggers) send every `run.*` event. Chat runs send `run.paused` and the
`approval.*` and `request.*` events.

### The event catalogue

`GET /v1/webhooks/events?api_version=…` returns the catalogue of one event format: every event with its `status`
and English and Arabic descriptions, the `families` you can subscribe to with a wildcard, the known `api_versions`,
and the signature format.

- `active` events are sent today.
- `reserved` events are names held for features still to come (tasks, sessions, messages, workflows,
  documents, tests and more). Subscribing to one gets `422 EVENT_RESERVED`. The `task.*` events (a task was
  created, assigned, accepted, declined, started, blocked, progressed, completed, failed or cancelled) are reserved
  this way. When they go live they carry ids, kinds and statuses only; you read the task itself through the API.
- `deprecated` events still work until their `sunset_at` date.

You can subscribe to a family with a wildcard, such as `run.*`, when that family has an active event. An endpoint
takes up to 100 event names.

## Create an endpoint

Admins and owners create endpoints:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/webhooks" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://hooks.example.com/aurateam",
    "events": ["call.ended", "call.failed", "call.analyzed"],
    "workspace_id": "'"$WORKSPACE_ID"'",
    "description": "CRM sync"
  }'
```

| Field | Meaning |
|---|---|
| `url` | Required; a public `http(s)` address. Private and internal addresses are refused. |
| `events` | Required; at least one event name or family wildcard (`run.*`), up to 100. |
| `api_version` | The [event format](#event-formats-and-versions): `v1` (default) or a dated version such as `2026-12-01`. |
| `agent_id` | Only this agent's events (calls, runs, approvals and the rest). Without it: every agent in the workspace. |
| `workspace_id` | The workspace the endpoint belongs to (defaults to the agent's or the key's). |
| `secret` | Optional (16–200 characters). If you leave it out, a `whsec_…` secret is generated. |
| `timeout_ms` | Per-attempt timeout (100–60000; 5000 by default). |
| `enabled` | Default `true`. |

The response contains the `secret` **once**. Store it. Later reads show only `secret_hint`.

Other operations:

- `GET /v1/webhooks`, `GET/PATCH/DELETE /v1/webhooks/{webhook_id}`
- `POST /v1/webhooks/{webhook_id}/rotate-secret`: a new secret that takes effect **immediately** (the old one stops working at once).
- `POST /v1/webhooks/{webhook_id}/test`: send a `webhook.test` event now (one attempt, no retries).
- `GET /v1/webhooks/{webhook_id}/deliveries`: the delivery log (filter by `status`, `event`), kept 30 days.

Up to 20 endpoints per workspace (`409 WEBHOOK_LIMIT`).

### Call events need `voice:read`

`call.*` events carry call content: caller names, callback numbers, messages and analyses. So the same rule as the
[event log](../more/event-log.md) applies:

- An API key (or a person signed in through an identity provider) needs `voice:read` to create or update an endpoint
  whose events include a call event, `call.*` or `*`. Without it the answer is `403 INSUFFICIENT_SCOPE`. This holds
  for every update of such an endpoint, including a change of `url` or `enabled`, and for rotating its secret
  (whoever holds the secret can sign requests that look like call events). Event names are checked first, so a
  malformed or unknown name such as `call` or `*.*` gets `422`. Removing the call events is allowed,
  and deleting the endpoint is always allowed.
- Whoever last created or updated the endpoint becomes its **subscriber**. Every `call.*` delivery checks the
  subscriber again first. If the subscriber key was deleted, has expired or lacks `voice:read`, or the subscriber
  person left the organization, or the subscriber belongs to another company than the endpoint's workspace, the call
  event is not sent. Its delivery shows `status: failed` with the reason in
  `last_error`, and its content is not kept. Other events keep flowing, and these skips never count toward the
  [automatic switch-off](#automatic-switch-off).
- **Endpoints created before this rule keep working.** Nobody was recorded as their subscriber, so they keep receiving
  `call.*` events as before. The first time one is saved again (any successful `PATCH`, by an owner, an admin or a
  key with `voice:read`), the saver becomes its subscriber and the new rule applies from then on. A key without
  `voice:read` cannot save it (`403`), and the endpoint stays as it was.
- Call events skipped because a subscriber lost access are not sent later, even after the endpoint is saved again.
  Replay them from the [event log](../more/event-log.md) (`GET /v1/events`, with `voice:read`).
- The delivery log leaves out `call.*` deliveries for a key without `voice:read`.

## Payload

```json
{
  "event": "call.ended",
  "event_id": "evt_3f9a1c7e5b2d4a6f8e0c1b3d5f7a9c2e",
  "timestamp": "2026-11-24T09:41:02.512345+00:00",
  "data": {
    "call_id": "8a7c2e10-…",
    "agent_id": "c1d2e3f4-…",
    "workspace_id": "f0e1d2c3-…",
    "session_id": "3e4f5a6b-…",
    "external_call_id": "gw-20261124-000123",
    "channel": "voice_phone",
    "engine": "elevenlabs",
    "direction": "inbound",
    "state": "completed",
    "started_at": "2026-11-24T09:39:02.500000+00:00",
    "ended_at": "2026-11-24T09:41:02.500000+00:00",
    "duration_seconds": 120.0,
    "ended_by": "agent",
    "end_reason": "caller said goodbye",
    "error": null,
    "cost": {
      "schema_version": 2,
      "total": 0.25, "voice": 0.2, "delegation": 0.04, "tool": 0.01, "currency": "USD",
      "components": {"voice": 0.2, "agent": 0.04, "tools": 0.01, "waiting": 0.0, "analysis": 0.0, "storage": 0.0},
      "per_minute": 0.125,
      "call_total": 0.25,
      "engine_total": 0.25
    },
    "variables": {"name": "Sara", "caller_number": "+9665•••678"},
    "summary": null
  },
  "meta": {"api_version": "v1", "webhook_id": "0b8e5a4c-…", "attempt": 1, "idempotency_key": "evt_3f9a1c7e5b2d4a6f8e0c1b3d5f7a9c2e"}
}
```

- `data.call_id` is the id for `GET /v1/voice/calls/{call_id}`.
- Webhooks never include the transcript; fetch the call for that.
- `call.analyzed` adds `analysis` and `recording` (`{url, expires_in, format}` or `null`; the link lasts one hour by default), and fills `summary`. The link is signed again for every attempt, so a late retry still carries a working link.
- The cost fields are explained in [Call cost](call-cost.md#in-webhooks).

## Event formats and versions

Each endpoint has an `api_version`, the format its events are sent in.

- **`v1`** is the format above. Existing endpoints keep it, byte for byte.
- **Dated versions** (the first is `2026-12-01`) add `schema_version` and `context`, the same for every event:

```json
{
  "event": "run.completed",
  "event_id": "evt_6b1f0e2d4c8a4f0b9d7e5c3a1b2f4d6e",
  "timestamp": "2026-12-02T07:00:04.120000+00:00",
  "schema_version": 1,
  "context": {
    "org_id": "…", "workspace_id": "…",
    "subject": {"type": "run", "id": "…"},
    "sequence": 4,
    "agent": {"id": "…", "slug": null, "name": "Morning reporter", "version": null},
    "channel": null, "transport": null,
    "session_id": "…", "run_id": "…",
    "correlation": {"conversation_id": null, "causation_id": null, "trace_id": null},
    "source": {"kind": "control_plane", "id": null}
  },
  "data": {"run_id": "…", "agent_id": "…", "session_id": "…", "attempt": 1},
  "meta": {"api_version": "2026-12-01", "webhook_id": "…", "attempt": 1, "idempotency_key": "evt_6b1f0e2d4c8a4f0b9d7e5c3a1b2f4d6e"}
}
```

- `context.sequence` orders the events of one subject (one call, one run). A gap can mean an event you did not
  subscribe to or filtered out, not a lost one.
- `context.agent.slug` and `context.agent.version` are `null` for now; they are filled once agent slugs and versions
  ship.
- On a dated version, a `call.analyzed` body larger than 256 KB carries `fetch_url` and `truncated: true` instead of
  `analysis`; fetch the call for the full analysis.

**Upgrade an endpoint** when your receiver understands the new format:

```bash
curl -X PATCH "$AURATEAM_BASE_URL/v1/webhooks/$WEBHOOK_ID" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"api_version": "2026-12-01"}'
```

The signing secret stays the same. Events already queued keep the format they were created with, so a retry never
changes shape. The change is written to the [audit log](../more/audit-log.md). Every request carries the endpoint's
format in the `X-AuraTeam-Api-Version` header.

## Headers

| Header | Value |
|---|---|
| `X-AuraTeam-Signature` | `t=<unix seconds>,v1=<hex signature>` |
| `X-AuraTeam-Event` | The event name. |
| `X-AuraTeam-Delivery` | The delivery id (the same on every retry to this endpoint). |
| `X-AuraTeam-Webhook-Id` | Your endpoint id. |
| `X-AuraTeam-Api-Version` | The endpoint's event format: `v1` or a dated version. |
| `User-Agent` | `AuraTeam-Webhooks/1` |

## Verify the signature

The signature is an HMAC-SHA256 of `"<t>." + <raw request body>`, keyed with your full secret (including `whsec_`), as lowercase hex. Verify it against the **raw bytes** of the body; parsing and re-serialising the JSON breaks the signature.

```python
import hashlib, hmac, time

def verify_aurateam_signature(secret: str, header: str, raw_body: bytes, tolerance_seconds: int = 300) -> bool:
    parts = dict(p.split("=", 1) for p in header.split(",") if "=" in p)
    try:
        ts = int(parts.get("t", ""))
    except ValueError:
        return False
    if abs(time.time() - ts) > tolerance_seconds:
        return False
    expected = hmac.new(secret.encode(), f"{ts}.".encode() + raw_body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, parts.get("v1", ""))
```

```javascript
// Node.js
const crypto = require("crypto");
function verifyAuraTeamSignature(secret, header, rawBody, toleranceSeconds = 300) {
  const parts = Object.fromEntries(header.split(",").map((p) => p.split("=", 2)));
  const ts = Number(parts.t);
  if (!Number.isInteger(ts) || Math.abs(Date.now() / 1000 - ts) > toleranceSeconds) return false;
  const expected = crypto.createHmac("sha256", secret).update(`${ts}.`).update(rawBody).digest("hex");
  const given = Buffer.from(parts.v1 || "", "utf8");
  return given.length === expected.length && crypto.timingSafeEqual(given, Buffer.from(expected, "utf8"));
}
```

`t` is the time of each attempt; every retry is signed again.

## Delivery and retries

- Success means an HTTP `2xx` answer. Redirects are not followed.
- Each attempt times out after `timeout_ms` (5 seconds by default).
- Up to 6 attempts, waiting about 5 s, 20 s, 80 s, 320 s and 1280 s between them (about 28 minutes in total).
- The body changes between retries (`meta.attempt` goes up), so **de-duplicate on `event_id`** (also sent as `meta.idempotency_key`).
- Events may arrive out of order. Use `timestamp` and the call's `state`.
- A webhook failure never affects the call.

## Automatic switch-off

After 15 events in a row fail every attempt, the endpoint is switched off (`enabled: false`, with `disabled_at` and `disabled_reason`) and a `webhook.disabled` event goes to the workspace's other endpoints. Fix your receiver, then turn it back on with `PATCH /v1/webhooks/{webhook_id}` `{"enabled": true}`, which also resets the failure count.

## Initiation webhooks

A second kind of endpoint, `kind: "initiation"`, lets you set call variables and overrides before the agent speaks. See [Call variables](../voice/call-variables.md#initiation-webhook).
