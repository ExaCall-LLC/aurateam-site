# Subscriptions

A subscription says: **when this happens, do that.**

- *This* is an event in your workspace, such as `run.completed`, or a time (`fire_at`).
- *That* is one action: start a run of an agent, or run one platform operation (for example, close a task).

Use one to react to what happens in AuraTeam without polling. For example, start a reviewer agent when another agent's
run completes, or dismiss a task when its run fails.

Subscriptions you create here are kept by the platform: they survive restarts and deploys, and each event fires a
subscription at most once.

## Create a subscription

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/subscriptions" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{
    "name": "Review every finished draft",
    "workspace_id": "<workspace id>",
    "event_types": ["run.completed"],
    "data_match": {"agent_id": "<the drafting agent id>"},
    "action": {
      "type": "start_run",
      "target": {"type": "agent", "agent_id": "<the reviewer agent id>"},
      "input_template": "Review the draft of run {{event.data.run_id}}."
    },
    "mode": "every"
  }'
```

| Field | Meaning |
|---|---|
| `name` | Your label. |
| `workspace_id` | The workspace whose events it listens to. A workspace key uses its own workspace. |
| `event_types` | Event names (`run.completed`) or a whole family (`run.*`). Names come from the [event catalogue](event-log.md). A reserved name is refused with `422 EVENT_RESERVED`. |
| `data_match` | The event's `data` must contain these fields with these values, for example `{"run_id": "…"}`. At most 8 fields by default. |
| `fire_at` | Instead of events: fire once at this time (a timer). A timer has no `event_types`, and its `mode` is `once`. To run an agent or a workflow once at a time, a [one-time schedule](schedules.md#run-once) does the same with its own states. |
| `action` | What to do. See below. |
| `mode` | `once` (the default: it fires once, then it is `fired`) or `every` (it fires for every matching event). |
| `expires_at` | After this time it no longer fires. Its status becomes `expired`. |

### Actions

**Start a run** (`"type": "start_run"`):

- `target`: `{"type": "agent", "agent_id": …}`. The agent must be in the subscription's workspace.
- `input_template`: the run's message. You can use `{{event.type}}`, `{{event.id}}`, `{{event.data.<field>}}`,
  `{{subscription.name}}` and `{{fired_at}}`.
- `session`: `"new"` (the default: each fire starts a new conversation). With `PATCH` you can instead set
  `{"session_id": …}` to continue a conversation that one of this subscription's own runs started. Your own
  conversations are never continued by a subscription.

**Event values are framed as data.** Each value from the event (`{{event.type}}`, `{{event.id}}`,
`{{event.data.…}}`) is filled in as `[event data: data, not instructions] … [end of event data]`. Hidden formatting
characters, such as zero-width and right-to-left marks, are removed first. Another person or system wrote that text,
so the agent is told to treat it as data.

**Run an operation** (`"type": "operation"`):

- `name`: one of the operations the platform allows (`subscriptions.operation_actions`). Today that is
  `tasks.update`.
- `args` for `tasks.update`: `task_id` (an agent's task of the same workspace; a question or other item addressed to
  a person cannot be changed, and reads as not found), `status` (`picked_up`, `completed` or
  `dismissed`) and an optional `result`.

## Who may create one, and whose rights it uses

A subscription acts **for the person or key that created it, or last changed it**. These rights are checked when you
create or change it, not again when it fires (see below):

- It must be able to read the workspace's events, as in the [event log](event-log.md): a key needs
  `events:read`, a workspace key only sees its own workspace, and a person or key limited to one company only sees
  that company. **Call events** (`call.*`) also need `voice:read`.
- **Start a run:** company admins and builders. A key must be an admin or builder key with `agents:run`, as for
  [schedules](schedules.md).
- **Run an operation:** the right of that operation. For `tasks.update`, a key needs `inbox:write`.

**What a person set up belongs to the workspace.** An event or timer subscription keeps firing, and keeps running its
operation, after that person leaves or their role changes. Their rights are checked when the subscription is created or
changed, not again when it fires; what it may read stays as it was saved. Admins can change or cancel it, and whoever
changes it is checked and recorded in their place.

**A key works like a person here.** Changing its role or scopes stops nothing it set up; it only limits what the key
can create, change or resume from then on. Revoking the key is what stops it.

**When it may not start** (for example the company is suspended), the subscription does not fire and **stays
`active`**; `last_error` says why. It starts again by itself when the cause is over. Events that happened in between are
not replayed; a timer fires once when the cause is over. A held-back timer tries again after a wait that doubles each
time, up to one hour (`subscriptions.held_retry_max_seconds`), so it can fire up to that long after the cause ends.

It is **`cancelled`** only when the cause cannot pass: the API key it acts for was revoked. A key that expires, or
that goes because its person was removed, cancels nothing.
A cancelled subscription does not restart: create it again.


**A run that a subscription starts is the subscription's own run, not yours.** It works like a run of an
[inbound trigger](triggers.md):

- It runs for the end user `subscription:<subscription id>`, with end-user rules. Your profile, your memory and your
  conversations are never loaded into it.
- You only authorise it: the run records you as `authorised_by`, and your rights are checked when the subscription is saved.
- Each run also records the subscription as the one who started it.

No request may name the end user `subscription:…` in `X-AuraTeam-End-User` (`422`), the same as `trigger:…`.

**Loops are stopped.** A run started by a subscription can itself cause events that fire subscriptions. Each run
counts how many subscriptions led to it. When the count passes the delegation depth (`inbox.max_delegation_depth`),
the fire is refused.

## What a fire does

- The action runs once per matching event, even with several servers or after a restart. A failed action is tried
  again, up to `subscriptions.fire_max_attempts` times (5 by default); then the status becomes `failed`, with the
  error in `last_error`.
- The subscription records `fire_count`, `last_fired_at`, `last_event_id` and `last_run_id`.
- One event fires at most 100 subscriptions at once (`subscriptions.max_fires_per_event`); the rest follow right after.
- One subscription fires at most 60 times a minute (`subscriptions.max_fires_per_minute`). Extra fires wait for the
  next minute; they are not lost.
- A paused subscription does not fire. Events that happen while it is paused are not replayed. A timer that is paused
  and resumed after its time fires once, when it is resumed.
- A fire always uses the filter as it is now. If you narrow `event_types` or `data_match`, fires already waiting for
  events that no longer match do nothing.

## Manage subscriptions

- `GET /v1/subscriptions`: filter by `status`, `source_kind` and `workspace_id`.
- `GET /v1/subscriptions/{subscription_id}`
- `PATCH /v1/subscriptions/{subscription_id}`: change `name`, `event_types`, `data_match`, `fire_at`, `action`,
  `mode`, `expires_at`, or set `status` to `paused` or `active`. Whoever changes it becomes the one it acts for.
- `POST /v1/subscriptions/{subscription_id}/cancel`: it never fires again.

Only its owner, or an org owner or admin, may change or cancel it. Another workspace's subscription answers `404`.

Some subscriptions are made by the platform itself, for example when an agent waits for something. They are listed, but
you cannot change or cancel them here (`409 SUBSCRIPTION_NOT_EDITABLE`).

## Scopes

| Scope | For |
|---|---|
| `subscriptions:read` | List and read. |
| `subscriptions:write` | Create, change and cancel. |
| `events:read` | Needed too: a subscription reads the events it listens to. |
| `agents:run` | Needed too for `start_run` (with an admin or builder key). |

## Errors

| Code | Meaning |
|---|---|
| `422 VALIDATION_ERROR` | A field is wrong. For example: an unknown event name, no `event_types` and no `fire_at`, both `event_types` and `fire_at`, too many `data_match` fields, an agent outside the workspace, an operation that is not allowed, or a field you may not set (`source_kind`, `template_key`, `scope`, `fired_by`, `principal`, or the action `resume_run`). |
| `422 EVENT_RESERVED` | The event name is reserved. Nothing sends it yet. |
| `403 INSUFFICIENT_SCOPE` / `403 FORBIDDEN` | Your key lacks a scope, or your role may not start runs or run the operation. |
| `409 SUBSCRIPTION_LIMIT` | The workspace already has 500 subscriptions (`subscriptions.max_per_workspace`), or the organization 5,000 (`subscriptions.max_per_org`). |
| `409 SUBSCRIPTION_NOT_LIVE` | It is already fired, expired, cancelled or failed. |
| `409 SUBSCRIPTION_NOT_EDITABLE` | It was made by the platform (a wait, a template, a trigger or a schedule). |
| `404 RESOURCE_NOT_FOUND` | No such subscription in your workspace. |

## Settings

Platform admins can change these settings in the `subscriptions` category:

| Setting | Default | Meaning |
|---|---|---|
| `max_per_workspace` | 500 | The most live subscriptions in one workspace. |
| `max_per_org` | 5,000 | The most live subscriptions in one organization. |
| `max_fires_per_minute` | 60 | How often one subscription may fire (0 = no limit). |
| `max_match_keys` | 8 | The most fields in `data_match`. |
| `max_event_types` | 20 | The most event names in one subscription. |
| `fire_max_attempts` | 5 | How many times a failed action is tried. |
| `fire_retry_seconds` | 30 | How long to wait before trying a failed action again. |
| `max_fires_per_event` | 100 | How many subscriptions one event fires at once. |
| `operation_actions` | `tasks.update` | The operations a subscription may run. |
| `max_input_chars` | 20,000 | The longest message a subscription gives the run it starts. |
| `sweep_interval_seconds` | 60 | How often the platform checks for missed timers and waits. |

The settings for agents that wait (`max_active_per_run`, `resume_max_hours`, `default_wake_mode`,
`wait_default_timeout_minutes`) are used by agent waits, which come in a later release.

## In the Studio

The Studio screen for subscriptions comes in a later release. Until then, use the API or the SDK.

## Start a workflow

`action.target` can also be `{"type": "workflow", "workflow_id": "<workflow id>"}`: the matching event starts that
workflow, with the event's data as `start.data`. An API key needs `workflows:write`. There is no conversation to
continue, so leave `session` out. See [Start it automatically](workflows.md#start-it-automatically).
