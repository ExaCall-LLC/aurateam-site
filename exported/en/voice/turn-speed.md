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
