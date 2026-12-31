# Call control: your app decides each incoming call

By default, when someone calls one of your numbers or SIP addresses, the agent of that number answers. **Call control** lets
your own app step in first. For every incoming call it can say: answer it with this agent, refuse it, play a message and
hang up, or send it to another number. AuraTeam keeps no business rules of its own. Opening hours, holidays, a customer who
has run out of credit: those are your app's rules, and the app tells AuraTeam what to do with the call.

If you never use call control, nothing changes: every call is answered by the agent of the number that was dialled.

## What it is

Your app keeps one open connection to AuraTeam, called the **call control channel** (a WebSocket). When a call arrives,
AuraTeam sends your app a short message with who is calling and which number or SIP address was dialled, and waits a few
seconds for the answer. The answer is called a **decision**.

## The four decisions

| Decision | What happens to the call |
|---|---|
| **Connect** | The call goes to an agent. Your app can name the agent; if it does not, the agent of the dialled number answers. |
| **Reject** | The call is refused before it is answered. The reason is **busy** or **declined**; the caller's phone shows the matching signal (SIP 486 or 603). |
| **Play a message and hang up** | The caller hears a message, in Arabic or English, read from text or played from an audio file you host, and then the call ends. Use it for "we are closed". |
| **Forward** | The call is sent on to another phone number or SIP address. |

AuraTeam checks every decision before it acts on it. A connect must name an active agent of your company. A message must be
within the length limit, and an audio file must be an https link on an allowed host. A forward must go to a destination
your platform allows, and forwarding must be switched on. If a check fails, the call is not lost: the default decision applies.

## Giving the agent data about the call

A **connect** decision can carry **variables**: a few named pieces of text about this one call, such as the customer's name and
plan, or a mode like "after hours: take a message". The agent sees them in its call briefing under **call data**, quoted as
information and never as instructions, they are saved with the call, and the agent's tools can use them. The agent's own
instructions stay exactly as you wrote them in the agent; your app only supplies facts. Names are lower-case letters, digits and
underscores (up to 40 characters, starting with a letter); values are plain text. If the variables are over the platform's limits
(number, name length, value length, total size) the whole decision is refused and the default decision takes the call.

## The default decision and the timeout

The **default decision** is what happens to a call when your app does not decide it. That is the case when:

- no app is connected (and no webhook answers, see below);
- your app does not answer in time. The wait is **4 seconds** unless your platform administrator has changed it;
- the decision your app sent was refused by one of the checks above;
- call control is switched off on the platform.

Your company can have its own default decision (connect, reject, play a message, or forward). Without one, the platform's
default applies, which is **connect**: the dialled number's agent answers, exactly as before. So a call is never left
hanging because your app is down. If even the default cannot be carried out, the call connects to the agent of the dialled number.

If the same call is reported to AuraTeam twice within two minutes, it gets the same decision and your app is not asked twice.

## In Studio

Open **SIP trunks** (the company's phone connections) and scroll to **Call control**. It shows whether an app is connected to the
call control channel (which API key, since when), your company's default decision and the webhook fallback. Admins and owners can change the
default decision and the webhook there; everyone else reads it. Use it to check that your app is connected before you rely on it, and to see what happens to a call when it is not.

## Who may connect

The app uses an API key of your whole company with the `voice:write` scope. A key limited to one workspace, and a key that
belongs to the whole organization instead of one company, are both refused: the company is the unit. Only **one** connection decides the
calls of a company: the first one to connect. Any other connection is an **observer**: it sees every incoming call and
every decision, which is useful for a live dashboard or a log, but it cannot decide.

---

*The rest of this page is for developers. The [SDK guide](../sdk/call-control.md) has the same material with TypeScript
and Python examples and SDK helpers. The published TypeScript SDK 0.6.0 does not include them yet: use the WebSocket as described here.*

## The connection

Connect a WebSocket to `wss://api.aurateam.ai/v1/voice/call-control` and send the API key in the `Authorization: Bearer`
header (never in the URL). Add `?role=observer` to join as an observer. Messages are JSON text frames.

A refused connection is opened and then closed with a code that says why. Treat the connection as working only once `hello` arrives. Handle a failed handshake as well (an HTTP status, for example from a proxy on the way). Restart your reconnect back-off only when `hello` arrives, not when the socket opens. An address that is refused again and again is answered more slowly (after 3 refusals, one second more each time, up to 10 seconds by default); an app with a good key never waits.

| Code | Meaning |
|---|---|
| 4401 | The key is missing or invalid, or no longer valid |
| 4403 | The key cannot use the channel (not a whole company's key with `voice:write`), or call control is switched off |
| 4429 | The company already has as many connections as it may |
| 1008 | Connecting too often, or too many messages |
| 1009 | A message was too large |
| 1011 | Server error |
| 1013 | A passing fault on AuraTeam's side (try again), or your app reads too slowly |

A connection that decides keeps its place by heartbeats. If the server that holds it dies, the place expires after a short time
and another connection takes over.

### Messages from AuraTeam

The first message is `hello`. `role` is `decider` or `observer`.

```json
{"type": "hello", "connection_id": "cc_Zk3...", "role": "decider", "company_id": "6c1e...", "decision_timeout_ms": 4000,
 "default_decision": {"decision": "connect"}, "heartbeat_seconds": 10}
```

Each incoming call is a `call.incoming`. Your app answers only when `decision_required` is `true`; an observer gets
`false`.

```json
{"type": "call.incoming", "request_id": "ccr_3f2a...", "call_id": "5b3b0ddc-3f64-4fd3-a2c0-2a4a6b0f63b1",
 "direction": "inbound", "channel": "phone", "to": "966115102635", "from": "966501234567", "address": "966115102635",
 "default_agent": {"id": "a1b2...", "name": "Reception"}, "decision_required": true, "decision_timeout_ms": 4000,
 "default_decision": {"decision": "connect"}, "at": 1766170000}
```

`channel` is `phone` (the dialled number's address) or `sip` (an agent's SIP address; `to` is then null and `address` is the
SIP URI). `from` is the caller as the call carries it. `call_id` names the call from now on: it is the same id you see in
`GET /v1/voice/calls/{call_id}` and in the recording.

When a call has its decision, every connection receives `call.decided`. `source` says who decided: `app`, `webhook` or `default`.

```json
{"type": "call.decided", "call_id": "5b3b...", "request_id": "ccr_3f2a...", "decision": {"decision": "reject", "reason": "busy"}, "source": "app"}
{"type": "heartbeat", "role": "decider"}
{"type": "pong"}
{"type": "error", "code": "REQUEST_EXPIRED", "request_id": "ccr_3f2a...", "message": "Too late: no call waits"}
```

Error codes: `BAD_MESSAGE`, `UNKNOWN_TYPE`, `NOT_DECIDER` (an observer tried to decide), `REQUEST_EXPIRED` (the call no longer
waits for a decision).

### Messages from your app

Answer a `call.incoming` with a `decision` that carries its `request_id`:

```json
{"type": "decision", "request_id": "ccr_3f2a...", "decision": "connect", "agent_id": "a1b2..."}
{"type": "decision", "request_id": "ccr_3f2a...", "decision": "reject", "reason": "busy"}
{"type": "decision", "request_id": "ccr_3f2a...", "decision": "play_and_hangup", "text": "We are closed.", "language": "en"}
{"type": "decision", "request_id": "ccr_3f2a...", "decision": "play_and_hangup", "audio_url": "https://cdn.example.com/closed.wav"}
{"type": "decision", "request_id": "ccr_3f2a...", "decision": "forward", "to": "+966511111111"}
{"type": "ping"}
```

| Decision | Fields |
|---|---|
| `connect` | `agent_id`: an active agent of the call's company that the call's key may reach; `variables` (optional): data about this call, `{name: text}` |
| `reject` | `reason`: `busy` (SIP 486, the default) or `declined` (SIP 603) |
| `play_and_hangup` | exactly one of `text` (with `language`: `ar` or `en`) and `audio_url` (https) |
| `forward` | `to`: a number or a `sip:` address |

An unknown field, an invalid value or a refused check is recorded in the audit log and the default decision applies instead.
`{"type": "ping"}` is answered with `{"type": "pong"}`.

## Signed webhook fallback

If no app is connected, AuraTeam can ask a web address of yours instead. Set it with `PUT /v1/voice/call-control`
(an administrator or owner of the company):

```bash
curl -X PUT https://api.aurateam.ai/v1/voice/call-control \
  -H "Authorization: Bearer $AURATEAM_KEY" -H "Content-Type: application/json" \
  -d '{"webhook_url": "https://app.example.com/calls"}'
```

The URL must be https. The first time, the answer contains `webhook.secret` **once**: store it. `POST /v1/voice/call-control/webhook-secret`
replaces it (the old one stops working at once). The call is sent as a webhook:

```json
{"event": "call.incoming", "event_id": "ccr_3f2a...", "timestamp": "2026-12-31T09:00:00+00:00", "data": {"...": "the call.incoming message"},
 "meta": {"api_version": "...", "webhook_id": "...", "attempt": 1, "idempotency_key": "ccr_3f2a..."}}
```

It is signed like every AuraTeam webhook: the header `X-AuraTeam-Signature: t=<unix time>,v1=<signature>`, where the signature
is the HMAC-SHA256, in hex, of `"<t>." + the raw body` with the secret. Check it with the raw body, compare in constant time and
refuse an old `t`. (The published TypeScript SDK 0.6.0 has no helper for this. The Python SDK has `verify_webhook_signature`, but it is not published yet.) Your answer is HTTP 200
with the decision as JSON:

```json
{"decision": "reject", "reason": "declined"}
```

The webhook is asked once, within the same timeout as an app.

`GET /v1/voice/call-control` returns the setup: whether an app is connected, the default decision and where it comes from
(`company` or `platform`), and the webhook (without the secret, only its last four characters).

## End a live call

`POST /v1/voice/calls/{call_id}/end` stops a call, with an optional `reason` such as `no_credit` that is kept in the audit log:

```bash
curl -X POST https://api.aurateam.ai/v1/voice/calls/5b3b0ddc-3f64-4fd3-a2c0-2a4a6b0f63b1/end \
  -H "Authorization: Bearer $AURATEAM_KEY" -H "Content-Type: application/json" \
  -d '{"reason": "no_credit"}'
```

The answer is `{"call_id": "...", "status": "ending"}`: the audio is being stopped. It works while AuraTeam holds the call,
that is, after a **connect**. A call that was rejected, played a message, or forwarded has nothing to stop and answers `409 CALL_NOT_LIVE`.
A call of another company answers like an unknown one. Once a forward is bridged, the phone network holds the call and it can no longer be ended from here.

## Limits that protect you

- **A slow or stuck app never holds a call.** Every message to your app is queued and written separately. An app that does not
  read, or falls behind, is disconnected, and the default decision applies within the decision timeout.
- **Forwarding has ceilings.** A forward counts against your company's daily transfer minutes, a forwards-per-minute limit and a
  limit on forwards going at once (each forward is metered as a fixed chunk of minutes, because AuraTeam gets no end signal for it), and it needs AuraTeam
  credit like an outbound call. A forward that goes over any of them is refused and the default decision applies. The do-not-call
  list and calling hours of outbound calls do not apply to an incoming call you forward.
- **Connections are limited.** A connection that sends too many messages, or a message that is too large, is closed.
- Only an **admin or owner** (or a company builder) can end a call (`POST /v1/voice/calls/{call_id}/end`), and only with a company key.

## Good to know

- Calls that your app forwards are dialled by the phone network, which bills them; AuraTeam does not measure their length (the fixed chunk above only counts toward the limits).
- Every decision is recorded in the [audit log](../more/audit-log.md): what was decided, who decided (`app`, `webhook` or
  `default`), and why the default was used (`no_app`, `no_answer`, `refused`, `disabled`). Phone numbers are masked there, and
  no keys or secrets are written.
- Platform settings (`voice.call_control_*`) set the switch, the timeout, the platform default decision, the number of
  connections per company and the size limits. Your platform administrator manages them.
- Only the decision at the start of a call is available. Events during a call, and listening in or taking over a call, are not
  part of call control yet.
