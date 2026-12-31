# Outbound calls: start a call from your app

Your app can ask an agent to call someone now: `POST /v1/voice/outbound-calls`. The agent speaks to the person like on any phone call, and the call is billed per second like an inbound one. Campaigns, call lists and multi-step retries are your app's job, on top of this API.

Starting or cancelling a call needs an admin, an owner or a builder (a plain `voice:write` key or a member cannot: a call spends money). Use your company's own API key: the voice routes belong to a company. A person starts calls from Studio, or your app starts them through the API. No agent can start a call by itself, so nobody can talk an agent into calling a number.

## Switch it on

1. The platform operator turns outbound calls on (platform setting `voice.outbound_enabled`, off by default) and has set the carrier (platform settings `voice.outbound_carrier_trunk` and the carrier's address in `voice.carrier_trunk`: AuraTeam then makes the carrier connection on each company's phone network account by itself; without a carrier, outbound calls are unavailable), and, when the carrier does not accept a leading `+` on numbers, how it wants numbers written (platform setting `voice.outbound_number_formats`, per carrier name: `plus`, `prefix`, `national`, and `from` for the caller ID; a carrier not listed gets `+` and the digits), and your company must have its phone network account (see [Phone numbers and SIP](phone-and-sip.md)).
2. An agent must allow it. In Studio, open the agent's **Voice settings** and turn on **This agent can make phone calls** (`config.voice.outbound` = `{"enabled": true}`), then publish if the agent publishes by hand.
3. Your company has a number to call from: a [phone number assigned to it](phone-numbers.md#outbound-calls-the-number-decides-the-route), or a **caller ID** your organization registered for it (below).

In Studio, **Calls > Outbound calls** shows a "Get ready to call" checklist while something is missing. An owner, admin or builder can allow an agent there (where changes go live by publishing, an owner or admin). An organization administrator adds the caller ID from the same checklist. An agent with unpublished changes is never published from that page.

## Start a call

```http
POST /v1/voice/outbound-calls

{"idempotency_key": "order-7781", "agent_id": "…", "to": "+966 50 123 4567", "caller_id": "+966 11 555 0000", "variables": {"customer_name": "Sara"}}
```

| Field | Meaning |
|---|---|
| `agent_id` | The agent that makes the call. |
| `to` | The number, with its country code: `+966501234567`, `00966501234567` or `966501234567`. Spaces and hyphens are ignored; brackets, dots and Arabic digits are refused (422 `OUTBOUND_DESTINATION_INVALID`), and a local form such as `0501234567` is not dialled. On a [`pbx` trunk](phone-numbers.md#outbound-calls-the-number-decides-the-route) it is sent as written and may be an extension. |
| `caller_id` | The number the person sees. Optional. It must be one of your company's numbers: an [assigned phone number](phone-numbers.md#outbound-calls-the-number-decides-the-route) or a registered caller ID. Left out: the agent's own number, else the company's default. |
| `variables` | `{{variables}}` of this call, like on inbound calls. `secret__…` values never reach the model. |
| `instructions` | Optional: what the agent is told for this call only. See [Instructions for one call](#instructions-for-one-call). |
| `max_call_seconds` | Optional: the longest this one call may last, in seconds (at least 30). See [A maximum length for one call](#a-maximum-length-for-one-call). |
| `expires_at` | Optional: how long the call may wait. See [A call that waits](#a-call-that-waits). |
| `called_person_organizer` | Optional, off: the person called gets their own Organizer on this call. See [The called person's Organizer](#the-called-persons-organizer). |
| `idempotency_key` | A repeat with the same key returns the first call and dials nothing. A call that `failed` without being answered lets go of the key, so you can retry with it, unless its [`rang`](#did-the-phone-ring) is `yes`, or its result is unknown (`unknown_if_dialled`). A canceled call never does: the repeat returns it with `status: canceled` and dials nothing, so a new call needs a new key. The same key with another agent or another number is refused: 409 `IDEMPOTENCY_KEY_REUSED`. |

The answer is the call as it stands, in `data` (`data.id`, `data.status: dialling`), as in every AuraTeam answer. Use `GET /v1/voice/outbound-calls/{id}` (or the list, filtered by `status`, `agent_id` or `source_id`, with `page` and `limit`, 50 by default and at most 200) to follow it, and `POST …/{id}/cancel` to cancel a call that is still ringing or hang up one in progress.

`status`: `queued`, `dialling`, `answered`, `completed`, `not_answered`, `busy`, `failed`, `canceled`, and for a call that may wait `waiting` and `missed` (more can be added: do not fail on a value you do not know). `not_answered` means that no answer reached us; in rare cases a call that was picked up for a moment can show it. When the person answers, the stored call is the same `voice_call` as an inbound one (`call_id` on the record, `direction: outbound`).

A call from a number of a phone provider's account goes out once calling out is switched on for that provider and
one of your company's numbers is routed ([calling out from a phone provider's number](phone-numbers.md#calling-out-from-a-phone-providers-number)).
Until then it is refused with `OUTBOUND_PHONE_LINE_PENDING`, and a waiting or scheduled call from such a number ends
`failed` with the same reason.

A call that was answered but could not run (the voice engine refused or was unavailable) is `failed`, with the reason; you also get `call.failed`. It keeps its idempotency key: the person was rung, so calling again is a new request with a new key.

### The called person's Organizer

A call the agent places normally gets nothing of its [Organizer](../agents/organizer.md): the call goes to somebody else and knows only its task. When your app rings **the person the entries are about**, for example an assistant ringing its owner, ask for their Organizer on that one call:

```json
{"idempotency_key": "brief-42", "agent_id": "…", "to": "+966 50 123 4567", "called_person_organizer": true}
```

On that call "remind me tomorrow at ten" and "what is still open?" work.

- **Whose entries:** those of the called number, under the person or API key that started the call. Never that key's own entries, never another number's. No variable, instruction or model can switch it on or change whose they are.
- **What it needs:** the agent's `organizer` setting on (else 409 `ORGANIZER_OFF`), the permissions `inbox:read` and `inbox:write` besides those of starting a call (else 403), a caller who may speak for an end user, so an organization's API key or an owner or admin, not a builder or a person's own key below admin (403 `ACT_AS_FORBIDDEN`), no `X-AuraTeam-End-User` header (422), and a number with its country code, so not an extension or a short code (422 `OUTBOUND_ORGANIZER_NUMBER`). `POST …/check` says the same without dialling.
- **The agent is told not to read anything out unasked.** This is an instruction to the agent, not a guarantee. It gets no brief on this call, only its Organizer tools and that instruction. On the voice pipeline the opening does not even have the tools; on the other voice engines only the instruction protects the opening.
- **What is said on the call can be remembered.** With automatic learning on, what is said, including what the agent read from the Organizer, can be stored as memory about the called person, and a later incoming call showing that number can be given it. To stop that, switch `organizer_incoming_calls` off: see [what that covers](../agents/organizer.md#what-the-call-leaves-behind).
- **Never on a phone menu** (`callee: ivr`), and not once the call was transferred.
- **What the person may plan:** a `wake` only, so only that is offered to the agent; no `call` and no `remind`. A `wake` needs `agents:run` on the key. The woken run is told that the note is the person's words, not its own instruction.
- **To read the same entries from your app:** take `end_user_id` (`tel:…`) from the call's record, `GET /v1/voice/calls/{call_id}`, and send it as `X-AuraTeam-End-User` to the [Organizer routes](../agents/organizer.md#through-the-api), with the key that started the call.
- **Calls in and calls out keep separate entries, on purpose:** a caller's number can be faked. A call that comes in to AuraTeam's phone service does not see these entries, and these calls do not see its entries.
- **To keep incoming calls without the Organizer at all,** switch [`organizer_incoming_calls`](../agents/organizer.md#incoming-phone-calls) off on the agent.
- **Limits of trust.** AuraTeam cannot hear whether a mailbox or somebody else picked up. The agent is told never to open the Organizer to a mailbox and to stop if somebody else takes the phone, but whoever answers and asks is answered. Keep no secrets in these entries.
- The call shows `called_person_organizer`, in the answer to the request and whenever you read it. A repeat with the same `idempotency_key` returns the first call as it was first asked, so read the field there.
- A [waiting call](#a-call-that-waits) checks the right to ask again before it is dialled. If it was lost, the call still goes out, without the Organizer, its `called_person_organizer` turns `false` and the audit log records it. For a company with its own sign-in, AuraTeam cannot see a change of role there: the role at the time of the request is used.
- Only the API's own calls have it. Schedules, triggers, workflows and the Organizer's `call` actions never do.

### A maximum length for one call

```json
{"idempotency_key": "order-7783", "agent_id": "…", "to": "+966 50 123 4567", "max_call_seconds": 180}
```

Use it when your app decides how long a call may be, for example from your customer's balance.

- **Counted from the answer**, not from the ringing. Keys and sounds during the call do not start the count again.
- Shortly before the limit the agent says a short goodbye that gives no reason, and hangs up. The goodbye is **inside** the limit. It starts about 12 seconds before the length you asked for: the goodbye time, 10 seconds (platform setting `voice.outbound_goodbye_seconds`; half the length on a very short call; 0 = no goodbye), and the 2 seconds below. If it cannot be said in time, the line is cut at the limit. While it plays, what the person says does not stop it. If the agent is already ending the call with its own farewell, that is the goodbye (`ended_by: "agent"`).
- The call ends a little early, 2 seconds (platform setting `voice.outbound_answer_margin_seconds`), so that the phone network never cuts the end of the goodbye.
- It only **lowers** the limits that already apply (the agent's, your company's, the platform's): a larger value changes nothing.
- Under 30 is refused with 422 `OUTBOUND_MAX_CALL_SECONDS_TOO_SHORT`.
- The call shows it as `max_call_seconds`: once dialled, the length that applies (also for a call that asked for none); before that, what you asked for. A [waiting call](#a-call-that-waits) keeps what you asked for.
- A repeat with the same `idempotency_key` returns the first call, whatever length the repeat asks for.
- A call that reaches its longest length ends with `ended_by: "max_duration"`. The goodbye is said on every call you start that reaches its limit, also without this field. The person is told nothing about money or accounts.
- Schedules and triggers cannot set it; their calls follow the agent's and your company's limits.

### A call that waits

Without `expires_at` a call goes out now or is refused. With it, a call that cannot go out right now is stored and dialled as soon as it can:

```json
{"idempotency_key": "reminder-12", "agent_id": "…", "to": "+966 50 123 4567", "expires_at": "2027-01-10T18:00:00+03:00"}
```

- The answer is 201 with `status: waiting` and `wait_reason`, the code a start would have been refused with: outside calling hours, too many calls at once or this minute, the daily cost limit, every line busy, or the phone network or platform briefly unavailable. `OUTBOUND_ALREADY_BEING_PLACED` means another attempt at this call is still under way; the call is tried again.
- When the fault is ours (our phone network access, a setting of ours, or our servers having no room to dial), `wait_reason` is `OUTBOUND_DELAYED_OUR_SIDE`: delayed by a problem on our side, the call goes out once it's solved. We are told. If its time runs out first, the call is `missed` with the reason `OUTBOUND_MISSED_OUR_SIDE`.
- It is tried again about every 30 seconds (platform setting `voice.outbound_wait_retry_seconds`). Your company's limits as they are **then** apply.
- Waiting calls of different companies are dialled at the same time, up to a number the platform sets (`voice.outbound_wait_parallel`); one company's calls go out one after another, so a long queue of one company, or a slow call, does not hold up another. When many are due, those close to their `expires_at` go first, then those that have waited long past their next try, then the rest; within each, companies take turns and the call that expires first goes first. The platform dials fewer at once when it is busy. A call waits its turn when many are due at once, so give `expires_at` some room.
- If `expires_at` passes first it is `missed`, with the last reason. It was never dialled, and its idempotency key stays used: to try again, send a new key.
- What can never work is refused at once, as without `expires_at`. If it becomes true while the call waits (the number is added to the do-not-call list, the agent or your caller ID is removed, the agent is moved to another workspace, the number can no longer be dialled as it was stored, credit runs out, or the phone network refuses the call), the call ends `failed` with that reason and you get `call.failed`. Credit is the exception when [credit is held for calls](../more/credit.md#credit-held-for-outbound-calls): the call keeps waiting until `expires_at`.
- `POST …/{id}/cancel` cancels a waiting call: nothing is ever dialled, and its key stays used. It appears in the call log and you get `call.failed` (`ended_by: canceled`).
- Changing, switching off or deleting the schedule or trigger that made a call cancels it: `status: canceled`, and `reason` says which (`OUTBOUND_SCHEDULE_CHANGED`, `…_SWITCHED_OFF`, `…_DELETED`, or the same with `OUTBOUND_TRIGGER_`). A call that was being dialled at that moment and did not ring ends the same way. One that may have rung keeps its own result, and so does one the phone network refused. A canceled call that was picked up all the same is hung up, with `reason: OUTBOUND_ANSWERED_AFTER_CANCEL` (calls stored earlier hold a sentence there).
- A waiting call that is dialled and then ends with no clear result, or whose time runs out during an attempt, gets no call record at that moment: its `call.failed` or `call.missed` carries `outbound_call_id`, not `call_id`.
- A waiting call is dialled **at most once**. If it is not known whether the phone rang, it is not dialled again.
- Who may place calls is checked when you ask. A waiting call still goes out if that person or key loses the right afterwards; cancel it if it should not.
- `expires_at` needs its UTC offset and may be at most 168 hours ahead (platform setting `voice.outbound_wait_max_hours`), else 422 `OUTBOUND_EXPIRES_AT_INVALID`. The date in the example is only an example: send one of your own, inside that limit.
- There is no start time: the call goes out as soon as it may.

### Instructions for one call

```json
{"idempotency_key": "order-7782", "agent_id": "…", "to": "+966 50 123 4567", "instructions": "Tell {{customer_name}} that the order is ready for pickup until Thursday. Offer delivery if they cannot come.", "variables": {"customer_name": "Sara"}}
```

- The agent gets them **after its own instructions**, under a heading that says they are for this conversation. They replace nothing: the agent's instructions and rules, its tool rights, approvals and the call briefing all stay in force.
- They hold for this call only, in both voice modes and in the agent runs the call hands work to.
- `{{variables}}` work in them, as in the agent's instructions: a value is treated as data, and a `secret__…` value is never put in.
- Only whoever starts the call sets them. The person on the phone cannot set or change them.
- At most 8000 characters (the platform operator can change the limit; `GET /v1/voice/outbound-policy` gives the one in force as `instructions_max_chars`). A longer text is refused with 422 `OUTBOUND_INSTRUCTIONS_TOO_LONG`; nothing is cut.
- Line breaks and tabs are kept; any other control character (a NUL, for example) is refused with 422 `OUTBOUND_INSTRUCTIONS_INVALID`.
- If your agent refuses unknown variables, a `{{name}}` that nothing gives a value is refused with 422 `VARIABLES_MISSING` when you start, and `check` reports it, before anyone is rung. An agent with an initiation webhook is judged only when the call is answered, because the webhook may supply the value.
- A call that we end before your agent speaks, because a variable is refused or the instructions cannot be read, is not charged.
- They are stored encrypted until the call starts and appear as `instructions` on the stored voice call (`GET /v1/voice/calls/{id}`), as you wrote them. They are not sent in call events.
- A repeat with the same `idempotency_key` returns the first call, whatever `instructions` the repeat carries.
- If they cannot be read when the person answers, the call is ended and its `reason` says so.

The variable `purpose` is something else: one short line in the call briefing, treated as data.

### When the result is unknown

Sometimes the phone network gives no clear answer (for example it takes too long), and the phone may or may not ring. The start then answers 502 `OUTBOUND_RESULT_UNKNOWN`, with the call's id in `data.id` so you can look it up. The call is stored with `status: failed` and `reason: unknown_if_dialled`. If the phone network reports on it later, the record is corrected: a person who picks up reaches your agent, and the call and its cost are stored. Until the time to answer has passed, it counts towards your limits.

- Repeating the request with the same `idempotency_key` returns that call (201) and dials nothing.
- To call again, decide that a second ring is acceptable and use a new key. Without a key, any repeat is a new call, so send one with every start.

`OUTBOUND_LINE_BUSY` (503) on a start means every line that carries your company's outgoing calls was in use: nothing was dialled and nothing is held, so try again shortly.

`OUTBOUND_BUSY` (503) on a start means the service as a whole is full: nothing was dialled and nothing is held, so try again shortly ([When the service is busy](../limits.md#when-the-service-is-busy)). A call with `expires_at` waits instead.

`OUTBOUND_PROVIDER_ERROR` on a start means the call was not placed: you can retry with the same key. A canceled call keeps its key for good: use a new key to call again.

A cancel answers 502 `OUTBOUND_PROVIDER_ERROR` when nothing could hang the call up: **the call may still be running**. Read the call again and cancel it again. A call of unknown result that you cancel is hung up as soon as the phone network names it, and if it is answered. Once the longest time such a call could last has passed, cancelling it answers 200 with the call.

A call the phone network never reports as finished is closed automatically after the longest call time has passed, about an hour later.

### Did the phone ring

Every outbound call has `rang`: `yes`, `no` or `unknown`. The same value is in the call, in the list and in the events `call.failed`, `call.missed` and `call.ended`. `yes` and `no` are given only when we know it; we never read it from the text of a reason.

| What happened | `rang` |
|---|---|
| Somebody or something answered, however the call ended: `completed`, `call was answered, but …`, `OUTBOUND_ANSWERED_AFTER_CANCEL` | `yes` |
| The phone network reported that it was ringing, whatever came after (`busy`, `no_answer`, `failed`, `canceled`, `unknown_if_dialled`) | `yes` |
| A waiting call that ended before it was dialled: `missed`, `canceled`, or `failed` with a refusal code | `no` |
| `the call could not be placed`, `the call was never placed`, or the phone network refused it (`OUTBOUND_PROVIDER_REFUSED`) | `no` |
| Our phone lines were all busy (`OUTBOUND_LINE_BUSY`): **the network's** line, before anything was dialled | `no` |
| The person called is busy (`busy`), with no ringing reported: **their** line | `unknown` |
| `no_answer`, `failed` with the network's text, `unknown_if_dialled`, or canceled after dialling, with no ringing reported | `unknown` |
| A call that is not over yet, unless it was reported ringing or answered | `unknown` |
| A call made before `rang` existed | `unknown` |

A report that arrives late can turn `unknown` into `yes`. Other early signals from the network (such as early media, which can be an announcement) do not make it `yes`.

**`rang` and your idempotency key.** A key is never let go when `rang` is `yes`: it stays held for good, and a new key is the way to call again. A call that rang is also never dialled again by itself: one that would have gone back to waiting ends as `failed` (reason `OUTBOUND_ALREADY_RANG`), or as `missed` if its time had already run out while it waited. An `unknown` call can still let go of its key (for example a `failed` with the network's text): to avoid ringing somebody twice, call again after `unknown` only if a second ring is acceptable.

## The daily cost limit

The limit counts the whole cost of each call, as the call's record shows it: speech, the agent's language model, tools, waiting lines, the analysis after the call and the recording's storage. A call still running counts at the amount it reserved when it started, and a running call is never cut for the limit.

A call that was interrupted, or that was answered and left no record, has a cost that is not fully known: for it the limit adds an estimate per minute to the total the Calls API shows, so the amount counted can be higher than that total. Browser and inbound calls are not part of this limit.

If nothing else recorded a call that was answered or may have rung, the platform adds it to your calls as failed some minutes later, or after the longest time it could have lasted, with `call.failed` and `call.completed` if it is less than a day old. A call that was refused at the start adds nothing: you already had the answer.

## Who the agent thinks it is talking to

The person on the line: the number you called, never whoever started the call. This holds for a call you start in Studio or with your own key, and for one that continues after keys or a sound.

- Memory kept per person is read and saved for the called number, the same as when that number calls you. A number with no memory has none.
- The agent is not told the name or job title of the person who started the call.
- Whoever started the call still counts for permissions, cost and the audit log, and can read that call afterwards.
- Only an API key's `X-AuraTeam-End-User` header is kept: name the person you are calling. A signed-in person's header is replaced by the number.
- To continue the call's conversation in the chat you have to be that person; whoever started the call can read it, and a message from them into it answers 404.
- When the other party has no number, no personal memory is read or saved. The same for a call that shows one of your own caller IDs, for example one transferred from a call you placed.
- Calling a person and being called back by them is the same person when the network writes the number with `+`, `00` or digits only. A national form (`05…`) and short numbers are not matched.
- A test call in the browser is you: it uses your own memory.

## Check before you call

`POST /v1/voice/outbound-calls/check` answers "may this call be made?" and dials nothing. Send the body you would send to start the call. Add `at` (a date and time with its UTC offset) to ask about a later time.

```http
POST /v1/voice/outbound-calls/check

{"agent_id": "…", "to": "+966 50 123 4567", "at": "2026-12-24T23:30:00+03:00", "variables": {"customer_name": "Sara"}}
```

```json
{
  "allowed_now": false,
  "problems": [
    {
      "code": "OUTBOUND_OUTSIDE_HOURS",
      "severity": "waits",
      "message": "Outbound calls are not allowed at this time of day",
      "field": "at",
      "params": null,
      "i18n": {"ar": "لا يُسمح بالمكالمات الصادرة في هذا الوقت من اليوم"}
    }
  ],
  "caller_id": "966115550000",
  "to": "966501234567",
  "trunk_kind": "network"
}
```

The object above is what `data` of the answer holds (it also has `limits`, see [Guards](#guards)). Every problem is listed at once, with the `code` a start would be refused with and the request field it concerns.

| `severity` | Meaning |
|---|---|
| `blocks` | The call cannot be made as given: change the request or the setup (for example a number on the do-not-call list, a caller ID that is not yours, credit used up). |
| `waits` | It could be made later: outside calling hours, too many calls at once or this minute, the daily cost limit, or a part of the platform that is briefly unavailable. |
| `warns` | Only for a time ahead: the limits and credit depend on how things stand then, so what they say today is a warning. |

- `allowed_now` is `true` when nothing blocks the call and nothing makes it wait, at the time you asked about.
- `trunk_kind` is `network` (the phone network) or `pbx` (your own phone system, where the country, calling-hours and do-not-call rules do not apply). It is `null` when no calling number could be chosen.
- `to` and `caller_id` are what would be dialled and shown, or `null` when they could not be worked out.
- `at` judges the calling hours only. Settings, numbers and the do-not-call list are read as they are now. A time less than a minute ahead, or in the past, is treated as now for the limits.
- The check does not contact the phone network, so it cannot tell that the network would refuse the call. `idempotency_key` is only checked for reuse on a different call.
- A check does not promise the call: it is checked again when you start it.

The check needs the same rights as starting a call and is limited per company (platform setting `voice.outbound_checks_per_minute`, 30 by default; then 429), because its answer says whether a number is on your do-not-call list.

## Results arrive as call events

| Event | When |
|---|---|
| `call.started` | The person answered and the agent's call began. |
| `call.ended`, `call.analyzed` | As for any call: duration, cost, analysis. |
| `call.completed` | Once per call, also when it never connected: everything about the call ([webhooks](../calls/webhooks.md#which-call-event-to-use)). Its events carry `outbound_call_id` ([which versions](../calls/webhooks.md#outbound-calls)). |
| `call.failed` | The call never connected. `ended_by` is `no_answer`, `busy`, `failed` or `canceled`; nothing is billed. The call also shows in the call log. A waiting call that ends with no call record has [another shape](../calls/webhooks.md#events-with-no-call_id). |
| `call.planned` | The call was stored to [wait](#a-call-that-waits). There is no `call_id` yet. |
| `call.missed` | A waiting call reached `expires_at` without being dialled. |

## Caller ID: only numbers your company holds

**For your organization's administrators:** AuraTeam does not verify that a number you register is yours; whoever registers a caller ID answers for it, and an organization admin can register any number for any of its companies. Showing a number you do not own is spoofing, so AuraTeam only dials from numbers your **organization registered for your company** (`POST /v1/companies/{company_id}/caller-ids`, an organization admin; a company cannot add its own). `GET /v1/voice/caller-ids` shows your company the list. Anything else is refused with `OUTBOUND_CALLER_ID_NOT_ALLOWED` before anything is dialled. One number can be the company's default.

A company never shows another company's number: a number your organization has assigned to other companies only cannot be registered or set as a caller ID override (409 `CALLER_ID_OF_ANOTHER_COMPANY`), and a call that would show it, because the number moved since, is refused (422 with the same code).

## Guards

Your company sets its own limits. A new company starts with your organization's [starting values](#starting-values-for-all-your-companies), else the platform's, and can call at once; your company's administrator raises or lowers any of them in your company's limits (`PATCH /v1/company/limits/outbound_calls`), and your organization's owner or administrator can do it for any company (`PATCH /v1/companies/{company_id}/limits/outbound_calls`). API keys can read them but not change them. A change counts from the next call, not for one that is running.

`GET /v1/company/limits/outbound_calls` shows what applies, whose value each one is, and what was spent today. `source` is `company` (your company's own), `organization` (the organization's upper bound), `default` (a starting value; with `organization_default: true` it is your organization's, else the platform's) or `none` (no limit). The [check](#check-before-you-call) answers the same `limits`. Send the `version` you read as `expected_version` with a change; if someone saved in the meantime you get 409 `VERSION_CONFLICT` with the newer values. A value of `null` goes back to the starting value: your organization's, else the platform's. When your organization has a starting daily cost limit, `null` brings that limit back, not "no limit".

Your organization may set an upper bound over all its companies (organization setting `voice.outbound_guards`); it is empty unless the organization fills it. It is not a starting value: a company cannot go past it. Premium-rate and satellite numbers are blocked for everyone. Calls you place count only against your own calls at once, not against the calls coming in to your organization. A call lasts as long as the agent's own longest call, or the platform's default when it sets none (10 minutes to start with), and never longer than your company's longest call, or what the call itself [asked for](#a-maximum-length-for-one-call). The phone line can have technical limits of its own: when every line is in use the call is refused with `OUTBOUND_LINE_BUSY`, never as your limit. You are responsible for the calling rules that apply to you, including the hours.

### Starting values for all your companies

An organization with many companies sets their limits in one place, with the organization setting `voice.outbound_starting_limits`. For each limit, a call uses the company's own value, else the organization's starting value, else the platform's. The upper bound `voice.outbound_guards` and the platform's blocked numbers always apply. A change counts from the next call of every company that has no value of its own; nothing is copied to the companies.

```
PATCH /v1/settings/voice/outbound_starting_limits
{"value": {"max_per_minute": 4, "calling_hours": {"timezone": "Asia/Riyadh", "sun": [["10:00", "20:00"]]}}, "merge": true}
```

The names are those of the [limits table](#guards). With `"merge": true` a change names only what it changes and `null` removes a starting value. Without it, `value` replaces all the starting values: a limit you leave out is removed, and `{}` removes them all. Note that `calling_hours` is replaced as a whole, and a day it does not list is closed.

| Who | May |
|---|---|
| Your organization's owner or administrator, signed in | set values that are **not looser than the platform's**: fewer destinations, shorter hours, fewer calls at once or a minute, shorter calls and ringing, more blocked prefixes. Also set a daily cost limit or lower it. |
| The platform operator | set any value, also looser ones (more countries, longer hours, more calls, longer calls, a higher cost limit or none) |
| API keys | read it (an organization's admin key), never change it |

A looser value from an organization answers 403. A value the operator made looser stays only while you leave it as it is: with `"merge": true` change other limits, or include it unchanged when you replace them all. Once you change or remove it, you cannot put it back; ask the operator. Ask the operator to raise or remove a daily cost limit. Calling hours in another time zone than the platform's count as looser. If the platform later tightens its own values, a value of yours that is now looser than the platform's is no longer applied; the platform's applies. A daily cost limit set for the first time counts calls already stored that day, but not calls still running, so the first day can go over by what those cost. A company's own administrator can still set its company's limits as described above.

`/v1/voice/outbound-policy` still works on the same values; an API key may only tighten them there. A looser value now answers 403 and one outside the accepted range 422 (both used to be accepted and ignored): a company administrator signs in and uses `PATCH /v1/company/limits/outbound_calls`.

| Guard | Meaning | Refusal |
|---|---|---|
| `allowed_countries` | Dial prefixes a call may go to (country codes). An empty list allows none. | `OUTBOUND_DESTINATION_REFUSED` |
| `blocked_prefixes` | Prefixes never dialled; they win over the allowed ones. | `OUTBOUND_DESTINATION_REFUSED` |
| `calling_hours` | When people may be called, in the time zone named in it (a window that names none is read in the platform's calling time zone, Asia/Riyadh by default, never UTC; a bad time zone or span is refused on save) (`{"timezone": "Asia/Riyadh", "sun": [["09:00","21:00"]], …}`). Your window and, if the organization sets one, its window must both be open. | `OUTBOUND_OUTSIDE_HOURS` |
| `max_concurrent` | Calls ringing or in progress at once, per company. | `OUTBOUND_CONCURRENCY_LIMIT` (429) |
| `max_per_minute` | Calls started per minute, per company. | 429 rate limit |
| `daily_cost_limit` | The most the company's outbound calls may cost in a day (none unless your organization or the company sets one; 0 = none). A call counts on the day it is dialled (UTC). Each call reserves its longest possible cost when it starts and gives it back when it ends, so a burst of calls cannot overspend. | `OUTBOUND_COST_LIMIT` (429) |
| `max_call_seconds`, `ring_timeout_seconds` | Longest call, and how long the phone rings. | |

**Writing a prefix.** `966`, `+966` and `00966` are the same: `+` and `00` in front are left out when a list is saved, for the platform's, the organization's and a company's lists, and the saved answer shows the value as it is used. Lists saved earlier with `00` are read the same way. An entry with no digits left (`00`, `+`) is refused; in the platform's lists, so is one with anything but digits, spaces, dashes and that `+`.

Also checked: the number must be a phone number (`OUTBOUND_DESTINATION_INVALID`), AuraTeam credit must not be used up (`CREDIT_EXHAUSTED`), and the number must not be on your **do-not-call list**.

## Do-not-call list

Numbers are compared written one way: the trunk `0` after the country code is dropped, so `+966501234567` and `+9660501234567` are one entry. When your organization adds a number your company had already listed, it becomes the organization's and the company cannot remove it.

`GET/POST /v1/voice/do-not-call` (up to 1000 numbers a request) and `DELETE /v1/voice/do-not-call/{id}`. Your organization can supply numbers for a company (`POST /v1/companies/{company_id}/do-not-call`); the company cannot remove those (`DO_NOT_CALL_TENANT`). A listed number is refused with `OUTBOUND_DO_NOT_CALL`.

## Keypad, sounds and phone menus

An outbound call has the keypad and sounds like an inbound one (over the call's audio stream; see [Call actions](call-actions.md)). To have the agent navigate a company's phone menu, see [Calling a phone menu](phone-menus.md).

## Answering-machine detection

Not available: AuraTeam does not detect answering machines on outbound calls. The agent hears whatever answers. The agent is given a rule for voicemail: by default it ends the call without a message, or it leaves your message once ([call briefing](call-briefing.md#turn-items-off-or-reword-them), `voicemail`).
