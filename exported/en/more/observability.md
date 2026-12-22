# Observability and debugging

## Runs and metrics

Every agent answer is stored as a run, with its tokens, cost, latency, tool calls and status.

- `GET /v1/runs` lists runs. Filter by `agent_id`, `session_id`, `status`, `end_user_id` or `workspace_id`, and sort by `started_at`, `latency_ms`, `input_tokens` or `cost`.
- `GET /v1/runs/{run_id}` returns one run.
- A run's `status` is one of `queued`, `running`, `paused`, `continuing`, `completed`, `failed`, `cancelled` or
  `expired`. A paused run waits for a person: see [Tool approvals](../agents/tool-approvals.md).
- `GET /v1/agents/{agent_id}/metrics` and `GET /v1/workspaces/{workspace_id}/metrics` give aggregates.
- Voice calls have their own records; see [Calls API](../calls/calls-api.md).

The Studio shows the same data on its **Runs** page.

## Background runs and cancelling

Runs started by a [schedule](schedules.md), a [trigger](triggers.md) or a message sent with
[`"background": true`](../getting-started/send-a-message.md#run-in-the-background) are **background runs**. They wait
in a queue (`queued`) and run on a worker (`running`), not inside your request:

- A run is not lost when a server restarts or a new version is deployed. It continues from its last finished step,
  on any server. A tool call that already finished is not run again; if it is unclear whether a call that changes
  something happened, the run pauses for an owner or admin to decide (see
  [uncertain effects](../agents/tool-approvals.md#uncertain-effects)).
- A run that takes longer than 30 minutes (by default) fails with the reason.
- Follow a background run with `GET /v1/runs/{run_id}` or the `run.*` [webhook](../calls/webhooks.md) events.
- Or watch it live: `GET /v1/runs/{run_id}/stream` (see below).

### Watch a background run live

```bash
curl -N "$AURATEAM_BASE_URL/v1/runs/$RUN_ID/stream" -H "Authorization: Bearer $AURATEAM_API_KEY"
```

The answer is a Server-Sent Events stream, whichever server you reach and whichever server runs the run:

| Event | Data | When |
|---|---|---|
| `run_start` | `{run_id, session_id, attempt}` | The run started. |
| `run.resumed` | `{run_id, session_id, attempt}` | The run went on on another server after a restart or a deploy. **Drop the partial answer you showed so far**: the text that follows replaces it. |
| `content_delta` | `{delta}` | A piece of the answer. |
| `tool_call_start` / `tool_call_end` | `{tool, input}` / `{tool, output}` | A tool call (output cut to 500 characters). Secret values of the conversation and credential-like text (tokens, passwords, keys) in the input and the output are hidden. In arguments only the credential's value is hidden, never what follows it. The same hiding applies to the arguments in run traces, session history and events; the stream and the history do not cut them. |
| `error` | `{code, message}` | Something failed. |
| `run_end` | `{run_id, status}` | The last event: `completed`, `failed`, `cancelled` or `paused`. |

- **Reconnecting.** Every few events carry an `id`. If the connection drops (or after a deploy), reconnect with the
  header `Last-Event-ID: <the last id you received>` (or `?after_seq=<id>`): you get what you missed, nothing twice.
  The stream can be resumed for 10 minutes (`runtime.stream_retention_seconds`). Ids only grow, but not by one: compare,
  never count. A `Last-Event-ID` that is not one of those ids (a whole number) is a `400 INVALID_LAST_EVENT_ID`.
- A paused run's stream ends with `run_end` `status: paused`; attach again after the approval is answered.
- An agent with output guardrails does not stream its answer: you get the tool names and the end, and read the
  checked answer in the conversation afterwards.
- An agent with a tool that needs approval is not streamed live for now: its stream carries only `run_start` and
  `run_end`.
- Who may attach: the same people as for `GET /v1/runs/{run_id}`; API keys need `runs:read`.

Cancel one:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/runs/$RUN_ID/cancel" -H "Authorization: Bearer $AURATEAM_API_KEY"
```

| `data.status` | Meaning |
|---|---|
| `cancelled` | The run was queued or paused; it is cancelled at once. |
| `cancelling` | The run is running; its worker stops it within a few seconds, and the run then shows `cancelled`. |
| anything else | The run had already finished; nothing changed. |

A `run.cancelled` event is sent. Who may cancel: the person or key that started the run, or an org owner or admin, in
the run's workspace (anyone else gets `404`). API keys need `runs:write`. Only background runs can be cancelled this
way; a message answered in its request ends with that request, and workflow runs use the workflow's own
[cancel](workflows.md#human-in-the-loop).

## Looking closer

When a run needs a closer look, AuraTeam offers two tools:

- **Tracing** shows the structure and timing of a run: which model calls and tool calls happened, in what order, and how long each took.
- **Request inspector** shows the raw HTTP request a run sent to its model, and the response.

## Tracing

A trace is a run's span tree: the agent run, each model call (with its messages and token counts) and each tool call (with its arguments and result), all with timings. Tracing is built on Agno's tracing.

### Which runs are traced

- Every run, when your platform operator has turned on tracing for all runs (off by default).
- Otherwise, every run of an agent with `config.settings.trace_runs` set to `true`.
- And any message sent with `trace: true`. Only owners and admins can do this; anyone else gets `403`.

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID/messages" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"message": "What does the Pro plan cost?", "stream": false, "trace": true}'
```

### Read a trace

Only owners and admins can read traces, and only for runs in their org (and, for a workspace key, their workspace):

```bash
curl "$AURATEAM_BASE_URL/v1/runs/$RUN_ID/trace" -H "Authorization: Bearer $AURATEAM_API_KEY"
```

`data` contains:

- `trace`: the summary, including `status`, `duration_ms`, `total_spans`, `error_count`, `start_time` and `end_time`.
- `spans`: every span, oldest first. Each has `span_id`, `parent_span_id` (to rebuild the tree), `name`, `span_kind`, `status_code`, `duration_ms`, timings and `attributes` (such as the messages, token counts, tool arguments and results).

A run without a stored trace returns `404`: it was not traced, its trace is still being written, or it has expired.

### Good to know

- Traces are written in the background, so a run never waits for them. A trace can appear a few seconds after the run ends.
- Traces are kept for 7 days by default; expired ones are purged every 6 hours.
- Traces hold your prompts and your users' messages. Turn tracing on for the agents you are investigating.

## Request inspector

The request inspector shows exactly what a run sent to its model: the system prompt, the conversation history, the tools JSON and the model parameters, as the HTTP request the platform built. It also shows the model's response. Use it to see why an agent answered as it did, or to check what your instructions, memory and tools add to the prompt.

It is off by default.

### Turn it on

For every run of an agent, set `config.settings.inspect_requests` to `true`:

```json
"settings": {"inspect_requests": true}
```

Remember that `PATCH /v1/agents/{agent_id}` replaces the whole `config`; see [Configure an agent](../agents/configure-an-agent.md#updating-an-agent).

For one message only, send `inspect: true`. Only owners and admins can do this; anyone else gets `403`.

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID/messages" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"message": "What does the Pro plan cost?", "stream": false, "inspect": true}'
```

Agent runs behind voice calls are recorded too when the agent setting is on.

### Read the records

Only owners and admins can read records:

```bash
curl "$AURATEAM_BASE_URL/v1/runs/$RUN_ID/model-requests" -H "Authorization: Bearer $AURATEAM_API_KEY"
```

`data` is a list with one item per HTTP call to the model, in order. A run that used tools or a [backup model](../agents/backup-models.md) usually has several. Each item has:

| Field | Meaning |
|---|---|
| `seq` | Order within the run. |
| `method`, `url` | The request sent to the model provider. |
| `request_headers` | Headers, without credentials. |
| `request_body` | The full body: system prompt, history, tools, parameters. JSON when it parses, else text. |
| `status_code`, `response_body` | The provider's answer. A streamed answer is stored as the list of its events. |
| `streamed` | Whether the answer was streamed. |
| `truncated` | `true` when a body was cut because it was too large. |
| `duration_ms`, `error` | Timing, and the error if the call failed. |
| `run_id`, `session_id`, `agent_id`, `workspace_id`, `created_at` | Where it belongs. |

A workspace key sees only its workspace's records. A run with no records returns an empty list.

### Good to know

- **Credentials are never stored.** Authorization and API-key headers are removed before saving.
- **Retention:** records are deleted after 7 days by default.
- **Size:** each request or response body is stored up to 1 MB by default. Larger bodies are cut and marked `truncated`.
- **Compressed responses** are stored decoded, so you can read them.
- **Not recorded:** workflow steps. Models whose provider library does not allow inspection are also not recorded; the run itself is not affected.
- Records hold your prompts and your users' messages. Turn inspection on while you debug and off afterwards.

## Response timing

Responses to signed-in administrators carry a `Server-Timing` header (platform setting **Server-Timing header**: admins by default, every signed-in caller, or nobody; never on errors or sign-in) that shows where the server spent the time:

```
Server-Timing: app;dur=18.4, db;dur=6.1, dbq;desc="4 statements"
```

- `app`: milliseconds until the first byte of the answer was ready.
- `db`: milliseconds of that spent in the database.
- `dbq`: how many database statements the request ran.

If your own measurement is much higher than `app`, the rest is the network between you and AuraTeam. A platform admin can also see the slowest routes and the slowest database statements in the admin portal. Requests slower than the platform setting **Slow request threshold** (default 300 ms) are logged once, without ids or content.
