# Transcriptions

Turn a recording into a transcript with timestamps and, when the model supports it, who said what.

You send an audio file (a link or an upload). AuraTeam accepts the job at once and works on it in the background. You
read the result when it is done, or get a webhook. The audio is kept only until the job ends.

Use it for recordings you already have: call recordings, voice notes, meetings. It is not for live audio (see
[voice](../voice/overview.md)).

## Send a recording

**From a link.** The link must be `https`. AuraTeam fetches it once, as soon as a worker picks the job up (before the job waits for its turn to be
transcribed), and does not keep the link afterwards. A short-lived signed link (for example a presigned object-storage
link) is fine. If the fetch fails (`AUDIO_FETCH_FAILED`), send the request again with a fresh link and a new `Idempotency-Key`.

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/transcriptions" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{
    "audio_url": "https://recordings.example.com/call-1234.wav?X-Amz-Signature=...",
    "language_hints": ["ar", "en"],
    "diarize": true,
    "channels": "auto"
  }'
```

**From a file.** Send it as `multipart/form-data` to `POST /v1/transcriptions/uploads`:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/transcriptions/uploads" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -F "file=@call-1234.wav" -F "language_hints=ar,en" -F "diarize=true"
```

Both answer `202` with the job:

```json
{ "success": true, "status": 202, "data": { "id": "6f1c…", "status": "queued", "provider": "elevenlabs", "model": "scribe_v1", … } }
```

| Field | Meaning |
|---|---|
| `audio_url` | The recording (https only). Addresses on internal networks are refused with `422`. |
| `language_hints` | Languages the audio is probably in, most likely first (`ar`, `en`). Optional. |
| `diarize` | `true` separates speakers (`speaker_0`, `speaker_1`). Only models that support it; others answer `422`. Default `false`. |
| `channels` | `auto` (default): a two-channel recording is split and each channel is one speaker (`channel_0`, `channel_1`); anything else is sent as it is. `mono`: never split. `stereo-split`: always split, and a recording that is not stereo is refused. |
| `provider`, `model` | Pick one of the offered models (for example `openai` and `whisper-1`). Leave both out for your default. |
| `workspace_id` | The workspace. A workspace key uses its own; a company key must name one. |
| `metadata` | A small JSON object that comes back with the job and in its webhook events. |

Send an `Idempotency-Key` header (up to 200 characters) so that a retried request returns the job you already created
instead of making a second one.

## Name the speakers (roles)

A diarized transcript says `speaker_0` and `speaker_1`; often you want to know who is who. Send `speaker_roles` with the
roles you care about and, once the transcript is ready, a small, cheap language model reads it and gives each speaker one
of your roles. The platform has no role names of its own: you choose them (for example `agent`, `customer`, `ivr`).

```json
{
  "audio_url": "https://recordings.example.com/call-1234.wav?X-Amz-Signature=...",
  "diarize": true,
  "speaker_roles": {
    "roles": ["agent", "customer", "ivr"],
    "hints": { "agent": "greets first and offers help", "ivr": "a recorded menu" }
  }
}
```

- `roles`: 2 to 8 short slugs (lower-case letters, digits, `-`, `_`; up to 32 characters), no repeats.
- `hints`: optional, up to 8 entries (key up to 64 characters, value up to 500) that help the model.
- On an upload, send `speaker_roles` as a JSON string form field.
- A request with `channels: "mono"` and no `diarize` is refused (`422`): there would be no speakers.
- It needs speakers: send `diarize: true`, or a stereo recording that is split (`channel_0`, `channel_1`). A transcript
  with no speakers ends with `speaker_roles.status` `failed` (`NO_SPEAKERS`).

**Already transcribed?** Label a finished job without transcribing it again (same body, scope `transcriptions:write`):

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/transcriptions/$ID/speaker-roles" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"roles": ["agent", "customer"]}'
```

It answers `202` at once with `speaker_roles.status` `pending`; a worker does the labelling. Once it has ended,
asking again replaces the previous result; while one is still `pending`, the answer is `409 SPEAKER_ROLES_PENDING`.
`409 TRANSCRIPTION_NOT_LABELLABLE` means the job is not `completed` or its segments are gone. `429
SPEAKER_ROLES_QUEUE_FULL` means too many labellings of your organization are waiting.

The result is on the job as `speaker_roles`:

```json
"speaker_roles": {
  "status": "completed",
  "items": [
    { "speaker": "speaker_0", "role": "agent", "confidence": 0.93, "source": "inferred" },
    { "speaker": "speaker_1", "role": "customer", "confidence": 0.8, "source": "inferred" }
  ],
  "model": "claude-haiku-5-5",
  "usage": { "input_tokens": 1000, "output_tokens": 100, "cost": 0.0015, "currency": "USD" },
  "error": null
}
```

`status` is `pending`, `completed` or `failed`. The labels are the model's inference (`source: "inferred"`), with a
`confidence` from 0 to 1. The step is checked strictly: every role must be one of yours, every speaker must be in the
transcript and every speaker must be labelled once; otherwise the step fails (`error.code`: `BAD_MODEL_OUTPUT`,
`UNKNOWN_ROLE`, `UNKNOWN_SPEAKER`, `INCOMPLETE_LABELS`, `MODEL_FAILED`, `NO_SPEAKERS`, `MODEL_NOT_AVAILABLE`,
`MODEL_UNPRICED`). A failed
labelling never changes the transcription itself. Its cost is its own line, apart from the speech-to-text `usage`: the
price of the model in the platform's model catalogue times the tokens, also recorded in your usage (channel
`transcription_speaker_roles`). Platform admins set the model, the instruction and how much transcript it reads, and
may switch the feature off for an organization (`422 SPEAKER_ROLES_DISABLED`).

## Read the result

```bash
curl "$AURATEAM_BASE_URL/v1/transcriptions/$ID" -H "Authorization: Bearer $AURATEAM_API_KEY"
```

`status` is `queued`, `processing`, `completed` or `failed`. When it is `completed` (the job is in `data`):

```json
{
  "id": "6f1c…",
  "status": "completed",
  "language": "ar",
  "segments": [
    { "speaker": "speaker_0", "start_ms": 0, "end_ms": 4200, "text": "السلام عليكم", "language": "ar" },
    { "speaker": "speaker_1", "start_ms": 4400, "end_ms": 6100, "text": "وعليكم السلام", "language": "ar" }
  ],
  "usage": {
    "audio_seconds": 312.4, "billed_seconds": 312.4,
    "provider": "elevenlabs", "model": "scribe_v1",
    "price_per_minute": 0.00667, "cost": 0.034726, "currency": "USD"
  }
}
```

- Every provider's answer is turned into these same segments, so you do not care which model did the work.
- A model that gives only plain text (no timestamps) returns one segment covering the whole recording, with
  `speaker` empty.
- When `status` is `failed`, `error` has a `code` and a `message` (see below) and there is no `usage`: a failed job costs nothing.
- Poll every few seconds, or use a webhook.

## Cost

The cost is the price per audio minute of the model, multiplied by the audio seconds. A stereo recording that is split
into two channels is sent as two recordings, so it is billed for twice its length (`billed_seconds`); `audio_seconds`
stays the recording's own length. The price list and your limits are set by the platform; your organization may have
its own prices. If the provider reports a longer recording than the file's header, you are billed for the longer one.
The cost is also recorded in your organization's usage (the runs list, with channel `transcription`).

## Webhooks

Subscribe a [webhook](../calls/webhooks.md) to `transcription.completed` and `transcription.failed`. For speaker roles
there are `transcription.speaker_roles.completed` and `transcription.speaker_roles.failed` (the outcome is in
`speaker_roles`). The event's data has
`transcription_id` (the job's id), `workspace_id`, `status`, `provider`, `model`, `language`, `usage`, `error`,
`completed_at` and your `metadata`. A speaker-role event's data has `transcription_id`, `workspace_id`, `status` (of
the labelling), `speaker_roles` and `metadata`. Neither carries the transcript: read it with
`GET /v1/transcriptions/{id}`.

## Repeated and invented text

Speech models sometimes loop on one phrase ("thank you thank you ...") over silence, or invent a stock phrase. The
platform removes copies of a segment repeated more than a set number of times in a row by the same speaker, and drops
segments that are exactly a known invented phrase. Both are platform settings.

## Limits and errors

Maximum audio length, maximum file size, how many jobs of your organization run at once and how many may wait are
platform settings (with per-organization overrides): see [Limits](../limits.md).

| Status and code | Meaning |
|---|---|
| `403 INSUFFICIENT_SCOPE` | The key needs `transcriptions:write` to send and `transcriptions:read` to read. |
| `404 RESOURCE_NOT_FOUND` | No such job in your organization and workspace (a job of another organization or workspace looks the same). |
| `413 AUDIO_TOO_LARGE` | The file is larger than the limit. |
| `422 VALIDATION_ERROR` | A bad option, an unknown model, `diarize` on a model without it, or a link that is not allowed (if your organization limits outbound hosts, the audio host must be on its allowed list). |
| `422 METADATA_TOO_LARGE` | `metadata` is larger than 8192 bytes (numbers like `1e300` count by the digits they are stored with). |
| `422 AUDIO_TOO_LONG` | The recording is longer than the limit. |
| `422 SPEAKER_ROLES_DISABLED` | Speaker roles are switched off for your organization. |
| `422 SPEAKER_ROLES_MODEL_NOT_AVAILABLE` | The platform's speaker-role model cannot run right now (it is missing from the catalogue or has no price). Nothing was queued or paid for. |
| `409 SPEAKER_ROLES_PENDING` | The job is already being labelled. |
| `409 TRANSCRIPTION_NOT_LABELLABLE` | `POST /v1/transcriptions/{id}/speaker-roles` on a job that is not `completed`, or whose segments are gone. |
| `429 TRANSCRIPTION_QUEUE_FULL` | Too many of your jobs are waiting. Try again shortly. |
| `503 PROVIDER_NOT_CONFIGURED` | No key for that provider is set up. An admin adds it under Providers. |

A job that fails has one of these `error.code` values: `AUDIO_URL_BLOCKED`, `AUDIO_FETCH_FAILED`, `AUDIO_TOO_LARGE`,
`AUDIO_TOO_LONG`, `CHANNELS_NOT_STEREO`, `PROVIDER_ERROR`, `PROVIDER_TIMEOUT`, `PROVIDER_NOT_CONFIGURED`,
`MODEL_NOT_OFFERED`, `JOB_FAILED`. A busy or unreachable provider is tried again several times with growing waits before
the job fails.

## Models

The platform offers ElevenLabs Scribe (separates speakers), OpenAI (`gpt-4o-transcribe`, `whisper-1`), Groq
(`whisper-large-v3-turbo`) and AssemblyAI (separates speakers). A provider is usable once its key is in Providers.
