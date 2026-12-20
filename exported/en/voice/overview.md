# Voice overview

The same agent that answers chat can answer phone and browser calls. You choose a voice **engine**, a **way to connect** the audio, and how the agent should sound and behave on the line.

## Engines

Set the engine with `config.voice.provider`. If it is empty, the platform default engine is used.

| Engine | `provider` value | How it works | Good for |
|---|---|---|---|
| Eleven Realtime | `elevenlabs` | A realtime voice model from ElevenLabs talks to the caller and calls the agent for lookups. | Natural voice, many stock and custom voices. |
| OpenAI Realtime | `openai` | A realtime voice model from OpenAI talks and calls the agent for lookups. | Fast turn-taking. |
| GPT-Live | `openai_live` | The voice model handles speech; **every** real answer comes from your AuraTeam agent. | When the agent's full tools, skills and memory must answer every turn. |
| Pipeline | `cascade` | Speech-to-text, then your agent, then text-to-speech, each a separate step you choose. | Full control of each step, word-exact pronunciation rules. |
| Turn-based | `turn` | One recorded utterance in, one spoken answer out, from an audio model. | Simple browser push-to-talk. |

Each engine needs its provider configured on the platform (ElevenLabs for Eleven Realtime, OpenAI for OpenAI Realtime and GPT-Live, the chosen STT and TTS providers for the Pipeline). `GET /v1/voice/catalog` shows which engines are ready for your org, and their models and voices. An owner or admin acting for the whole organization (not inside one company) can read it too, for the Providers screen: it then lists the engines, models and built-in voices only, never a company's custom voices, and it cannot name an agent or a workspace.

### Per-engine settings on the agent

| Engine | Fields in `config.voice` |
|---|---|
| OpenAI Realtime | `model`, `voice` |
| Eleven Realtime | `elevenlabs_model`, `elevenlabs_voice`, `temperature` (0–1.5) |
| GPT-Live | `openai_live_model`, `openai_live_voice` |
| Turn-based | `turn_model` (as `"<provider type>:<model id>"`), `transcribe_model`, `turn_voice` |
| Pipeline | `stt_provider`, `stt_model`, `stt_language`, `tts_provider`, `tts_model`, `tts_voice` |

Shared fields: `language` (default `en`), `persona` (replaces the agent's instructions on calls; not used by the Pipeline), `instructions_suffix`, `reply_length` (`short`, `medium`, `long`; default `short`), `max_duration_seconds`, `tool_policy`, `delegate_tool`, `search_knowledge_tool`, `calculator_tool`.

Turn detection for OpenAI Realtime and Eleven Realtime: `turn_detection` (`semantic_vad` or `server_vad`), `eagerness`, `vad_threshold`, `silence_duration_ms`, `prefix_padding_ms`, `interrupt_response`. The simpler [interruption level](conversation.md#interruption) is usually enough.

The voice config is checked when you save the agent; invalid values return `422`.

## Two ways to connect

| | Mode 1: AuraTeam carries the audio | Mode 2: you carry the audio |
|---|---|---|
| Who runs the engine | AuraTeam | Your own voice gateway |
| Main endpoint | WebSocket `/v1/agents/{agent_id}/voice/stream` | `POST /v1/voice/sessions` |
| You send | Raw audio | Transcripts, tool calls, the end of the call |
| Read more | [Mode 1](mode-1-stream.md) | [Mode 2](mode-2-sessions.md) |

For browser apps there are also direct browser sessions and the turn-based endpoint; see [Mode 1](mode-1-stream.md#browser-calls).

## What happens on every call

- The agent may speak first with an [opening](conversation.md#openings).
- [Conversation behaviour](conversation.md) handles interruptions, silence, "hold on" and dead lines.
- The agent can look things up (`search_knowledge`), ask the full agent (`ask_agent`), and [end the call](conversation.md#ending-the-call).
- [Speaking styles](speaking-styles.md) and [custom voices](custom-voices.md) control how it sounds.
- At the end, a [call record](../calls/calls-api.md) is stored with transcript, [cost](../calls/call-cost.md), [recording and analysis](recordings-and-analysis.md), and [webhooks](../calls/webhooks.md) fire.

## Who may place calls

- The agent must belong to your org; a workspace key can use only its workspace's agents.
- Signed-in users of the org can call any agent.
- API keys need the `voice:write` scope (the default `all:all` qualifies). See [Scopes](../getting-started/authentication.md#scopes).

## Limits

- Up to 5 concurrent calls per org by default (`429 VOICE_CALL_LIMIT`).
- Calls end at the agent's `max_duration_seconds`, or 10 minutes by default, and never last more than 15 minutes by default.
- See [Limits and quotas](../limits.md).
