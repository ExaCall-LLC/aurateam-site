# Mode 2: bring your own voice runtime

In mode 2 your own voice gateway runs the engine and carries all audio. AuraTeam prepares the session (instructions, voice, tools, opening, limits), answers tool calls with your agent, stores the call record and runs the analysis.

Use mode 2 when you already operate a voice stack (for example a LiveKit agent or your own SIP service) and want AuraTeam to be the brain.

## Access

Use an API key with the `voice_gateway` scope (older keys with `*` also work). A key with only `voice_gateway` can call only `/v1/voice/sessions`. Keys with the default `all:all` scope are refused, because the session contains the agent's full instructions. Create a dedicated key:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/api-keys" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"name": "voice-gateway", "workspace_id": "'"$WORKSPACE_ID"'", "scopes": ["voice_gateway"]}'
```

## Lifecycle

1. **Compose**: `POST /v1/voice/sessions`
2. **Tools**: `POST /v1/voice/sessions/{session_id}/tools/{name}` whenever the engine calls a tool
3. **Live saves**: `POST /v1/voice/sessions/{session_id}/events` at least every 10 seconds
4. **Recording** (optional): `POST /v1/voice/sessions/{session_id}/recording`
5. **Complete**: `POST /v1/voice/sessions/{session_id}/complete`

A composed session holds one of your org's concurrent-call slots until you complete it.

## 1. Compose the session

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/voice/sessions" \
  -H "Authorization: Bearer $GATEWAY_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "agent_id": "'"$AGENT_ID"'",
    "engine": "openai_realtime",
    "channel": "phone",
    "call_id": "call-7",
    "caller": {"number": "+966500000001", "name": "Sara"},
    "variables": {"plan": "gold"},
    "overrides": {"recording_notice": false}
  }'
```

> **Engine names differ in mode 2.** Use `openai_live`, `openai_realtime`, `elevenlabs`, `cascade` or `turn`. OpenAI Realtime is `openai_realtime` here (not `openai`).

`overrides` may set `style_id`, `style`, `dialect_policy`, `delegate_output`, `voice` and `recording_notice` for this call. Two optional top-level fields are `direction` (`inbound` or `outbound`) and `called_number`.

No session is opened when there is no credit (`402 CREDIT_EXHAUSTED`) or the concurrent-call limit is reached (`429 VOICE_CALL_LIMIT`).

The response (`201`) contains everything your gateway needs:

- `session_id` (the call id), `agent_session_id`, `agent`, `engine`
- `instructions`, `model`, `voice`, `language`, `opening`, and an engine-native `session` object
- `tools` (JSON schemas) and `tool_names`
- `waiting`, `conversation` (silence-timer policy), `recording`, `loudness`, `style`
- `limits` (max call seconds, idle timeout, checkpoint interval, …)
- `credentials`: either `sdk_ephemeral` (a short-lived secret with the session preloaded, for `elevenlabs` and `openai_realtime`) or `gateway_key` (your gateway uses its own vendor key, for `openai_live`, `cascade`, `turn`). Your org's stored provider keys are never returned. The composed instructions and the client secret are for your server: do not pass them to a browser.
- `endpoints`: the tool, event and complete URLs

## 2. Answer tool calls

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/voice/sessions/$SESSION_ID/tools/ask_agent" \
  -H "Authorization: Bearer $GATEWAY_KEY" \
  -H "Content-Type: application/json" \
  -d '{"arguments": {"question": "Where is my order?"}}'
```

| Tool | Arguments | Used by |
|---|---|---|
| `search_knowledge` | `query` | Realtime and turn engines |
| `ask_agent` | `question` | Realtime and turn engines |
| `mcp_…` | the tool's own | The agent's [MCP tools](mcp-tools-in-calls.md), listed in the session's `tool_names` |
| `calculate` | `expression` | When the agent enables the calculator |
| `delegate` | `message`, optional `heard` (the caller's words) | GPT-Live: returns the agent's answer split into `parts` |
| `agent_turn` | `text` | Pipeline: the agent stage |
| `waiting_line` | all optional: `caller`, `query`, `tool`, `prior`, `index` | A generated waiting line |
| `end_call` | `reason`, `farewell` | When the agent ends the call |
| `transfer_call`, `send_dtmf`, `play_audio`, `take_message`, `open_ticket` | as in the tool's schema in `tools` | The agent's [call actions](call-actions.md). A step your gateway must carry out is answered with `action` (`transfer`, `dtmf` or `play`) and `control_event`. `send_dtmf` and `play_audio` work only with a `gateway_id` registered for them; else they answer `ok: false` |

Send `"stream": true` to receive Server-Sent Events: `progress` (what to say while waiting), for `agent_turn` also `delta`, `tool_start` and `tool_end` (`{"text": …}`), then `result` or `error` (`{code, message}`). A tool that is not offered returns `404 VOICE_TOOL_NOT_FOUND`. A failed lookup returns `ok: false` with a short apology line for the engine to say.

## 3. Save progress

```json
{"events": [
  {"type": "transcript", "role": "assistant", "text": "Ahlan.", "at": 0.4},
  {"type": "transcript", "role": "user", "text": "Hi", "at": 1.2},
  {"type": "barge_in", "at": 1.0},
  {"type": "transcript", "role": "assistant", "text": "How can I help?", "at": 1.9, "response_ms": 640}
]}
```

Up to 200 events in one request. Event types: `transcript`, `barge_in`, `metrics`, `dtmf`, `call`. `at` is seconds since the call started. If nothing about the call arrives (events, a tool request or the recording) for 300 seconds by default (`limits.stale_after_seconds`), the call is marked `interrupted` and charged. You can still upload the recording and send `complete` once: the call is then stored as completed and only the difference is charged. Send `duration_seconds` with it; without it the call ends at the last moment its events date with `at`, else at your last request. A cut call is charged only up to the latest `at` you sent (or your latest tool request), so send `at` with your events. Events and tool requests for an interrupted call get `409 VOICE_SESSION_ENDED`. When the call is marked, webhooks send `call.ended` with `state: "interrupted"` and `result_unknown: true`; completing it sends one more `call.ended`, which is the truth.

## 4. Upload the recording (optional)

Multipart upload with field `file` (two channels: caller left, agent right; WAV, Ogg/Opus, MP3 or WebM) and optional `duration_seconds`. Upload before you complete. If recording is off for this call, you get `409 VOICE_RECORDING_DISABLED`.

## 5. Complete

```json
{"ended_by": "hangup", "duration_seconds": 12.5}
```

Optional fields: `usage` (engine token usage, so realtime token cost can be priced), `error` (marks the call failed), `silence_actions` (`check_in`, `hold_check_in`, `end` counts), `conversation_stats` (`noise_turns_dropped`, `vad_counted`, `response_resets` counts, and `vad_failing`: 1 if transcription was failing at the end), `loudness`, `transcript`, `recording_url`. Completing stores the call and its cost, starts the analysis and frees the call slot.

`duration_seconds` is the call's length. The platform fee is charged on the smaller of it and the voice provider's reported usage (GPT-Live's `billed_seconds`), when there is one. Send the time from the start of the call until the other party hung up, or until you ended it, without the time spent closing connections or uploading the recording. `ended_at` is the session's start plus this value. Without it the length runs until your `/complete` request arrives, so always send it. On GPT-Live, `usage.openai_live.billed_seconds` also prices the voice engine when `usage_confirmed` is true, and you are never charged for engine seconds beyond `duration_seconds`.

## Your gateway's responsibilities

- Run the silence timers described in `conversation` and report what happened in `silence_actions`. See [Conversation behaviour](conversation.md).
- Say platform lines the way the session tells you. `conversation.lines` has each line (`check_in`, `hold_check_in`, `end`); on realtime engines each has a `say` object with the engine events to send, in order. The `end_call` answer has `farewell_say`, and streamed `progress` events have `say` too.
- **Eleven Realtime ignores `response.create` instructions.** For this engine `say.via` is `caller_note`: send the line as a user text item (a bracketed note), then `response.create` without tools. Never send it as `response.create` with `instructions`. OpenAI Realtime gets `response_instructions`.
- When `conversation.drop_noise_turns` is true, drop caller turns transcribed without words: delete the item (`conversation.item.delete`), and send `response.cancel` (and clear the queued audio) only if the engine is answering that same turn (match the `item_id`), never an answer to a later turn.
- Start the silence clock as `conversation.check_in_from` says, and apply `conversation.vad_fallback` if transcription fails. On the Pipeline, pick the fixed line from `conversation.lines` in the language of the caller's last turn.
- Hang up when `end_call` answers `action: "hangup"`.
- Apply the `loudness` settings to the agent's audio.

## Custom voices in mode 2

With `gateway_key` engines, your gateway needs the provider's voice id. AuraTeam returns it only to a gateway registered by your platform operator for that provider account (`gateway_id`). Otherwise you get `409 VOICE_NOT_SHAREABLE`; use an `sdk_ephemeral` engine instead.

## When the engine cannot be opened

Routing chooses the source when the session is composed. If your gateway cannot open the engine with the credentials it got, call `POST /v1/voice/sessions` again with `failed_source` (the `routing.source` of the answer: `aurateam` or `own:<provider id>`, never an AuraTeam account) and `failed_session_id` (the `session_id` you could not open; it is ended as a failed call and its slot released). You get the next source not given out yet, or `503 VOICE_NO_SOURCE_LEFT` when none is left; a `failed_source` the call was not given is `422`. The answer's `routing.price_per_minute` is the catalogue price of the source; the call's run records it with the minutes served. See [Routing for realtime voice](routing.md). When very many calls start at the same moment, this call can answer `503 VOICE_BUSY` with a `Retry-After` header: nothing was opened, so retry ([When the service is busy](../limits.md#when-the-service-is-busy)).
