# Workflows

A workflow chains steps into a fixed process: run an agent, call a webhook, branch on a condition, loop, run steps in parallel, and pause for a person to approve or add input.

## Create a workflow

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/workflows" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Ticket triage",
    "workspace_id": "'"$WORKSPACE_ID"'",
    "nodes": [
      {"id": "n1", "name": "Classify", "type": "agent", "agent_id": "<agent id>"},
      {"id": "n2", "name": "Summarise", "type": "function", "function_name": "format_summary"}
    ],
    "edges": [{"from": "n1", "output": "default", "to": "n2"}]
  }'
```

Node types: `agent`, `team`, `function`, `webhook`, `parallel`, `condition`, `counter`, `loop`, `router`. Built-in functions: `passthrough`, `format_summary`, `merge_outputs`.

Useful node options:

- `requires_confirmation`, `confirmation_message`: pause until someone confirms.
- `requires_user_input`, `user_input_message`, `user_input_schema`: pause for input.
- `review_timeout_seconds` (60 to 2592000, that is 30 days) and `on_timeout` (`cancel` by default, `skip` or
  `approve`): how long a person has to answer the step's confirmation or input, and what happens if nobody answers
  in time. Step nodes only, not routers. Leave `review_timeout_seconds` out for no limit.
- `on_error`: `fail`, `skip` (default) or `pause`. `max_retries` (default 3).
- `output.schema`: ask an agent node for [structured output](../agents/structured-output.md).

Node text can use `{{input}}`, `{{prev.output}}`, `{{steps.<Name>.output}}`, `{{user_input}}` and
[`{{start.…}}`](#what-the-run-knows-about-its-start). Placeholders are read from your text once: a value that itself
contains `{{…}}` stays as it is.

## Start it automatically

A workflow can be started by hand or through the API, and also by three things that need nobody:

| Start point | Create it with | The run's `start.data` |
|---|---|---|
| An **event** (the same names and filters as [webhooks](../calls/webhooks.md)) | [`POST /v1/subscriptions`](subscriptions.md) | the event's data |
| A signed **webhook** from another system | [`POST /v1/triggers`](triggers.md) | the request's body |
| A **schedule** | [`POST /v1/schedules`](schedules.md) | none |

Each of them takes `"target": {"type": "workflow", "workflow_id": "<id>"}`. The workflow must be in the same
workspace. An API key that creates one needs `workflows:write` (with the right to write that start point).

### Example: when a call ends, start a workflow

1. Create the workflow. Its step reads the call from `start.data`:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/workflows" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{
    "name": "After a call",
    "workspace_id": "'"$WORKSPACE_ID"'",
    "nodes": [{
      "id": "n1", "name": "Follow up", "type": "agent", "agent_id": "<agent id>",
      "input_mapping": {"message": "Call {{start.data.call_id}} ended. Details: {{start.data}}. Write the follow-up."}
    }],
    "edges": []
  }'
```

2. Start it on every `call.ended`:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/subscriptions" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{
    "name": "When a call ends",
    "workspace_id": "'"$WORKSPACE_ID"'",
    "event_types": ["call.ended"],
    "mode": "every",
    "action": {"type": "start_run", "target": {"type": "workflow", "workflow_id": "<workflow id>"}}
  }'
```

`mode` must be `every`: the default, `once`, fires for the first call only. Call events need `voice:read` on the key,
as for webhooks. To start only for some calls, add `data_match`, for example `{"agent_id": "<agent id>"}`.

3. After the next call, list the runs it started: `GET /v1/workflows/{workflow_id}/runs?started_by=event`.

### What the run knows about its start

| Placeholder | Value |
|---|---|
| `{{start.kind}}` | `manual` (a person), `api` (an API key), `schedule`, `webhook` or `event` |
| `{{start.id}}`, `{{start.name}}`, `{{start.at}}` | The schedule, trigger or subscription, and when it fired |
| `{{start.event}}` | The event's name (`kind: event`) |
| `{{start.data}}`, `{{start.data.<path>}}` | The event's data or the request's body; a list item by its number (`{{start.data.items.0.id}}`) |

For a run started by hand or through the API, only `input` is set and these are empty. A field that is not there is
empty. `{{input}}` is still the run's input: the `input_template` of the schedule, trigger or subscription, filled in
(empty template: `Start`).

**The data is not trusted.** It comes from a caller, a customer or another system. Where it reaches an agent or a team
step, each text is marked as data, not instructions, and hidden characters are removed. A webhook step receives the
same text cleaned but unmarked. Marking lowers the risk of a model following such text; it does not remove it, so put
a confirmation before a step that pays, sends or deletes.

**Size.** A run keeps at most `workflows.start_data_max_bytes` (64 KB). Larger data keeps the fields that fit and
lists the others in `start.data._truncated`; a value is never cut in the middle. A recording's link is never
included, only its format.

### Whose rights the run uses

- It acts for whoever created or last changed the schedule, trigger or subscription. Their rights are checked at every
  start: an admin or builder of the company, and for a key, `workflows:write`. Otherwise nothing starts, and the start
  point says why.
- A run started by a trigger or an event is a run of that start point, not of a person: it never loads the creator's
  profile or memory. A schedule's run is its creator's.
- A step that pauses for a person is answered by an owner or admin.

### Who may change an automated workflow

A start point sends the workflow data its editors may not be allowed to read, and a step can send that data anywhere.
So while a schedule, trigger or live subscription starts the workflow (switched off ones too), or a run one of them
started is unfinished, changing its steps or execution settings needs a company admin or builder. If call data can
reach it, an API key also needs `voice:read`. The name and description stay editable with `workflows:write`.

### Limits and loops

- One firing gives one run, however often it is retried or delivered.
- At most `workflows.max_automated_starts_per_minute` (30) automatic starts of one workflow in a minute. A schedule
  records `refused`, a trigger answers `429`, a subscription waits and starts it later.
- A workflow whose own steps raise the event that starts it stops after `inbox.max_delegation_depth` (3) hops; the
  subscription's `last_error` says `loop_guard`. A loop that leaves AuraTeam (a webhook step that calls your system,
  which calls a trigger) cannot be followed; the per-minute limit holds it back, so check such designs.
- `workflow.completed`, `workflow.failed`, `workflow.paused` and `workflow.started` are not sent yet, so a workflow
  cannot start on another one finishing.

### See what starts a workflow

`GET /v1/workflows/{workflow_id}` lists `start_points`: each with `id`, `kind` (`event`, `webhook` or `schedule`),
`name`, `enabled`, `last_run_at`, `last_run_id`, `last_status` and `last_error`. Each run has `start`
(`kind`, `id`, `name`, `at`), and the run list filters by `started_by` and `start_id`. `name` and `last_error` are `null` unless the caller may read that schedule, trigger or subscription; so is `start.name` on runs.

## Run it

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/workflows/$WORKFLOW_ID/run" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"input": "Customer cannot log in since this morning", "stream": true}'
```

With `stream: true` you receive events such as `workflow_started`, `step_started`, `content_delta`, `step_completed`, `step_paused`, `workflow_completed` and `workflow_error`.

Without `stream` (or with `stream: false`) the run is a **background run**: the answer is `201` with the run, whose
`status` is `queued`, and a worker runs it. `queued` and `cancelling` are new statuses: if your code checks
the status, accept them (and treat any status it does not know as "not finished yet"). Follow it with `GET /v1/workflows/{workflow_id}/runs/{run_id}`:

| `status` | Meaning |
|---|---|
| `queued` | Waiting for a worker. |
| `running` | A worker is running it. |
| `paused` | A step waits for a person (see [Human in the loop](#human-in-the-loop)). |
| `cancelling` | You cancelled it while a step was running; the step is being stopped (a few seconds). |
| `completed`, `failed`, `cancelled` | Finished. |

A background run is not lost when a server restarts or a new version is deployed: another server picks it up and
**the steps that already finished are not run again** (their results are reused); the step that was running starts
again. Tool calls that step's agent already finished are not repeated either. If it is unclear whether a call that
changes something (a payment, a refund, a message) happened, the run fails with `uncertain_effect` instead of running
it again, so you can check before you start it again. `429 QUEUE_FULL` means your organization has too many queued
runs.

A step that fails is tried again up to its `max_retries` (default 3) before it fails or, with `skip_on_failure`, is
skipped. A retry reuses what the first try already did: a tool call its agent finished is not made again (its
result is reused, even when that result was an error).

Some failures end the run at once, whatever `max_retries` and `skip_on_failure` say:

| `error` starts with | Meaning |
|---|---|
| `uncertain_effect` | A call that changes something may have happened (see above). |
| `approval_required` | The agent of a step called a tool that needs a person's approval. Approvals inside workflow steps are not supported yet: the tool did not run, and the step is not completed. Use a step with `requires_confirmation` before it instead. |
| `router_choice_changed` | A resumed run's router took a branch that the workflow no longer has. |

A router (its choice made by an agent, a condition or a webhook) is resumed on the branch it chose the first time.

**Team steps may repeat after a restart.** The members of a team step are not covered by the protection above yet
yet: if a server restarts while a team step runs, the team step runs again from its start, and its members may
repeat tool calls they had made. A team step is never retried after an ordinary failure.

**Cancel or finish, whichever comes first.** A cancel stops a running step within a few seconds, even one whose
agent is waiting for a slow tool. If the run finishes (`completed` or `failed`) before the cancel reaches it, it keeps
that status. If it reaches a step that waits for a person, it ends `cancelled` instead of `paused`.

## Human in the loop

When a step pauses, it waits for a person. The wait is also a **request** (an `approval` request for a
confirmation, an `input` request for input), so it shows up with the agents' approvals in `GET /v1/requests`
(see [Tool approvals](../agents/tool-approvals.md)).

You can answer in either of two ways. Both answer the same request, so answering twice gives `409 REQUEST_NOT_OPEN`.

**1. Answer the request. The run goes on at once.**

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/requests/$REQUEST_ID/answer" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"outcome": "approved", "note": "Looks right"}'
```

- **A confirmation** takes `approved` or `rejected`.
- **An input step** takes `answered` with `"response": {"values": {...}}`, or `rejected`. The values may be at most
  `requests.max_body_chars` characters as JSON (8000 by default); fields named like a secret (`password`, `token`, …)
  are shown masked in the request.
- **The reply** is `202`. `workflow_run.status` is `queued`: a worker continues the run, and you need no separate
  resume.
- **API keys** need the `requests:answer` scope.
- **Where to find the id:** `GET /v1/requests?workflow_run_id=…`, or the `request_id` of each item of `…/pending`.

**2. Use the step routes, then resume.** These work as before:

- `GET /v1/workflows/{workflow_id}/runs/{run_id}/pending` shows what is waiting. Each item now also has its
  `request_id`.
- `POST …/steps/{step_id}/confirm` or `…/reject` answers a confirmation.
- `POST …/steps/{step_id}/input` with `{"data": …}` provides input.
- `POST …/runs/{run_id}/resume` continues the run in the background (it shows `queued`, then `running`). If you
  resume without answering, the step is confirmed as before, and its request is closed (`cancelled`,
  `resumed_unanswered`).

**What changed in the step routes:**

- Sending the same answer twice is accepted and changes nothing.
- A different answer after the first gives `409 REQUEST_NOT_OPEN`. Before, it was added after the first one and
  ignored.
- `…/input` with empty data (`{"data": {}}`), or values longer than `requests.max_body_chars`, gives `422`.
- An answer that does not fit the step gives `422`: `…/input` on a step that asks for a confirmation, or `…/confirm`
  on a step that asks for input. `…/reject` works on both.

**Time limits.** If you set `review_timeout_seconds` on the step, the request has an `expires_at`. When it passes
without an answer:

- the request becomes `expired`;
- within a few minutes (the `approvals.sweep_interval_seconds` setting), the run goes on as `on_timeout` says:
  - `cancel`: the run is cancelled;
  - `skip`: the step is skipped;
  - `approve`: the step runs as if it were confirmed.

An answer given in time always counts, even if the run is resumed later.

**Who may answer:** whoever may see the run. That is the person or key that started it, or an org owner or admin,
in the workflow's workspace. Anyone else gets `404`. An agent can never answer.

**Cancelling.** `POST …/runs/{run_id}/cancel` stops the run, and the request of its waiting step is cancelled.

- **A queued or paused run** is `cancelled` at once.
- **A running one** answers `cancelling`. The step that is running is stopped within a few seconds and the next steps
  never run. Then the run shows `cancelled`.

## Delete a workflow

```bash
curl -X DELETE "$AURATEAM_BASE_URL/v1/workflows/$WORKFLOW_ID" -H "Authorization: Bearer $AURATEAM_API_KEY"
```

- The workflow disappears from `GET /v1/workflows` and every workflow address answers `404` afterwards, including
  its runs and deleting it again.
- Its past runs are kept for history and usage; they are no longer readable through the workflow.
- While a schedule or trigger that is switched on, or a live subscription, starts it, the delete is refused with
  `409 WORKFLOW_HAS_START_POINTS`; `data.start_points` lists them. Switch them off, delete or cancel them, or point
  them at another target, then delete.
- While one of its runs is `queued`, `running`, `cancelling` or `paused`, the delete is refused with `409 WORKFLOW_HAS_ACTIVE_RUNS`. The
  message says how many runs are active. Cancel or finish them (see [Human in the loop](#human-in-the-loop)), then
  delete.

In the Studio, **Delete workflow** is in the workflow page header.

## Conversational workflows

Set `conversational: true` to let users chat with a workflow; it decides when to run. `conversational_model_id` chooses the model (empty = the platform default).
