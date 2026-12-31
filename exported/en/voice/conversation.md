# Openings and conversation behaviour

These settings decide how the agent starts a call, reacts to interruptions and silence, keeps the caller informed while it works, and ends the call. All of them live in the agent's `config.voice`. Empty fields use the platform defaults shown below.

## Openings

`config.voice.opening`:

| Field | Values | Meaning |
|---|---|---|
| `speaks_first` | `true` (default) / `false` | Whether the agent speaks first or waits for the caller. |
| `mode` | `fixed` / `generated` | `fixed`: say `message` word for word. `generated`: `message` is an instruction and the model writes the greeting. |
| `message` | up to 1000 characters | The line or the instruction. |
| `language` | `auto` or a language code | For generated openings: the language to greet in. `auto` = the call's language. |

Out of the box the agent speaks first with a short generated greeting ("Greet the caller briefly in one short sentence and ask how you can help.").

```json
"opening": {"speaks_first": true, "mode": "fixed", "message": "Hello {{first_name}}, this is Noura from Acme. How can I help?"}
```

- Fixed openings can use [call variables](call-variables.md); the value is spoken as is.
- If the call is recorded and the recording notice is on, the notice is said first, even when the agent does not speak first.
- Your [initiation webhook](call-variables.md#initiation-webhook) can replace the opening for one call.
- Openings work on every engine. On the turn-based engine, request it with `opening: true`.

## Interruption

`config.voice.conversation.interruption` sets how easily the caller can cut the agent off:

| Level | Effect |
|---|---|
| `low` | The agent is harder to interrupt; it ignores short noises. |
| `medium` (default) | The engine's own settings are used unchanged. |
| `high` | The agent stops as soon as the caller speaks. |

`low` and `high` override the agent's own `eagerness` or `vad_threshold` on OpenAI Realtime and Eleven Realtime. On [HUMAIN](overview.md#humain) this setting has no effect: HUMAIN handles interruptions itself.

### When the engine misses the end of a sound

On calls over the audio stream, a voice engine sometimes hears a short word or the agent's own echo and then never says that the caller has stopped. The platform does not wait for ever:

- When the line has been quiet for about 6.5 seconds (counted from the end of the agent's own speech), the platform stops waiting. Silence check-ins and the dead-line hang-up work again.
- If nobody has answered half a second later, the agent goes on by itself, once: it answers what the caller said, or continues the answer that was cut. If the sound cut the agent off and the engine is still finishing that answer out of hearing, the agent goes on once it has, which can add a few seconds. If the engine reports the end of the sound late, you may hear the agent answer a second time, after its first answer. It does this on GPT Realtime and Eleven Realtime; the turn-based engine only starts its silence checks again.
- "Quiet" is measured against the line's own noise, not a fixed volume, so a soft voice still counts. The quick way (about 6.5 seconds) works on a quiet or nearly silent line. **On a line with ordinary background noise (room sounds, a noisy phone line), expect the wait to be 120 seconds, even when the caller's voice is much louder than the noise:** every peak of the noise counts as sound. After 120 seconds the platform only starts its silence checks again.

Interrupting the agent works as before. A platform administrator can turn this off or change the times under platform settings, Voice, Conversation: "Never stay silent" (on), "Stop waiting after" (6500 ms), "Then speak after" (500 ms), "Longest caller turn" (120 seconds) and the instruction the agent is given. On a voice gateway of your own ([mode 2](mode-2-sessions.md)), the composed session's `conversation` object gives you the same values; your gateway applies them.

### What the agent remembers after an interruption (pipeline engine)

On the pipeline engine (speech to text, model, text to speech), the transcript and the agent's memory of the conversation keep only the part of an answer the caller heard, followed by `[cut off]` in the agent's memory. This applies to every speech-to-text option, with no setting to turn on:

- "Go on" continues from where the caller stopped hearing.
- The run record's output is the heard text. The unheard rest of the answer is not kept anywhere.
- Results of tools the agent used stay. If none of the answer was heard and no tool ran, the question is taken together with the caller's next words.
- An answer the caller hangs up on is stored as far as it was heard.
- If a sentence cannot be turned into speech, the transcript and memory stop before it.
- What the agent learns from a turn (memory, the session summary) is taken after the answer has played, from the heard text.
- A transcript with no words ("…") no longer stops an answer.

How much was heard is an estimate: the platform has no exact playback position, so it works it out from what it has sent and when, and rounds down to a whole word. Expect it to be off by about a word, more on a slow connection. The live `transcript` event of an answer may already have been sent in full when the caller interrupts; the stored transcript is corrected.

### After a sound without words (pipeline engine)

Some speech-to-text options interrupt the agent as soon as they hear a sound ("interrupt on speech start"). A cough or a door then pauses the agent. If no words follow, it goes on from the start of the sentence it was saying: 1.5 seconds after the sound ends when the speech service has answered with no words (or said it could not transcribe the sound), and 4.5 seconds after it when no transcript of the sound ever comes. Any word counts as the caller speaking, including "yes", "ok" or a repeated number, and stops the answer, also when the words arrive after the agent has gone on. A tool that had not started yet waits until this is known. The agent waits for a transcript that is still being made, of this sound or an earlier one, up to three times the set time, so that it does not talk over the caller; words that arrive later than that can find it speaking again. If the speech service never reports that a sound has ended and sends no transcript, the wait ends with the longest-turn limit (120 seconds).

A platform administrator sets, under platform settings, Voice, Pipeline: "Go on after a sound without words" (1500 ms; 0 makes a sound stop the answer for good), "Pauses per answer" (3; after that the next sound over the agent's voice stops the answer for good, as before) and "Cut-off mark". The call record counts these under `false_interruptions`, apart from `interruptions`; a sound while nothing could be heard is not counted, and the field is absent when there were none.

## Smooth playback

On phone and browser calls over the audio stream, the platform collects a little of the agent's audio before it starts to play, and keeps the listener's side supplied slightly ahead of time, so that audio arriving unevenly is not heard as small breaks. An answer therefore starts up to 0.2 seconds later than it would without this. Two amounts decide this, in milliseconds (0 to 1000): the **start buffer**, collected before the agent starts to speak (default 200), and the **refill buffer**, collected again when the audio runs out in the middle of speech and more arrives within a second (default 100; 0 collects as much as at the start). A start buffer of 0 holds nothing back. Less answers sooner; more avoids breaks. The platform settings give the defaults (`voice.stream_start_buffer_ms`, `voice.stream_refill_buffer_ms`), the organization setting `voice.stream_playout` (`{"start_buffer_ms": 200, "refill_buffer_ms": 100}`) replaces them for its calls, and an agent's `config.voice.playout` (the same two names) replaces both; each call's `metadata.quality` shows the amounts it used. Interrupting still stops the agent at once. A gateway of your own must handle the `clear_event` it named and drop the audio it holds: the platform sends it ahead of time, so without that the agent keeps talking for a moment after an interruption. It should also judge whether the agent is still speaking by the audio it has left to play: judged by when audio arrives, "quiet" can come about 0.3 seconds early, or silent frames can be counted as speech.

On GPT-Live calls the pauses inside an answer are played as the model sends them (up to 0.8 seconds in a row). A kept pause does not count as the agent speaking: it changes neither interruption nor hang-up. A platform administrator sets both amounts under platform settings, Phone gateway: "Audio collected before playing" (200 ms) and "Audio sent ahead" (300 ms); 0 and 60 ms turn this off (on GPT-Live, also set "Pause kept inside an answer" to 0). This does not apply to GPT Realtime or Eleven Realtime calls that do not go through the audio stream.

The record of each call over the audio stream carries `metadata.quality`: how fast the audio arrived from the voice engine compared with real time, the pauses inside answers because the engine sent silence (`engine_sent_silence`, GPT-Live) or because its next piece came late (`engine_late_audio`), each with the first ones as second of the call and length (silence before an answer to what the caller said is counted apart, as `engine_silence_between_turns`; `engine_late_audio` compares each piece only with the one before it and skips gaps over 1 second, so read it together with the next figure; with noise on the caller's line a pause can land in either silence figure, so read those two together), the time the agent took to start answering on GPT-Live (`response_time`: an estimate from how loud the caller is, which line noise can falsify; `turns_without_sample` says how many turns have no figure), how often the listener's side ran out of audio in the middle of speech (`ran_empty_in_speech`, our estimate from what was sent and when), the longest break between two pieces sent and its cause, and the amounts in force (`start_buffer_ms`, `refill_buffer_ms`, `send_ahead_ms`). On browser calls it can also carry `listener`: what the browser's own player measured (how often and how long it ran out, the longest wait between two arriving pieces). The browser reports these, so read them as the client's figures.

A web client reports them on the call's own WebSocket with `{"event": "player_stats", "underruns": 0, "underrun_ms": 0, "longest_underrun_ms": 0, "longest_arrival_gap_ms": 0, "arrival_variation_ms": 0, "target_ms": 60}`: whole numbers, totals since the call started, every few seconds; the last report stands.

## Silence check-ins and the dead line

`config.voice.conversation`:

| Field | Range | Default | Meaning |
|---|---|---|---|
| `check_in_enabled` | true/false | `true` | Say a short check-in when the line goes quiet. |
| `check_in_after_seconds` | 2–60 | `4` | Silence before a check-in. |
| `check_in_max` | 0–5 | `2` | Check-ins in a row before giving up. |
| `hold_patience_seconds` | 5–300 | `30` | How long to wait after the caller says "hold on". |
| `end_on_dead_line` | true/false | `true` | End the call when the line stays silent. |
| `dead_line_seconds` | 3–120 | `8` | Extra silence after the last check-in before hanging up. |

How it works:

- The silence clock runs only while the agent is idle (not speaking, not looking something up) and the caller is quiet. Only the caller's words reset it.
- After `check_in_after_seconds`, the agent says one short line in the caller's language ("Are you still there?"), up to `check_in_max` times.
- **Hold on.** If the caller says a phrase such as "hold on", "one moment", "let me check" (or Arabic equivalents such as «لحظة» or «انتظر»), the first check-in waits `hold_patience_seconds` instead.
- **Goodbye.** After the caller says goodbye, no check-ins follow. A goodbye alone never ends the call; the call ends if the line then stays quiet.
- **Dead line.** After the last check-in, if `dead_line_seconds` more pass in silence, the agent says a short goodbye and hangs up. The call is stored with `ended_by: "no_response"`. If the caller speaks during that goodbye, the hang-up is cancelled.

```json
"conversation": {
  "interruption": "low",
  "check_in_after_seconds": 6,
  "check_in_max": 2,
  "hold_patience_seconds": 45,
  "end_on_dead_line": true,
  "dead_line_seconds": 10
}
```

### Fine-tuning (platform settings)

These are **platform-wide settings** (`voice.conversation_<name>`) that a platform administrator sets. They are **not** agent fields: if you put them in an agent's `config.voice.conversation`, they are dropped without an error.

| Setting | Values | Default | Meaning |
|---|---|---|---|
| `check_in_from` | `playout_end` / `last_word` | `playout_end` | When the silence clock starts after the agent spoke. `playout_end`: when the caller has heard the agent's last word. `last_word`: the earlier timing, a short quiet gap after the engine's last audio. |
| `vad_fallback` | `auto` / `always` / `off` | `auto` | Normally only the caller's transcribed words reset the clock. If transcription fails, detected speech can count instead. `auto`: only after missed transcripts or a transcription error. `always`: for an engine without transcription. `off`: words only. |
| `vad_fallback_min_ms` | 100–10000 | `700` | Detected speech shorter than this never counts. |
| `vad_fallback_missed_turns` | 1–10 | `2` | How many speech turns in a row get no transcript before `auto` treats transcription as failing. |
| `vad_fallback_transcript_wait_ms` | 300–15000 | `2500` | How long a transcript may take to arrive before it counts as missed. |
| `vad_fallback_max_resets` | 1–20 | `3` | At most this many detected-speech resets between two turns with words, so a noisy line cannot keep a dead call open. |
| `drop_noise_turn_engines` | list of engines | `["elevenlabs"]` | On these engines, a turn transcribed without words ("…", empty, punctuation only) is dropped before the model answers it. Eleven Realtime can hear silence on phone lines. |
| `line_language` | `caller_turn` / `call` | `caller_turn` | The language of fixed lines (Pipeline check-ins and goodbyes). `caller_turn` follows the language of the caller's last turn, among the call's languages. |

A turn transcribed without words never counts as the caller speaking. When a noise turn is dropped, the engine's answer is cancelled only if it is answering that turn, never a later real one, and it is not counted as an interruption. A platform administrator can also tune Eleven Realtime's turn detection on phone calls (`voice.elevenlabs_phone_turn_detection`); this is not an agent field, and the interruption level still applies on top.

These behaviours run on stream calls ([mode 1](mode-1-stream.md)) on every engine. In [mode 2](mode-2-sessions.md) AuraTeam sends the policy and your gateway runs the timers. They are not available on direct browser sessions or turn-based calls.

## Waiting speech

When the agent needs time (a knowledge search, a long tool call), it can tell the caller. `config.voice.waiting`:

| Field | Meaning |
|---|---|
| `enabled` | Turn waiting speech on or off (on by default). |
| `mode` | `phrases`: use your messages. `generated`: create a line from what the agent is doing. |
| `first_ms` | Wait before the first line (0–30000 ms; 4000 by default). |
| `interval_ms` | Gap between lines (2000–60000 ms; 8000 by default). |
| `max_messages` | Lines per wait (up to 5; 1 by default). |
| `messages` | Up to 10 phrases, each up to 300 characters. |
| `filler_before_tool` | Say a short filler before a tool starts (on by default). |

Voice-model engines treat your phrases as instructions and say them in their own words; the Pipeline speaks them exactly. [HUMAIN](overview.md#humain) says its own waiting lines: only `enabled`, `first_ms` and `filler_before_tool` apply there. A line that has not been spoken yet is dropped once the answer is ready. The Pipeline uses quicker defaults (first line after 1.2 s, up to 2 lines).

## Ending the call

The agent can hang up with the `end_call` tool. It is **off by default**. `config.voice.end_call`:

| Field | Meaning |
|---|---|
| `enabled` | Give the agent the tool. |
| `min_call_seconds` | Refuse to end calls shorter than this (0–3600; 10 by default). |
| `instruction` | When the agent may end the call (added to the tool's description). |
| `farewell` | The goodbye line. |

```json
"end_call": {"enabled": true, "min_call_seconds": 20, "instruction": "Only after confirming the booking.", "farewell": "Thanks for calling, goodbye!"}
```

The tool is meant only for when the caller clearly asks to end the call, or your instruction allows it. A "goodbye" is not a request to hang up. On [HUMAIN](overview.md#humain) the hang-up is HUMAIN's own action, so `min_call_seconds` cannot be enforced. The call record shows `ended_by: "agent"` and the agent's `end_reason`. In mode 2, the tool answers `action: "hangup"` and your gateway hangs up.

## When the agent cannot answer

If a turn fails (a tool failed to load, the model refused, or it timed out), the caller hears a short apology and the call continues. Failed turns are reported by [agent tests](../testing/agent-tests.md#reading-errors).
