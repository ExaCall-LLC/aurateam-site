# Call actions: transfer, take a message, open a ticket

A voice agent can transfer a phone call to a person or team, take a message for your business, and open a ticket in your helpdesk. Each action is **off until you turn it on** in the agent's `config.voice`. The texts the agent reads and the per-call limits are platform settings (group "Call actions").

## Transfer a call

`config.voice.transfer`:

| Field | Meaning |
|---|---|
| `use_company_targets`, `company_target_names` | Also offer the company's named targets (see below), all or only those names. |
| `enabled` | `true` to offer `transfer_call`. |
| `targets` | The people or teams the agent may transfer to (names in any language, e.g. Arabic: letters, digits, spaces, `_ . -`; up to 64 characters; `number` is reserved): `[{name, kind, destination, description, when, mode?, hours?}]`. `kind`: `extension`, `number`, `queue` or `sip`. The agent picks a target **by its name** and never sees anything else. Write a `number` destination with its country code, for example `+966501234567`; a Saudi 920 number as `+966920012345`. |
| `allow_numbers` | Let the agent dial a number the caller gives. Needs `number_prefixes`. |
| `number_prefixes` | The only prefixes such a number may start with, for example `["+96611"]`. `00` is read as `+`; spaces and dashes are ignored. Keep them narrow: a broad prefix such as `+1` also allows that country's premium-rate numbers. A prefix is compared with the number as it is dialled: write it with the `+` (`+966`). `966` or `٩٦٦` without one matches only a number given without `+`, never `+966…`. A value with no digits after `+` or `00` is refused. |
| `hours` | Business hours for the agent (or per target): `{"timezone": "Asia/Riyadh", "sun": [["09:00", "17:00"]], ...}`. A day not listed is closed. |
| `via` | `auto` (default): your call-control account when it performs transfers, else your gateway. `provider` or `gateway` to force one. |
| `provider_id` | Which call-control account to use (one of the agent's company's own; default: its oldest active one). |
| `mode` | `blind` (hand the call over) or `warm` (the phone system announces the caller first). |
| `instruction`, `announce` | Extra guidance for the agent; a line it says before transferring. |

```json
"transfer": {
  "enabled": true,
  "targets": [
    {"name": "sales", "kind": "queue", "destination": "600", "description": "The sales team", "when": "the caller wants to buy"},
    {"name": "billing", "kind": "extension", "destination": "201", "description": "Billing"}
  ],
  "hours": {"timezone": "Asia/Riyadh", "sun": [["09:00", "17:00"]], "mon": [["09:00", "17:00"]]}
}
```

On the audio stream, a browser or other client connection is offered `transfer_call` only when its start message declares `transfer` ([Call actions in a browser](browser-actions.md)). Direct browser sessions (a client secret or WebRTC) never get it.

The example uses `queue` and `extension` targets. They work only when the platform allows them (`transfers.extensions` and `transfers.queues` in [what this platform allows](#what-this-platform-allows)); saving the agent does not check this.

**Who carries out the transfer:**

- **Your own voice gateway (call-control webhook).** In the Studio, open **Phone connections → Your own voice gateway** (a company's own, or the default the tenant's administrators set for all companies; the page says which one applies). It is used on [mode 2](mode-2-sessions.md) sessions and on calls through AuraTeam's phone network, not on your own audio stream connections (mode 1, next point). Otherwise connect a SIP trunk. Through the API: `PUT /v1/voice/own-gateway` (company) or `PUT /v1/providers/voice-gateway` (tenant default). Give an https URL, a signing secret and the actions it performs (`transfer`). AuraTeam sends a signed JSON request (`X-AuraTeam-Signature`, the same scheme as event webhooks) with the call ids, the target and the mode. Your system answers `{"accepted": true}` or `{"accepted": false, "message": "..."}`.
- **Your gateway.** Mode 1: declare `"call_control": ["transfer"]` in the start message; AuraTeam sends `{"event": "transfer", ...}` on the call's socket after the agent's announcement. A connection you open with your own stream ticket or API key is treated like a browser: the event carries only the target's **name** (no number, kind or reason), so your gateway maps names to destinations, and `via` and your call-control account are not used. You may answer `{"event": "transfer_result", "request_id", "accepted", "message"}`. Mode 2: set `call_control: transfer` on the gateway account; the tool result carries `{"action": "transfer", "target", "mode", "control_event"}` for you to act on.

**Calls on AuraTeam's own phone network .** Nothing to set up on your side: when a call comes in through AuraTeam's SIP network, `transfer_call` works with the same targets, hours and number rules as above. The agent says its line, the call is handed to the network, and the network dials the target:

- **Transfers to a phone number** go out through the platform's carrier (`voice.transfer_carrier_trunk`, else the outbound carrier); the platform operator sets it once and AuraTeam makes the carrier connection on every company's phone network account.
- **Blind** (default): the new party is dialled and bridged straight away. The platform setting `transfer_blind_method` picks how: `dial` (default; works with every carrier, AuraTeam stays in the call and counts its seconds) or `refer` (the carrier takes the call over completely; it must accept SIP REFER).
- **Warm**: the caller hears hold music (`transfer_dial_music_url`) while the target rings; when they pick up they hear a short briefing from the agent (the transfer's reason), then the two are connected.
- A target of kind `extension` rings a registered extension, `queue` joins a queue, `number` and `sip` dial out.

Safety: the network dials only what the agent's own targets allow. The agent names a target, never a destination; the destination is read again from your current settings when the network asks for it, so changing or removing a target takes effect at once. A number must also start with a prefix in the platform setting `transfer_destination_prefixes`. A SIP address must be on an allowed host; the prefix applies to it only when the part before `@` is a number (`sip:sales@host` needs none). While the prefix list is empty, neither numbers nor SIP addresses can be dialled. A transferred call is cut after `transfer_max_duration_seconds`, and its seconds are recorded on the call (`transfer_leg_seconds`). Calls are recorded by AuraTeam itself; a transferred call is not recorded after the hand-over.

The platform operator switches this on for the network (a platform setting) once the network is ready to ask AuraTeam what to do when a call's audio connection ends. Until then a transfer is refused and the agent offers to take a message.

When a transfer cannot be made (nothing configured, refused, closed, timed out) the agent offers to take a message if `take_message` is on.


## Company transfer targets

Instead of repeating the same targets on every agent, a company can keep them once: `POST /v1/voice/transfer-targets` (`name`, `kind`, `destination`, `description`, `when`, `mode`, `hours`, `enabled`; an admin or owner). An agent uses them when its transfer settings say `"use_company_targets": true`; `"company_target_names": ["Billing"]` limits it to some. An agent's own target of the same name wins. The destination is checked for its kind (digits with an optional `+` for a number, a `sip:` address, a short code for an extension or queue) and is the only thing that is ever dialled: the agent sends a name, never a destination. Removing or disabling a target stops transfers to it at once, even one the agent already asked for. Each company sees only its own targets; 409 `TRANSFER_TARGET_EXISTS` for a name already used (any case). Company targets reach calls on AuraTeam's streams (mode 1) and phone network; a mode 2 gateway session still uses the agent's own targets.

## Press keypad digits and play sounds

Two more tools, both off until you turn them on in the agent's `config.voice`:

- `"dtmf": {"enabled": true, "instruction": "..."}` gives the agent `send_dtmf`: it presses digits (`0-9`, `*`, `#`, up to `voice.dtmf_max_digits`) on the call, for example to answer an automatic phone menu. Digits are counted on the call record, never stored.
- `"play": {"enabled": true, "items": [{"name": "hold", "url": "https://...", "description": "Hold music", "loop": 3}]}` gives the agent `play_audio`: it plays one of **your** sounds by name (an `https://` address; `voice.play_allowed_hosts` can limit the hosts). The agent never sends an address.

For both the audio **keeps going**: AuraTeam sends the keys on the call's own audio stream (the phone network plays the tones to the other side, `voice.stream_dtmf_duration_ms` each) and streams the sound into the call itself, then tells the agent it is done. Nothing pauses and nothing is greeted again; the call record lists the action with `via: stream`. On GPT-Live the agent behind the voice model does this: the voice model is told to hand keypad, sound, transfer and end-call requests to it. Sounds are fetched once from an allowed host (`voice.play_allowed_hosts`), WAV or any format the server can convert, up to `voice.play_fetch_max_bytes`. If your phone network does not support it yet or you set `voice.stream_control_enabled` off, the earlier behaviour applies: the call pauses while the network does it and then connects the same conversation again (`ended_by: resumed`, `resumed_from`). Limits per call: `voice.dtmf_max_per_call`, `voice.play_max_per_call`; a sound stops after `voice.play_max_seconds`. The description above is for calls on AuraTeam's own phone network. A browser or gateway connection gets these tools too when its start message declares `dtmf` or `play`, and carries them out itself ([Call actions in a browser](browser-actions.md)). On the phone network they also work on **outbound** calls placed through it (keypad and sounds; a transfer needs the network's call hook, which an outbound call does not have yet, so an outbound agent is not given `transfer_call`). To navigate a company's phone menu see [Calling a phone menu](phone-menus.md).

**Limits that keep transfers from costing money you did not intend.** These are platform settings (group "Call actions"): `voice.transfer_destination_prefixes` is the list of country codes a transfer to a **number** or a **SIP address** may dial: **while it is empty, number and SIP transfers are switched off** (`966`, `+966` and `00966` are the same there). A SIP address whose part before `@` is a name, not a number, needs an allowed host and a list that is not empty, but no matching prefix. A SIP address must also be on a host in `voice.transfer_allowed_sip_hosts` (empty = none; private, loopback and metadata addresses are never allowed) and has the form `sip:user@host` with nothing else in it (no `?`, `;`, `&` or `%`). A destination you save is written with the digits `0-9`; a number a caller says may use any digits. Saving a target (agent or company) applies the same rules. While the platform has not switched that kind of transfer on at all, the target is saved with a warning that says so (`TRANSFERS_NOT_ENABLED`). Once it is switched on, a new or changed destination the rules would refuse is not saved (`422`), and one saved earlier and left unchanged is saved with a warning. Warnings are `transfer_target_warnings` on an agent and `warning` on a company target. The rules are checked again when the agent asks and when the phone network asks: a refused transfer never hangs up, the agent answers with what to offer instead. `voice.transfer_daily_minutes_cap` limits the minutes a company's transferred calls may use per day. A transfer that does not connect (busy, no answer, rejected) gives the call back to the agent, which tells the caller. **Extension and queue transfers are off** until the platform operator sets how their names are written on the shared phone network (`voice.transfer_extension_scope`, which must contain `{company_host}` so a name never reaches another company's user or queue; for example `{company_host}-{extension}`). The seconds of a bridged transfer leg, counted from when the other side answers, are recorded as `transfer_leg_seconds` and in the company's daily minutes cap for information; they are not what is billed. A transfer handed over with SIP REFER is not counted (the call has left AuraTeam).

A failed transfer (and, on the older path described above, keypad digits and a sound) pauses the call on the phone network and brings it back. **The conversation carries over**: the agent is reminded of the last turns and what just happened (not greeted again), its per-call limits keep counting across the parts, and `call_actions` on the call record covers the whole call. Platform settings limit how many parts one call may be split into and how long it may last in total. A sound plays only from a host named in `voice.play_allowed_hosts` (empty: AuraTeam's own storage host), on a plain `https://` address that resolves to a public address.

## Take a message

`config.voice.take_message`: `{"enabled": true, "instruction": "..."}`. The agent records the caller's name, a callback number, the message and its urgency (`low`, `normal`, `high`, `urgent`).

**The callback number.** The platform has the number of the call in full, even when the agent sees it shortened, so the agent offers to call back on it and asks for a number only when the caller wants another one or the call has none. This also applies to tickets.

- A number the caller gives may be said in any digits (`0-9`, `٠-٩`, `۰-۹`), with spaces, dashes, `+` or `00`.
- A number that cannot be used (words, letters, hidden digits, fewer than 3 digits, fewer than 7 when it starts with `+`, `00` or `0`, more than 15) is **not** replaced by the caller's own: nothing is recorded, and the agent is told to ask again.
- A caller who gives no usable number and does not want to be called on the one they called from: the message is recorded without a number.

The answer the agent gets for an unusable number is the platform setting `voice.callback_number_unusable_message`.

**Read back.** When a message is recorded or a ticket opened, the agent is told the last digits of the number noted and how many digits it has, so that a half-said number is noticed (`voice.callback_number_noted_message`); for the call's own short number (an extension) it is told only that the number of this call was noted (`voice.callback_number_own_message`). When there is none, it is told not to promise a call back (`voice.callback_number_none_message`). What it is told to do about a wrong or missing number depends on what it can still do on the call: record a message with the right one (`voice.callback_number_fix_message`); or, when taking messages is off or the limit per call is used up, say honestly that it cannot be changed (`voice.callback_number_cannot_fix_message`), and write the right number into a ticket only if one is still to be opened (`voice.callback_number_in_ticket_message`).

- The message is stored on the call (`metadata.call_actions.messages`). Its number follows your phone-number setting (masked by default).
- The `call.message_taken` [webhook](../calls/webhooks.md) event carries the **full** callback number by default, so you can call back. The platform setting `voice.take_message_event_phone_numbers` can switch it to `masked`.

## Open a ticket

`config.voice.open_ticket`: `{"enabled": true, "provider_id": "...", "instruction": "..."}`. The agent opens a ticket in your helpdesk with a subject, a description, the transcript so far, a link to the call (when a call link is set) and the caller's name and number.

- Add a **Zoho Desk** account in the Studio under **Integrations** (a company's own; through the API `PUT /v1/voice/helpdesk`; temporary until business apps connect through qLink): Desk API URL and accounts URL (your data centre), OAuth client ID and secret, refresh token (scope `Desk.tickets.CREATE`), Desk organization ID, department ID and optional priority names.
- An email the caller says on the call is **not verified**, so it is written into the ticket's description and never used as the ticket's contact. Otherwise anyone could file a ticket under a real customer's record.

## What this platform allows

`GET /v1/voice/call-actions/capabilities` tells you, before you set anything up, what the platform lets an agent do on a call. Any member of a company may read it (the tenant level does not: it governs, it does not work with calls). It is the same for every company and holds nothing secret.

| Field | Meaning |
|---|---|
| `transfers.numbers` | `enabled` and the `prefixes` a number must start with. Off while no prefix is listed. The prefixes are shown on purpose: they limit what an agent may dial, and you need them to fill in a target that will work. |
| `transfers.sip` | `enabled` (a prefix and a host are listed), the allowed `hosts` and the `prefixes`. |
| `transfers.extensions`, `transfers.queues` | `enabled`: whether extension and queue transfers are on. How their names are written on the shared phone network is not shown. |
| `transfers.default_mode`, `max_per_call`, `max_duration_seconds` | Blind or warm by default, transfers one call may request, and the longest a transferred leg may last. |
| `dtmf` | `max_per_call`, `max_digits`, `tone_ms` for keypad presses. |
| `sounds` | `enabled`, the allowed `hosts`, `own_storage_only` (no host is listed: only files you upload to AuraTeam can be played), `max_per_call`, `max_seconds`. |

Use it to show "not available on this platform" honestly, instead of saving a target whose transfers will be refused during calls. Call the endpoint directly.

## Your accounts


The voice gateway has two levels: a company's own, and a tenant default that every company without its own inherits (the company's own wins. Clearing it returns to the default; turning it off means no gateway for that company, it does not fall back. Companies see that a default applies, not its address). Helpdesk accounts are always one company's. Call-control and helpdesk accounts are your organization's own: they are used only for your calls and need no own-keys allowance. Each account belongs to one company and serves only the calls of that company's agents: a call on another company's agent never uses it, even when that agent names its id. A company with no active account of its own gets "not available": the agent offers to take a message instead. Org admins and owners add and edit them in Providers. Secrets are encrypted and never shown again. Other users see only each account's name, type and whether it is on, so they can pick it in an agent's settings.

## What the call record keeps

`metadata.call_actions` lists `transfers` (target, status, adapter), `messages` and `tickets` (number, link, or the error). Each entry has an `id`. Per-call limits: `voice.transfer_max_per_call`, `voice.take_message_max_per_call`, `voice.open_ticket_max_per_call`.
