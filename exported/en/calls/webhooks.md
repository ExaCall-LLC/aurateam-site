# Webhooks

Webhooks push events to your server as they happen, so you do not need to poll: calls, runs, approvals, schedules
and triggers. Every event is also kept in the [event log](../more/event-log.md), so you can replay what you missed.

## The result of an outbound call

One outbound call has one result: `call.ended`, `call.failed` or `call.missed`. You do not get `call.failed` twice for it, whatever happens later (a late report from the phone network, a cancel).

The one correction: `call.failed` with `result_unknown: true` means we do not know how the call went: whether it was placed at all, or how an answered call ended when its record is missing. If the call did connect, its `call.ended` follows, and that is the truth. With `result_unknown: false` the result is certain and no other result follows: no `call.ended` is sent after it. `result_unknown` says whether the outcome may still be corrected; whether the phone rang is said by [`rang`](../voice/outbound-calls.md#did-the-phone-ring) alone.

`call.completed` is still sent once when the call is in the call log, also after such an early `call.failed`.

## Events

| Event | Sent when |
|---|---|
| `call.started` | A call record was opened (`state: "in_progress"`). |
| `call.ended` | A call was stored as `completed` or `interrupted`. Includes duration, `ended_by`, `end_reason`, cost and variables. An `interrupted` call (cut off before its end was saved) has `result_unknown: true`: if its real end arrives afterwards, one more `call.ended` follows, and that is the truth. |
| `call.failed` | Sent instead of `call.ended` when the call failed (engine unavailable, voice unavailable, variables refused). Includes `error`. On an [outbound call](../voice/outbound-calls.md), `result_unknown` says whether the outcome may still be corrected (whether the phone rang is in `rang`): see [the result of an outbound call](#the-result-of-an-outbound-call). A waiting outbound call that ends with no stored call record has [another shape](#events-with-no-call_id): `outbound_call_id` and `reason`, with no `call_id` and no `error`. |
| `call.analyzed` | The post-call analysis finished (automatically or after a manual re-run). Adds the full `analysis` and a temporary `recording` link. |
| `call.completed` | Once per call, after `call.ended` or `call.failed`, when the transcript, recording and analysis are settled. For an `interrupted` call it goes out once with what was saved (`result_unknown: true`); a correction comes only as `call.ended`. Everything about the call in one event: see [Which call event to use](#which-call-event-to-use). An outbound call's `rang` is not on it: it is on the call itself and on its three result events, `call.failed`, `call.missed` and `call.ended`. |
| `call.planned` | An outbound call was stored to wait ([a call that waits](../voice/outbound-calls.md#a-call-that-waits)): `outbound_call_id`, `reason`, `expires_at` ([all fields](#events-with-no-call_id)). `reason` is `null` for a call made by a schedule or a trigger. There is no `call_id` yet. |
| `call.missed` | A waiting call reached `expires_at` without being dialled: `outbound_call_id`, `reason`. `reason` is `null` when none was recorded, as for a schedule's or trigger's call that was never tried. |
| `call.message_taken` | A voice agent took a message on a call ([call actions](../voice/call-actions.md)): `call_id`, `call_link`, and `message` with `caller_name`, `callback_number` (full by default), `message` and `urgency`. |
| `run.queued`, `run.started`, `run.resumed` | A background run was accepted, started on a worker, or continued after a pause or a restart. |
| `run.paused` | A run paused because a tool needs a person ([tool approvals](../agents/tool-approvals.md)). |
| `run.completed`, `run.failed`, `run.cancelled` | A background run finished, failed after its last attempt, or was cancelled. Their fields are listed [below](#fields-of-run-events). Read the answer from the run. |
| `approval.requested`, `approval.decided`, `approval.expired` | A tool call waits for approval, was answered, or expired (`reason`: expired or superseded). |
| `request.created`, `request.answered`, `request.expired`, `request.cancelled` | A [request](../agents/tool-approvals.md#everything-waiting-for-you-the-requests-list) was created, answered (`outcome`, `answered_by`), expired, or cancelled (`reason`, such as `run_ended`). Each `approval.*` event of a tool call is followed by its `request.*` twin. Ids, kinds and statuses only: read the request itself through the API. |
| `automation.stopped` | A schedule, trigger or subscription was switched off because the API key it acts for was revoked (`kind`, `id`, `name`, `reason`). |
| `schedule.fired` | A [schedule](../more/schedules.md) started its run. |
| `schedule.missed` | A schedule's run did not happen; `due_at`, `outcome` and `reason` say which and why. |
| `automation.loop_stopped` | An automation did not start work because its chain reached a [loop limit](../more/schedules.md#automation-loops). |
| `trigger.received` | A signed [trigger](../more/triggers.md) request started its run. |
| `webhook.disabled` | Another endpoint in the workspace was switched off after repeated failures: `webhook_id`, `url`, `reason`, `failures`. Sent only to workspace-wide endpoints. |
| `agent.version_published` | A new [version](../agents/versions.md) of an agent was published: `agent_id`, `version` (number), `content_hash`, `reason`. |
| `agent.alias_moved` | An alias now points to another version: `agent_id`, `alias`, `from_version` (`null` the first time), `to_version`, `reason`. |
| `transcription.completed`, `transcription.failed` | A [transcription](../more/transcriptions.md#webhooks) finished or failed. |
| `transcription.speaker_roles.completed`, `transcription.speaker_roles.failed` | Naming the speakers of a transcription finished or failed. |

Background runs (from schedules and triggers) send every `run.*` event. Chat runs send `run.paused` and the
`approval.*` and `request.*` events.

### Fields of run events

Every `run.*` event carries `run_id`, `agent_id` and `session_id`. The rest differs:

| Event | Also in `data` |
|---|---|
| `run.queued` | nothing else (no `attempt`) |
| `run.started`, `run.resumed` | `attempt` |
| `run.completed` | `attempt`; on a dated version also `cost` and `usage` (`input_tokens`, `output_tokens`, `reasoning_tokens`). `v1` endpoints get neither: read the cost from the run |
| `run.failed` | `attempt`, and `error` when a reason is known |
| `run.cancelled` | `attempt`, and `cancelled_by` or `reason` when known |
| `run.paused` of a background run | `attempt`; for a tool approval also `reason`, `pause_reason`, `pending_approvals`, `expires_at` |
| `run.paused` of a chat run | `pending_approvals`, `expires_at` (no `attempt`) |

Treat every field other than the first three as optional.

### Which call event to use

**Need everything? Subscribe to `call.completed`** and set `include`. It is sent once for every finished call, also
when analysis is off, when there is no recording, after a call the platform restart interrupted, and for an outbound
call that never connected.

| You want to | Use |
|---|---|
| Show a live call | `call.started` |
| Know at once that a call is over, or that it could not run | `call.ended`, `call.failed` |
| Get the analysis as soon as it is ready, also after a manual re-run | `call.analyzed` (not sent when analysis is off) |
| Store the finished call: analysis, recording, transcript | `call.completed` |

A `call.*` subscription includes `call.completed`, also on endpoints created before it existed. If you list event
names, add it. Calls stored before `call.completed` was introduced do not send it.

After a long outage a queued `call.completed` can arrive late, as any webhook can; the payload carries the call's own times.

`call.completed` waits for the recording and the analysis at most 10 minutes (a platform setting). `parts` says how
each one ended:

| State | Meaning |
|---|---|
| `ready` | It is there. |
| `off` | Recording or analysis is switched off. |
| `failed` | Making it failed (`analysis.error` says why). |
| `none` | There is nothing: no speech, no recording made or kept by the platform, or a call that never ran. |
| `timed_out` | Not finished within the limit. A later analysis still arrives as `call.analyzed`; `call.completed` is not sent again. |
| `withheld` | The call had secret variables and no masked copy of what was said exists, so nothing written from it is sent (below). |

Its `data` is the usual call data with `analysis` (or `null`), `recording` (`{url, format, expires_in}` or `null`),
`parts`, and, when the endpoint includes them, `transcript` and `tool_calls`. Example for an outbound call:

```json
{
  "event": "call.completed",
  "event_id": "evt_9c1d4b7a2e8f4c0a9b3d5e7f1a2c4b6d",
  "timestamp": "2026-12-22T09:41:19.204113+00:00",
  "data": {
    "call_id": "8a7c2e10-…",
    "agent_id": "c1d2e3f4-…",
    "workspace_id": "f0e1d2c3-…",
    "session_id": "3e4f5a6b-…",
    "external_call_id": "gw-20261222-000123",
    "channel": "voice_stream",
    "engine": "cascade",
    "direction": "outbound",
    "state": "completed",
    "started_at": "2026-12-22T09:39:02.500000+00:00",
    "ended_at": "2026-12-22T09:41:02.500000+00:00",
    "duration_seconds": 120.0,
    "ended_by": "agent",
    "end_reason": "caller said goodbye",
    "error": null,
    "cost": {"schema_version": 2, "total": 0.25, "currency": "USD", "call_total": 0.253, "engine_total": 0.25},
    "variables": {"name": "Sara", "called_number": "+9665•••678"},
    "summary": "The customer confirmed the delivery time.",
    "outbound_call_id": "5b2f9a64-…",
    "source": null,
    "analysis": {
      "status": "completed",
      "summary": "The customer confirmed the delivery time.",
      "sentiment": "positive",
      "frustration": "low",
      "success": true,
      "success_reason": "Delivery time confirmed.",
      "data": {"delivery_slot": "morning"},
      "analyzed_at": "2026-12-22T09:41:18.900000+00:00",
      "model": "openai:gpt-5-mini",
      "cost": 0.003
    },
    "recording": {"url": "https://files.example.com/…", "format": "opus", "expires_in": 3600},
    "parts": {"transcript": "ready", "recording": "ready", "analysis": "ready"},
    "transcript": [
      {"role": "assistant", "text": "Hello Sara, I am calling about your delivery.", "at": 0.8},
      {"role": "user", "text": "Yes, tomorrow morning is fine.", "at": 5.2}
    ],
    "tool_calls": [
      {"name": "lookup_order", "at": null, "duration_ms": 240.0, "ok": true,
       "arguments": {"order": "A-1042"}, "result": "{'status': 'out for delivery'}"}
    ]
  },
  "meta": {"api_version": "v1", "webhook_id": "0b8e5a4c-…", "attempt": 1, "idempotency_key": "evt_9c1d4b7a2e8f4c0a9b3d5e7f1a2c4b6d"}
}
```

The `analysis`, `recording` and cost fields are the same as in `call.analyzed`.

### Transcript and tool calls

Set `include` on an endpoint to add call content to `call.ended`, `call.failed`, `call.analyzed` and `call.completed`:

```bash
curl -X PATCH "$AURATEAM_BASE_URL/v1/webhooks/$WEBHOOK_ID" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"include": ["transcript", "tool_calls"]}'
```

- `transcript`: `[{role, text, at}]`, the same turns as `GET /v1/voice/calls/{call_id}` (`at` is seconds since the
  call started). Values of secret call variables (`secret__…`, four characters or more) are shown as `[redacted]`
  (see *Secrets* below).
  Phone numbers that the caller or the agent said are not changed, as in the Calls API.
- `tool_calls`: `[{name, at, duration_ms, ok, arguments, result}]` for the tools used on the call. Secrets and
  credential-like values are masked and results are cut at 500 characters. On a call with secret variables,
  `arguments` and `result` are `null`. What is available depends on who ran the
  tool:
  - Tools the voice model ran itself (knowledge search, handing a question to the agent, connected tool servers, call
    actions such as transfer or take a message): with `at`. A connected tool server's tool keeps only the shape of the
    arguments and the size of the answer.
  - Tools the agent ran while answering (the speech-to-text pipeline, and questions handed to the agent): with
    arguments and result; `at` is `null`.
- Setting `include` needs `voice:read`, like call events. `[]` turns it off. It is empty by default, and endpoints
  without it receive exactly what they did before.
- The content is read when each delivery is made. It is not stored in the event log or the delivery log, so
  `GET /v1/events` never returns it.

### Secrets

On a call with secret variables, the summary, the analysis, the transcript sent here and the agent's `end_reason`
are made from a copy of the words masked during the call. When that copy does not exist, `summary`, `end_reason` and
`analysis` are `null` (in `call.ended`, `call.analyzed` and `call.completed`), transcript text is `[redacted]` and
`parts` says `withheld`. The accent check's notes are never sent for such a call. A secret variable with an empty value
hides nothing, so a call whose secret variables are all empty is not treated as a call with secrets.

Masking has limits:

- Only the exact value is masked. A secret that is spelled out, split across turns, or written differently by speech
  recognition is not recognised.
- Values shorter than four characters are not masked.
- **Recording audio is never masked.** Whoever can open the recording link hears what was said.
- The Calls API and the stored transcript are unchanged.

### Outbound calls

Every event of an [outbound call](../voice/outbound-calls.md) carries `outbound_call_id` (the id returned when you
started the call) and `source`, also when the call never connected (when such a call has a record, its `variables` hold
the public variables of your request). On an event with a `call_id`, `source` is `null`. On `v1` endpoints these two new fields are on `call.completed` only, so that the
bodies of the older events do not change; dated versions have them on every event of the call. One exception: an event
with no `call_id` carries them on `v1` too, as nothing else names the call. Those are `call.planned`, `call.missed`, and
a `call.failed` of a waiting call that has no call record (every other `call.failed` has a `call_id`). `call.failed` of an
outbound call also adds `result_unknown`, on `v1` too. `call.failed`, `call.missed` and `call.ended` of an outbound
call add `rang` (`yes`, `no` or `unknown`: [did the phone ring](../voice/outbound-calls.md#did-the-phone-ring)), on
`v1` too.

#### Events with no `call_id`

`call.planned`, `call.missed` and a `call.failed` of a waiting call that has no call record carry only these fields in
`data`: `outbound_call_id`, `agent_id`, `workspace_id`, `direction` (`"outbound"`), `state` (`waiting`, `missed` or
`failed`), `reason`, `expires_at`, `source` (`"api"`, `"schedule"` or `"trigger"`: what made the call) and `source_id`
(the schedule or trigger, else `null`). `call.missed` adds `rang`; this `call.failed` adds `rang` and `result_unknown`.
A receiver that expects `call_id` on every `call.*` event breaks on these: read `outbound_call_id`.

### Calls on a chosen version

A browser call started on a [chosen version or the draft](../agents/versions.md#try-another-version-or-the-draft-on-a-browser-call)
is a real call and sends the same events, with one more field on every one of them, `v1` endpoints included:
`agent_version` (`"draft"` or the version number). Other calls do not have the field. If your app acts on calls,
check it.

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
takes up to 100 event names (a platform setting).

## Create an endpoint

Admins, owners and a company's builders create endpoints (an API key also needs the `webhooks:write` scope; `webhooks:read` to list them):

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
| `events` | Required; at least one event name or family wildcard (`run.*`), up to 100 by default. |
| `api_version` | The [event format](#event-formats-and-versions): `v1` (default) or a dated version such as `2026-12-01`. |
| `include` | Optional: `transcript`, `tool_calls` ([call content](#transcript-and-tool-calls)). |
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
- `GET /v1/webhooks/{webhook_id}/deliveries`: the delivery log (filter by `status`, `event`), kept 30 days by default.

Up to 20 endpoints per workspace by default, initiation webhooks included (`409 WEBHOOK_LIMIT`).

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
- While call events are refused, the endpoint itself says so: `GET /v1/webhooks` and `GET /v1/webhooks/{webhook_id}`
  return `call_content_refused` (`reason`, `message`, `message_ar`; otherwise `null`). To fix it, a member of the
  company saves the endpoint, or an API key with `voice:read` owns it (save the endpoint with that key). Saving it as a
  person who is not a member does not help.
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
- The transcript and the tool calls are sent only to endpoints that [include them](#transcript-and-tool-calls).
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
  An event of an outbound call with no `call_id` (`call.planned`, `call.missed`, and a `call.failed` of a waiting
  call with no call record) has a one-off `subject.id` (`evt:…`): match these by `data.outbound_call_id`.
- `context.agent.slug` and `context.agent.version` are `null` for now; they are filled once agent slugs and versions
  ship.
- On a dated version, a `call.analyzed` body larger than 256 KB (a platform setting) carries `fetch_url` and `truncated: true` instead of
  `analysis`; fetch the call for the full analysis.
- On every version, a `call.completed` body, or a body with `include`d content, that is larger than 256 KB leaves out
  `transcript` and `tool_calls` first, then `analysis`, and carries `fetch_url` and `truncated: true`. Fetch the call
  from `fetch_url`.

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
- By default up to 6 attempts, waiting about 5 s, 20 s, 80 s, 320 s and 1280 s between them (about 28 minutes in total). These are platform settings.
- The body changes between retries (`meta.attempt` goes up), so **de-duplicate on `event_id`** (also sent as `meta.idempotency_key`).
- Events may arrive out of order. Use `timestamp` and the call's `state`.
- A webhook failure never affects the call.

## Automatic switch-off

After a set number of events in a row fail every attempt (15 by default), the endpoint is switched off (`enabled: false`, with `disabled_at` and `disabled_reason`) and a `webhook.disabled` event goes to the workspace's other endpoints. Fix your receiver, then turn it back on with `PATCH /v1/webhooks/{webhook_id}` `{"enabled": true}`, which also resets the failure count.

Each endpoint says how it is doing in `health`:

| `health` | Meaning |
|---|---|
| `ok` | Nothing is wrong, or a person turned the endpoint off (also one that was switched off automatically before). |
| `failing` | Still on, but several events in a row failed every attempt (10 by default). One success returns it to `ok`. |
| `switched_off` | Switched off after repeated failures. |

`GET /v1/webhooks?health=failing` and `?health=switched_off` list the endpoints that need attention.

**While an endpoint is off, events are not delivered to it.** A delivery that was waiting for a retry is marked failed only if the retry comes due while the endpoint is off; turn the endpoint on before then and it is still sent. The events stay in the [event log](../more/event-log.md) for as long as the log keeps them (30 days by default). Read them with `GET /v1/events` (call events also need `voice:read`). Turning the endpoint on does not send them.

### Who is told

When an endpoint becomes `failing` or `switched_off`, the company's admins and the organization's owners and admins who are members of that company get a notice in their Studio inbox. The notice names each endpoint by the name you gave it (its description), or by its id when it has none, never by its address. A name that looks like it holds an address (with `://`, a host followed by a path, or a user and password before a host) is left out, and the id is used. While a notice is unread, further endpoints of the same workspace in the same state join it instead of making new ones. It is removed with the endpoint, the workspace or the person. The same state of one endpoint is announced at most once in 24 hours. **Nobody is told outside AuraTeam**: there is no email or message, so someone has to open the Studio to see it. In a company with its own sign-in, only people who belong to that company with an admin role and have signed in at least once are told: a person of the whole organization who is an admin only through the company's sign-in is not. An organization admin can turn these notices off with the setting `webhooks.notify_admins` (on by default).

A notice is read with `GET /v1/inbox` (`kind: "notice"`, with `notice_type`, `link`, and the Arabic text in `title_ar` and `instruction_ar`) and dismissed with `PATCH /v1/inbox/{item_id}` `{"status": "dismissed"}`. It cannot be answered.

## Initiation webhooks

A second kind of endpoint, `kind: "initiation"`, lets you set call variables and overrides before the agent speaks. See [Call variables](../voice/call-variables.md#initiation-webhook).
