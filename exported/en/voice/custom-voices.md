# Custom voices

A custom voice is a voice designed for your org from a written description, for example "a warm adult female voice with a Najdi accent". You reference it by its AuraTeam id in agents, styles and calls; AuraTeam creates and manages the matching voice at each voice provider.

Creating and changing voices needs the `admin` or `owner` role (a company builder may too).

## Where custom voices work

| Provider | Engines |
|---|---|
| `openai` | GPT-Live |
| `elevenlabs` | Eleven Realtime, and the Pipeline's ElevenLabs text-to-speech |

OpenAI Realtime and the turn-based engine cannot use custom voices (`VOICE_ENGINE_INCOMPATIBLE`). [HUMAIN](overview.md#humain) speaks only its own voices: a custom voice is not used there, and the call takes a HUMAIN voice without an error.

Each provider gets its own **version** of the voice (the API calls it a *realisation*). On the engines in the table, a call never falls back silently to a stock voice: if the engine's provider has no ready version, the call fails with `VOICE_REALISATION_MISSING`.

## Consent

Voices are designed from descriptions. **Never imitate a real person without their documented consent.** You confirm this with `consent_confirmed: true` when you create a voice; AuraTeam records who confirmed it and when.

Voices created before consent was recorded show `consent.legacy: true`. Record consent for them with:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/voice/voices/$VOICE_ID/consent" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"consent_confirmed": true, "note": "Designed from a description; no real person."}'
```

## Create a voice

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/voice/voices" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Najdi female",
    "description_fields": {"gender": "female", "age": "adult", "accent": "Saudi Najdi", "tone": "warm"},
    "script_hint": "هلا والله، معك نورة من خدمة العملاء…",
    "language": "ar",
    "consent_confirmed": true,
    "providers": ["openai", "elevenlabs"]
  }'
```

| Field | Meaning |
|---|---|
| `name` | Required. |
| `description` or `description_fields` | What the voice sounds like (at least 10 characters). Fields: `gender`, `age`, `accent`, `tone`, `energy`, `pace`, `pitch`, `use_case`, `extra`. Describe a voice, never a real person. |
| `script_hint` | What the voice says while it is designed. Steers pronunciation and rhythm. |
| `language`, `locale`, `gender`, `notes` | Optional details. |
| `providers` | Which providers to create versions for now. Default `["openai"]`; `[]` creates none yet. |
| `workspace_id` | Empty = org-wide. |

Preview the exact text each provider will receive with `POST /v1/voice/voices/description-preview`. `GET /v1/voice/voices/providers` shows each provider's abilities, your quota use, and the consent policy.

If a provider fails, you get `424 VOICE_PROVIDER_ERROR`; the voice is kept so you can retry that version.

## ElevenLabs: pick from previews

ElevenLabs works in two steps:

```bash
# 1. Generate previews
curl -X POST "$AURATEAM_BASE_URL/v1/voice/voices/$VOICE_ID/realisations" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"provider": "elevenlabs", "preview_text": "مرحبا، معك نورة من خدمة العملاء. كيف أقدر أساعدك اليوم؟ …"}'

# 2. Keep the one you like
curl -X POST "$AURATEAM_BASE_URL/v1/voice/voices/$VOICE_ID/realisations" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"provider": "elevenlabs", "preview_id": "<chosen preview>"}'
```

Step 1 returns `status: "previews"` with playable audio for each preview. `auto_pick: true` keeps the first preview in one step. ElevenLabs expects a `preview_text` of 100–1000 characters. A preview id from an older set returns `409 VOICE_PREVIEW_UNKNOWN`; generate again.

OpenAI versions are created in one step.

## Takes: try another version

Keep the version in use and try alternatives ("takes") next to it:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/voice/voices/$VOICE_ID/realisations/elevenlabs/candidates" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"auto_pick": true}'
```

- A take can use the voice's text or its own (`description`, `description_fields`, `script_hint`).
- Listen with `POST …/realisations/{provider}/sample` (`realisation_id` selects a take; ElevenLabs only — OpenAI voices play only in GPT-Live calls).
- Put a take in use with `POST …/candidates/{candidate_id}/activate`. Calls switch to it at once, and its text becomes the voice's text. The previous version stays as a take.
- Discard one with `DELETE …/candidates/{candidate_id}`. You cannot discard the version in use (`409 VOICE_CANDIDATE_ACTIVE`).
- By default, up to 3 takes per provider besides the one in use (`409 VOICE_CANDIDATE_LIMIT`).

## Stale versions

If you edit a voice's `description`, `description_fields` or `script_hint`, existing versions keep the sound they were made with. The version in use then shows `stale: true`.

A stale version still works. To bring it up to date, create a take with the current text, listen to it, and activate it.

## Version status

| Status | Meaning |
|---|---|
| `creating` | The provider is creating it. |
| `previews` | ElevenLabs previews are waiting for your choice. |
| `ready` | Usable in calls. |
| `failed` | Creation failed (hidden from the voice view). |
| `needs_regeneration` | Cannot be used; create it again, or keep it as is with `POST …/realisations/{provider}/accept`. |
| `unknown` | Creation timed out; it may exist at the provider. |

## Use a custom voice

- Agent: `config.voice.openai_live_voice`, `config.voice.elevenlabs_voice`, or `config.voice.tts_voice` (Pipeline).
- Style: `tts_voices`.
- One call: `voice` in the stream start message or mode 2 `overrides`.

`GET /v1/voice/catalog` lists your custom voices with `custom: true`.

## Delete and clean up

- `DELETE /v1/voice/voices/{voice_id}` hides the voice at once and deletes each provider copy. Calls that name it then fail with `VOICE_NOT_FOUND`.
- `DELETE /v1/voice/voices/{voice_id}/realisations/{provider}` removes all versions for one provider.
- `POST /v1/voice/voices/cleanup` retries provider deletions that did not finish (also runs daily).
- `POST /v1/voice/voices/reconcile` compares your provider account with AuraTeam's records. Send `provider` (`openai` or `elevenlabs`); without `delete_ids` it is a dry run. Both need a company API key that is not limited to one workspace (a workspace key gets 403).

## Limits

- 50 custom voices per org by default (`409 VOICE_LIMIT`).
- Each take counts toward the provider's own quota (OpenAI: 100 by default; `409 VOICE_PROVIDER_QUOTA`).

## Voice cloning

Cloning a voice from recordings exists but is **off by default** (`403 VOICE_CLONING_DISABLED`). When your platform operator enables it, it requires the speaker's documented consent (`speaker_consent`) and clean WAV samples.
