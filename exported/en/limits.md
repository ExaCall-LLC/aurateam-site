# Limits and quotas

These are the default limits. Your platform operator can change most of them for your deployment.

## Rate limits

All return `429 RATE_LIMIT_EXCEEDED` with a `Retry-After` header.

| What | Limit |
|---|---|
| Agent messages | 60 per minute per org (all keys and users together); answers to approvals, schedule "run now" and trigger runs count too. Your operator can set another value per org. |
| Inbound trigger requests | 60 per minute per trigger, 120 per minute per sending address |
| Voice sessions and turns (tickets, browser sessions, turn requests) | 60 per minute per org |
| Voice tool calls (`ask_agent`, `search_knowledge`, browser call records) | 120 per minute per org |
| Call analysis re-runs | 30 per minute per org |
| Agent test runs | 10 per minute per org |
| MCP tool calls | 120 per minute per key or user |

## Capacity

| Resource | Limit | Error |
|---|---|---|
| [Calls at once](#calls-at-once) (calls coming in, GPT-Live and gateway sessions) | 5 per org to start with; your operator sets your organization's value | `429 VOICE_CALL_LIMIT` (GPT-Live browser calls: `429 VOICE_CALL_CAP`); stream close code `4429` |
| Call length | the agent's `max_duration_seconds`, else 10 min; never more than 15 min. Calls you place have their own [longest call](voice/outbound-calls.md), up to 30 min | The call ends with `ended_by: "max_duration"` |
| Live sandboxes | 10 per org | `429 SANDBOX_LIMIT_REACHED` |
| Transcriptions: recording length, file size | 2 hours, 100 MB (platform settings, per-org overrides) | `422 AUDIO_TOO_LONG`, `413 AUDIO_TOO_LARGE` |
| Transcriptions: running at once, waiting | 5 running, 1000 waiting per org | extra jobs wait; `429 TRANSCRIPTION_QUEUE_FULL` when the waiting limit is reached |
| Sandbox size | 4 CPU, 8 GB | Larger requests are lowered |
| Speaking styles | 200 per org | `409 STYLE_LIMIT` |
| Custom voices | 50 per org; 3 extra takes per provider | `409 VOICE_LIMIT`, `409 VOICE_CANDIDATE_LIMIT` |
| Webhook endpoints | 20 per workspace; 100 event names per endpoint | `409 WEBHOOK_LIMIT`, `422` |
| Schedules | 100 per workspace; at most one fire a minute | `409 SCHEDULE_LIMIT`, `422` |
| Triggers | 100 per workspace | `409 TRIGGER_LIMIT` |
| Waiting background runs | 1,000 per org | `429 QUEUE_FULL` |
| Background runs executing at once | 50 per org, 20 per agent | the rest wait their turn |
| Attachments of one message | 10 files, 20 MB in all | refused before the run |
| Test scenarios | 200 per agent; 30 checks and 30 caller turns each | `409 TEST_SCENARIO_LIMIT`, `422` |
| Test runs | `repeat` up to 20; 200 conversations per run | `422` |
| Projects | 200 per workspace; per project 50 instruction docs, 5,000 memories, 100 secrets, 100 peers | `422 PROJECT_LIMIT`, `DOC_LIMIT`, `MEMORY_LIMIT`, `SECRET_LIMIT`, `PEER_LIMIT` |

## Calls at once

This value counts phone calls coming in, voice streams, GPT-Live browser calls and the sessions your own voice gateway composes (mode 2), of **all your companies together**. Browser calls on OpenAI Realtime or Eleven Realtime that the browser connects itself, and turn-based voice, are not counted. It starts at 5. Your platform operator sets the value of your organization; you read it, you do not change it.

- **See it:** organization admins, acting for the organization, read the number that applies in `max_concurrent_calls` of `GET /v1/voice/catalog` (null for everyone else). The organization setting `voice.max_concurrent_calls_per_org` (`GET /v1/settings/voice/max_concurrent_calls_per_org`, organization admins and tenant-wide keys) holds your own value, and is empty while you follow the platform's. Company and workspace keys and members do not see the value.
- **A change** applies to the next call. Lowering the value never ends a call that is running: new calls are refused until enough have ended.
- **A refused call** is kept in your [audit log](more/audit-log.md) as `voice.call_refused`, with the reason (`calls_at_once`) and the company of the refused call (`GET /v1/audit?action=voice.call_refused`). The first 10 refused calls of a company in a minute each get an entry; after that one entry is written at the 100th, one at the 1,000th and so on, so a caller that retries in a loop does not fill the log. `refused_this_minute` in each entry is the company's count in that minute up to and including that call. Organization admins (acting for the organization) and tenant-wide keys also read in it the limit, whether it is your own value or the platform's, and how many calls that company was running. The `429` itself, and everyone else, say only that the limit is reached. The platform keeps watch: its operator can be alerted before your organization reaches its value and when a call is refused.
- **One company can use all of them:** there is no separate limit per company for incoming calls yet.
- **Calls you place** are not counted here. Each company has its own [calls at once and calls a minute](voice/outbound-calls.md) for those.

## When the service is busy

Apart from your own limits, the service as a whole has a capacity. If it is full, a new call may not be taken. Calls already running go on, and somebody who answered a call you placed is never cut off because of it. Try again shortly.

| Where | What you see |
|---|---|
| A call coming in on a phone number | The caller hears busy |
| A voice stream | Close code `1013`, reason `VOICE_BUSY` |
| A GPT-Live browser call | `503 VOICE_BUSY` with a `Retry-After` header |
| Your voice gateway opening a session (`POST /v1/voice/sessions`) | `503 VOICE_BUSY` with a `Retry-After` header. No session was opened and no call place is held: retry |
| Starting a call without `expires_at` | `503 OUTBOUND_BUSY` with a `Retry-After` header. Nothing was dialled and nothing is held: retry, with the same `idempotency_key` |
| A call with `expires_at` | It waits with `wait_reason` `OUTBOUND_DELAYED_OUR_SIDE` and is dialled when there is room |

Very many calls starting at the same moment take turns for a few seconds. A new call that cannot get its turn in time is refused as above. For a call coming in on a phone number this is decided before it is answered: the caller hears busy instead of being picked up and cut off. A call somebody already answered is not refused for this reason.

A refused call coming in, stream, gateway session or GPT-Live call is in your [audit log](more/audit-log.md) as `voice.call_refused` with the reason `busy`.

## Sizes

| Item | Limit |
|---|---|
| File upload | 100 MB (`413 FILE_TOO_LARGE`) |
| Voice turn request body | 5 MB (`413 REQUEST_TOO_LARGE`) |
| Structured output schema | 20,000 characters |
| `backup_models` | 5 models |
| Agent variables | 100 declared; 500 per message; 50 kept per call, values cut at 500 characters |
| Project instruction doc / memory body / secret value | 100,000 / 20,000 / 10,000 characters (`422`) |
| Tool calls per run | `tool_call_limit`, 25 by default (max 200) |
| Knowledge search | `limit` up to 50 |
| Website source | 50 pages, 3 links deep, 15 s per page, 600 s and 500 requests per sync, 5 MB per page, 20 websites per knowledge base by default (settings) |
| Browser call transcript | 400 rows |
| Call analysis custom fields | 20 |
| Recording retention | 90 days by default, 365 maximum |
| Trigger request body | 64 KB (`413 PAYLOAD_TOO_LARGE`); signature within 5 minutes |
| Schedule / trigger input template | 20,000 characters |
| Event log retention | 30 days (an org can shorten it) |
| Background run length | 30 minutes, then the run fails |
| Waiting approval | expires after 24 hours (uncertain effects: 7 days) |
| Dated webhook body | 256 KB; a larger `call.analyzed` sends `fetch_url` instead of the analysis |
| `call.completed` and bodies with `include` (every version) | 256 KB; then `fetch_url` replaces the transcript and tool calls, then the analysis |
| Wait of `call.completed` for the recording and analysis | 10 minutes |

## Fixed context budget

AuraTeam keeps each run's context small on purpose, so agents stay fast as your data grows. Memory adds about 2,000 tokens per run at most, history is limited by `num_history_runs`, and knowledge search results are capped. The platform trims to the budget; it does not return an error.
