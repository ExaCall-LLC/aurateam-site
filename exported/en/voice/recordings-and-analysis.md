# Recordings and call analysis

## Recordings

Calls are recorded by default as one stereo file: the caller on the left channel and the agent on the right. Agent audio the caller never heard (cut off by an interruption) is not recorded.

Which calls have recordings:

- Every call over AuraTeam's audio stream, on every engine of the stream (Eleven Realtime, OpenAI Realtime, GPT-Live, HUMAIN and the Pipeline): phone calls, Studio's test calls, and your own app's stream connections.
- Mode 2 calls, if your gateway uploads the file.
- Not: direct browser sessions (the browser connects straight to the provider, for example over WebRTC, so the audio never reaches AuraTeam) and turn-based calls.

### Settings on the agent

`config.voice.recording`:

| Field | Meaning |
|---|---|
| `enabled` | `false` turns recording off for this agent. An agent cannot turn recording on if the platform has it off. |
| `retention_days` | How long to keep recordings. Default 90 days; maximum 365 (a higher value is rejected with `422`). Both are platform settings. |
| `notice_enabled` | Announce the recording at the start of the call (off by default). |
| `notice` | The announcement text (up to 500 characters). |

The default notice is "This call may be recorded for quality and training purposes." followed by an Arabic version. Some laws require such a notice; check what applies to you. A call can turn the notice on or off with `recording_notice` in the start message (for example when your phone system already announced it).

### Download a recording

```bash
curl "$AURATEAM_BASE_URL/v1/voice/calls/$CALL_ID/recording" -H "Authorization: Bearer $AURATEAM_API_KEY"
```

The response contains a temporary `url`, its lifetime `expires_in` in seconds (5 minutes by default) and details of the recording: `format`, `content_type`, `sample_rate`, `channels`, `duration_seconds`, `size_bytes`, `retention_days`, `truncated`, `expires_at` (when the recording itself is deleted, not when the link stops working). The default format is Ogg/Opus (`audio/ogg`); always use the returned `content_type`.

- `404 RECORDING_NOT_FOUND`: the call has no recording.
- `410 RECORDING_EXPIRED`: it was deleted when its retention ended.

## Call analysis

After every call AuraTeam reads the transcript and writes an analysis. It is on by default and works on every engine.

The result is in `analysis` on `GET /v1/voice/calls/{call_id}`:

| Field | Meaning |
|---|---|
| `status` | `completed`, `failed` (timeout or model error) or `skipped` (no transcript). |
| `error` | Why it `failed` or was `skipped`. |
| `summary` | Two or three sentences: why the caller called, what happened, what comes next. |
| `sentiment` | `positive`, `neutral` or `negative`. |
| `frustration` | `low`, `moderate` or `high`. |
| `success`, `success_reason` | Whether the call met its goal, and why. |
| `data` | Your custom fields (below). |
| `dialect_adherence`, `dialect_reason` | 0–100 score when the call used a dialect style. |
| `model`, `cost`, `analyzed_at` | How and when it was produced. |

### Customise it

`config.voice.analysis`:

```json
"analysis": {
  "enabled": true,
  "summary_instructions": "One sentence on the reason for the call and one on the outcome.",
  "success_criteria": "The caller booked an appointment or was told the next available date.",
  "data_fields": [
    {"name": "appointment_date", "description": "The booked date, if any", "type": "string"},
    {"name": "follow_up_needed", "description": "Whether a human must call back", "type": "boolean"}
  ]
}
```

- `data_fields`: up to 20 in total by default. `name` is lower-case letters, digits and underscores; `type` is `string`, `number`, `integer` or `boolean`.
- `model`: a model id for the analysis. Empty = the platform's analysis model, else the agent's model.
- `accent_judge`: also score the agent's accent by listening to the recording.

### Run it again

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/voice/calls/$CALL_ID/analyze" -H "Authorization: Bearer $AURATEAM_API_KEY"
```

This re-runs the analysis with the agent's current settings, even if automatic analysis is off (by default up to 30 per minute per org). Every analysis sends a [`call.analyzed` webhook](../calls/webhooks.md).

You can filter the call list by `sentiment`, `frustration` and `success`. See [Calls API](../calls/calls-api.md).
