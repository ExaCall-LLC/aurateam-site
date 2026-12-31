# Routing for realtime voice

A realtime voice engine (OpenAI Realtime, GPT-Live, Eleven Realtime) keeps one live connection open for the whole call. **Model routing** gives these engines the same sources, order and failover as text, with two moments in a call where it can switch.

You see routing here only when an engine has two or more sources for your organization (your own keys, AuraTeam's accounts). With one account nothing changes: the call uses it, as before.

## Which sources an engine has

A source is one account of the engine's provider: one of your own providers (`own:<provider id>`) or AuraTeam (`aurateam`). Set the order in [Model routing](../agents/model-routing.md) like any other model. A realtime engine is the model `realtime:<engine>`, for example `realtime:openai`, `realtime:openai_live` or `realtime:elevenlabs`. A custom rule can name it (`target_kind: "model"`); the preference order applies to it too. AuraTeam's own accounts always show as `aurateam`.

## Before the call starts

The call tries the first source. If it does not open a session in time, or answers with a server error, a rate limit or a rejected key, the next source is tried. The wait for one source is the platform setting `routing.voice_connect_timeout_seconds` (default 5 s) and all attempts together stay within `routing.time_budget_voice_seconds`. The caller hears nothing extra: the greeting simply starts a little later. If no source opens a session, the call ends as a call with an unavailable engine always did. A request that every source would refuse (a rejected session setup) never moves on.

If every source of the engine failed, the call may start on another engine. This is the platform setting `routing.realtime_engine_fallback` (default: OpenAI Realtime and GPT-Live fall back to Eleven Realtime, and the other way round). It applies **only before the call starts**, never in the middle of it, because another engine speaks with another voice. A call with a custom voice that exists only on one provider never changes engine.

## When a session drops in the middle of a call

Off by default. When the platform setting `routing.voice_reconnect_enabled` is on, a session that drops abnormally (the connection breaks, the engine fails) is replaced by one on the **next source of the same engine**. The caller's line and the recording stay up. The new session is told the last turns of the call (`routing.voice_reconnect_replay_turns`, at most 20) and that the connection dropped. The caller hears a short silence of at most `routing.voice_reconnect_budget_seconds` (default 6 s); if your agent has a waiting line (`voice.waiting.messages`), the new session says it first. If no source connects in time, or the call already reconnected `routing.voice_reconnect_max_per_call` times (default 1), the call ends. A normal end, a hang-up, or the agent ending the call is never a drop.

A reconnect uses a second source for the rest of the call and both are billed.

## What the call records

`runs.metadata.routing` of the call lists every attempt and every source that served a part of the call:

```json
{
  "served_by": {"source": "aurateam", "model": "realtime:openai", "failovers": 1},
  "failovers": [{"source": "aurateam", "engine": "openai", "phase": "connect", "class": "server_error", "ms": 412}],
  "segments": [{"source": "aurateam", "engine": "openai", "phase": "connect", "seconds": 184.2,
                "price_per_minute": 0.06, "cost": 0.184}],
  "engine_fallback": "elevenlabs"
}
```

Each connected segment shows what the source costs per minute (the catalogue price) and what its minutes cost, so a failover's cost is visible next to its quality. For a source that is your own key, the figure is the catalogue price only: you pay your vendor directly. AuraTeam's accounts appear only as `aurateam`: no vendor account, no key, no vendor error text.

## Phone gateways (mode 2)

When your own gateway opens the engine connection, routing chooses the source when the session is composed (`POST /v1/voice/sessions`). The answer has `routing`: `{source, price_per_minute, budget_seconds}`. If the gateway cannot open the engine with the credentials it was given, it asks again with `failed_source` (the `routing.source` it was given: `aurateam` or `own:<provider id>`, never an AuraTeam account id) and `failed_session_id` (the `session_id` of the call it could not open). That session is ended as a failed call and its call slot released, so asking again never blocks the gateway. The answer is the first source not given out yet for that call, however the sources' health changed meanwhile; when none is left you get `503 VOICE_NO_SOURCE_LEFT`. One of the two fields without the other is `422`. A `failed_source` that is not the source the call was given is `422`. Staying within `budget_seconds` over all attempts is the gateway's job. A gateway that wants to reconnect in the middle of a call composes again the same way.

## Settings (platform admin)

| Setting | Default | Meaning |
|---|---|---|
| `routing.voice_connect_timeout_seconds` | 5 | Longest wait for one source to open a session |
| `routing.time_budget_voice_seconds` | 6 | All attempts before the call starts |
| `routing.voice_reconnect_enabled` | off | Reconnect a dropped session |
| `routing.voice_reconnect_budget_seconds` | 6 | Longest wait while reconnecting |
| `routing.voice_reconnect_max_per_call` | 1 | Most reconnects of one call |
| `routing.voice_reconnect_replay_turns` | 8 | Turns the new session is told (at most 20) |
| `routing.voice_reconnect_instruction` | | The note given to the new session |
| `routing.realtime_engine_fallback` | OpenAI, GPT-Live to Eleven, and back | Engine that takes over before the call starts; remove it to turn the swap off |

## The pipeline's speech-to-text and text-to-speech

The pipeline engine (speech-to-text, then the agent, then text-to-speech) follows the same sources and order. Each stage option is a model for routing: `stt:<provider>:<model>` and `tts:<provider>:<model>`, for example `stt:elevenlabs:scribe_v2_realtime` or `tts:openai:gpt-4o-mini-tts`. The preference order applies to them; a custom rule (`target_kind: "model"`) can name one stage option, so speech-to-text can use another source than text-to-speech.

- **Speech-to-text:** the call opens the stage on the first source that works, within `routing.voice_connect_timeout_seconds` per source and `routing.time_budget_voice_seconds` overall.
- **Text-to-speech:** a line that fails before any audio went out is spoken by the next source, and the rest of the call stays on it. A failure after audio started is not repeated.
- The call's `runs.metadata.routing` lists each stage's failovers (with `stage`: `stt` or `tts`) and its segments with `model` and the price: `price_per_minute` for speech-to-text, `price_per_1k_chars` for text-to-speech. AuraTeam's accounts appear only as `aurateam`.

## What the voice catalog says about each engine

`GET /v1/voice/catalog` gives every engine under `providers`: `provider_types` (the provider types whose key runs it; for the pipeline also `stt_provider_types` and `tts_provider_types`), `languages` (the language codes it serves), `arabic_note` (`{en, ar}` or null: the platform operator writes it in the setting `voice.engine_notes`, nothing is built in) and `price_per_minute` (USD per connected minute, or null) with `billing`: `per_minute`, `tokens` (the engine is billed by tokens, so there is no per-minute price) or `stages` (the pipeline: speech-to-text per minute and text-to-speech per 1K characters, see the prices of its stage options).

A price of `0` in the platform settings means *not priced*, not *free*: the catalog shows `price_per_minute: null` and a call's run record shows `price_per_minute` and `cost` as `null` for it. (A live engine whose price setting is `0`, such as OpenAI Realtime, billed by tokens, now reads as `null` where it used to read `0`.)
