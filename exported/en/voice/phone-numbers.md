# Phone numbers and routing: the tenant's trunks, numbers and assignment

A tenant that connects its own phone systems manages its **phone trunks** and the **numbers** on them in one place, then
gives each number to a company and, optionally, to one of that company's agents. A company never adds or claims a number:
it sees the numbers assigned to it, read only.

This page is for the **tenant administrator** (an owner or admin working at the tenant level). Companies read their own
numbers (see [A company's numbers](#a-companys-numbers)).

## Add an ExaCall number (one request)

ExaCall is a built-in phone provider: a number allotted to your organization needs **no connection details**. Name the
number, the company that gets it and the agent that uses it:

```bash
curl -X POST https://api.aurateam.ai/v1/phone-numbers \
  -H "Authorization: Bearer $AURATEAM_KEY" -H "Content-Type: application/json" \
  -d '{"provider": "exacall", "number": "966115062590", "company_id": "<company id>", "agent_id": "<agent id>"}'
```

```json
{
  "success": true,
  "status": 201,
  "message": "Number added",
  "data": {
    "provider": "exacall",
    "state": "scheduled",
    "reason": null,
    "who": null,
    "message": null,
    "previous_agent_id": null,
    "default_number": null,
    "incoming_elsewhere": false,
    "number": {"id": "<number id>", "number": "966115062590", "company_id": "<company id>", "agent_id": "<agent id>",
               "is_default_outbound": true, "trunk_name": "Platform numbers", "enabled": true, "...": "..."}
  }
}
```

AuraTeam puts the number on the trunk `Platform numbers`, assigns it to the company and the agent, makes it the company's
default outbound number if it has none (only a number that can call out), and sets up calling out. `provider` must be `exacall` (anything else is refused
with 422); write the number with its country code, in any spelling (`+966 11 506 2590`, `00966115062590`). The national
spelling (`011 506 2590`) is accepted when it can only mean one of your allotted numbers. **Read `state`, not the HTTP status:** 201 means this request gave the company the number, 200
everything else, including a request that could not give it (`number` is `null`).

| `state` | Meaning |
|---|---|
| `ready` | The agent can call out from the number now. It does not cover your [credit](../more/credit.md): a call can still be refused when the balance or a limit does not allow it. |
| `scheduled` | The connection is being set up by itself, usually within a minute. Send the same request again to check. |
| `needs_attention` | Something is missing: `reason` names it, `message` says what to do and `who` must act (`platform_operator`, `organization_admin` or `company_admin`). |

**When the agent also has another number.** A call that names no `caller_id` leaves from one number only. If that is
another, working number, the answer is still `ready` and `default_number` names it: send this number as `caller_id` to
call from it. If that other number cannot call out, the answer is `needs_attention` with `DEFAULT_NUMBER_UNUSABLE`; if
it is on a line that is not managed here, so it cannot be checked, `needs_attention` with `DEFAULT_NUMBER_NOT_CHECKED`.

**Incoming calls.** `state` is about calling out. `incoming_elsewhere: true` means calls *to* this number are answered by
another of your companies, which holds it in an older form (without its country code): remove that entry there.

| `reason` | What it means | The number was given |
|---|---|---|
| `OUTBOUND_AGENT_DISABLED` | Outbound calls are off for the agent. They are **not** switched on for you: the company switches them on in the agent's voice settings and publishes it. | yes |
| `AGENT_NOT_ACTIVE`, `COMPANY_NOT_ACTIVE` | The agent or the company is not active. | yes |
| `OUTBOUND_OFF` | Outbound calls are off on the platform. | yes |
| `OWN_PHONE_SYSTEM` | The number is already on a trunk of your own phone system. Unassign it, remove it from that trunk and send the request again. | yes (on that trunk) |
| `ROUTE_NOT_DEFINED` | The number was already on a line set up outside this request, so readiness cannot be checked here. | yes (on that trunk) |
| `NUMBER_OFF`, `TRUNK_OFF` | The number or its trunk is switched off. | yes |
| `NO_ROUTE` | The number was already on one of your own trunks that cannot call out. Unassign it, remove it from that trunk and send the request again. Until then, calls without `caller_id` may be refused. | yes (on that trunk) |
| `DEFAULT_NUMBER_UNUSABLE` | A call without `caller_id` would leave from another of the company's numbers, which cannot call out. Unassign that number from the agent, or choose another default outbound number. | yes |
| `DEFAULT_NUMBER_NOT_CHECKED` | A call without `caller_id` leaves from another of the company's numbers, on a line that is not managed here. It may well work: test it, or send this number as `caller_id`. | yes |
| `ON_OWN_TRUNK` | The company already had the number on one of your own trunks, written another way than it was allotted (or with another caller ID). Unassign it, remove it from that trunk and send the request again. Until then, calls without `caller_id` may be refused. | yes (on that trunk) |
| `NOT_ALLOTTED`, `TRUNK_MISCONFIGURED`, `SETUP_FAILED` | The platform operator has to fix the number's setup. | yes |
| `NO_DEFAULT_CARRIER` | Calling out from ExaCall numbers is not set up on the platform yet. | no, nothing changed |

Sending the request again is safe. Sending the same number with **another agent of the same company** moves it to that
agent (`previous_agent_id` names the earlier one). If the company also has the number on another trunk, only one entry
gets the agent and a different agent is cleared from the others: incoming calls to the same number on that other line then
no longer reach an agent. A number another of your companies has, however it is written, is
**never moved** (`409 NUMBER_OF_ANOTHER_COMPANY`): take it back first. A request that would make another company show
this number as its caller ID answers `409 CALLER_ID_OF_ANOTHER_COMPANY`. A refused request changes nothing.

A number written **without its country code** is read in every country that uses a leading 0. So another company's local
entry can refuse a number (and keep it out of the free list) although it is a different line, for example an entry of
another country or a 9-digit extension of its phone system. Write that entry with its country code, or remove it. A number that is not allotted to your organization for calling out answers
`422 NUMBER_NOT_ALLOTTED`. A company or agent that is not yours answers 404.

**Free numbers.** The numbers allotted to you that no company has:

```bash
curl "https://api.aurateam.ai/v1/phone-numbers/available?provider=exacall" -H "Authorization: Bearer $AURATEAM_KEY"
```

**Take a number back** from a company by unassigning it: `PUT /v1/phone-numbers/{number_id}/assignment` with
`{"company_id": null}`. The agent can no longer call from it and the number is free again.

## Numbers from your ExaCall telephony account

If you buy your customers' numbers in ExaCall telephony, AuraTeam can read them and set them up there for you. You type no
connection details and allot nothing by hand.

1. **Set your key once**, as the organization's administrator. The key needs these rights in telephony:
   `customers:read`, `numbers:read`, `numbers:route`, `sip-trunks:read`, `sip-trunks:read-code` and `sip-trunks:link`
   (or `sip-trunks:manage`). It never needs to order or release numbers.

   ```bash
   curl -X PUT https://api.aurateam.ai/v1/providers/phone-operators/exacall \
     -H "Authorization: Bearer $AURATEAM_KEY" -H "Content-Type: application/json" \
     -d '{"api_key": "<your telephony key>"}'
   ```

   A company may use its own key instead (`PUT /v1/voice/phone-operators/exacall/key`, with the company's key).
2. **Say which customer each company is.** Only the organization's administrator (or an organization key with
   `numbers:write`) can do this, because it decides whose numbers and phone balance the company uses.

   ```bash
   curl -X PUT https://api.aurateam.ai/v1/companies/<company id>/phone-account \
     -H "Authorization: Bearer $AURATEAM_KEY" -H "Content-Type: application/json" \
     -d '{"provider": "exacall", "customer_id": "<customer id in telephony>"}'
   ```

   When you activate a company, send it as `activation.phone_account`.
3. **See the customer's numbers**: `GET /v1/companies/<company id>/phone-account/numbers`. Every number is listed with
   where its calls go now: `here`, `elsewhere` or `none`. Add `?refresh=true` to read telephony again. Listing changes
   nothing.
4. **Give a number to an agent** with `POST /v1/phone-numbers`, as below. AuraTeam then makes its connection in
   telephony if there is none and points the number to it. The answer says `scheduled` while this is being done.

A number that already goes somewhere else is refused with `NUMBER_ROUTED_ELSEWHERE`. To move it, send `take_over` with
the `destination_seen` it was listed with. If the number has moved since you looked, you get the same refusal with the new
value.

```bash
curl -X POST https://api.aurateam.ai/v1/phone-numbers \
  -H "Authorization: Bearer $AURATEAM_KEY" -H "Content-Type: application/json" \
  -d '{"provider": "exacall", "number": "966115062590", "company_id": "<company id>", "agent_id": "<agent id>", "take_over": "<destination_seen>"}'
```

The refusal is 409 and its `data` carries `destination` (`elsewhere`, `none` or `here`), `destination_name` and the
`destination_seen` to send. `PUT /v1/phone-numbers/{number_id}/assignment` takes `take_over` too.

Giving the number to another agent of the same company changes nothing in telephony. Unassigning it, or its agent, leaves
it with no destination there, if it still pointed to AuraTeam. If you move a number in telephony later, AuraTeam leaves it
there and shows it as going elsewhere.

After a number is pointed to AuraTeam it shows as `scheduled` until telephony has set it up. If telephony cannot make the
change, the number shows `needs_attention` with the reason `change_failed`; it is tried again by itself only when
telephony says it can be.

A number is `ready` only when the connection at telephony works and the change is confirmed. While the connection is being
set up (`connection_setting_up`) or another change of the number runs there (`number_busy`), the request waits and is tried
again. A connection that failed or is switched off (`connection_not_active`), or a suspend or resume that did not work
(`number_needs_resume`), shows `needs_attention`: put it right in telephony and send the request again. Taking a number
back that keeps failing also shows `needs_attention`, and is still tried, less and less often.

### Calling out from a phone provider's number

Once the platform has switched calling out on for the phone provider, an agent's outbound call can leave from any active
number of the company's customer. It goes out through telephony and is charged to that customer. Nothing is typed or set
up by you.

- **Which number.** A number routed to AuraTeam is picked like any other: the request's `caller_id`, the agent's own
  number, then the company's default outbound number. A number whose calls go **somewhere else** (your phone system,
  people, nowhere) can call out too, but only when you choose it: name it in `caller_id`, or, if it is assigned in
  AuraTeam, set it as the company's default outbound number. When a number is moved elsewhere in telephony it stops
  being the default; set it again if you want calls to keep leaving from it.
- **The company needs one number routed here once.** Routing the first number is what makes the connection in telephony
  that calls go out on. Until then a call is refused with `OUTBOUND_PHONE_LINE_PENDING`.
- **Where to.** Telephony takes numbers in Saudi Arabia (`966`) only; others are refused with
  `OUTBOUND_DESTINATION_REFUSED`.
- **Calls at once** are limited to what telephony allows your customer; over it a call answers `OUTBOUND_LINE_BUSY`.
- Right after a number is set up, a call can answer `OUTBOUND_ROUTE_NOT_READY` for a minute.
- If telephony cannot take the call just then, before anything rings, the call ends as failed with the reason
  `OUTBOUND_LINE_BUSY`: try again later. A call that may wait goes back to waiting by itself, a few times (five unless the platform sets another number),
  each pause twice the one before; then it fails with the same reason. Such a try does not count against your calls a
  minute.

Until calling out is switched on, or while telephony's side is not ready, a call from such a number is refused with
`OUTBOUND_PHONE_LINE_PENDING`; incoming calls work. It is never sent over another line.

A call on such a number, incoming or outgoing, cannot be
forwarded or transferred to a phone number; the agent is told so and stays on the call. SIP addresses and extensions
work as usual. A number released in telephony is taken away here.

Numbers allotted to you by hand and numbers on your own SIP trunks work as before; AuraTeam asks telephony nothing about
them. If you archive an agent, its number stays with the company with no agent, and callers hear what an unassigned
number answers. Closing the organization takes its numbers back in telephony.

Changing or removing a company's customer id takes its numbers back. If telephony does not answer, numbers already set up
keep working; a request that cannot be carried out within an hour ends, and you send it again.

## Trunks

A **trunk** is one phone connection of the tenant: a phone system, a SIP provider or a carrier account. Today a trunk is
`custom`: you type its numbers. (A trunk that fetches its numbers from an account, such as ExaCall, Plivo or Twilio, comes in a
later version; creating one now answers 422. ExaCall numbers need no trunk of yours: see
[Add an ExaCall number](#add-an-exacall-number-one-request).)

```bash
curl -X POST https://api.aurateam.ai/v1/phone-trunks \
  -H "Authorization: Bearer $AURATEAM_KEY" -H "Content-Type: application/json" \
  -d '{"name": "Riyadh PBX", "method": "ip", "host": "203.0.113.10", "transport": "tcp"}'
```

| Field | Meaning |
|---|---|
| `name` | A name for people, unique in the tenant (capital letters do not matter). |
| `method` | How calls on the trunk are recognised: `domain` (they arrive at the tenant's own address; the default), `ip` (by the phone system's public IPv4 address `host` and `port`; two trunks of one tenant cannot share an address) or `password` (the phone system registers with a username and a password made for it). |
| `transport` | `udp`, `tcp` or `tls`. Only `tls` is encrypted; the answer says so. Left out: the platform default. |
| `max_calls` | Most calls at once. Left out: the platform default. |
| `caller_id` | The trunk's default caller ID, sent as you typed it. The receiving phone system or carrier may replace it. Empty: each call shows the number it leaves from. |
| `destination_kind` | `network` (the phone network: the country, calling-hours and do-not-call guards apply) or `pbx` (a private phone system: the destination is free text, sent as written, and those three guards do not apply). Credit, limits, call records and the keypad apply to both. |
| `destination_format` | How a dialled phone number is written: `as_given`, `plus` (with `+`), `no_plus` (without `+`) or `national` (the country code in `national_code` replaced by `0`). `destination_prefix` goes in front of every destination. |
| `unassigned_action` | What a caller hears on a number nobody is assigned to: `busy` (the default) or `message` (with `unassigned_message`). Never silence. |

Every field has a default chosen for you; the platform defaults are settings an administrator can change. A trunk can be
switched off (`enabled: false`) and changed later with `PATCH /v1/phone-trunks/{id}`; how it is recognised never changes
(make another trunk). A trunk is removed with `DELETE`, once none of its numbers is assigned.

A `password` trunk's answer holds the `username` and the `password` **once**. Only a fingerprint of the password is kept:
if it is lost, make a new one with `POST /v1/phone-trunks/{id}/rotate-credentials`.

## What to enter in your phone system

Every trunk's answer carries a complete `connection` block, whatever its `method`:

| Field | Meaning |
|---|---|
| `host`, `port`, `transport` | Your tenant's own address: **send your calls to it** (`domain` and `ip` trunks) or **register at it** (`password` trunks). The port depends on the transport: read it, never assume 5060. `host` is empty until the phone network has been set up for your tenant. |
| `username` | The login (`password` trunks). The password is shown once, when the trunk is made or replaced. |
| `source_address` | The address we expect your calls to come from (`ip` trunks), as you entered it. |
| `technical_prefix` | Eight digits to dial **in front of every number** (`ip` trunks). It tells your calls apart from other tenants' behind the same provider address, so keep it private. `shared_source_address` is true when another account receives calls from the same address: the prefix is then the only thing that separates you. |
| `inbound_number_format` | How the number must be dialled to us: international form, with or without a leading `+`. |
| `dial_format` | The way we dial numbers to you: your `destination_format` and `destination_prefix`, with an `example`. |
| `our_signalling_addresses`, `our_media_ranges` | The addresses our calls and call audio come from: allow them in your phone system's firewall. Empty when none is published. |
| `encrypted`, `note` | Only `tls` is encrypted. |

### Status

A trunk's `status` says whether it can carry calls now:

- `pending`: not set up in the phone network yet, or changed since. `status_reason` says what it is waiting for.
- `ready`: the phone network holds exactly this configuration.
- `error`: something failed; `status_reason` says what in plain words and the trunk is tried again, except where it asks you to act (for example **replace the password** of a `password` trunk whose password was never sent).
- `off`: you switched it off.

Making or changing a trunk sets it up in the phone network straight away; if that has to wait, the trunk shows `pending` and is tried again. A new password is sent to the phone network in the same call that makes it (if the phone network is not available, creating a `password` trunk answers 503 `TRUNKS_NOT_AVAILABLE` and keeps nothing): if it cannot be set, `POST /v1/phone-trunks/{id}/rotate-credentials` answers 503 `TRUNK_PASSWORD_NOT_SET`, shows no new password, and the old one keeps working.

## Numbers

A number is **free text**: an extension, a local number or a public number, in any format. It only has to be unique
**inside its trunk**, so the same number may appear on several trunks. Two spellings of one phone number
(`+966 11 506 2590`, `00966115062590`) count as the same number. So do the number in Arabic or other digits, inside a
`tel:` or `sip:` address, and with the trunk `0` after the country code (`+966 011 …`). A national number (`011 …`) is
kept as written.

A number another company of your organization already has can't be given to a second one: assigning or changing it
answers `409 NUMBER_OF_ANOTHER_COMPANY`. To move a number, assign it to the other company in one step. If yours is a
different number, write it with its country code. Numbers that two companies already share keep working, and extensions
(fewer than 7 digits) belong to their own phone system.

A trunk holds up to 50,000 numbers (the platform can set another limit); beyond it, adding answers
`409 TRUNK_NUMBER_LIMIT`. Add large lists in several requests. A change is set up in the phone network only
for the numbers and companies it concerns.

```bash
curl -X POST https://api.aurateam.ai/v1/phone-trunks/$TRUNK/numbers \
  -H "Authorization: Bearer $AURATEAM_KEY" -H "Content-Type: application/json" \
  -d '{"numbers": "966115062590\n966115062591\n1001, 1002", "label": "Riyadh office"}'
```

Paste a block (one number per line, or separated by commas) or send a list. The answer lists what was `added`, what
already existed (`existing`) and what could not be used (`problems`, with the reason); nothing is dropped silently. A
number can carry its own `caller_id`, a `label`, and be switched off: change one with
`PATCH /v1/phone-trunks/{trunk_id}/numbers/{number_id}` (`number`, `label`, `caller_id`, `enabled`; the add request takes only
`numbers` and `label`), and remove it with `DELETE` on the same address. On a `custom` trunk the caller ID is: the number's
own, else the trunk's default, else the number itself.

`GET /v1/phone-numbers` lists every number of the tenant (filter by `trunk_id`, `company_id` or `unassigned=true`). Every
number carries `routing`: `{"state": "routed" | "not_routed", "reason": ..., "message": ...}`, whether a call to it reaches
its agent now. The `reason` of a number that is not routed is one of `trunk_off`, `trunk_not_ready` (the connection is not
ready yet), `number_off`, `not_assigned`, `no_agent`, `not_allotted` (the trunk is on a carrier connection shared with other accounts, so a number works only after the platform has allotted it to your account: typing a number does not claim it; a trunk with `shared_carrier: false` needs no allotment: an `ip` or `password` trunk, or one the platform has marked as your own phone system), `network_rules_pending` (the phone network is still being set up for the number) or `network_rules_failed` (the phone network could not be set up for
the number yet; it is tried again by itself).

## Assign a number to a company and an agent

```bash
curl -X PUT https://api.aurateam.ai/v1/phone-numbers/$NUMBER/assignment \
  -H "Authorization: Bearer $AURATEAM_KEY" -H "Content-Type: application/json" \
  -d '{"company_id": "<company id>", "agent_id": "<agent id>"}'
```

- The agent must belong to that company (otherwise 404). `GET /v1/phone-numbers/agents?company_id=...` lists the agents
  a number may be given to, with their ids and names only.
- `agent_id` may stay empty: the number then belongs to the company without an agent yet.
- Moving a number to another company, or unassigning it (`"company_id": null`), clears its agent and, if it was, the
  company's default outbound number. A number that is assigned cannot be deleted.
- A number with `"caller_id_exception": true` still shows another company's number when it calls. Moving or unassigning it
  ends that exception, and giving it back to the same company is refused (`409 CALLER_ID_OF_ANOTHER_COMPANY`) until its
  caller ID is changed.

### Outbound calls: the number decides the route

An outbound call always leaves from one of the company's assigned numbers, and that number's trunk is the route. The number is chosen in this order:

1. the number the request names as `caller_id` (it must be assigned to the company; any spelling of it works);
2. otherwise the agent's own first number;
3. otherwise the company's **default outbound number**;
4. otherwise the call is refused with `NO_CALLING_NUMBER` (422).

A company with no assigned number keeps the earlier behaviour (its registered caller IDs and the platform's carrier). A company that has numbers may still name one of its older registered caller IDs until the date in `voice.outbound_legacy_caller_ids_until` (a platform setting, 2027-01-07 by default); after that only its assigned numbers can be used (`OUTBOUND_CALLER_ID_NOT_ALLOWED`).

**A number must be routed, and allotted when the route is shared.** On a route several tenants share, the platform allots a number to your organization before it can be a caller ID (otherwise 422 `NUMBER_NOT_ALLOTTED`: ask support; a route that only your tenant uses needs no allotment). On a shared route the caller ID that is actually sent must be allotted too, so a caller ID override on a number or trunk must itself be one of your allotted numbers. A `pbx` trunk can only call out through a route marked private to your organization (otherwise 422 `OUTBOUND_PBX_NOT_ALLOWED`), and the trunk needs a route to the phone network (otherwise 503 `OUTBOUND_NOT_AVAILABLE`: ask support). A trunk with no route never sends calls through anyone else's connection. A caller ID longer than 32 characters is refused (`OUTBOUND_CALLER_ID_TOO_LONG`).

**Caller ID.** The call shows **the number it leaves from**, written the way the trunk wants it on your own phone system (`destination_format`: `no_plus` sends it without `+`, `plus` with `+`, `national` with `0` in place of the country code). A trunk's `caller_id` is never applied to every number: it is only an optional override for a trunk that needs one (for example a private phone system), and a number's own `caller_id` wins over it. Carriers that check the caller ID would otherwise reject the call.

**On the platform's shared carriers** `destination_format`, `destination_prefix` and `national_code` cannot be set or changed (422); a prefix can be removed. A trunk keeps the style it already has, unless the platform has its own for that carrier. These fields are yours to set on your own phone system or carrier.

**Destination.** On your own phone system or carrier the dialled number is written with the trunk's `destination_format` and `destination_prefix`. On a `network` trunk the country, calling-hours and do-not-call guards apply; on a `pbx` trunk the destination may hold only digits, `+`, `*` and `#` (up to 40), is sent as written, and those three guards do not apply. Credit, limits, call records and the keypad apply to both.

Choose the default outbound number:

```bash
curl -X PUT https://api.aurateam.ai/v1/phone-numbers/companies/$COMPANY/default-outbound \
  -H "Authorization: Bearer $AURATEAM_KEY" -H "Content-Type: application/json" \
  -d '{"number_id": "<number id>"}'
```

It must be one of that company's own numbers (404 otherwise) and enabled (409 `NUMBER_DISABLED`); `null` clears it.

### Is calling out ready?

When the platform allots you a number and names your company, the number is put on a trunk called `Platform numbers`, assigned to the company and, if the company has none, made its default outbound number. The connection to the carrier is then set up by itself, normally within a minute. There is nothing else to configure; the agent that calls still needs outbound calls switched on.

This read is the company's own: use that company's API key.

```bash
curl https://api.aurateam.ai/v1/voice/phone-readiness -H "Authorization: Bearer $COMPANY_KEY"
```

The answer lists the company's numbers with `ready`, and for what is missing a `reason`, a `message` and `who` has to act (`organization_admin` or `platform_operator`):

| `reason` | Meaning | Who |
|---|---|---|
| `NO_NUMBER` | The company has no number. Add an allotted one with `POST /v1/phone-numbers` ([add an ExaCall number](#add-an-exacall-number-one-request)), or your own; if none is free, ask the platform operator for one | organization administrator |
| `OUTBOUND_OFF` | Outbound calls are off on the platform | platform operator |
| `NUMBER_OFF`, `TRUNK_OFF` | The number or its trunk is switched off | organization administrator |
| `NO_ROUTE`, `NOT_ALLOTTED` | The number has no way out, or is not allotted for calling out | platform operator |
| `NOT_SET_UP_YET` | The connection is being set up | happens by itself |
| `PHONE_PROVIDER_CALLS_OUT_OFF` | Calling out is switched off for the connection at the phone provider; giving a number to an agent switches it on | you |
| `PHONE_PROVIDER_ROUTE_MISSING` | The phone network has no route to the phone provider yet | the platform operator |
| `SETUP_FAILED` | Setting it up failed; the operator is alerted | platform operator |

`ready: null` is a number whose connection you manage yourself (your own phone system). If the platform takes a number back, calls from it stop at once.

## Receiving calls on a number

When someone dials a number saved on one of your trunks, the call is answered by the agent the number is assigned to. There is
nothing to set up beyond the steps above: assigning, unassigning, switching off or deleting a number takes effect on the next
call.

| The number is... | The caller hears |
|---|---|
| assigned to a company **and** an agent, switched on, on a trunk that is ready | the agent |
| saved, but not assigned to a company or an agent, or switched off | the trunk's `unassigned_action`: busy, or your spoken `unassigned_message` |
| not saved on any trunk of yours, or the trunk is switched off | the call is refused |

The number can be dialled in any form: `966115062590`, `+966115062590`, `00966115062590`, or the national form `0115062590` (the
trunk's `national_code` says which country code it is). An `ip` trunk's phone system dials the **technical prefix** shown in its
connection details first. A number of one tenant never reaches another tenant, even when both saved the same digits.

Your carrier must send the calls for the number to the address in the trunk's connection details (`host`). To move a number you
already receive through a company's own address, assign it here, point the carrier at the new address, test a call, then delete
the old voice address.

Only numbers made of digits can be dialled in from the phone network; an extension written with letters is for outbound
use and for your own phone system.

## A company's numbers

A company reads the numbers assigned to it with `GET /v1/voice/numbers` (with its own API key): the number, its label, the trunk's name, the agent
it is given to, whether it is the default outbound number and the caller ID it shows. It cannot add, change or claim one.
Ask your tenant administrator.

## Who can do what

| | Tenant administrator | Company |
|---|---|---|
| Trunks and their numbers | create, change, delete | none (403) |
| Assign a number, choose the default outbound number | yes | none |
| See numbers | all of the tenant's | its own, read only |

Another tenant's trunks and numbers are never visible (404).

## Errors

| Code | When |
|---|---|
| `TRUNK_NAME_IN_USE` (409) | The name is taken in your tenant. |
| `TRUNK_ADDRESS_IN_USE` (409) | Another `ip` trunk already receives calls from that address. |
| `TRUNK_LIMIT`, `TRUNK_NUMBER_LIMIT` (409) | The tenant's trunk limit, or a trunk's number limit, is reached (platform settings). |
| `TOO_MANY_NUMBERS` (422) | A pasted list is longer than the platform allows at once. |
| `NUMBER_ASSIGNED`, `TRUNK_HAS_ASSIGNED_NUMBERS` (409) | Unassign first. |
| `NO_CALLING_NUMBER` (422) | An outbound call named no number, the agent has none and the company has no default outbound number. |
| `NUMBER_DISABLED` (409) | A disabled number cannot be a company's default outbound number. |
| `NUMBER_NOT_ALLOTTED` (422) | The number is not allotted to your organization for calling out. |
| `NUMBER_OF_ANOTHER_COMPANY` (409) | Another of your companies has the number. |
| `TRUNK_HAS_NO_PASSWORD` (409) | Only a `password` trunk has a password to replace. |

Studio shows the same screens under **Phone connections**: trunks with their numbers, bulk paste, labels, on and off,
caller IDs, assignment to a company and an agent, and each company's default outbound number.
