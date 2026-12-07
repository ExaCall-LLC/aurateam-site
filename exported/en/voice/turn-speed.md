# Voice turn speed and audio level

## Faster agent answers on calls

On a call, the voice model often hands work to your AuraTeam agent (`ask_agent`, GPT-Live delegations, Pipeline turns). These settings make those agent runs faster. Set them on the agent in `config.voice.agent_turn`; they replace the platform defaults.

| Field | Values | Default | Effect |
|---|---|---|---|
| `reasoning` | `default`, `off`, `low` | `default` | How much the model reasons on voice turns. Less reasoning means faster answers. If the model must reason, `off` becomes `low`. |
| `memory_prefetch` | true/false | `false` | Search memory for the caller's words before the model runs and add the results, so the model can answer without a separate memory lookup. |
| `provider_routing` | object | `{}` | Routing preferences for OpenRouter models, for example `{"sort": "latency"}`. |

```json
"voice": {"agent_turn": {"reasoning": "low", "memory_prefetch": true, "provider_routing": {"sort": "latency"}}}
```

Notes:

- `reasoning` and `provider_routing` take effect only on models served through OpenRouter. On other providers they are ignored. They also apply to [backup models](../agents/backup-models.md).
- Allowed `provider_routing` keys: `sort`, `order`, `only`, `ignore`, `allow_fallbacks`, `require_parameters`, `data_collection`, `quantizations`, `max_price`, `preferred_min_throughput`, `preferred_max_latency`.
- A speed setting that fails is skipped; it never fails the turn.

Other ways to keep calls fast:

- Keep `reply_length` at `short`.
- Use [waiting speech](conversation.md#waiting-speech) so the caller hears something during long lookups.
- Use `metrics=1` on the [stream](mode-1-stream.md) to see time to first audio per turn.

## Output loudness

Agent audio is levelled so every voice sounds equally loud on the phone.

| Field | Meaning |
|---|---|
| `output_normalize` | `true` (default) levels the agent's audio; `false` keeps the voice's own level. |
| `output_gain_db` | A fixed extra gain in dB applied after levelling (default 0). |

Levelling applies to stream calls on every engine. Recordings sound like what the caller heard. In mode 2 the session returns a `loudness` block for your gateway to apply.
