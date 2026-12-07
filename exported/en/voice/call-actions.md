# Call actions: transfer, take a message, open a ticket

A voice agent can transfer a phone call to a person or team, take a message for your business, and open a ticket in your helpdesk. Each action is **off until you turn it on** in the agent's `config.voice`. The texts the agent reads and the per-call limits are platform settings (group "Call actions").

## Transfer a call

`config.voice.transfer`:

| Field | Meaning |
|---|---|
| `enabled` | `true` to offer `transfer_call`. |
| `targets` | The people or teams the agent may transfer to (names in any language, e.g. Arabic: letters, digits, spaces, `_ . -`; up to 64 characters; `number` is reserved): `[{name, kind, destination, description, when, mode?, hours?}]`. `kind`: `extension`, `number`, `queue` or `sip`. The agent picks a target **by its name** and never sees anything else. |
| `allow_numbers` | Let the agent dial a number the caller gives. Needs `number_prefixes`. |
| `number_prefixes` | The only prefixes such a number may start with, for example `["+96611"]`. `00` is read as `+`; spaces and dashes are ignored. Keep them narrow: a broad prefix such as `+1` also allows that country's premium-rate numbers. |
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

Browser calls have no phone line, so `transfer_call` is never offered on them.

**Who carries out the transfer:**

- **Your phone system (call-control webhook).** Add a `call_control_webhook` account in Providers: an https URL, a signing secret and the actions it performs (`transfer`). AuraTeam sends a signed JSON request (`X-AuraTeam-Signature`, the same scheme as event webhooks) with the call ids, the target and the mode. Your system answers `{"accepted": true}` or `{"accepted": false, "message": "..."}`.
- **Your gateway.** Mode 1: declare `"call_control": ["transfer"]` in the start message; AuraTeam sends `{"event": "transfer", ...}` on the call's socket after the agent's announcement, and you may answer `{"event": "transfer_result", "request_id", "accepted", "message"}`. Mode 2: set `call_control: transfer` on the gateway account; the tool result carries `{"action": "transfer", "target", "mode", "control_event"}` for you to act on.

When a transfer cannot be made (nothing configured, refused, closed, timed out) the agent offers to take a message if `take_message` is on.

## Take a message

`config.voice.take_message`: `{"enabled": true, "instruction": "..."}`. The agent records the caller's name, a callback number (the number they call from when they give none), the message and its urgency (`low`, `normal`, `high`, `urgent`).

- The message is stored on the call (`metadata.call_actions.messages`). Its number follows your phone-number setting (masked by default).
- The `call.message_taken` [webhook](../calls/webhooks.md) event carries the **full** callback number by default, so you can call back. The platform setting `voice.take_message_event_phone_numbers` can switch it to `masked`.

## Open a ticket

`config.voice.open_ticket`: `{"enabled": true, "provider_id": "...", "instruction": "..."}`. The agent opens a ticket in your helpdesk with a subject, a description, the transcript so far, a link to the call (when a call link is set) and the caller's name and number.

- Add a **Zoho Desk** account in Providers: Desk API URL and accounts URL (your data centre), OAuth client ID and secret, refresh token (scope `Desk.tickets.CREATE`), Desk organization ID, department ID and optional priority names.
- An email the caller says on the call is **not verified**, so it is written into the ticket's description and never used as the ticket's contact. Otherwise anyone could file a ticket under a real customer's record.

## Your accounts

Call-control and helpdesk accounts are your organization's own: they are used only for your calls and need no own-keys allowance. Each account belongs to one company and serves only the calls of that company's agents: a call on another company's agent never uses it, even when that agent names its id. A company with no active account of its own gets "not available": the agent offers to take a message instead. Org admins and owners add and edit them in Providers. Secrets are encrypted and never shown again. Other users see only each account's name, type and whether it is on, so they can pick it in an agent's settings.

## What the call record keeps

`metadata.call_actions` lists `transfers` (target, status, adapter), `messages` and `tickets` (number, link, or the error). Each entry has an `id`. Per-call limits: `voice.transfer_max_per_call`, `voice.take_message_max_per_call`, `voice.open_ticket_max_per_call`.
