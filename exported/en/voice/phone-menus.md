# Calling a phone menu: the agent presses the keys

An agent can call a company's automatic phone menu ("for sales press 1…") and reach the branch you name. Start the call as usual (`POST /v1/voice/outbound-calls`, see [Outbound calls](outbound-calls.md)) and say in the call's `variables` that the other side is a menu and what you want from it:

```json
{"agent_id": "…", "to": "+966 9200 33 120", "variables": {"callee": "ivr", "goal": "reach sales"}}
```

`callee` set to `ivr` (also `menu`, `phone_menu`, `machine`, `auto_attendant`) switches on **menu mode** for this call. `goal` is what the agent must reach, in your words. Which variable and which values mean a menu, and which names hold the goal, are platform settings (`voice.menu_mode_variable`, `voice.menu_mode_values`, `voice.menu_goal_variables`); `voice.menu_mode_enabled` turns the mode off. API-only: Studio shows menu calls in the call log with their key presses; starting one from Studio comes later.

## What the agent does

1. **Stays silent.** It says nothing when the menu answers (not even the recording notice) and never talks over it. The platform also holds back the voice model's speech until a person answers (`voice.menu_silence_gate_enabled`), so even a model that tries to speak cannot talk over the menu.
2. **Listens, then presses.** When the menu has said its options the model presses the key for your goal with `send_dtmf`, listens again, and repeats until it reaches the goal. If no option fits it waits for the menu to repeat, or presses the key for an operator.
3. **Speaks only to a person.** When a real person answers, it calls `human_reached` once and then speaks: who it is and what it needs.

The [call briefing](call-briefing.md) tells the agent all of this at the start of the call, in the call's language (English or Arabic). The texts are settings (`voice.call_briefing_texts`, keys `menu.*`), and a company or an agent can change them.

## Fast keypad on GPT-Live

A menu waits only a few seconds, but GPT-Live has no function tools of its own: a keypad request normally goes to the agent behind it, a full turn of 10 to 20 seconds. So on a menu call the platform reads the menu's options itself. When the menu says, for example, "for sales, press 1" and the goal is "reach sales", the platform presses 1 at once, with the same keypad tool, limits and record, and tells GPT-Live in one line to stay quiet. No agent turn runs for that step.

* It reads options with `voice.menu_option_patterns` (English and Arabic, "for sales press 1", "اضغط 2 للدعم الفني") and presses only when exactly one option matches the goal best. Any doubt (no goal, no match, two equal matches) goes to the agent, the normal slow way. `voice.menu_fast_path_enabled` turns it off.
* A menu that repeats its options is not answered with the same key again and again: after `voice.menu_fast_same_key_max` presses in a row of one key (2 by default) the turn goes to the agent.
* It waits `voice.menu_fast_settle_ms` (250 ms) for the menu's last words instead of the usual GPT-Live wait.
* The same call can switch to an engine with function tools instead (`voice.menu_engine_switch`, off by default; engine in `voice.menu_engine`).

The keypad goes over the call's own audio stream (`via: stream`): nothing pauses. A menu call has the keypad even when the agent's own settings leave it off (`voice.menu_force_keypad`) and up to `voice.menu_dtmf_max_per_call` presses. That allowance only replaces the platform default (`voice.dtmf_max_per_call`): a lower cap you set is kept, whatever the call's variables say. Every call, menu or not, is also capped at `voice.dtmf_max_total_digits` digits in all (200 by default).

## Evidence

* The call record lists every press in `call_actions.dtmf` with its time (`at_seconds` from the start of the call, `at` as a timestamp), how many digits (never which), `via: stream` and `menu_key_latency_ms`.
* **`menu_key_latency_ms`**: the time from the end of the menu's speech (on GPT-Live: when it hands the turn over) to the first keypad frame on the wire. The target is under 3 seconds (`voice.menu_key_latency_target_ms`); a slower press is logged as a warning (`voice_menu_key`). The call record's `menu` section holds all presses, the last, the maximum and whether a person was reached.
* The recording stays two-channel (the menu on one, the agent on the other), so you can hear the menu change after each press. The tones themselves are RFC 4733 telephone-events sent through the phone network, so they are in the call's capture, not in the recording.

## Transfers on outbound calls

Keypad and sounds work on every outbound call through the phone network. A transfer needs the network's call hook, which an outbound call does not have yet: on an outbound call the agent is not given `transfer_call` and the briefing does not mention it (outbound blind and warm transfer are a later step).

If you turn the engine switch on, use an OpenAI voice for the agents that call menus: a GPT-Live-only or custom voice that the other engine cannot use ends the call at connect.
