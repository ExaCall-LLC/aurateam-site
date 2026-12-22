# Schedules

A schedule starts an agent run, or a [workflow](workflows.md#start-it-automatically), at fixed times: a daily report at 8:00, a weekly clean-up, a reminder every hour.
Each run is a [background run](observability.md#background-runs-and-cancelling): it runs on a worker, survives a
restart, and can be cancelled.

## Create a schedule

Owners and admins create schedules. API keys also need `schedules:write` and `agents:run` (for a workflow target,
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
| `cron` | Five fields: minute, hour, day of month, month, weekday. `@daily`-style macros work too. |
| `timezone` | IANA name, such as `Asia/Riyadh` (default `UTC`). The cron is read in this zone. |
| `target` | `{"type": "agent", "agent_id": …}` or `{"type": "workflow", "workflow_id": …}`, in the schedule's workspace. |
| `input_template` | The run's message (a workflow's input). Placeholders: `{{schedule.name}}`, `{{due_at}}`, `{{fired_at}}`. |
| `workspace_id` | Required for org-wide keys and people; a workspace key uses its own workspace. |
| `enabled` | Default `true`. |

The response shows `next_run_at`. A cron that can never fire (such as `0 0 31 2 *`), a field count other than five,
or a schedule that fires more often than once a minute is refused with `422`.

**Time zone changes.** When clocks go back, a daily schedule still fires once. When clocks go forward and a local time
does not exist, it fires at the next time that does.

## What a fire does

At each due time the agent runs with the filled-in message. A `run.queued` event and a `schedule.fired` event are
sent (subscribe to them on a [webhook](../calls/webhooks.md)), and the schedule records `last_run_at`, `last_run_id`,
`last_status` and `fire_count`.

- The run acts for the person or key that created or last changed the schedule. At each fire that person must still
  be an admin or owner of the org (a key must still exist, be unexpired, be an admin key and hold `agents:run`).
  Otherwise the fire is skipped: `last_status: "skipped"` with the reason in `last_error`.
- A due time that is found more than 10 minutes late (for example after an outage) is not run late: it is recorded as
  `missed`, and the schedule moves on to the next time.
- Each due time fires once, even when several servers are running.

For a workflow target the fire starts a workflow run instead; `schedule.fired` then carries `workflow_id` in place of
`agent_id`, and a deleted or broken workflow gives `skipped` with the reason. When the workflow's limit on automatic
starts is reached, the fire is `refused`. See
[Start it automatically](workflows.md#start-it-automatically).

## Manage schedules

- `GET /v1/schedules`, `GET /v1/schedules/{schedule_id}`
- `PATCH /v1/schedules/{schedule_id}`: change any field; a new cron or time zone recomputes `next_run_at`. Whoever
  changes it becomes the one the runs act for.
  An API key that changes a schedule must be an admin or builder key holding the target's scope (`agents:run` or
  `workflows:write`), or the change is refused with `403`. A change that only sets `enabled` to `false` needs no
  target scope and leaves who the runs act for unchanged.
- `DELETE /v1/schedules/{schedule_id}`
- `POST /v1/schedules/{schedule_id}/run`: fire once now. Refused with `409 SCHEDULE_DISABLED` when the schedule is
  off, and `429 SCHEDULE_TOO_SOON` within a minute of the last fire.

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
| `422 SCHEDULE_TARGET_UNAVAILABLE` | Run now only: the agent is gone, archived or no longer in the workspace, or the person or key the schedule acts for lost access. |
| `422 VALIDATION_ERROR` on `target.agent_id` | Create or `PATCH` named an agent that does not exist, is archived, or is not in the schedule's workspace. |
| `429 QUEUE_FULL` | Too many runs are waiting in your org; try again later. |
