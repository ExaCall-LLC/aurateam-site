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
| Concurrent voice calls | 5 per org | `429 VOICE_CALL_LIMIT` (GPT-Live browser calls: `429 VOICE_CALL_CAP`); stream close code `4429` |
| Call length | the agent's `max_duration_seconds`, else 10 min; never more than 15 min | The call ends with `ended_by: "max_duration"` |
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
| Test scenarios | 200 per agent; 30 checks and 30 caller turns each | `409 TEST_SCENARIO_LIMIT`, `422` |
| Test runs | `repeat` up to 20; 200 conversations per run | `422` |
| Projects | 200 per workspace; per project 50 instruction docs, 5,000 memories, 100 secrets, 100 peers | `422 PROJECT_LIMIT`, `DOC_LIMIT`, `MEMORY_LIMIT`, `SECRET_LIMIT`, `PEER_LIMIT` |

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
