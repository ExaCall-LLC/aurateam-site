# Mode 1: stream audio to AuraTeam

In mode 1 your phone gateway (or app) opens a WebSocket to AuraTeam and sends the caller's audio. AuraTeam runs the engine, the agent and the call behaviour, and streams the agent's voice back.

```text
wss://<your AuraTeam API host>/v1/agents/{agent_id}/voice/stream
```

## Authenticate

Use one of:

- `Authorization: Bearer <API key or user token>` on the WebSocket upgrade request (optionally with `X-AuraTeam-End-User`).
- `?ticket=vst_…` in the URL, for gateways that cannot send headers. Tokens in the URL (`?token=`) are refused.

Get a ticket from your server:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID/voice/stream-ticket" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"call_id": "call-7", "from": "+966500000001", "to": "+966110000000", "direction": "inbound", "variables": {"plan": "gold"}}'
```

```json
{"data": {"ticket": "vst_…", "expires_in": 60, "stream_path": "/v1/agents/<agent id>/voice/stream?ticket=vst_…"}}
```

A ticket works once and expires after 60 seconds by default. The body fields are optional; `end_user` sets the caller's end-user reference (as `X-AuraTeam-End-User`). `call_id`, `from` and `to` of a ticket stay whatever the start message says (the message only fills what the ticket does not name); the ticket's `direction` is used when the start message carries none; the two `variables` are merged, and the start message wins per name.

For a browser call you can also send `version` (a version number or `"draft"`) to run something other than `live`. It needs a permission and the call is a real one: see [versions](../agents/versions.md#try-another-version-or-the-draft-on-a-browser-call). Your client must check that the ticket answer repeats `version`: an older server ignores it and runs `live`.

## Query parameters

| Parameter | Meaning |
|---|---|
| `ticket` | The single-use ticket. |
| `provider` | Engine for this call: `elevenlabs`, `openai`, `openai_live`, `humain` or `cascade`. Default: the agent's engine. |
| `clear_event` | Name of the event sent to you when the caller interrupts, so you can flush queued audio (for example `clear`). |
| `transcripts=1` | Send transcript events. |
| `partials=1` | Send partial transcripts. |
| `metrics=1` | Send latency metrics per turn. |

## Start message

Send a start message within 10 seconds (by default). If you send audio first, defaults apply.

```json
{"event": "start", "format": "s16le", "sampleRate": 16000, "outputSampleRate": 16000, "channels": 1,
 "callId": "call-7", "from": "+966500000001", "to": "+966110000000", "call_direction": "inbound",
 "variables": {"plan": "gold"}, "recording_notice": false}
```

Other start fields: `streamSid`, `style`, `style_id`, `dialect_policy`, `delegate_output`, `voice` (per-call overrides), `channel: "browser"` for browser calls, and `call_control` (what your gateway or page can do when the agent asks: `"transfer"`, `"dtmf"`, `"play"`; see [Call actions in a browser](browser-actions.md)).

## Audio format

- **16-bit linear PCM only.** `format` can be little-endian (`s16le`, the default) or big-endian (`s16be`, `l16`). G.711 μ-law/A-law is not supported; convert it in your gateway.
- Any sample rate. Input defaults to 16000 Hz; output defaults to the input rate.
- Mono or stereo (stereo input is mixed down).

## Messages

You send:

- Binary frames of raw PCM, or `{"event": "media", "media": {"payload": "<base64>"}}`.
- `{"event": "dtmf", "digit": "5"}` when the caller presses a key. The agent is told which key was pressed.
- `{"event": "stop"}` (or `hangup`) when the caller hangs up.
- `{"event": "hold"}` and `{"event": "resume"}` to put the call on hold and take it off.
- `{"event": "action_result", "request_id": "cc_…", "accepted": true}` to answer a `transfer`, `send_dtmf` or `play` event (`false` with a `message` to refuse).

You receive:

- The agent's audio in 20 ms frames at `outputSampleRate`, paced in real time: binary, or `{"event": "media", "media": {"payload": "<base64>"}}` if you send your audio that way.
- `{"event": "<clear_event>"}` when the caller interrupts.
- `{"event": "transcript", "role": "user" | "assistant", "text": "…"}` with `transcripts=1`.
- `{"event": "transcript.partial", "role": …, "text": …}` with `partials=1`: the text so far of the sentence being spoken.
- `{"event": "hold_state", "on": true}` in answer to `hold` or `resume`.
- `transfer`, `send_dtmf` and `play`, only for what you declared in `call_control` ([shapes](browser-actions.md)).
- `{"event": "metrics", "turn": 3, "latency_ms": {"to_first_audio": 820}}` with `metrics=1`. The keys of `latency_ms` differ by engine, and a key can be missing.
- `{"event": "stop", "reason": "…"}` when AuraTeam ends the call: the agent hangs up, your app ends it, a time, silence or hold limit is reached, and so on. Treat any `stop` as "hang up"; `reason` is text, not a fixed code.
- `{"event": "call_summary", …}` just before the close, on the Pipeline with `metrics=1`: turns, average time to first audio and cost.
- `{"event": "error", "code": "…", "message": "…"}` before a failure close.

## Close codes

A call refused **before the connection opens** (4401, 4402, 4403, 4404, 4429, and 4400 for a bad end-user header) is a failed WebSocket handshake: your client gets HTTP `403` and no close code (the same when the ticket could not be read). The other codes, and 4400 for a bad start message, arrive as real close codes. Handle both a failed handshake and a close code for any refusal, because which of the two you get may change.

| Code | Meaning |
|---|---|
| 4400 | Bad start message or end-user header. |
| 4401 | Not authenticated, or the ticket is missing, used or expired. |
| 4402 | No credit left for the call (reason `CREDIT_EXHAUSTED`). |
| 4403 | Not allowed. |
| 4404 | Agent not found. |
| 4422 | The call was refused while being set up: required variables are missing and the agent refuses calls without them (`VARIABLES_MISSING`), or its rules could not be read (`CALL_RULES_UNAVAILABLE`, try again). The `error` event carries the code. |
| 4429 | Your org or company reached its concurrent-call limit. |
| 1011 | The voice engine is unavailable. |
| 1013 | Temporary: the ticket could not be read, or the service is busy (reason `VOICE_BUSY`, see [When the service is busy](../limits.md#when-the-service-is-busy)); retry shortly. |

## During and after the call

- If your gateway sends nothing for 30 seconds (by default), the call is treated as hung up.
- The caller's phone number is stored only as a hashed end-user reference.
- When the call ends, a call record is stored; see [Calls API](../calls/calls-api.md).
- If a realtime engine cannot be opened, the call may start on another one: see [Routing for realtime voice](routing.md).

## Browser calls

For calls placed from a web page there are three options:

1. **The stream above**, with `channel: "browser"` in the start message.
2. **Direct browser sessions** (`POST /v1/agents/{agent_id}/realtime/session?provider=elevenlabs|openai|openai_live`). AuraTeam returns a short-lived credential and the browser connects to the engine itself. Your page must forward the model's tool calls to `POST /v1/agents/{agent_id}/voice/tools/search_knowledge` and `…/voice/tools/ask_agent` (and an agent's [MCP tools](mcp-tools-in-calls.md), named `mcp_…`, to `…/voice/tools/mcp`) with the returned `session_id`, and post the finished call to `POST /v1/agents/{agent_id}/voice/calls` so it is stored. For GPT-Live, the browser then sends its WebRTC offer to `POST /v1/agents/{agent_id}/realtime/live/connect`.
3. **Turn-based** (`POST /v1/agents/{agent_id}/voice/turn`): send one recorded utterance (`audio_b64`, WAV) and receive the spoken answer as Server-Sent Events (`user_transcript`, `audio`, `transcript`, `done`, …). Send `opening: true` to get the call opening.

Silence check-ins, the dead-line hang-up, the end-call tool and recordings are available on stream calls and mode 2, not on direct browser sessions or turn-based calls.

Browser pages and other clients get the same actions as events: see [Call actions in a browser](browser-actions.md) (declare what the page supports in `call_control`; hold, an on-screen keypad, transfer and sound events).
