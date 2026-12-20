# Keypad and sounds during a call: how it works

During a phone call an agent can **press keypad keys** (for example to answer an automatic phone menu: "press 1 for sales") and **play a sound** to the other side (for example hold music). This page explains what happens behind those two actions, which limits apply, and what you see afterwards. To turn them on, see [Call actions](call-actions.md#press-keypad-digits-and-play-sounds-phone-network-calls); the same actions for browser calls are in [Call actions in a browser](browser-actions.md).

## What the caller and the agent experience

- The call **keeps going**. The conversation does not pause, nobody is greeted again, and the agent hears the other side right after the keys or the sound.
- Keys are played on the call as ordinary keypad tones, so the phone menu on the other side hears them as if a person had pressed them. Each tone lasts `voice.stream_dtmf_duration_ms`; a tone length is never shorter than 40 ms or longer than 1000 ms.
- A sound is fetched once from one of **your own** sounds, converted if needed, and played into the call. It stops by itself after `voice.play_max_seconds`.
- The agent is told when it is done, or why it could not be done, and decides what to say.

## Where the agent runs does not matter

A call's audio is held by one AuraTeam server, but the agent that decides to press a key can be running on another server or in a background worker (for example the agent behind a GPT-Live voice model). AuraTeam therefore addresses each keypad or sound command to the **call's own id**, the same id you see in the [Calls API](../calls/calls-api.md), and delivers it to the server that holds that call. The command carries only its intent:

- the server holding the call checks again that the call belongs to the same organization and company as the command;
- it re-checks everything against **the call's own agent settings**: the allowed characters (`0-9`, `*`, `#`), the digit limit, and, for a sound, that the name is in the agent's own list. An address or a loop count sent along with a command is ignored;
- a command that arrives late or twice is dropped, and the wait for an answer is limited (`voice.call_control_reply_timeout_seconds`, 20 seconds by default, never more than 60).

Sharing commands between servers uses the platform's Redis. If your platform runs one server only, or the administrator turned `voice.call_control_redis_enabled` off, only the server holding the call can act, which is enough on a single server.

## Limits

| Limit | Setting |
|---|---|
| Keys per press | `voice.dtmf_max_digits` |
| Presses per call | `voice.dtmf_max_per_call` |
| Sounds per call | `voice.play_max_per_call` |
| Length of one sound | `voice.play_max_seconds` |
| Size of a sound file | `voice.play_fetch_max_bytes` |
| Hosts a sound may come from | `voice.play_allowed_hosts` |

Administrators change them in the platform settings (group "Call actions"). An attempt that is refused does not use any of the call's allowance.

## If it cannot be done

If the keys could not be sent at all (for example the call has just ended, or the phone network does not support it yet), AuraTeam falls back to the earlier way when the call allows it: the call pauses while the phone network plays the keys or the sound, and then connects the same conversation again. If the network never confirmed that the keys went out, AuraTeam does **not** try again, because the keys may already have been pressed; the agent is told so.

| Reason in the call record | Meaning |
|---|---|
| `call_not_held` | No server holds the call's audio (it ended, or has not started). |
| `no_reply` | The server holding the call did not answer in time. The keys may have gone out; nothing is repeated. |
| `command_failed` | The server holding the call tried and failed. |
| `owner_mismatch` | The call belongs to another company. |
| `expired` | The command arrived too late. |

## What you see afterwards

The call record (`metadata.call_actions`) lists each press or sound with `via: stream` when it went over the call's own audio, or the earlier way with `ended_by: resumed`. The digits themselves are never stored, only how many were pressed. Refused attempts are kept in `call_actions.refused` for audio actions.

## From your own app

Your app cannot yet press keys on a live call through the API. What your app can already do is [decide each incoming call](call-control.md) and end a live call.
