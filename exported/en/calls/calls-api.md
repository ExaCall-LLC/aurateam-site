# Calls API

Every voice call is stored as a **call record**: who called, which engine answered, the transcript, cost, recording and analysis. Calls appear in the list while they are still live.

> Calls come in from your phone system or your gateway, and AuraTeam can also place them: see [outbound calls](../voice/outbound-calls.md). A gateway of your own can dial too, and then streams the answered call to AuraTeam ([mode 1](../voice/mode-1-stream.md)) or runs it in [mode 2](../voice/mode-2-sessions.md). The `direction` field says which way the call went.

## List calls

```bash
curl "$AURATEAM_BASE_URL/v1/voice/calls?agent_id=$AGENT_ID&started_from=2026-11-01T00:00:00Z&sentiment=negative" \
  -H "Authorization: Bearer $AURATEAM_API_KEY"
```

| Filter | Values |
|---|---|
| `agent_id`, `workspace_id` | Limit to an agent or workspace. |
| `started_from`, `started_to` | ISO times (from inclusive, to exclusive). |
| `sentiment` | `positive`, `neutral`, `negative` |
| `frustration` | `low`, `moderate`, `high` |
| `success` | `true`, `false`, `unknown` |
| `delegate_output`, `dialect`, `style_id` | Voice settings used. |
| `usage_mark` | `usage_missing`, `usage_estimated`, `usage_low`: OpenAI browser calls marked for their token usage ([Call cost](call-cost.md)). |
| `page`, `limit`, `order` | `limit` is 20 by default and at most 100 (a platform setting); newest first. |

The sentiment, frustration and success filters match only calls whose analysis completed. A workspace key sees only its workspace's calls.

A list item has the fields below, with a short `analysis` summary. It does not have `transcript`, `variables`, `instructions`, `initiation`, `call_actions`, `briefing` or `avg_response_ms`: read one call for those.

## Get one call

```bash
curl "$AURATEAM_BASE_URL/v1/voice/calls/$CALL_ID" -H "Authorization: Bearer $AURATEAM_API_KEY"
```

| Field | Meaning |
|---|---|
| `id` | The call id (used in webhooks as `call_id`). |
| `agent_id`, `workspace_id`, `session_id`, `end_user_id` | Who and where. |
| `state` | `in_progress`, `completed`, `failed` (the engine never started; see `error`), `interrupted` (the platform restarted mid-call, or could not save the call at its end; what was saved is kept). |
| `error` | Why a `failed` call did not start or connect. |
| `gateway_call_id` | Your gateway's own id of the call, when it has one. |
| `engine`, `channel`, `direction`, `language`, `models` | How the call ran. `channel` is `voice_phone` or `voice_stream` (a phone call; which one depends on the engine), `voice_browser` or `voice_live`. |
| `started_at`, `ended_at`, `duration_seconds` | Timing. The length ends when the call is over for the other party: when they hang up, or, when your agent or AuraTeam ends the call, once its last words are played and the call is ended. Time spent closing connections or saving the record is not counted. After an idle timeout the call ends at the last activity of either side: the last thing received from the other side, or the last of the agent's audio sent to it. `ended_at` is `started_at` plus `duration_seconds` (an `interrupted` call: see `state`). |
| `ended_by` | Who or what ended it, for example `hangup`, `agent`, `no_response`, `max_duration`, `idle_timeout`, `engine_unavailable`, `credit_exhausted`. |
| `end_reason` | The agent's reason when it ended the call, or why the platform ended it (such as no credit left). |
| `agent_version` | Only on a call started on a [chosen version or the draft](../agents/versions.md#try-another-version-or-the-draft-on-a-browser-call): `"draft"` or the version number. |
| `resumed_from` | The call this one continues, when the agent pressed keypad digits or played a sound and the call came back (`ended_by: resumed` on the first part). Otherwise empty. |
| `transfer_leg_seconds` | Seconds of a bridged transfer leg (from the hand-over to its end, ring time included), counted for billing. Empty when there was none. |
| `turns`, `avg_response_ms` | Number of caller turns and average answer time. |
| `transcript` | `[{role, text, at, response_ms}]`; `at` is seconds since the start, `response_ms` is the time from the caller's last word to the agent's first audio. |
| `variables` | The public variable values and where each came from. |
| `initiation` | The outcome of your initiation webhook. |
| `instructions` | The [instructions for this one call](../voice/outbound-calls.md#instructions-for-one-call), as written. |
| `briefing` | The exact [call briefing](../voice/call-briefing.md) the agent was given. |
| `call_action_summary` | How many call actions ran (`count`, `by_tool`, `tools`). |
| `call_actions` | What the agent did on the call: `transfers`, `messages` and `tickets` ([call actions](../voice/call-actions.md)). |
| `style`, `dialect`, `delegate_output` | The speaking style snapshot used. |
| `cost` | See [Call cost](call-cost.md). |
| `interrupted_charge` | Only for a call that was cut off: `amount` and `currency` charged from its start to its last saved moment, the `seconds` charged, and `added_at_end` if it was completed afterwards. |
| `recording` | Recording details; download it with `GET /v1/voice/calls/{call_id}/recording`. |
| `analysis` | See [Recordings and analysis](../voice/recordings-and-analysis.md). |

## Re-run the analysis

`POST /v1/voice/calls/{call_id}/analyze`. See [Recordings and analysis](../voice/recordings-and-analysis.md#run-it-again).

## Record a browser call

Calls made with direct browser sessions or the turn-based engine do not pass through AuraTeam's audio path. To store them, post the finished call:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID/voice/calls" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "<session_id from the browser session>",
    "engine": "elevenlabs",
    "started_at": "2026-11-24T09:38:57Z",
    "ended_by": "hangup",
    "transcript": [
      {"role": "assistant", "text": "Hello, how can I help?", "at": 0.5},
      {"role": "user", "text": "What time do you close?", "at": 3.1}
    ]
  }'
```

- `session_id` and `started_at` are required. The duration is measured from `started_at` to the time of this request.
- What AuraTeam saw of the call wins over what the request says. When the session got its credential from the realtime session endpoint, the engine is the one it was issued for, and the start is held within the time that credential could connect. A credential that had already expired at the start you give is not used: it did not start that call. Each credential covers one record. AuraTeam keeps a note of each issued credential (its session and the signed-in user or key id) until the retention time ends (30 days by default, a platform setting), also when that user or key is deleted earlier. For turn-based calls, the call started no later than the first turn AuraTeam ran in it (a quiet time longer than 3 minutes, a platform setting, separates two calls).
- Send `duration_seconds`, the length your client measured: the start is then the time of this request minus that length, so a wrong clock on the client does not matter, and no more than that length is billed. So record with the same `session_id` the credential or the turns had.
- OpenAI Realtime calls on AuraTeam's key must also send the token `usage`: see [Call cost](call-cost.md).
- `engine` must be a voice engine (`openai`, `openai_live`, `openai_realtime`, `elevenlabs`, `turn`, `cascade`, `openrouter`, `browser`); any other name is recorded as `browser`.
- Up to 400 transcript rows.
- The response (`201`) returns the run id, duration and cost. The analysis runs afterwards.

## End a live call

`POST /v1/voice/calls/{call_id}/end`: see [Call control](../voice/call-control.md). To cancel or hang up a call you started, use `POST /v1/voice/outbound-calls/{id}/cancel` ([outbound calls](../voice/outbound-calls.md)).

## Get notified

Instead of polling, subscribe to [call webhooks](webhooks.md).
