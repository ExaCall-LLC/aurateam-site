# Voice turn speed and audio level

## Faster agent answers on calls

On a call, the voice model often hands work to your AuraTeam agent (`ask_agent`, GPT-Live delegations, Pipeline turns). These settings make those agent runs faster. Set them on the agent in `config.voice.agent_turn`; they replace the platform defaults.

| Field | Values | Default | Effect |
|---|---|---|---|
| `reasoning` | `default`, `off`, `low` | `default` | How much the model reasons on voice turns. Less reasoning means faster answers. If the model must reason, `off` becomes `low`. |
| `memory_prefetch` | true/false | `false` | Search memory for the caller's words before the model runs and add the results, so the model can answer without a separate memory lookup. |
| `provider_routing` | object | `{}` | Routing preferences for OpenRouter models, for example `{"sort": "latency"}`. |
| `prompt_cache` | true/false | `true` | Ask a Claude model to cache the agent's instructions, which are the same on every turn, so it answers a little sooner. |

```json
"voice": {"agent_turn": {"reasoning": "low", "memory_prefetch": true, "provider_routing": {"sort": "latency"}}}
```

Notes:

- `reasoning` and `provider_routing` take effect only on models served through OpenRouter. On other providers they are ignored. They also apply to [backup models](../agents/backup-models.md).
- Allowed `provider_routing` keys: `sort`, `order`, `only`, `ignore`, `allow_fallbacks`, `require_parameters`, `data_collection`, `quantizations`, `max_price`, `preferred_min_throughput`, `preferred_max_latency`.
- A speed setting that fails is skipped; it never fails the turn.
- `prompt_cache` applies to Pipeline calls only, to Claude models on AuraTeam's own provider accounts. What you are charged does not change. Each model has a shortest prompt it can cache (for Claude Haiku 4.5 it is 4,096 tokens, for Claude Haiku 5.5 it is 512); a shorter prompt is processed as before. Providers such as OpenAI cache a repeated start of a prompt by themselves.

Other ways to keep calls fast:

- Keep `reply_length` at `short`.
- Use [waiting speech](conversation.md#waiting-speech) so the caller hears something during long lookups.
- Use `metrics=1` on the [stream](mode-1-stream.md) to see time to first audio per turn.

## Pipeline calls: connections kept open

A Pipeline call keeps its connections to the model provider and to the text-to-speech provider open from one turn to the next, so an answer does not wait for a new connection. They are opened when the call starts and when the caller starts speaking, and closed when the call ends. The platform setting `voice.cascade_connection_keep_seconds` (default 30) is how long an idle one is kept; 0 opens a new connection for every request. A kept connection that has died is noticed by the network itself (`voice.cascade_connection_unanswered_ms`, 3000, where the server system supports it), and the request is sent again on a new one. As a last resort, a request on a kept connection with no reply at all after `voice.cascade_model_resend_after_ms` (5000; voice: `voice.cascade_voice_resend_after_ms`, 1500) gets a second one beside it, and the first answer is used. A turn where that happened has `second_requests` in `turn_metrics`. If your organization uses its own model or voice key, its provider may in such rare cases bill one answer twice.

## Pipeline calls: starting before the turn is confirmed

The speech-to-text service gives the final text of what the caller said a little after they stop. The agent does not wait for it: it starts on the words heard so far, once they have stayed the same for a moment after the caller stops speaking. This is on for every Pipeline agent; `voice.early_start: false` on an agent (or the platform setting `voice.cascade_early_start`) turns it off.

If the final text says the same, that run is the answer and it comes sooner. If it says something else, the run is thrown away and the turn runs as usual. Spacing, letter case, punctuation and Arabic diacritics are ignored in the comparison. Numbers (`1.5` is not `15`), hamza and every letter count, and so does a question mark.

Until the turn is confirmed nothing happens: no tool runs, nothing is added to the conversation, the memory or the call record, nothing is charged and nothing is said.

A thrown-away start is not charged. The call record counts them under `early_starts` (`started`, `used`, `dropped`); they are not part of the call's cost.

No early start is made for an agent with a sandbox, while something is still being said, during a goodbye, on a phone menu, after a turn the agent failed, when the organization's credit is at its warning level or below, or for text longer than `voice.cascade_early_start_max_chars` (400). One thing the caller says starts at most `voice.cascade_early_start_max_per_turn` (2) runs.

The agent's model and its backup models must both be within the price limit. A start whose final words have not come after `voice.cascade_early_start_max_wait_seconds` (10) is thrown away. Only models whose input price is at most `voice.cascade_early_start_max_input_price` (1 USD per million tokens) are asked early; a dearer model, or one without a price in the catalogue, is asked once the turn is confirmed. After `voice.cascade_early_start_max_drops_in_a_row` (5) thrown-away starts in a row the call makes no more.

An agent's connected tool servers (MCP) are not contacted for a turn that is not confirmed. The early run uses the tool list the call already read on an earlier turn; until there is one, the turn waits. The server is connected to when a tool is called, after confirmation, and its list is read again then: a tool that is gone or that changed is not run. A start made before a change to the agent, its tools, their approvals, guardrails or model keys is thrown away.

On an organization's own model key no early start is made, so that provider bills nothing extra; the same for a model over the price limit and for an agent whose runs are traced. The platform setting `voice.cascade_early_start_own_keys` changes that.

`voice.cascade_early_start_after_end_ms` (250) is how long the words must stay the same after the end of speech. With ElevenLabs or Deepgram speech-to-text, which write while the caller speaks, a start can also be made before they finish, after `voice.cascade_early_start_stable_ms` (800) without a change (0 turns that off).

## Pipeline calls: the first answer

When a Pipeline call connects, the agent's turn is prepared once while the caller hears the greeting, so that the first answer is as quick as the later ones. Nothing is written, no tool runs and nothing is sent to the model. The greeting goes first, and at most `voice.cascade_prepare_first_answer_at_once` (4) calls of one API process prepare at the same time; a call that would wait over two seconds is not prepared. The platform setting `voice.cascade_prepare_first_answer` turns this off.

## Calls have limits of their own (the voice working profile)

An agent works differently on a call than in chat: a caller waits in silence. These limits apply to calls only; chat, workflows, jobs, API messages and turn-based voice work without them.

| Setting (`channels.…`) | Default | What it does in a call |
|---|---|---|
| `voice_recall_wait_ms` | 400 | Longest wait, from the caller's last words, for memory found by meaning. Then the search goes by words (any word of the question), and what arrives later is given to the next answer, marked as found for the earlier words. Pinned memory and rules are always there. |
| `voice_knowledge_wait_ms` | 1000 | The same for a knowledge or memory search the agent makes. |
| `voice_knowledge_results`, `voice_knowledge_result_tokens` | 0 (as in chat) | Fewer and shorter knowledge excerpts. |
| `voice_waiting_line_after_ms` | 2700 | A word or two ("One sec.") is said when the agent has asked for a tool, said nothing, and the tool still runs after `voice_tool_line_after_ms` (300) or the model is still silent `voice_tool_line_model_ms` (700) after it (both 0: never for tools); and else when no sound is on its way and the model has said nothing this long after the caller's words; at most once in five seconds, and one line for one wait, the agent's own waiting phrases counted. An agent with waiting phrases of its own, or generated ones (`voice.waiting.messages`, `mode: generated`), keeps those for its tools, at their own time, and gets no line when a tool is asked for. Never for a turn that is only a greeting (`voice.cascade_greeting_phrases`), nor for a tool that acts on the call. Never while the caller is talking: a sound that has not ended holds the line back, however long. A sound that ended and got no words (a cough) holds it for three times `voice.cascade_resume_after_ms` only. Nor while a call action or a transfer is under way. `voice.waiting.enabled: false` on the agent switches it off. |

An agent can have its own values under `voice.profile` (the same names without `voice_`); 0 means no limit. They apply to Pipeline calls, and to the agent's work behind a voice model (`ask_agent`) during a call. Turn-based voice is not a call and runs as chat does.

**A knowledge search that was cut off goes by words.** Any meaningful word of the question counts, rarer words for more; question and filler words are left out, and Arabic is read plainly (hamza forms, taa marbuta, the article, joined prefixes, harakat). It finds less than the search by meaning, above all when the caller's words are not the document's. A document written with harakat inside its words may be missed. When a cut search (of knowledge or memory) finds nothing, the agent is told the search is not finished, never that there is no such information.

A call holds no database connection while it waits for the embedding service, and no number of searches or calls is turned away: each request ends by the embeddings timeout or with its call. The agent is told "no results" only after a search by meaning that ran to its end (where no embeddings provider is set up, the search by words is the whole search).

Memory search starts on the caller's words while they are still speaking, at most twice a turn, one of them kept for the moment the caller is quiet. Where the speech-to-text reports no end of speech (HUMAIN, ElevenLabs), the platform's own 250 ms of quiet is the end: the early start and that lookup begin then. The call record shows, per turn, what was left out (`left_out`), whether a waiting line was said (`waiting_line`), what the early start did (`early`), and `speech_end_to_final`, `speech_end_to_first_sound`, `first_model_call`, `tool` and `second_model_call`.

## Pipeline calls: noises written as words

A touch on a laptop, a knock or a click can come back from speech-to-text as a word ("Mm", "Thank you"). The platform listens to the line. One rule: a text is a noise only if **no sound at speech level** was heard in the five seconds before its words (`noise_window_ms`, at least one second). Speech level is at least a tenth of the caller's usual loudness, above the background, for at least 100 ms (`noise_quieter_than`, `noise_min_voiced_ms`). Where HUMAIN times its words, their times are the window.

It is careful by design: a touch within five seconds of speech counts as words. Nothing is ignored where the caller cannot be told from the background, speaks close to the floor, or nothing says when the words were spoken (no word times and no partial). The rule compares with the caller only after three of their sounds, a second together, have carried words (`noise_usual_sounds`, `noise_usual_ms`); until then only a short list ("mm", "thank you", a lone digit). Real short answers (yes, no, ok, إيه, لا, نعم, طيب) are dropped only where there is no sound at all, and a text of more than three words never is. A paused answer goes on.

**Pipeline calls only.** GPT-Live, ElevenLabs' agent and HUMAIN's agent hear the caller themselves and ignore these values, also where an agent has them saved.

**Switch it off** when real words are missed: the platform's `channels.voice_noise_ignore` (Admin, group "Pipeline (STT, agent, TTS)"), or for one agent `voice.profile.noise_ignore: false` (an agent can also switch it on where the platform's is off). Off, every text counts as said and nothing is held back; the numbers are still logged. A change counts from the next call. The other values: `noise_window_ms`, `noise_min_voiced_ms`, `noise_quieter_than`, `noise_floor`, `noise_max_words`, `noise_first_words`, `noise_never_words` (empty: the platform's). An agent's own words are **added** to the platform's, per language; to change what an agent ignores more than that, use the switch and the numbers.

The call record keeps each ignored text under `ignored_noise` (`text`, `why`, `speech_ms`, `loudest`, `usual`), and each turn its `sound`. A loud short knock counts as words.

## Pipeline calls: where the time goes

With `metrics=1`, and in the call record under `turn_metrics`, each turn's `latency_ms` can hold:

| Key | Time |
|---|---|
| `stt_final` | End of the caller's speech to the final text. |
| `agent_context` | Final text until the agent's context is ready. |
| `to_model_request` | Final text until the request goes to the model. |
| `model_connect` | Opening a connection to the model provider; 0 when one was already open. |
| `model_first_token` | Request to the model until its first words (includes a tool call that runs first). |
| `agent_first_token` | Final text until the model's first words. |
| `first_piece` | First words until there is a phrase to speak. |
| `tts_connect` | Opening a connection to the voice; 0 when one was already open. |
| `tts_first_byte` | Request to the voice until its first sound. |
| `to_first_audio` | End of the caller's speech until the answer's first sound. |
| `early_start_lead` | How long before the final text the agent started (turns marked `early_start`; `agent_context` and `to_model_request` are left out for them). |

## When the caller adds to a request (GPT-Live)

The agent works on one hand-off at a time. When a new one arrives while the previous one is still being worked out, the new one replaces it: the agent gets both sets of words and gives one answer. A request is never replaced once a tool that may change something has started, nor while its answer is being handed to the voice, nor more than `voice.openai_live_replacements_max` times in a row (default 2; 0 turns this off). GPT-Live can be told silently about the replaced hand-off (`voice.openai_live_replaced_note`, empty by default).

Only a tool saved as read-only counts as not changing anything. Tools from MCP servers and connections, and the platform's own tools, count as possibly changing, so a request is not replaced after one of them has started.

The replaced run is kept with the status `cancelled`, not as failed. It is charged for the model requests that had completed; a request cut off half way reports no usage and is not charged.

On the call record, a delegated turn carries its timings under `run`: connecting and listing connected tools (`tool_connect_ms`), preparing the run (`setup_ms`), first token (`first_token_ms`, `model_first_token_ms`), the number and size of the tool definitions sent to the model (`tool_definitions`, `tool_definition_chars`) and the number of model requests. An answer the voice had not started to say when the caller spoke again or something newer came is marked `not_spoken`.

## Output loudness

Agent audio is levelled so every voice sounds equally loud on the phone.

| Field | Meaning |
|---|---|
| `output_normalize` | `true` (default) levels the agent's audio; `false` keeps the voice's own level. |
| `output_gain_db` | A fixed extra gain in dB applied after levelling (default 0). |

Levelling applies to stream calls on every engine. Recordings sound like what the caller heard. In mode 2 the session returns a `loudness` block for your gateway to apply.
