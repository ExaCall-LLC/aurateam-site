# Voice overview

The same agent that answers chat can answer phone and browser calls. You choose a voice **engine**, a **way to connect** the audio, and how the agent should sound and behave on the line.

## Engines

Set the engine with `config.voice.provider`. If it is empty, the platform default engine is used.

| Engine | `provider` value | How it works | Good for |
|---|---|---|---|
| Eleven Realtime | `elevenlabs` | A realtime voice model from ElevenLabs talks to the caller and calls the agent for lookups. | Natural voice, many stock and custom voices. |
| OpenAI Realtime | `openai` | A realtime voice model from OpenAI talks and calls the agent for lookups. | Fast turn-taking. |
| GPT-Live | `openai_live` | The voice model handles speech; **every** real answer comes from your AuraTeam agent. | When the agent's full tools, skills and memory must answer every turn. |
| HUMAIN | `humain` | HUMAIN's voice agent answers: its own speech recognition, language model and Arabic voices. It gets your agent's instructions and the call's opening. | Saudi and other Arabic voices. |
| Pipeline | `cascade` | Speech-to-text, then your agent, then text-to-speech, each a separate step you choose. | Full control of each step, word-exact pronunciation rules. |
| Turn-based | `turn` | One recorded utterance in, one spoken answer out, from an audio model. | Simple browser push-to-talk. |

Each engine needs its provider configured on the platform (ElevenLabs for Eleven Realtime, OpenAI for OpenAI Realtime and GPT-Live, HUMAIN for HUMAIN, the chosen STT and TTS providers for the Pipeline). `GET /v1/voice/catalog` shows which engines are ready for your org, and their models and voices. An owner or admin acting for the whole organization (not inside one company) can read it too, for the Providers screen: it then lists the engines, models and built-in voices only, never a company's custom voices, and it cannot name an agent or a workspace.

**GPT-Live, when the caller goes on talking.** GPT-Live sometimes passes a sentence to the agent before the caller has finished. On calls over the audio stream and in direct browser sessions, what the caller adds while the answer is being prepared is taken in: the agent starts again with the whole sentence, once the caller is quiet. Short words that only show they are listening ("okay", "uh huh", «ايه», «طيب») change nothing. If the agent has already started something that cannot be taken back (a booking, a message), it gives that answer and then deals with the addition. A ready answer waits briefly while the caller is still speaking. If the addition comes when the answer is already finished, the caller may hear that answer first, with the addition answered right after. A platform administrator sets the quiet time, the longest wait and the listening words under platform settings, Voice, GPT-Live. This does not apply to a voice gateway of your own ([mode 2](mode-2-sessions.md)).

**GPT-Live, when an answer is expected.** While the agent is working on an answer, the call does not ask whether the caller is still there and does not end by itself. If the work fails, or there is no answer within the longest wait (90 seconds, and never less than the agent time limit plus 15 seconds), the caller is told that the lookup failed, and a later question is still answered. A platform administrator sets the longest wait under platform settings, Voice, GPT-Live. This covers requests GPT-Live passes to the agent: if the voice says it is checking and never passes the request on, no answer comes.

### Per-engine settings on the agent

| Engine | Fields in `config.voice` |
|---|---|
| OpenAI Realtime | `model`, `voice` |
| Eleven Realtime | `elevenlabs_model`, `elevenlabs_voice`, `temperature` (0–1.5) |
| GPT-Live | `openai_live_model`, `openai_live_voice` |
| HUMAIN | `humain_voice` |
| Turn-based | `turn_model` (as `"<provider type>:<model id>"`), `transcribe_model`, `turn_voice` |
| Pipeline | `stt_provider`, `stt_model`, `stt_language`, `tts_provider`, `tts_model`, `tts_voice` |

Shared fields: `language` (default `en`), `persona` (replaces the agent's instructions on calls; not used by the Pipeline), `instructions_suffix`, `reply_length` (`short`, `medium`, `long`; default `short`), `max_duration_seconds`, `tool_policy`, `delegate_tool`, `search_knowledge_tool`, `calculator_tool`.

Turn detection for OpenAI Realtime and Eleven Realtime: `turn_detection` (`semantic_vad` or `server_vad`), `eagerness`, `vad_threshold`, `silence_duration_ms`, `prefix_padding_ms`, `interrupt_response`. The simpler [interruption level](conversation.md#interruption) is usually enough.

The voice config is checked when you save the agent; invalid values return `422`.

For the Pipeline, choose `stt_provider` + `stt_model` and `tts_provider` + `tts_model` from what `GET /v1/voice/catalog` lists for you. A choice it does not list is refused with `422` when you save or publish an agent or create one from a template. A call of an already published agent that names such a choice still goes on: that step runs the platform default (or another listed option), so the caller may hear a different voice. The call record's `models` shows what ran, with `stt_note` or `tts_note` saying the chosen option was not available. To fix it, pick a listed option (or leave the fields empty), save and publish.

**Arabic names.** The catalog gives `label_ar` beside `label` for its `languages` and the Pipeline's `stt` and `tts` options, where one is set; show `label` when it is absent. An option or language your operator renamed has none until they add it.

## HUMAIN

Add your HUMAIN key under providers (type `humain`), or use the platform's where your operator has added one. The key needs HUMAIN's `agent` and `tts` scopes. New HUMAIN keys have `tts` by default but **not** `agent`: tick `agent` when you create the key, or turn it on later on the key's page. Without `tts` there is no recorded greeting: HUMAIN says the opening itself. Then set `config.voice.provider` to `humain` and pick a voice in `humain_voice`; `GET /v1/voice/catalog` lists them under `providers.humain.voices` (Nourah, Sara, Abdullah and Abdulaziz speak Saudi Arabic; Fadi, Youssef and Yassin Levantine, Egyptian and Moroccan). Saving a new HUMAIN voice that is not in that list answers `422` with the allowed ids. For Eleven Realtime, an agent may set how it detects the end of the caller's turn on its phone calls in `elevenlabs_phone_turn_detection` (`type`, `eagerness`, `threshold`, `silence_duration_ms`, `prefix_padding_ms`).

- **Where it works.** Calls over the audio stream ([mode 1](mode-1-stream.md)): phone calls in and out, and a browser your server bridges to the stream. Not the direct browser session, the turn-based endpoint or your own voice gateway.
- **What it can do.** It talks by your agent's instructions, the opening, the dialect and the business rules, and uses the same voice tools as the other realtime engines, with the same permissions, approvals and records: knowledge search, `ask_agent`, the calculator, your MCP tools (when `mcp_tools` is on), transfer, take a message, open a ticket, keypad and sounds. It hangs up with HUMAIN's own action. It does not run phone menus.
- **Recorded greeting.** Turn on the instant greeting (`config.voice.call_start.instant_greeting_enabled`, or the company's call-start policy) and give a fixed opening: after the answer the line stays quiet (1 second by default), then the opening plays from a recording in the agent's own HUMAIN voice while HUMAIN connects behind it. `greeting_delay_ms` (0 to 5000) sets the quiet. A "hello?" does not stop it; talking over it for longer (about a second by default) does (unless `interrupt_response` is false), and what they say reaches the agent. The recording is made when the agent is saved or published (an agent made from a blueprint, a version moved back, or a company switching the option on waits for its first call), or by the first call that finds none (HUMAIN then says the opening itself that once), and costs HUMAIN credit for its characters. A recording notice at the start of the greeting is always played to its end; the caller can only interrupt after it. A recording is at most 20 seconds: a longer greeting (estimated before anything is paid, `voice.humain_greeting_chars_per_second`) is said live, and saving the agent says so (`greeting_warning`). Recordings are your organization's own, and by default at most 50 are made a day (`voice.humain_greeting_renders_per_org_per_day`). A greeting just under that estimate can still come out longer in a slow voice: it is then paid for once, not kept, and said live. Not recorded: an opening with `{{variables}}`, a generated opening, more than 1,500 characters.
- **At most 16 tools.** Saving or publishing that puts an agent on HUMAIN above that is refused (`HUMAIN_TOO_MANY_TOOLS`); the message says how many are built in and how many places are left for your own. The built-in actions count. An agent already above the limit can still be trimmed. Rolling back to an earlier version is always allowed: if that version is above the limit, the answer carries a warning, and its calls go to the fallback engine (or fail when there is none). The same happens to calls if the list grows afterwards (a tool server adds tools). Agents on other engines are not affected.
- **If HUMAIN cannot be reached** and another voice engine takes the call, it speaks with a voice of the same gender as the HUMAIN voice you chose, unless the agent names a voice for that engine.
- **In Studio.** HUMAIN is added under Providers > Voice > HUMAIN (the key). On the agent's voice tab you pick HUMAIN and one of its voices (each with its dialect), set "Quiet before the greeting" for the recorded greeting, and see "x of 16 tools used": the built-in actions and your own tools together. API: `GET /v1/voice/catalog?agent_id=` gives `providers.humain.max_tools`, `built_in_tools`, `tools_used` and each voice's `name_ar`, `dialect` and `gender`; `call_start.defaults.greeting_delay_ms` is the default quiet.
- **What differs from the other engines.** HUMAIN decides turn-taking itself: `conversation.interruption`, the turn-detection fields (`turn_detection`, `eagerness`, `vad_threshold`, …) and `temperature` have no effect, and `interrupt_response: false` only protects the recorded greeting. While a tool runs, HUMAIN says its own waiting lines: `waiting.enabled`, `waiting.first_ms` and `waiting.filler_before_tool` apply; your `messages`, `mode`, `interval_ms` and `max_messages` do not. [Custom voices](custom-voices.md) are not used. The call speaks `humain_voice`; a HUMAIN voice id in the start message's `voice` replaces it. A value the catalog does not list (a custom voice id too) gets the default HUMAIN voice, without an error.
- **Recording.** HUMAIN calls are recorded like other calls over the audio stream ([Recordings](recordings-and-analysis.md)).
- **Tool results** longer than 15 KiB are cut, and HUMAIN's agent is told so. A tool that takes too long (just under two minutes by default) counts as failed.
- **Hanging up.** HUMAIN can always hang up: with `end_call` off, the agent is only told not to, and the minimum call length of `end_call` cannot be enforced.
- **Dialect.** Gulf dialects (Najdi and Hijazi included) are sent as HUMAIN's Gulf Arabic, and Egyptian, Levantine and Modern Standard Arabic as their own. With the `mirror_caller` policy HUMAIN follows the caller's dialect.
- **Price.** Per **started** minute, counted from the moment HUMAIN joins the call: a 61-second call is two minutes. The platform fee is unchanged. An outgoing call reaches HUMAIN only once it is answered.
- **When a call cannot start** (a refused key, no credit, no free place), it goes to the engine your platform names as HUMAIN's fallback; with none, the call ends and its record says why ([error codes](../more/error-codes.md): `HUMAIN_…`). On the platform's key the record says only `HUMAIN_UNAVAILABLE` or `HUMAIN_BUSY`. A call never changes engine after it has started.

## HUMAIN in the Pipeline

The Pipeline can use HUMAIN's speech recognition and voice with your own agent in between, separately or together. This is not [HUMAIN's voice agent](#humain): your AuraTeam agent answers every turn, with its own model, tools and memory.

| Step | Set on the agent | What it is |
|---|---|---|
| Speech-to-text | `stt_provider: "humain"`, `stt_model: "realtime"` | HUMAIN's realtime recognition. Arabic, English and both mixed. |
| Text-to-speech | `tts_provider: "humain"`, `tts_model: "nebula"`, `tts_voice` | HUMAIN's `nebula` with the same seven voices as their agent, spoken in Arabic or English. |

- **Key.** The `humain` provider you add under Providers. A new HUMAIN key's default scopes already cover both steps; the `agent` scope is only for their voice agent.
- **Voices.** `GET /v1/voice/catalog` lists them under `providers.cascade.tts.options` (`humain:nebula`), with Arabic names, gender and dialect. With no `tts_voice` you get the same default voice as their agent. [Custom voices](custom-voices.md) are not used.
- **Language.** Recognition listens for Arabic and English together (`codeswitch`), whatever language the agent answers in. Set `stt_language` to `ar` or `en` to listen for one of them only.
- **End of the caller's turn.** The earlier of two: HUMAIN says the caller paused, or the line has been quiet for a short moment (0.6 seconds by default) and every word said so far has arrived. On a noisy line only HUMAIN decides. If the caller goes on, what they add is taken as part of the same request.
- **Interrupting.** As with other options that interrupt on first words: the caller's words stop the answer, and the voice request is cancelled.
- **Tags.** HUMAIN's emotion and style tags (`[happy]`, `<emotion …>`) are removed from the text before it is spoken, so they are never read aloud or obeyed.
- **Silence.** When no audio arrives (hold, mute), silence is sent in its place so that recognition stays open. It counts in the recognition time.
- **Price.** Estimates in the platform's option list: recognition per minute of audio, voice per 1,000 characters. They are assumptions from HUMAIN's published credit prices without a plan; your HUMAIN account is what HUMAIN bills.
- **When it fails.** The call record's `stt_errors` or `tts_errors` (and `error` when the call could not start) says why: `HUMAIN_KEY_REJECTED`, `HUMAIN_SCOPE_MISSING`, `HUMAIN_NO_CREDIT`, `HUMAIN_BUSY` (a limit of your HUMAIN plan), `HUMAIN_TEXT_TOO_LONG` or `HUMAIN_UNAVAILABLE` ([error codes](../more/error-codes.md)). On the platform's key a refused key, a missing permission or an empty account reads `HUMAIN_UNAVAILABLE`. A lost connection is opened again without losing what the caller said; when new attempts make no progress several times, the caller hears a goodbye that asks them to call again (`voice.cascade_hearing_lost_texts`, per language) and the call ends.
- **HUMAIN's limit.** 60 new connections a minute for each key. A call uses two, each interruption one more, and each reconnect one. So one key starts at most 30 calls in a minute, fewer when callers interrupt; on the platform's key this is shared by every organization. At the limit, a call that is starting waits briefly, then uses your other HUMAIN account where you have one, else ends with `HUMAIN_BUSY`. In a running call, a sentence whose connection is refused is tried for up to 5 seconds, then not spoken (`tts_errors`, and `tts_unspoken` notes the turn, the piece's position, its length and why, not its words); the next one tries again. For more calls, use your own key or ask HUMAIN to raise the limit.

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

## Who the voice is

The voice model's instructions start with the agent's voice persona. Without one, OpenAI Realtime, Eleven Realtime, HUMAIN and turn-based calls use the agent's instructions (on GPT-Live your agent reads its instructions itself, behind the voice). An agent with **neither a persona nor instructions** starts the call with the same identity line as in chat: its name and its description. A second line tells the model not to read this out or quote it (both lines are platform texts an operator can edit); the agent can still say who it is and what it does. The description is then part of what the model is told, so write it as you would write instructions; one longer than the platform's limit is cut. Calls your browser connects itself (OpenAI Realtime, Eleven Realtime with a client secret, GPT-Live over WebRTC) do not get the identity line for now, because the browser can read what the model was told; they start as before. Calls a server holds get it, the voice stream bridged to a browser included.

## Business rules on calls

The agent's [rules](../more/blueprints-rules-inbox.md#rules) apply on calls as they do in chat: the same rules in the same order, in the voice model's instructions on every engine and on every kind of call (browser, phone in and out, your own gateway). They are read when the call starts, so a rule you change applies from the next call.

- The voice model takes a limited amount of text. Past the platform's limit, rules are left out whole in the same way as under chat's own limit (lowest priority first; a rule replaced by one that is left out applies again); mandatory rules are always given.
- If a voice engine refuses the instructions of a call that has rules (OpenAI Realtime), the call ends with `CALL_RULES_UNAVAILABLE`. If the caller has heard none of the agent's audio it costs nothing; otherwise the time until then is charged like any call that breaks off.
- **Where rules apply.** On every call whose connection to the voice model is held by a server: phone calls in and out, your own voice gateway, the voice stream (including a browser your server bridges to it), turn-based and Pipeline calls.
- **Where the voice itself does not get them, for now.** Browser calls on OpenAI Realtime, Eleven Realtime (with a client secret from `POST /v1/agents/{agent_id}/realtime/session`) and GPT-Live (WebRTC): the voice model is not told the rules, because the browser can read what the model was told. With GPT-Live the agent behind the voice applies them in its answers. For the same reason a person on such a call can read your agent's voice instructions, so put nothing confidential in them. On the two Realtime engines too, a question the model passes to your agent is answered with the agent's rules.
- If the rules cannot be read (after one quick second try), the call does not start. An outgoing phone call is not dialled (the request answers `OUTBOUND_UNAVAILABLE`; a waiting call is tried again later). Otherwise (`CALL_RULES_UNAVAILABLE`; a phone or gateway stream gets the `error` event and close code 4422), nothing is charged and the platform operator is alerted. Chat behaves the same way: the agent does not answer without its rules. Pipeline calls start, and each turn fails or succeeds as a chat message does.
- The call's record says how many rules were given and their size (`rules`), never their text. Pipeline calls have no such entry (your agent answers each turn and gets its rules as in chat), nor do turn-based calls from the browser, which read the rules at each turn, nor browser calls whose voice is not told the rules.

## Who may place calls

- The agent must belong to your org; a workspace key can use only its workspace's agents.
- Signed-in users of the org can call any agent.
- API keys need the `voice:write` scope (the default `all:all` qualifies). See [Scopes](../getting-started/authentication.md#scopes).

## Limits

- Calls at once per organization: 5 to start with; your platform operator sets another value for your organization (`429 VOICE_CALL_LIMIT`). See [Calls at once](../limits.md#calls-at-once).
- Calls end at the agent's `max_duration_seconds`, or 10 minutes by default, and never last more than 15 minutes by default.
- See [Limits and quotas](../limits.md).
