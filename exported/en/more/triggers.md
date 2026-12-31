# Inbound triggers

A trigger lets another system start an agent run, or a [workflow](workflows.md#start-it-automatically), by sending a signed HTTP request: a new order, a form sent, an
alert. The request needs no API key; it is signed with the trigger's own secret. Each run is a
[background run](observability.md#background-runs-and-cancelling).

## Create a trigger

Owners, admins and company builders create triggers. API keys also need `triggers:write` and `agents:run` (for a workflow target,
`workflows:write`).

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/triggers" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{
    "name": "New order",
    "target": {"type": "agent", "agent_id": "<agent id>"},
    "input_template": "A new order arrived: {{body.order_id}}. Full payload: {{payload}}",
    "workspace_id": "<workspace id>"
  }'
```

The response contains:

- `secret` (`trsec_…`), shown **once**. Store it where the sending system can use it. Later reads show only
  `secret_hint`.
- `url_path`: `/v1/triggers/{trigger_id}`, the address to send to (after your `$AURATEAM_BASE_URL`).

Placeholders in `input_template`: `{{payload}}` (the raw body), `{{body.<field>}}` (a field of a JSON body),
`{{trigger.name}}` and `{{received_at}}`.

### Start a workflow

Use `"target": {"type": "workflow", "workflow_id": "<workflow id>"}`. The run reads the body as
[`{{start.data.<field>}}`](workflows.md#what-the-run-knows-about-its-start), and `input_template`, if set, is its
`{{input}}`; the body's text is marked as data there. The trigger then also shows `last_status` (`fired`, `skipped` or
`refused`) and `last_error`. A deleted or broken workflow answers the sender `422 TRIGGER_TARGET_UNAVAILABLE`, and the
workflow's limit on automatic starts answers `429`. Its runs are listed like an agent's, without `session_id`,
`agent_id` or `input`, and have no messages; read one with
`GET /v1/workflows/{workflow_id}/runs/{run_id}`. The list shows the runs of the trigger's current target type.

## Retry safely

Send an `Idempotency-Key` header with the create (your own value: letters, digits and `. _ : -`). If the answer is lost, send
the same request with the same key: you get the trigger the first one made, not a second one. The key with another
request is `409 IDEMPOTENCY_KEY_REUSED`. A key counts for your own sign-in or API key, in the workspace, for as long as the
trigger exists: after you delete it, the same request makes a new one.

The secret is shown only once, so a repeated answer never carries it. If you lost the first answer,
[rotate the secret](#manage-triggers) to get a new one.

## Send a signed request

Sign exactly like AuraTeam signs its [webhooks](../calls/webhooks.md#verify-the-signature):

- Header: `X-AuraTeam-Signature: t=<unix seconds>,v1=<hex>`.
- `v1` is the HMAC-SHA256 of `"<t>." + <raw request body>`, keyed with the **full** secret (including `trsec_`),
  as 64 lowercase hex characters.
- `t` is the current time in whole seconds, without leading zeros. No spaces in the header, and only these two keys.
- Sign the exact bytes you send. Serialise the JSON once and send that string.

**curl** (use `--data-binary`, so the body is sent byte for byte):

```bash
SECRET="trsec_..."        # the trigger's secret
BODY='{"order_id": "A-1001", "status": "paid"}'
T=$(date +%s)
SIG=$(printf '%s.%s' "$T" "$BODY" | openssl dgst -sha256 -hmac "$SECRET" | awk '{print $NF}')
curl -X POST "$AURATEAM_BASE_URL/v1/triggers/$TRIGGER_ID" \
  -H "Content-Type: application/json" \
  -H "X-AuraTeam-Signature: t=$T,v1=$SIG" \
  --data-binary "$BODY"
```

**Node.js** (18 or later):

```javascript
const crypto = require("crypto");

async function sendTrigger(baseUrl, triggerId, secret, payload) {
  const body = JSON.stringify(payload);
  const t = Math.floor(Date.now() / 1000);
  const v1 = crypto.createHmac("sha256", secret).update(`${t}.${body}`).digest("hex");
  const res = await fetch(`${baseUrl}/v1/triggers/${triggerId}`, {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-AuraTeam-Signature": `t=${t},v1=${v1}` },
    body,
  });
  return res.json();
}
```

**Python**:

```python
import hashlib, hmac, json, time, urllib.request

def send_trigger(base_url: str, trigger_id: str, secret: str, payload: dict) -> dict:
    body = json.dumps(payload).encode()
    t = int(time.time())
    v1 = hmac.new(secret.encode(), f"{t}.".encode() + body, hashlib.sha256).hexdigest()
    request = urllib.request.Request(
        f"{base_url}/v1/triggers/{trigger_id}",
        data=body,
        method="POST",
        headers={"Content-Type": "application/json", "X-AuraTeam-Signature": f"t={t},v1={v1}"},
    )
    with urllib.request.urlopen(request) as response:
        return json.load(response)
```

A good request answers `202` with `data: {trigger_id, run_id, status: "queued"}`. A `run.queued` and a `trigger.received`
event are sent.

## A trigger that makes a phone call

`target` may be `{"type": "call", …}` as for [schedules](schedules.md#schedule-a-phone-call). A signed request then
stores one call and answers `202` with `outbound_call_id` (`run_id` is empty).

- `to` may be exactly `{{body.<field>}}`: **the sender of the request then chooses whom you call**, so guard the
  trigger's secret. The number goes through the same rules as any call (countries, calling hours, do-not-call, your
  limits) and never through a private phone system. A fixed number stays fixed.
- A variable's text may use `{{body.<field>}}`; instructions never do. These values are text from outside.
- While this trigger's call to a number is open, another request for that number gets `409 OUTBOUND_CALL_ALREADY_OPEN`
  with the open call's id in `data.outbound_call_id`. Nothing is stored, so the same request may be sent again later.
- When the request chose the number and it may not be called (the do-not-call list, a destination that is not allowed),
  the answer is the same `422 OUTBOUND_DESTINATION_REFUSED` for every such reason. The true one is in the trigger's
  `last_error`.
- Switching off, deleting or changing the `target` of a trigger cancels its waiting calls, as for a schedule.
- Any other refusal answers with its own code and is kept in the trigger's `last_error`.

Without `voice:read` the call target is partly [hidden](schedules.md#schedule-a-phone-call).

## Where the answers appear

Each request is a run and a conversation of its own. The conversation belongs to the trigger, not to a person, so it
is **not** in anyone's chat list. Read it from the trigger instead:

- `GET /v1/triggers/{trigger_id}/runs`: the trigger's recent runs, newest first. Each has `started_at`, `status`
  (`queued`, `running`, `paused`, `completed`, `failed`, `cancelled`), the start of the message it sent (`input`),
  the start of the answer (`output`), `error` for a failed run (owners and admins only), `session_id` and `agent_id`. Paged with `page` and
  `limit` (at most 100); filter with `status`. A run that has not started yet has no `input` or `output` yet.
- `GET /v1/triggers/{trigger_id}/runs/{run_id}/messages`: that run's whole conversation (the message the trigger
  built and the agent's reply), read-only. Owners and admins can add `include=tool_calls` for the tool calls.

Anyone who can read the trigger can read its runs: every person of the organization (members too; the Studio shows
the triggers of the workspace you are in), and API keys of the trigger's workspace, or company keys, holding
`triggers:read`. Another workspace's key or another organization gets
`404`. A key without `triggers:read` gets `403 INSUFFICIENT_SCOPE`. A call that speaks for an end user
(`X-AuraTeam-End-User`) gets `404`.

**Run details are for owners and admins.** A run's error and its tool calls are shown only to org owners and admins
(people and admin API keys), as on [`GET /v1/runs/{run_id}`](observability.md). Members, and member API keys, see
each run's status, the message it sent and the answer: the runs list has no `error` field for them, and
`include=tool_calls` is ignored. Every person of the organization can read every trigger, so the details stay with the
roles that already see them.

The end user `trigger:…` is reserved for these runs: an `X-AuraTeam-End-User` header that starts with `trigger:` is
refused with `422`.

Org owners and admins can also open the conversation as before: `GET /v1/runs/{run_id}` gives the `session_id`, then
`GET /v1/agents/{agent_id}/sessions/{session_id}/messages`. A schedule's runs are the creator's own conversations while they are there, then the schedule's.

## Rules

The numbers below are the defaults; the platform operator can change them.

- **Time window:** `t` must be within 5 minutes of the server's clock.
- **Each signature works once.** Sending the same signed request again gets `409 TRIGGER_REPLAYED`. To retry, sign
  again with a new `t`.
- **One answer for every refusal:** an unknown or disabled trigger, a malformed signature header, a `t` outside
  the window and a wrong signature all get
  `401 TRIGGER_SIGNATURE_INVALID`, so the address reveals nothing.
- **Size:** at most 64 KB of body (`413 PAYLOAD_TOO_LARGE`).
- **Rate:** 60 requests a minute per trigger and 120 per sending address (`429`), and every run counts against your
  org's message limit.
- **Runs are end-user runs.** A trigger's runs carry the end user `trigger:<trigger_id>`: they never load the
  creator's personal memory and follow the [project rules](projects.md) for end users. The creator only authorises
  them, and the trigger goes on when they are gone. Revoking the API key it acts for switches it off. When it cannot
  start (the company is suspended, the target is gone) the request gets `422 TRIGGER_TARGET_UNAVAILABLE`. A run's
  conversation and its approvals are for owners, admins and whoever may edit the trigger now; an approval request is
  addressed to whom the run was started with, also after an edit.
- **Other errors:** `409 TRIGGER_LIMIT` when creating more than 100 triggers in a workspace, and `429 QUEUE_FULL`
  when too many runs are waiting in your org (try again later).

## Manage triggers

- `GET /v1/triggers`, `GET /v1/triggers/{trigger_id}` (shows `last_received_at`, `last_run_id`, `receive_count`)
- `GET /v1/triggers/{trigger_id}/runs` and `GET /v1/triggers/{trigger_id}/runs/{run_id}/messages`: see
  [Where the answers appear](#where-the-answers-appear)
- `PATCH /v1/triggers/{trigger_id}`: name, description, target, template, `enabled`
- `DELETE /v1/triggers/{trigger_id}`
- `POST /v1/triggers/{trigger_id}/rotate-secret`: a new secret, shown once. The old one stops working at once
  (unless your operator set a grace period).

Whoever changes a trigger or rotates its secret becomes the one its runs are authorised by. An API key that does
this must be an admin or builder key holding the target's scope (`agents:run` or `workflows:write`), or the call is
refused with `403`. A `PATCH` that only sets `enabled` to `false` needs no target scope and leaves that unchanged.

## In the Studio

**Triggers** (Operate group) shows each trigger's full address, agent, last request and count. Creating a trigger or
rotating its secret opens a dialog with the secret and ready-made curl, Node and Python snippets. The secret is
shown only in that dialog.

**Recent runs** on a trigger's card opens the trigger's page. It lists the trigger's runs: time, status, the start of
the message it sent and the start of the answer (owners and admins also see a failed run's error). Select a run to
read its whole conversation (owners and admins also see its tool calls). The conversation is
read-only: you cannot reply in it. Members see the runs too; only owners, admins and company builders change the trigger.
