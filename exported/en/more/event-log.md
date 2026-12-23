# Event log

Every event AuraTeam sends to [webhooks](../calls/webhooks.md) is also kept in an event log. Read it to catch up on
events your receiver missed, to rebuild state, or to see what happened to a run, a call or a schedule.

## Read events

```bash
curl "$AURATEAM_BASE_URL/v1/events?type=run.*&limit=100" -H "Authorization: Bearer $AURATEAM_API_KEY"
```

| Parameter | Meaning |
|---|---|
| `type` | An event name (`call.ended`) or a family (`run.*`). |
| `subject_type`, `subject_id` | Events about one thing, such as one run or one call. |
| `workspace_id` | For org-wide callers: one workspace. |
| `after` | The `next_cursor` of the previous page, or an `event_id` to continue after it. |
| `limit` | 1–200 (default 50). |

Each item is an event in the [dated format](../calls/webhooks.md#event-formats-and-versions), without `meta`:
`event`, `event_id`, `timestamp`, `occurred_at`, `schema_version`, `context` and `data`.

- Events come **oldest first**. Keep calling with `after` = `pagination.next_cursor` until it is empty.
- `context.sequence` orders the events of one subject; a gap can mean an event you did not subscribe to or filtered
  out, not a lost one. De-duplicate on `event_id`.
- It is a replay log, not a live feed: an event appears about 10 seconds after it happened, so a cursor never skips
  one. Use webhooks for real time.
- `pagination.total` is the size of this page, not of the whole log.

## Who sees what

- People and API keys with `events:read`.
- A workspace key sees only its own workspace. An org-wide caller sees every workspace, or one with `workspace_id`.
- For API keys, `call.*` events need `voice:read` as well; without it they are left out.
- `call.completed` is in the log like any call event. The transcript and tool calls an endpoint
  [includes](../calls/webhooks.md#transcript-and-tool-calls) are never stored in the log.
- A `call.analyzed` or `call.completed` recording link is signed fresh when you read it, for people and for keys with
  `recordings:read`. Everyone else gets only the recording's `format`.

## Late events

An event keeps the time it happened (`timestamp`), even when it reaches you later.

- **Webhooks** are delivered late too. Compare `timestamp` with your clock if timing matters.
- **Subscriptions** (also those of the SDK and coding agents) start no run and run no operation for an event that
  AuraTeam handed on, or began to work on, more than one hour after it happened. The subscription stays active, and its last error says
  `missed` with the time. A platform administrator can change the limit (`events.max_start_lateness_seconds`;
  `0` = no limit). A start that waits because of a rate limit is not affected: it starts late.
- A run's end event (`run.completed`, `run.failed`, `run.cancelled`) that could not be stored is added within about an
  hour. Its `context.written_late` is `true` and its `timestamp` is when the run ended. It carries the run's ids and
  error, not the other fields of the usual event: read the run for those.

## How long events are kept

30 days by default. Owners and admins can shorten it for the org with the org setting `events.retention_days`
(`0` = the platform's value; a longer value has no effect):

```bash
curl -X PATCH "$AURATEAM_BASE_URL/v1/settings/events/retention_days" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" -d '{"value": 7}'
```

## In the Studio

**Settings → Event log** lists the active workspace's events with filters for type or family and subject, "Load
more", and a drawer with each event's context and data. Owners and admins set the retention on the same page.
