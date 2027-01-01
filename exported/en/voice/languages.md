# Languages and language switching

## The call language

`config.voice.language` sets the main language of calls (default `en`). `GET /v1/voice/catalog` lists the languages offered.

## Switching language during a call

With language switching on, the agent answers each turn in the language the caller used, or the one they asked for, and switches back when they do. It never tells the caller it speaks only one language.

| Field | Meaning |
|---|---|
| `language_switching` | `true` or `false`. Empty = the platform default (on). |
| `languages` | The languages allowed on the call, for example `["ar", "en", "ur"]`. Empty = the platform default (Arabic and English). |

```json
"voice": {"language": "ar", "language_switching": true, "languages": ["ar", "en", "ur"]}
```

How it works:

- Switching is driven by an instruction added to every engine when the call has two or more languages. There is no separate detection step.
- Regional codes are reduced to the base language (`pt-br` becomes `pt`).
- When a [speaking style](speaking-styles.md) has a dialect, its rules apply whenever the agent speaks that style's language.

### Pipeline engine

On the Pipeline, speech-to-text listens in the call language unless the chosen STT option supports automatic language detection. The STT options offered by default do not, except HUMAIN, which listens for Arabic and English together ([HUMAIN in the Pipeline](overview.md#humain-in-the-pipeline)). With the others, for multilingual Pipeline calls, test with your callers or choose a realtime engine.

## Dialects

Dialects are handled by [speaking styles](speaking-styles.md). The agent's `config.voice.dialect_policy` (also settable per call) is `fixed` (keep the style's dialect whatever the caller speaks; the default) or `mirror_caller` (follow the caller's dialect).
