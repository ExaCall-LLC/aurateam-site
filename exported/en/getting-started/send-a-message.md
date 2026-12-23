# Send a message

`POST /v1/agents/{agent_id}/messages` runs the agent on one message. It answers either as one JSON response or as a live event stream.

## Request

| Field | Type | Meaning |
|---|---|---|
| `message` | string, required | The user's message. |
| `stream` | boolean, default `true` | `true` returns Server-Sent Events; `false` returns one JSON response. |
| `session_id` | string | Continue an existing conversation. Leave it out to start a new one. |
| `user_id` | string | Who is speaking. Defaults to the caller (the user, or the API key). |
| `workspace_id` | string | Act inside this workspace (user tokens and org-wide keys). |
| `variables` | object | Values for `{{placeholders}}` in the agent's instructions (up to 500 entries). See [Configure an agent](../agents/configure-an-agent.md#variables). |
| `output_schema` | object | A JSON Schema for this answer only. See [Structured output](../agents/structured-output.md). |
| `expose_thinking` | boolean | Stream the model's reasoning for this run (overrides the agent setting). |
| `inspect` | boolean | Record the exact model requests of this run (owners and admins). See [Request inspector](../more/observability.md#request-inspector). |
| `trace` | boolean | Store this run's trace (owners and admins). See [Tracing](../more/observability.md#tracing). |
| `background` | boolean, default `false` | Run the message in the background: the answer is `202` at once and a worker runs it. See [Run in the background](#run-in-the-background). |

Optional header: `X-AuraTeam-End-User` to tag the session and run with your own end-user id.

## Response without streaming (`"stream": false`)

`data` contains:

- `run_id`, `session_id`, `agent_id`
- `content`: the reply text, or a JSON object when structured output is used
- `content_type`: `"json"` only for structured output
- `tool_calls`: a list of `{tool, input, output}` (output cut to 500 characters; secrets and credential-like text such as `password=…` are hidden in both)
- `input_tokens`, `output_tokens`, `cost`, `latency_ms`
- `status`: `"completed"`
- `load_warnings`: only when a tool loaded with warnings

## Response with streaming

The response has content type `text/event-stream`. Each frame is:

```text
event: <name>
data: <JSON>
```

| Event | Data | When |
|---|---|---|
| `run_start` | `{run_id, session_id}` | First event of every run. |
| `tool_load_warning` | warning details | A tool loaded with a warning. |
| `content_delta` | `{delta}` | A piece of the reply. Join them in order. |
| `thinking_delta` | `{delta}` | A piece of the model's reasoning. Only when thinking is exposed and the model reasons. |
| `tool_call_start` | `{tool, input}` | The agent started a tool. |
| `tool_call_end` | `{tool, output, duration_ms}` | The tool finished (output cut to 500 characters). |
| `error` | `{code, message}` | Something failed. More than one can arrive. |
| `run_end` | `{run_id, input_tokens, output_tokens, cost, latency_ms, …}` | Last event. May also carry `reasoning_tokens`, `status: "failed"`, and `structured`. |

Notes:

- Errors found **before** the stream starts (bad key, unknown agent, validation, rate limit) come back as a normal JSON error with the right HTTP status. Once the stream has started, the HTTP status is `200` even if the run fails; watch for `error` events.
- Stream `error` codes: `AGENT_PAUSED` (the agent is paused; you get only this event), `TOOL_LOAD_FAILED` (followed by a short `run_end` with `status: "failed"`), `AGENT_RUN_FAILED`.
- If saving the answer took too long, the stream ends with `AGENT_RUN_FAILED` saying that it is not known whether the result was stored: read the run (the id from `run_start`) before you send the message again.

## Run in the background

Send `"background": true` when you do not want to wait for the answer, for example a long task or a message sent from
a job of your own:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID/messages" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -H "Idempotency-Key: weekly-report-2026-48" \
  -d '{"message": "Summarise this week'"'"'s tickets", "background": true}'
```

The answer is `202` with `data` = `{run_id, session_id, status: "queued", duplicate}`. Then:

- A worker runs the message. A restart or a deploy does not lose it: it goes on from its last finished step on any
  server (see [Background runs and cancelling](../more/observability.md#background-runs-and-cancelling)).
- Follow it with `GET /v1/runs/{run_id}` (`queued` → `running` → `completed`, `failed`, `paused` or `cancelled`), or
  with the `run.*` [webhook](../calls/webhooks.md) events.
- Read the reply in the conversation: `GET /v1/agents/{agent_id}/sessions/{session_id}/messages`.
- Stop it with `POST /v1/runs/{run_id}/cancel`.
- A tool that needs approval pauses the run until someone answers (see [Tool approvals](../agents/tool-approvals.md)).
- `Idempotency-Key` (optional header, 1 to 200 characters: letters, digits and `. _ : -`; otherwise `422`): the same
  key, from the same caller, for the same message returns the run already accepted (`duplicate: true`) instead of
  starting a second one. Keys are yours alone: another person or key using the same key starts its own run. The same
  key for a different message is `409 IDEMPOTENCY_KEY_REUSED`.

One conversation runs one message at a time. While a background run of a conversation is queued or running:

- another background message to it waits in line behind it;
- a message answered in the request (`background` left out) gets `409 SESSION_BUSY`. Wait for the run, or send it
  with `background: true`.

And while a message of a conversation is being answered in its request, a background message to it gets
`409 SESSION_BUSY` too; send it when the answer has arrived.

`background` cannot be combined with `attachments`, `output_schema`, `inspect`, `trace`, `"stream": true` or a
`user_id` other than your own (`422`). `429 QUEUE_FULL` means your organization has too many queued runs.

## Showing the model's reasoning

Set `config.settings.expose_thinking` to `true` on the agent, or send `expose_thinking: true` on a message. Reasoning arrives as `thinking_delta` events, in streaming mode only, and only for models that reason. `run_end.reasoning_tokens` appears when it is above zero.

## Errors without streaming

| HTTP | Code | Meaning |
|---|---|---|
| 400 | `AGENT_PAUSED` | The agent's `status` is not `active`. |
| 409 | `TOOL_LOAD_FAILED` | An attached tool could not be loaded. The run does not continue without it. |
| 409 | `SESSION_BUSY` | A background run of this conversation is still queued or running. |
| 424 | `AGENT_RUN_FAILED` | The model or run failed. |
| 424 | `MODEL_RATE_LIMITED`, `MODEL_REQUEST_TOO_LONG`, `MODEL_CONTENT_REFUSED`, `MODEL_REQUEST_NOT_ACCEPTED`, `MODEL_TEMPORARILY_UNAVAILABLE` | The model provider refused or failed the request. See below. |
| 429 | `RATE_LIMIT_EXCEEDED` | Too many messages. See [Limits](../limits.md). |

## When the model itself fails

For a model served by AuraTeam's account, a failed run carries a plain text and one of these codes, in the response and in the stream's `error` event. The stored run and webhooks carry the text only:

| Code | What you can do |
|---|---|
| `MODEL_RATE_LIMITED` | Too many requests for the model right now: wait a moment and send again. |
| `MODEL_REQUEST_TOO_LONG` | The conversation or message does not fit the model: shorten it, start a new conversation or choose another model. |
| `MODEL_CONTENT_REFUSED` | The model refused the content: change the request. |
| `MODEL_REQUEST_NOT_ACCEPTED` | The model can't accept a tool's definition, or a picture or file: the text says which. Change it, or choose another model. |
| `MODEL_TEMPORARILY_UNAVAILABLE` | Anything else, including a refusal we can't attribute with certainty (we are alerted): choose another model or try again later. |

For a model served by your own provider key, you see your provider's message, with any key removed.

## Sessions and history

- `GET /v1/agents/{agent_id}/sessions` lists sessions (filter by `user_id` or `end_user_id`).
- `GET /v1/agents/{agent_id}/sessions/{session_id}/messages` returns the messages, oldest first. Add `include=tool_calls` to get tool calls.
- If you close the chat in the middle of an answer, before its `run_end` event (or the connection is lost), what was produced is stored. It is charged once only if your platform administrator switched on **Charge chats left halfway** (off by default). The run is `cancelled`, and the history shows your message and the partial answer with `cut_off: true`. The agent does not see that turn in later messages. To let an answer finish while you are away, send the message with `background: true`.
- If the model stops part-way through an answer of an agent with backup models, no other model goes on with it: the run is `failed` with "The model stopped before the answer was finished. Try again.", and the history shows your message and the partial answer with `cut_off: true`.
- `DELETE /v1/agents/{agent_id}/sessions/{session_id}` ends a session.
- How much history the agent sees is controlled by `config.settings.add_history_to_context` and `num_history_runs` (default 5 previous runs).

## Runs

Every answer is stored as a run.

- `GET /v1/runs` lists runs (filter by `agent_id`, `session_id`, `status`, `end_user_id`, `workspace_id`).
- `GET /v1/runs/{run_id}` returns tokens, cost, latency, timing and status.
- `GET /v1/agents/{agent_id}/metrics` and `GET /v1/workspaces/{workspace_id}/metrics` give aggregates.
- `GET /v1/runs/{run_id}/trace` shows a traced run's spans and timings, and `GET /v1/runs/{run_id}/model-requests` shows its exact model requests when inspection was on. See [Observability and debugging](../more/observability.md).
