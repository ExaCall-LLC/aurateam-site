# Speaking styles and starter templates

A speaking style describes **how** an agent speaks on calls: the dialect, vocabulary, tone, formality, pronunciation and preferred voices. You write the content once; AuraTeam sends each part to the engines that can use it, and measures after the call how well the agent kept to the dialect.

Styles belong to your org. A style with no `workspace_id` is shared by every workspace. Creating and changing styles needs the `admin` or `owner` role (a company builder may too).

## Start from a template

AuraTeam ships starter templates. List them:

```bash
curl "$AURATEAM_BASE_URL/v1/voice/styles/templates" -H "Authorization: Bearer $AURATEAM_API_KEY"
```

The default set covers Saudi Najdi (`ar-najdi`), Saudi Hijazi (`ar-hijazi`), Gulf (`ar-gulf`), Egyptian (`ar-egyptian`), Levantine (`ar-levantine`), Modern Standard Arabic (`ar-msa`), American English (`en-us`) and British English (`en-gb`). Your platform operator may change the list.

You can use a template id directly as a style, or copy it into your own style to edit it:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/voice/styles/from-template" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"template_id": "ar-najdi", "name": {"en": "Riyadh support"}}'
```

The copy is yours. It takes the template's dialect, language, instruction, pronunciation, spelling rules, lexicon, STT language and voices. Vocabulary, tone and formality start empty.

## Create or edit a style

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/voice/styles" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": {"en": "Bank formal", "ar": "رسمي"},
    "dialect": "Saudi Najdi",
    "language": "ar",
    "instruction": "تكلّم نجدي محترم.",
    "vocabulary": [{"word": "سمّ", "standard": "تفضّل"}],
    "formality": "formal"
  }'
```

| Field | Meaning |
|---|---|
| `name` | `{en, ar}`; `en` is required. |
| `instruction` | Required. How to speak, written in the dialect itself (up to 8000 characters). |
| `language`, `dialect`, `locale` | For example `ar`, "Saudi Najdi", `ar-SA`. |
| `vocabulary` | Up to 200 `{word, standard}` pairs: the word to use instead of the standard one. |
| `tone`, `formality` | Short descriptions, e.g. "warm, patient", "formal". |
| `pronunciation` | How to **say** words. Sent to voice models. |
| `spelling_rules` | How to **write** spoken words. Sent to whoever writes the spoken text. |
| `pronunciation_by_engine`, `spelling_rules_by_engine` | Rules for specific engines or providers (below). |
| `pronunciation_lexicon` | Up to 500 `{written, spoken}` word swaps for text-to-speech. |
| `stt_language` | Speech-to-text language hint. Defaults to `language`. |
| `tts_voices` | Preferred voice per engine, e.g. `{"openai_live": "<voice id>", "elevenlabs": "<voice id>"}`. Custom voices are allowed. |
| `notes` | Your notes. |

- `PATCH /v1/voice/styles/{style_id}` changes only the fields you send. Each change adds 1 to `version`.
- Reads return `engine_instruction`, the text the engines actually receive.
- Each call stores a snapshot of the style it used, so later edits do not change past calls.
- Up to 200 styles per org by default (`409 STYLE_LIMIT`).

## Per-engine rules

Engines differ. For example, one voice model may spell a sound one way, and a text-to-speech voice may need another. Targeted rules let one style serve every engine:

```json
"pronunciation_by_engine": [{"text": "ق like the Saudi ج", "engines": ["openai_live"]}],
"pronunciation_lexicon": [{"written": "رقمك", "spoken": "رجمك", "engines": ["cascade"], "providers": ["elevenlabs"]}]
```

- Untargeted `pronunciation` and `spelling_rules` go to every engine.
- A targeted rule applies when its `engines` list is empty or names the call's engine, **and** its `providers` list is empty or names the call's provider. For "either/or", add two rules.
- Engine names: `openai_live`, `openai`, `elevenlabs`, `cascade`, `turn`, `humain`. Unknown names are rejected with `422`, so a typo never goes unnoticed.
- `pronunciation_lexicon` is applied only by the Pipeline's text-to-speech. The transcript keeps the written word.
- A field that does not apply to an engine is simply not sent. This is not an error.

## Use a style

On the agent:

```json
"voice": {"style_id": "<style id or template id>"}
```

`"none"` turns styles off. On a single call you can pass `style_id` or an inline `style` in the stream start message or the mode 2 `overrides`.

Order, most specific first: the call's inline `style`, the call's `style_id`, the agent's `style_id`, then the platform default (none by default). An unknown id at one level falls through to the next.

Related agent fields:

- `dialect_policy`: `fixed` (default) or `mirror_caller`.
- `delegate_output` (live engines): `verbatim` (the agent's answer is spoken as written; default) or `brief` (the agent returns the facts and the voice model phrases them in the dialect).

## Template updates

When AuraTeam improves a template, styles copied from it can take the improvement. Nothing changes until you choose.

Every style read includes `template_update`: `null` when there is nothing to review, otherwise `{template_id, changed: [fields], baseline}`. Only template changes count; your own edits to the style do not trigger it.

### Review

```bash
curl "$AURATEAM_BASE_URL/v1/voice/styles/$STYLE_ID/template-update" -H "Authorization: Bearer $AURATEAM_API_KEY"
```

```json
{"data": {"template_id": "ar-najdi", "baseline": "copy",
  "fields": [{"field": "instruction", "template": "<template's new value>", "style": "<your current value>"}]}}
```

Each changed field shows the template's value next to yours.

### Apply or dismiss

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/voice/styles/$STYLE_ID/template-update" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"apply": ["instruction", "pronunciation_by_engine"]}'
```

- Fields in `apply` are copied from the template into your style.
- Every other changed field is **dismissed**: your value stays and that update stops showing.
- `{"apply": []}` dismisses everything.
- `version` goes up only if at least one field was applied.
- Afterwards `template_update` is `null` until the template changes again.

Fields that can be updated: `dialect`, `language`, `locale`, `instruction`, `pronunciation`, `spelling_rules`, `pronunciation_by_engine`, `spelling_rules_by_engine`, `pronunciation_lexicon`, `stt_language`, `tts_voices`. Anything else returns `422`.

`baseline: "unknown"` appears on older copies made before change tracking. For those, the comparison is against your current values, so your own edits also show as differences.
