# Schedules

A schedule starts an agent run, or a [workflow](workflows.md#start-it-automatically), at fixed times (a daily report at 8:00, a weekly clean-up, a reminder every hour) or once, at one time.
Each run is a [background run](observability.md#background-runs-and-cancelling): it runs on a worker, survives a
restart, and can be cancelled.

## Create a schedule

Owners, admins and company builders create schedules. API keys also need `schedules:write` and `agents:run` (for a workflow target,
`workflows:write` instead of `agents:run`).

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/schedules" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{
    "name": "Morning summary",
    "cron": "0 8 * * 1-5",
    "timezone": "Asia/Riyadh",
    "target": {"type": "agent", "agent_id": "<agent id>"},
    "input_template": "Write the summary for {{due_at}} ({{schedule.name}}).",
    "workspace_id": "<workspace id>"
  }'
```

| Field | Meaning |
|---|---|
| `name`, `description` | Your labels. |
| `cron` | Repeats. Five fields: minute, hour, day of month, month, weekday. `@daily`-style macros work too. Give `cron` or `run_at`, not both. |
| `run_at` | Once, at this time, such as `2027-03-01T09:00:00`. It must be in the future, at most five years ahead. See [Run once](#run-once). |
| `max_late_seconds` | Once only: the most seconds after `run_at` it may still start (0 to 604800; default 3600, set by the platform). |
| `timezone` | IANA name, such as `Asia/Riyadh` (default `UTC`). The cron, or a `run_at` without an offset, is read in this zone. |
| `target` | `{"type": "agent", "agent_id": …}` or `{"type": "workflow", "workflow_id": …}`, in the schedule's workspace. |
| `input_template` | The run's message (a workflow's input). Placeholders: `{{schedule.name}}`, `{{due_at}}`, `{{fired_at}}`. |
| `workspace_id` | Required for a company key and for people; a workspace key uses its own workspace. |
| `enabled` | Default `true`. |

The response shows `next_run_at`. A cron that can never fire (such as `0 0 31 2 *`), a field count other than five,
or a schedule that fires more often than once a minute is refused with `422`.

**Time zone changes.** When clocks go back, a daily schedule still fires once. When clocks go forward and a local time
does not exist, it fires at the next time that does.

## Retry safely

Send an `Idempotency-Key` header with the create (your own value: letters, digits and `. _ : -`). If the answer is lost, send
the same request with the same key: you get the schedule the first one made, not a second one. The key with another
request is `409 IDEMPOTENCY_KEY_REUSED`. A key counts for your own sign-in or API key, in the workspace, for as long as the
schedule exists. After you delete it, the same request makes a new one.

## Run once

Give `run_at` instead of `cron`. With an offset (`2027-03-01T09:00:00+03:00`) it is that instant; without one it is a
time in `timezone`. A time that happens twice when clocks go back means the first one. A time that does not exist when
clocks go forward is moved forward by the jump: 02:30 starts at 03:30. (A repeating schedule in the same night starts at
the next time that exists.)

The answer's `state` says where it stands:

| `state` | Meaning |
|---|---|
| `scheduled` | Waiting for its time. `next_run_at` equals `run_at`. |
| `due` | Its time has come and the run is being started. |
| `paused` | Switched off before its time. |
| `fired` | It ran. The schedule is switched off. |
| `missed` | It did not start: found later than `max_late_seconds` (for example after an outage), or switched off over its time. `last_error` says which. |
| `skipped`, `refused`, `failed` | Its time came but no run started; `last_error` says why. |

If the run is turned away for the moment (too many runs are waiting, or the workflow's limit on automated starts), it
is tried again, about every half minute, while it may still start within `max_late_seconds`; after that it is
`missed`, with the last refusal in `last_error`. A finished one-time schedule does not count towards the most
schedules a workspace may have.

A one-time schedule runs at most once. Resuming it after its time does not start it. To run it again, `PATCH` a new
`run_at` (this also switches a finished schedule on again). Run now uses a one-time schedule up: it starts the run
at once, the schedule is `fired` and does not start again at its time (the answer says `schedule_done: true`, and its `schedule` shows it as any list does: `enabled: false`, no
`next_run_at`, `state: fired`). The run starts a few seconds after its time, so a very small `max_late_seconds` records it as missed.

A one-time run that did not happen (`missed`, `skipped`, `refused` or `failed`) sends a `schedule.missed` event
(`schedule_id`, `due_at`, `outcome`, `reason`), to whoever can receive `schedule.fired`.

A repeating schedule has `state` `active` or `paused`.

A [subscription](subscriptions.md) with `fire_at` also does something once at a time; use a schedule when the point is
when something runs.

## What a fire does

At each due time the agent runs with the filled-in message. A `run.queued` event and a `schedule.fired` event are
sent (subscribe to them on a [webhook](../calls/webhooks.md)), and the schedule records `last_run_at`, `last_run_id`,
`last_status` and `fire_count`.

- A schedule belongs to its workspace. The right to set it up is checked when it is created, changed or switched on
  again. It keeps running afterwards, also when the person who made it leaves the company or loses their role.
- While that person is a member (or their key works), each run is theirs, with their profile and memory. Once they are
  gone, each run is the schedule's own: the end user is `schedule:<schedule_id>` under the
  [end-user rules](projects.md), no person's profile or memory is loaded, and the schedule shows `runs_as: "schedule"`.
- Who may see such a run's conversation and answer its approvals: owners and admins, and whoever may edit the schedule
  now. An approval request of a run that is going is addressed to whom the run was started with, also after an edit.
- **Deleting a project does the same for the project's own keys.**
- **Revoking an API key stops what acts for it.** Its schedules, triggers and subscriptions are switched off, with the
  reason in `last_error`, and an `automation.stopped` event is sent for each. Its runs that are queued and have not
  started are cancelled too ([what a revoke cancels](../getting-started/authentication.md)). A key that only expires,
  or that goes because its person was removed, stops nothing.
- **A run is judged by the key it was started with**, also when somebody else edits the schedule or trigger while the
  run is going.
- Nothing starts while the company is suspended. A fire whose target is gone or no longer in the workspace is skipped
  (`last_status: "skipped"`, reason in `last_error`).
- A repeating schedule's due time that is found more than 10 minutes late by default (for example after an outage) is not run late: it is recorded as
  `missed`, a `schedule.missed` event is sent, and the schedule moves on to the next time.
- Each due time fires once, even when several servers are running.

For a workflow target the fire starts a workflow run instead; `schedule.fired` then carries `workflow_id` in place of
`agent_id`, and a deleted or broken workflow gives `skipped` with the reason. When the workflow's limit on automatic
starts is reached, the fire is `refused`. See
[Start it automatically](workflows.md#start-it-automatically).

## Schedule a phone call

`target` may be a phone call: `{"type": "call", "agent_id": …, "to": "+9665…"}`, with the same `caller_id`, `variables`
and `instructions` as [starting a call](../voice/outbound-calls.md), and `wait_up_to_minutes`. It takes no
`input_template`. You need the right to start calls (an API key: `voice:write`); what can never work is refused when you
save it (`422 AUTOMATION_CALL_REFUSED`, every problem at once). `secret__` variables are not kept on a schedule.

A due time stores one call, which is dialled when it may be (calling hours, your limits); after `wait_up_to_minutes`
(a day unless you say, a platform setting) it is `missed`. The call is the schedule's own: nobody's profile or memory is
loaded. `schedule.fired` and the answer of run now carry `outbound_call_id`; `GET /v1/voice/outbound-calls?source_id=…`
lists a schedule's calls.

- While a call of this schedule to the same number is still waiting, ringing or running, the next due time makes no call
  and says so: `last_status: "refused"` with `OUTBOUND_CALL_ALREADY_OPEN`, and `schedule.missed` with `outcome: "refused"`.
- Deleting or switching off the schedule, or changing its time or anything in its `target` (number, agent, variables,
  instructions, caller ID, waiting time), cancels its waiting calls, and the answer says how many (`canceled_calls`). A
  call already dialled goes on. One being placed at that moment rings, or ends `canceled`. A canceled call's `reason` says why
  (`OUTBOUND_SCHEDULE_CHANGED`, `…_SWITCHED_OFF`, `…_DELETED`; `OUTBOUND_TRIGGER_…` for a trigger). A change
  of the name or description alone cancels nothing.
- While the company is not active, its waiting calls are held (`wait_reason: "OUTBOUND_COMPANY_NOT_ACTIVE"`) until it
  is active again or their time runs out.
- The number, instructions and variables are a call's content. An API key or sign-in without `voice:read` reads the target
  with `type`, `agent_id`, a masked `to` and `hidden: true`. Sending that hidden target back is refused: send the whole
  call, or leave `target` out.
- The audit log keeps a call target's type, agent, masked number and variable names, never the values or instructions.
- Revoking the API key that set it up stops it and its waiting calls.

## Automation loops

Automations can start each other: a subscription starts an agent when a run finishes, and that run finishes too.
AuraTeam follows each such line of automated starts as one chain. A schedule, a signed trigger or a subscription
adds to it. An agent that hands a task to another agent does not.

A chain has two limits: how many automated starts may follow one another, and how many it may make in all. Your
platform administrator chooses what happens at a limit:

- **Report only** (the default): the work starts, and the server log records it.
- **Stop**: the work does not start, the subscription shows `loop_guard` as its last error, and one
  `automation.loop_stopped` event is sent for the chain.

A stricter limit of subscriptions applies in both cases: a subscription does not start work after three runs in a row
that subscriptions started one from another (your platform administrator can change the number). So the example above
stops there even when the chain limits only report. It also sends `automation.loop_stopped`. No subscription may start
work on that event. Calls and requests from outside AuraTeam start a new chain.

## Manage schedules

- `GET /v1/schedules`, `GET /v1/schedules/{schedule_id}`
- `PATCH /v1/schedules/{schedule_id}`: change any field; a new cron or time zone recomputes `next_run_at`. `cron`
  turns a one-time schedule into a repeating one and `run_at` the other way; to change a one-time schedule's time zone,
  send `run_at` with it. Whoever
  changes it becomes the one the runs act for.
  An API key that changes a schedule must be an admin or builder key holding the target's scope (`agents:run` or
  `workflows:write`), or the change is refused with `403`. A change that only sets `enabled` to `false` needs no
  target scope and leaves who the runs act for unchanged.
- `DELETE /v1/schedules/{schedule_id}`
- `POST /v1/schedules/{schedule_id}/run`: fire once now (a one-time schedule is done after it). Refused with `409 SCHEDULE_DISABLED` when the schedule is
  off, and `429 SCHEDULE_TOO_SOON` within a minute of the last fire. You need the right to run the target; the run is
  the schedule's, as a timed one, and who it acts for does not change.

Another workspace's schedule answers `404`.

## In the Studio

**Schedules** (Operate group) lists each schedule with its cron in plain words, next and last run, fire count and
status, and offers Run now, enable/disable and edit. "Fire history" opens the [event log](event-log.md) for that
schedule.

## Errors

| Code | Meaning |
|---|---|
| `409 SCHEDULE_LIMIT` | The workspace has the most schedules it may have (100 by default). |
| `409 SCHEDULE_DISABLED` | Run now on a disabled schedule. |
| `429 SCHEDULE_TOO_SOON` | Run now too soon after the last fire. |
| `422 SCHEDULE_TARGET_UNAVAILABLE` | Run now only: the agent is gone, archived or no longer in the workspace, the company is suspended, or the API key the schedule acts for was revoked. |
| `422 VALIDATION_ERROR` on `target.agent_id` | Create or `PATCH` named an agent that does not exist, is archived, or is not in the schedule's workspace. |
| `429 QUEUE_FULL` | Too many runs are waiting in your org; try again later. |
