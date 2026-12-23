# Tool approvals and paused runs

Some tool calls should not run until a person says yes: a refund, an email to a customer, a change in another
system. Mark such tools as needing approval, and a run that wants to call one **pauses** until someone answers.

## Choose which calls need approval

Approval is set per tool attachment, when you attach the tool or later with `PATCH`. Only owners and admins can set
or change it.

```bash
curl -X PATCH "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID/tools/$LINK_ID" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"approval": {"mode": "none", "functions": {"issue_refund": "confirm"}, "voice_policy": "refuse"}}'
```

| Field | Values | Meaning |
|---|---|---|
| `mode` | `none` / `confirm` | `confirm`: every call of this attachment waits for approval. |
| `functions` | `{name: "none" \| "confirm"}` | Per function (the name the model sees). Wins over `mode`. |
| `voice_policy` | `allow` / `refuse` | Voice calls never pause. `refuse`: the tool is not run and the agent hears a short refusal. `allow`: it runs without approval. |

A field you leave out follows your org's `approvals.*` setting, then the platform default (`none`: tools run at once).

Where a pause is not possible, the tool is not run and the model is told it was refused: workflow steps, the
[MCP server](../more/mcp-server.md) and agent tests.

## When a run pauses

In chat (`POST /v1/agents/{agent_id}/messages`):

- **Streaming:** one `tool_approval_required` event per waiting call (`run_id`, `tool_call_id`, `tool`, `arguments`,
  `kind`, `expires_at`), then `run_end` with `status: "paused"`.
- **Sync:** the answer has `status: "paused"`, `pending_approvals` and `expires_at`.
- A `run.paused` [webhook](../calls/webhooks.md) event is sent, and one `approval.requested` per waiting call.

Read what is waiting:

```bash
curl "$AURATEAM_BASE_URL/v1/runs/$RUN_ID/approvals" -H "Authorization: Bearer $AURATEAM_API_KEY"
```

`data` has `status`, `pause_reason` (`approval` or `uncertain_effect`), `pending`, `expires_at`, `decisions` (answers
so far) and, for an expired pause, `expired_reason`. Arguments are shown so the approver can decide; secrets are
masked.

Credential-like text inside a value is hidden too (`db_password=…`, `api_key: …`, `Authorization: …`, a password in a
URL), in arguments, proposed values and feedback questions, here and in requests and events. You always see the whole
action: only the credential's value is hidden, never what follows it. The value ends at a space, a quote, a backslash or a
shell or URL separator (`& | ; < > ( )` and similar), so part of a password that holds one of these can stay visible. The tool
receives the original values when you approve. If a proposed `input` value shows `[redacted]`, type the whole value
again: the marker is refused.

Each pending call has a `kind`:

| `kind` | How to answer |
|---|---|
| `confirm` | `approved: true` or `false`. |
| `input` | `approved: true` and `values` with a value for every field in `fields`. |
| `feedback` | `approved: true` and `selections`: the chosen option labels per question. |
| `unsupported` | Can only be rejected. |

## Everything waiting for you: the requests list

`GET /v1/requests` lists every open request you may answer, across runs: tool calls of paused agent runs (chat and
background runs, including runs that work on an [inbox task](../more/blueprints-rules-inbox.md#inbox)) and the human
gates of paused [workflow](../more/workflows.md) runs. Newest first, cursor-paged. Studio's **Inbox → Approvals**
reads it.

```bash
curl "$AURATEAM_BASE_URL/v1/requests?status=open&kind=approval&kind=input&kind=choice" \
  -H "Authorization: Bearer $AURATEAM_API_KEY"
```

Each request has:

| Field | Meaning |
|---|---|
| `id` | Stable while the request is open. A run that asks again (a new pause) makes new requests with new ids. |
| `kind` | `approval` (approve or reject; also a call that can only be rejected), `input` (fill fields) or `choice` (pick options). |
| `subject` | A tool call: `tool`, `arguments` (secrets masked), `call_kind` and the `fields` or `questions` to fill. A gate: `step_id` and `step_name`. Either, for a schedule that runs without its creator: `schedule_name`. |
| `sender` | Who asks: the agent (`kind: "agent"`) or the workflow (`kind: "workflow"`), with its name. |
| `recipient_address` | Whom it is addressed to: `person://id/…` or `app://id/…`, the person or key that started the conversation (for a trigger run, the trigger's creator). For a schedule that runs without its creator: the key that made it, else `null`, which means whoever may edit the schedule. |
| `run_id`, `pause_token`, `tool_call_id` | The run and pause it belongs to (tool calls). |
| `workflow_run_id`, `workflow_id`, `step_id` | The workflow run and step (gates). |
| `task` | The inbox task the run works on (`id`, `title`), if any. |
| `earlier_decisions` | Answers already given in the same run, so a second request for the same task is told apart from the first. |
| `expires_at` | When the pause expires unanswered. A gate has one only when its step sets `review_timeout_seconds`, and then `subject.on_timeout` says what happens. |

Filters: `kind` (repeat it for several), `run_id`, `workflow_run_id`, `task_id` and `workspace_id`. `status` is
`open` (the default), `answered`, `expired` or `cancelled` ([answered requests](#requests-already-answered)); any
other value is a `422`. `limit` is capped by the setting `requests.max_list_limit` (200; the default page is
`requests.default_list_limit`, 50), and `pagination.total` counts every request of that status you may see. The open
list leaves out expired pauses, answered gates, uncertain effects and finished runs.

**Who sees a request is who may answer it.** A run's calls: the person or API key that started the conversation, or
an org owner or admin, in the run's workspace, and only the caller's own end user's runs when it speaks for one. A
gate: the person or key that started the workflow run, or an org owner or admin. A workspace API key sees only its
workspace. API keys need `requests:read`.

**Answer an agent's tool call** one at a time with `POST /v1/requests/{request_id}/answer` (next section), or a whole
run at once with `POST /v1/runs/{run_id}/approvals` ([Answer](#answer)). A call you answered leaves the open list (it
is in `status=answered`) while the other calls of its run still wait. A workflow gate is answered with the same route
(its run then goes on at once: `202`, `workflow_run.status: "queued"`) or on the workflow step routes (see
[Human in the loop](../more/workflows.md#human-in-the-loop)).

### Requests already answered

An agent's tool calls stay readable after they are closed, so you can see who approved the earlier calls of a run
that still waits for the rest:

```bash
# Every answered call of one run
curl "$AURATEAM_BASE_URL/v1/requests?status=answered&run_id=$RUN_ID" \
  -H "Authorization: Bearer $AURATEAM_API_KEY"

# One request, whatever its status
curl "$AURATEAM_BASE_URL/v1/requests/$REQUEST_ID" \
  -H "Authorization: Bearer $AURATEAM_API_KEY"
```

`status` is `answered` (someone answered it), `expired` (its pause expired unanswered) or `cancelled` (its run ended
first). An answered request also has:

| Field | Meaning |
|---|---|
| `outcome` | `approved` or `rejected` (`approval`); `answered` or `rejected` (`input` and `choice`). |
| `response` | What was answered: `values` (`input`) or `selections` (`choice`), and the `note`. Secret values are masked; what was typed for a hidden field is never shown. |
| `answered_by` | Who answered: `kind` `person` (with the user's `id`) or `application` (with the API key's `id`). |
| `answered_at` | When. |

`GET /v1/requests/{request_id}` returns one request in any status. A pause past its expiry is expired when you read it.
Who sees a closed request is the same as for an open one (the run's rule above, in the request's company). Anything
else, including an id that does not exist, is a `404` "Request '…' not found". Workflow gates are listed only while
they are open; read their history on the workflow run. API keys need `requests:read`.

### Answer one request

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/requests/$REQUEST_ID/answer" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"outcome": "approved"}'
```

| Field | Meaning |
|---|---|
| `outcome` | `approval`: `approved` or `rejected`. `input` and `choice`: `answered` or `rejected`. A workflow gate takes the same (an input gate: `answered` with `response.values`). |
| `response` | `input`: `{"values": {field: value}}`, a value for every field (a masked value must be typed again). `choice`: `{"selections": {question: [option labels]}}`. Leave it out for `approval`. |
| `note` | Told to the model with a rejection. |

The answer returns the request (`status: "answered"`, `outcome`, `response`, `answered_by`) and the run:

- **Other calls of the run still wait:** `run.status` is `paused` and `run.continued` is `false`. The run goes on when
  its last call is answered, through either route.
- **The last call of a background run:** `202`, `run.status: "queued"`. A worker continues the run.
- **The last call of a chat run:** `200`. The run continues in this request and `run.result` holds what the agent
  answered (the same body as `POST /v1/runs/{run_id}/approvals` with `stream: false`). To stream it, answer through
  `/approvals` instead.

A request is answered once: a second answer gets `409 REQUEST_NOT_OPEN`. Who may answer is who may answer the run's
approvals (anyone else gets `404`), and only a person or an application: an agent never answers another agent's
request. API keys need `requests:answer` (or `runs:write`, for an agent's tool call only: a workflow gate needs
`requests:answer`).

## Answer

Send one decision for **every** call that still waits (a call already answered through
`POST /v1/requests/{request_id}/answer` may be left out, or sent again with the same decision; a different decision
gets `409 REQUEST_NOT_OPEN`):

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/runs/$RUN_ID/approvals" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"decisions": [{"tool_call_id": "call_1", "approved": true}], "stream": false}'
```

A rejected call is not run; the model is told, with your `note` if you send one. Every answer records who gave it.

- **Chat runs** continue in the same request: as a stream (`stream: true`, the default, with the same events as
  sending a message) or as one sync answer.
- **Background runs** (from [schedules](../more/schedules.md) and [triggers](../more/triggers.md)) answer `202` with
  `{run_id, status: "queued", attempt, max_attempts, decisions}`. A worker continues the run, even after a restart or
  on another server; `stream` is ignored. Follow it with `GET /v1/runs/{run_id}` or the `run.*` webhook events.

Who may see and answer: the person or API key that started the run, or an org owner or admin, in the run's
workspace. Anyone else gets `404`. API keys need `runs:write`.

A pause survives restarts and deploys. The answer is applied once: a second answer, or two sent at the same time,
gets `409 RUN_NOT_PAUSED` for all but the first.

If an answer was taken but the run could not start continuing (the database was away), no tool ran and the approval
waits again. When that cannot be done at once, the run stays `continuing` with a "try again" answer, and after
`approvals.unstarted_reopen_minutes` (5 by default) it is `paused` again: answer it anew.

Every call of a pause is also stored as a request (`GET /v1/requests` lists it with the same id, and
`GET /v1/requests/{request_id}` reads it in any status). It is `answered`
when you answer it, `expired` when the pause expires or is superseded, and `cancelled` when the run ends without it.

If the approval cannot be prepared (storage or a masking guardrail is unavailable), none is offered: a chat run is
`failed` with an error that says so, and tools that already ran stay done. A background run waits and tries again.

When a chat run goes on after your answer and takes longer than `approvals.continue_timeout_minutes`, it is marked
`failed`, and an approved tool may already have run. If it finishes after all, the run stays `failed`: what it
produced and which tools ran are kept in the run's `metadata.late_result`, and are counted and charged like any
other part of the run. Check there before you send the request again.

A run that paused finishes after your answer also when the credit balance has reached zero meanwhile, a background
run too; new messages are refused until credit is added.

If you close the chat in the middle of an answer, what was produced is stored and the run is `cancelled`. It is
charged only if your platform administrator switched on **Charge chats left halfway** (off by default).

## Expiry and new messages

A pause expires after `approvals.expire_minutes` (24 hours by default). It then shows `status: "expired"` with
`expired_reason: "expired"`, an `approval.expired` event is sent, and answering it gets `409 APPROVAL_EXPIRED`.

**A new chat message in a paused conversation** follows the agent setting `chat_message_on_paused_session`:

- `expire_pause` (default): your own waiting approval expires with `expired_reason: "superseded"` and the new message
  runs. The Studio shows such a card as "superseded", not "expired".
- `reject`: the message is refused with `409 SESSION_PAUSED`. Answer or wait out the approval first.

Only your own pause (same person or key, same end user) is ever superseded. If **another person's** approval is
waiting in the conversation, your message gets `409 SESSION_PAUSED` in both modes: ask them to answer, or start a new
conversation.

Background runs use `job_message_on_paused_session`: `queue` (default: the new run waits until the paused one is
answered) or `expire_pause`. Both settings go in the agent's `config.settings`; without them the platform defaults
apply.

## Uncertain effects

Background runs record each tool call before and after it runs. If the server running a call is lost in the middle
of a call that changes something (sending, paying, writing), nobody knows whether it happened. The run then pauses
with `pause_reason: "uncertain_effect"` instead of running the call twice.

`GET /v1/runs/{run_id}/approvals` shows the call in `uncertain`: `kind`, `tool`, `arguments` (secrets masked) and
`reason`. `kind` is:

- `started`: the call began and its server was lost.
- `mismatch`: the recorded call does not match what the model asked for.
- `needs_person`: the call still has to run and needs an approval that a resumed run cannot ask for.

An org owner or admin decides (API keys need `runs:write` and the admin role):

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/runs/$RUN_ID/uncertain-effect" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"action": "mark_done", "result": {"refund_id": "rf_123"}, "note": "Checked in the payment system"}'
```

| `action` | Effect |
|---|---|
| `retry` | Run the call again. |
| `mark_done` | The call did happen. `result` (required) is what the model sees as its result. |
| `fail` | End the run as `failed` (`run.failed`). |

The answer is `202` with `status: "queued"` (the run continues on a worker), or `200` with `status: "failed"`. The
decision is written to the [audit log](../more/audit-log.md). A second decision gets `409 RUN_NOT_PAUSED`. Such a
pause cannot be answered through `/approvals` (`409 RUN_NOT_CONTINUABLE`) and expires after 7 days by default.

## Errors

| Code | Meaning |
|---|---|
| `409 RUN_NOT_PAUSED` | Already answered or decided. Reload the run. |
| `503 TEMPORARILY_UNAVAILABLE` | The paused run could not be loaded just now. The approval stays open: send the same answer again. |
| `409 REQUEST_NOT_OPEN` | The request was already answered, expired or cancelled; or `/approvals` got a different decision for a call already answered through `/v1/requests`. |
| `403 ANSWERER_NOT_ALLOWED` | Only a person or an application answers an agent's request. |
| `409 APPROVAL_EXPIRED` | The pause expired or was superseded; `GET …/approvals` shows `expired_reason`. |
| `409 RUN_NOT_CONTINUABLE` | This pause is not answered through `/approvals` (an uncertain effect). |
| `409 SESSION_PAUSED` | The conversation has a waiting approval. Answer it first, or start a new conversation. |
| `422 VALIDATION_ERROR` | A pending call has no decision, or a decision is incomplete (`fields` names it). |
