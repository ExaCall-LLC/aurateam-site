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
  Both work only where a run [can pause](#where-a-step-can-ask-for-a-person).
- `review_timeout_seconds` (60 to 2592000, that is 30 days) and `on_timeout` (`cancel` by default, `skip` or
  `approve`): how long a person has to answer the step's confirmation or input, and what happens if nobody answers
  in time. Step nodes only, not routers. Leave `review_timeout_seconds` out for no limit.
- `on_error`: `fail`, `skip` or `pause`. The default is `fail` with `data_version` 2 and `skip` with 1.
  `max_retries` (default 3).
- `skip_on_failure`: skip a step that failed. `on_reject`: what rejecting the step's confirmation does. `skip` (the
  default) **leaves the step out and the run goes on**; `cancel` stops the run. `else_branch`, which the API description
  also lists, is refused on a step (`422`): a step has no else branch. A step saved with it earlier can still be edited: the answer warns you, and its runs fail until you choose `skip` or `cancel`.
- Webhook nodes: `url`, `timeout_seconds` (5 to 300, default 30), `on_failure` (`fail` by default, `default` with
  `default_output`, `cancel` or `pause`).
- `output`: `{"name", "description", "schema"}` asks an agent node for
  [structured output](../agents/structured-output.md).

Node text can use `{{input}}`, `{{prev.output}}`, `{{steps.<Name>.output}}`, `{{user_input}}`,
[`{{start.…}}`](#what-the-run-knows-about-its-start) and any [field of a step](#data-between-steps). Placeholders are
read from your text once: a value that itself contains `{{…}}` stays as it is.

### Connect the nodes

The graph has exactly one start node, and no cycles (repeat with a `loop` node). Each edge is
`{"from", "output", "to"}`; `output` is `default` unless the node is one of these:

| Node | Its fields | Edges out |
|---|---|---|
| `condition` | `condition_rule` (see [Branch on fields](#branch-on-fields)) or `condition` (such as `prev.output contains 'yes'`) | `then` and `else`, both required |
| `counter` | `max_count` | `reached` and `not_reached`, both required |
| `router` | `choices`: a list of `{"name", "node_id", "when"}` | one edge per choice, its `output` the choice's name; a `default` edge for what comes after the router |
| `parallel` | `children`: node ids run at the same time | `default` |
| `loop` | `children`, `max_iterations` (1 to 10, default 3), `end_rule` or `end_condition` | `default` |
| `team` | `team`: `{"members": [agent ids], "mode"}`; `mode` is `coordinate` (default), `route`, `broadcast` or `tasks` | `default` |

A node listed in `children` needs no edge. A condition, a router and typed output together:

```json
{
  "name": "Route an order",
  "workspace_id": "<workspace id>",
  "nodes": [
    {"id": "classify", "name": "Classify", "type": "agent", "agent_id": "<agent id>",
     "output": {"name": "ticket", "description": "The ticket", "schema": {"type": "object",
       "properties": {"kind": {"type": "string"}, "total": {"type": "number"}}, "required": ["kind", "total"]}}},
    {"id": "big", "name": "Big order", "type": "condition",
     "condition_rule": {"field": "steps.Classify.output.total", "op": "greater_than", "value": 500}},
    {"id": "check", "name": "Check", "type": "agent", "agent_id": "<agent id>"},
    {"id": "pass", "name": "Pass", "type": "function", "function_name": "passthrough"},
    {"id": "route", "name": "Route", "type": "router", "choices": [
      {"name": "Billing", "node_id": "billing",
       "when": {"field": "steps.Classify.output.kind", "op": "equals", "value": "billing"}},
      {"name": "Other", "node_id": "other"}]},
    {"id": "billing", "name": "Billing answer", "type": "agent", "agent_id": "<agent id>"},
    {"id": "other", "name": "Support answer", "type": "agent", "agent_id": "<agent id>"},
    {"id": "reply", "name": "Reply", "type": "agent", "agent_id": "<agent id>"}
  ],
  "edges": [
    {"from": "classify", "to": "big"},
    {"from": "big", "output": "then", "to": "check"},
    {"from": "big", "output": "else", "to": "pass"},
    {"from": "check", "to": "route"},
    {"from": "pass", "to": "route"},
    {"from": "route", "output": "Billing", "to": "billing"},
    {"from": "route", "output": "Other", "to": "other"},
    {"from": "route", "to": "reply"}
  ]
}
```

## Data between steps

A step's output is text. When it is JSON (a typed agent step, a webhook that answers JSON), later steps can read
one field of it, compare it, and send it on.

### Versions

`data_version` says how a workflow behaves. A new workflow is created with `2`, which is what this section
describes. A workflow saved before stays on `1` and runs as it did: a missing `{{start.data.…}}` field is empty, a
typed answer that does not fit is passed on as text, and `on_error` defaults to `skip`. Editing it does not move it.
Move it yourself when you are ready (a run
already queued or paused keeps the version it started with for how data is read and what happens when a step fails.
It runs the steps as they are saved when it runs. If, while it waits, the version is switched and the steps or
connections are also edited, in either order, it fails with `workflow_changed`; start it again). A copy or an import keeps its version when you
send `data_version` with it:

```bash
curl -X PATCH "$AURATEAM_BASE_URL/v1/workflows/$WORKFLOW_ID" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"data_version": 2}'
```

Switching this way sets every step that had `on_error: skip` to `fail` (`skip` was the old default). To keep a step
skipping, send `nodes` and `edges` with `on_error: "skip"` afterwards, or in the same call.
`GET /v1/workflows/{workflow_id}` returns `data_version`.

### Read a field

| Placeholder | Value |
|---|---|
| `{{steps.<Name>.output.<path>}}` | A field of that step's JSON output |
| `{{prev.output.<path>}}` | A field of the previous step's output |
| `{{start.data.<path>}}` | A field of the event or request that started the run |

A path is field names joined by dots; a list item is its number: `{{steps.Order.output.items.0.sku}}`. A step's name
may be in any language and may contain spaces and dots, but not `{`, `}`, `??` or `.output`. Field names that contain
a space or a dot cannot be read one by one.

### When a field is missing

A missing field, and a `null` one, **fail the step**, so that an empty value is never sent outside. The error names
the field (`missing_field: steps.Order.output.id …`) and never a value. To allow it, give a default after `??`:

```text
Hello {{steps.Order.output.name ?? there}}. Note: {{start.data.note ??}}
```

The default is the text you write (`??` alone is empty); it cannot contain `{` or `}`. A step that failed or did not run (the other branch of a
condition) counts as missing. A run started by hand has no `start.data`, so give defaults if you also run the workflow
by hand.

What the failure does is the step's `on_error`:

- `fail` (the default): the run is `failed`, even when the step is inside a condition, loop, router or parallel
  block. `error` names the step and the field.
- `skip`: you asked for this. The step is marked `success: false` with its error, nothing is sent by it, and the run
  goes on and may end `completed`.
- `pause`: the same as `fail` for data: a retry would meet the same data.

### Typed output

Give an agent or team step `output` with a JSON schema (see [structured output](../agents/structured-output.md)).
The model is asked for that shape. Names, types, `enum`, `required`, nested objects and typed lists are checked;
other keywords (`minimum`, `pattern`, …) are not enforced. If its answer does not fit, the same model is asked to rewrite it, **without
tools** (nothing the step did is done again), up to `workflows.output_repair_attempts` times (2). A very long answer
is not sent back. Then the step fails with `output_invalid` and the names of the fields that were wrong. Those calls
count in the run's `usage`.

### Branch on fields

Use a rule instead of a text condition:

- a `condition` node: `condition_rule`
- a `loop` node: `end_rule` (it reads the steps inside the loop)
- a `router` node: `when` on each choice. The first choice whose rule holds is taken. One choice may have no `when`;
  it is taken when no rule holds. With a `when` on every choice and none holding, the run fails with `no_route`.

```json
{"all": [
  {"field": "steps.Order.output.total", "op": "greater_than", "value": 500},
  {"any": [
    {"field": "start.data.tags", "op": "contains", "value": "vip"},
    {"field": "steps.Order.output.country", "op": "in", "value": ["SA", "AE"]}
  ]}
]}
```

| `op` | True when the field |
|---|---|
| `equals`, `not_equals` | is (is not) the value. Capital letters count: `"Yes"` is not `"yes"` |
| `greater_than`, `greater_or_equal`, `less_than`, `less_or_equal` | is above or below the value |
| `contains` | is text that has the value inside it (capital letters ignored), a list with that item, or an object with that key |
| `exists` | has a value (`"value": false` asks for the opposite) |
| `in` | is one of the items of the value, a list |

How types compare:

- Two texts compare as text. So `"0501"` is not `"501"`, and phone numbers and ids stay as they are. Text also
  orders as text (`"9"` is greater than `"10"`).
- A JSON number equals the same number written plainly: `5` equals `"5"`, but not `"05"`, `"+5"`, `"5e0"` or `" 5"`.
  Whole numbers keep every digit.
- `true` and `false` equal only themselves, never `1`, `0` or `"true"`.
- A missing field and `null` are the same: every comparison is false, **except `not_equals`, which is true**.
- Dates are not compared as dates.

`equals` and `not_equals` do not take `null` (use `exists`).

There is one case a rule cannot judge: a field of an output that is not JSON, is too large or too deeply nested, or
belongs to a failed step. The run then fails (`unreadable_field`); it is never treated as "not equal".

A rule may hold at most 50 conditions, 5 levels deep. Rules are data: nothing in them is run as code.

### Send data to a webhook step

In `input_mapping`, a value that is exactly one placeholder keeps its JSON type, and you may nest objects and lists:

```json
"input_mapping": {"order_id": "{{steps.Order.output.id}}", "lines": "{{steps.Order.output.items}}",
                  "text": "Order {{steps.Order.output.id}} is ready"}
```

Keys are not filled. The step's `url` is fixed: an address can never be filled from data. If the service answers
JSON with a `content` or `output` field, that field is the step's output; set `full_response: true` to keep the whole
answer.

In the error messages of runs and traces, and in our logs, an address is shown as its scheme and host with a short code, for example `https://hooks.example.com/…#a1b2c3d4`: its path, query and user name can hold a key. The code is made from the address and a key of the server: the same address shows the same code, and the address cannot be guessed from it.

### Checked when you save

Saving a version 2 workflow is refused (`422`), with the place (`nodes[2].input_mapping.message`), when a text is
longer than 20000 characters or a placeholder is not closed, or when it reads a
step that does not exist, or that does not run before this one, a field that the step's output schema does not have,
or when an address contains `{{`. The check cannot know the fields of an untyped step.

### What a run shows

Each item of `step_results` has its `content` (the output) and, when that is JSON, `data` (the same, parsed): whoever
may read one may read the other. Agent, team and webhook steps also have `input`, what they were given, and
`missing_fields` when defaults were used. Because `input` can repeat what started the run, it is left out for an API
key without `voice:read` on a run started by an event, and without `triggers:read` on a run started by a webhook.

**Values from outside are not trusted.** A field you read into an agent or team step is marked as data, not
instructions, whether it came from the start or from a step. A **whole** output (`{{prev.output}}`,
`{{steps.<Name>.output}}`, or a step with no `input_mapping`) is **not** marked: read the fields you need, and put a
confirmation before a step that pays, sends or deletes.

**Other errors inside a block.** This section is about data. Any other error (a webhook that answers 500, say) inside a
router, parallel or condition block does not fail the run, even with `on_error: fail`: the step is marked
`success: false` and the run goes on. Check the run's `failed_steps`: it names each step that failed, with the block
it is in (`step_name`, `block_name`, `block_type`), also when the run is `completed`.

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

For a run started by hand or through the API, only `input` is set and these are empty. A field of `start.data` that
is not there fails the step (with `data_version` 1 it is empty): see
[When a field is missing](#when-a-field-is-missing). `{{input}}` is still the run's input: the `input_template` of the schedule, trigger or subscription, filled in
(empty template: `Start`).

**The data is not trusted.** It comes from a caller, a customer or another system. Where it reaches an agent or a team
step, each text is marked as data, not instructions, and hidden characters are removed. A webhook step receives the
same text cleaned but unmarked. Marking lowers the risk of a model following such text; it does not remove it, so put
a confirmation before a step that pays, sends or deletes.

**Size.** A run keeps at most `workflows.start_data_max_bytes` (64 KB). Larger data keeps the fields that fit and
lists the others in `start.data._truncated`; a value is never cut in the middle. A recording's link is never
included, only its format.

### Whose rights the run uses

- The right to set up a schedule, trigger or subscription is checked when it is saved. It keeps starting runs
  afterwards, also when the person who saved it leaves or loses their role. Revoking the API key it acts for switches
  it off; a key that only expires does not.
- A run started by a trigger or an event is a run of that start point, not of a person: it never loads the creator's
  profile or memory. A schedule's run is its creator's while they are there, then the schedule's own.
- A step that pauses for a person is answered by an owner or admin, or, for a run that is the schedule's or trigger's
  own, by whoever may edit it now.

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

With `stream: true` you receive events such as `workflow_started`, `step_started`, `content_delta`, `step_completed`, `step_paused`, `workflow_paused`, `workflow_completed` and `workflow_error`.

A streamed run that stops for a person ends the stream with `step_paused` and `workflow_paused`: it is paused, with
its request in `GET /v1/requests`, and you answer it like any other paused run.

A conversational workflow that can stop for a person (approval, input, or `on_error: "pause"`) does not stream while
it runs: when it has finished or paused, you receive each step's events, with one `content_delta` of text for each top-level step.
Such a run may send no `step_progress` or `team_member_response` events.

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

An agent step whose agent run ends in an error is not run again, because its tools may already have acted: it fails
or, with `skip_on_failure`, is skipped. Other steps that fail, and an agent step that fails before its agent runs, are
tried again up to `max_retries` (default 3) first. When a step runs again, a tool call its agent finished is not made
again (its result is reused, even when that result was an error).

Some failures end the run at once, whatever `max_retries` and `skip_on_failure` say:

| `error` starts with | Meaning |
|---|---|
| `uncertain_effect` | A call that changes something may have happened (see above). |
| `approval_not_supported_here` | A step asks for approval or input where a run [cannot pause](#where-a-step-can-ask-for-a-person): it did not run. Move the approval in front of the block. |
| `approval_required` | The agent of a step called a tool that needs a person's approval. Approvals inside workflow steps are not supported yet: the tool did not run, and the step is not completed. Use a step with `requires_confirmation` before it instead. |
| `router_choice_changed` | A resumed run's router took a branch that the workflow no longer has. |

A step that cannot load its stored conversation just now is never skipped, whatever `skip_on_failure` and
`on_error` say. A background run waits and tries again. A streamed run fails with "This could not be loaded just now.
Please try again in a moment."; the steps before it did run, so check what they did before you run it again.

A router (its choice made by an agent, a condition or a webhook) is resumed on the branch it chose the first time.

**Team steps may repeat.** The members of a team step are not covered by the protection above yet. `max_retries`
does not apply to a team step, but the run can be tried again (after a server restart, or after a failure that ends
it): the team step then starts from the beginning, and its members may repeat tool calls they had made.

**Cancel or finish, whichever comes first.** A cancel stops a running step within a few seconds, even one whose
agent is waiting for a slow tool. If the run finishes (`completed` or `failed`) before the cancel reaches it, it keeps
that status. If it reaches a step that waits for a person, it ends `cancelled` instead of `paused`.

## Human in the loop

### Where a step can ask for a person

A run can pause only at a step of the main path: an `agent`, `team`, `function` or `webhook` node that is not inside
a block, or a `router` that asks for input. A step inside a `condition`, `counter`, `loop`, `parallel` or `router`
block cannot ask, and neither can the block itself. Where branches meet again, you are back on the main path; if they
never meet, everything after the block is inside it.

- Creating or changing such a workflow is refused with `422`, naming the step. Put the approval or the input step in
  front of the block. An existing workflow can still be read and deleted.
- A workflow saved earlier still runs, until it reaches such a step: the step does not run, and the run fails with
  `approval_not_supported_here`, whatever `on_error`, `skip_on_failure` or `max_retries` say.
- In a `parallel` block, the steps listed before the one that needs approval may already have finished, with their tool
  calls and costs, when the run stops. So put the approval in front of the block.

A step can ask for a person only in the `nodes` and `edges` format. The old `steps` format cannot pause:
creating or changing a workflow with `steps` that asks for approval or input (`requires_confirmation`,
`requires_user_input`, their messages and schema, or `on_error: "pause"`) is refused with `422`, and nothing is saved.
If you sent these fields in `steps` before, they were ignored and the step ran without asking: recreate that workflow
with `nodes` and `edges`. One case stops now instead: a saved `steps` workflow that asked inside a step's `config`
fails with `approval_not_supported_here` when it reaches that step, and the step does not run.

In a node, ask only with the documented names, `requires_confirmation` and `requires_user_input`. Other names for a review
(`requires_output_review`, `human_review`, or these flags inside `config`) are refused with `422`. Any other unknown
field is ignored: a step with an invented name such as `requiresConfirmation` runs without asking.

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

- `GET /v1/workflows/{workflow_id}/runs/{run_id}/pending` shows what is waiting. Each item has `step_name` and
  `request_id`. In the routes below, `{step_id}` is that item's `step_name` (URL-encoded).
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

## Size limits

A workflow has at most 500 nodes, the children of parallel and loop blocks included, and four times as many
connections (`422`). A request that creates or edits one is at most 2 MB (`413`). The platform operator can change
both. A stored workflow above the node limit keeps running and can still be renamed or switched off, but its steps cannot be
edited (nor its version switched) until it is within the limit.

A version 2 definition also holds at most 2000 placeholders and rule conditions, 20000 values in its input mappings,
output schemas and rules together, 32 levels of nesting, and keys, ids and step names of at most 200 characters; `type`
in an output schema is a JSON type. A `parallel` or `loop` block holds only agent, team, function, webhook and condition
nodes.
