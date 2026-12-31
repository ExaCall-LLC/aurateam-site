# How a phone call starts: ringing, an instant greeting, a short sound

GPT-Live needs about 2.5 to 2.8 seconds to start. On a phone call that is silence: the caller hears nothing, then the agent. Three options (all **off by default**) remove it. Each is a setting you can choose for the whole platform, for a company (Studio: Phone connections → *How calls start*) or for one agent (agent → Voice → *How calls start*). The agent's choice wins, then the company's, then the platform's.

| Option | What the caller hears | Setting |
|---|---|---|
| **Ring until the agent is ready** | Ringing while the agent starts. The call is answered only when the agent is ready, and the agent speaks at once. If the agent is not ready within the longest ringing time (8 seconds by default) the call is answered anyway and falls back to the options below. Each ringing call starts a billed agent session, so by default a company can have at most 20 waiting at once (`voice.late_answer_max_warm_sessions`); calls above that are answered the usual way. | `voice.late_answer_enabled`, `voice.late_answer_max_seconds`, `voice.late_answer_max_warm_sessions` |
| **Instant greeting** | When the agent's opening is **fixed**, the greeting is recorded once in the agent's own voice and played the moment the call is answered, while the agent starts. The agent does not say it again, and what the caller says meanwhile is kept and given to the agent. | `voice.instant_greeting_enabled` |
| **Fallback sound** | A short neutral tone, or the agent saying "one moment" (in English or Arabic), when there is no greeting to play. Never music. | `voice.fallback_sound` (`tone`, `one_moment`, `none`) |

Ringing works on incoming GPT-Live calls over the phone network. The instant greeting and the fallback sound work on GPT-Live and HUMAIN calls ([HUMAIN's greeting rules](overview.md)). On other engines the call starts as before.

A phone call always uses the agent's **published** version: changes you saved but did not publish affect neither how the call starts nor what the agent says. If you publish or roll back while a phone is ringing, the answered call uses the new live version; it may start a little more slowly.

## The recorded greeting

The recording is made by the agent's own engine voice and cached. Change the greeting text, the voice, the engine or its model and a new recording is made; nothing needs to be cleared. The first call after a change has no recording yet: it gets the fallback sound and the agent greets as usual, and the next call is instant. The recording notice (when your settings announce recording) is part of the recording, so it is said once.

The greeting is stored in the call's transcript as the agent's first line.

## What the caller says while the agent starts

With or without a recorded greeting, what the caller says before the agent is ready is kept and given to it in order. The voice engine takes audio only a little faster than real time, so complete silence on the line is left out of the kept audio and the rest follows as fast as the engine takes it. Words said before the agent began speaking do not cut its greeting off. If any of it could not be delivered, the call's quality record says how much (`caller_audio`).

## What is measured

Every call records two times in its details (`call_start`):

- `time_from_answer_ms`: from the call being answered to the agent's first sound;
- `time_to_first_agent_audio_ms`: from the call reaching AuraTeam (when the caller starts to hear ringing or silence) to the agent's first sound.

With ringing on, the first is short and the second includes the ringing. Compare the two across the options to choose. AuraTeam sees the answer when the call's audio starts, a few milliseconds after the answer.

## Set it with the API

```bash
# the company's choice (company admin)
curl -X PUT https://api.aurateam.ai/v1/voice/call-start-policy \
  -H "Authorization: Bearer $KEY" -H "Content-Type: application/json" \
  -d '{"config": {"instant_greeting_enabled": true, "fallback_sound": "tone"}}'
```

The fields are `late_answer_enabled`, `late_answer_max_seconds` (1 to 25), `instant_greeting_enabled`, `fallback_sound` and, for HUMAIN, `greeting_delay_ms` (0 to 5000: the quiet after the answer before the recorded greeting). `PUT` replaces the company's earlier values, and fields it does not know or cannot accept are dropped without an error: check `config` in the answer. An agent sets the same fields in `config.voice.call_start`. A field left out follows the next level up.
