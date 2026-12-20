# Call control: decide each incoming call from your app

Your app decides what happens to every phone or SIP call that reaches your company: connect it to an agent, refuse it, play
a message and hang up, or forward it. AuraTeam holds no business rules (opening hours, holidays, credit); your code does.
What the channel is and how it looks to a non-developer is in the [user guide](../voice/call-control.md); the wire
format is described there too. This page is the SDK side, in TypeScript and Python.

The app opens one WebSocket to `WS /v1/voice/call-control`. For each incoming call the platform sends a `call.incoming`
message and waits (4 seconds by default) for a `decision`. No answer, or an answer it refuses, means the **default
decision** applies; with no app connected the call behaves as it always did (the dialled number's agent answers).

## Install

| | Install | Notes |
|---|---|---|
| TypeScript | `npm install @aurateam.ai/sdk ws` | `ws` is an **optional** peer dependency: the global `WebSocket` cannot set the `Authorization` header, so the channel uses `ws`. You can pass your own implementation with the `WebSocket` option. |
| Python | `pip install "aurateam-sdk[call-control]"` | The extra installs `websockets` (14 or later), imported only when the channel connects. Without it you get an error that names the extra. |

Importing the SDK opens no connection and no socket. The webhook helpers below need neither package.

The key is sent as `Authorization: Bearer` on the upgrade request, never in the URL. It must belong to a whole company (a
company key; a key limited to a workspace is refused) and have the `voice:write` scope; a tenant-wide key is refused (close code 4403).

## Connect and decide

**TypeScript**

```typescript
import { AuraTeam, CallControl, Decision, type IncomingCall } from "@aurateam.ai/sdk";

const aurateam = new AuraTeam(); // AURATEAM_API_KEY, AURATEAM_BASE_URL

const channel = CallControl.fromClient(aurateam, {
  onIncoming: async (call: IncomingCall) => {
    console.log(call.call_id, call.channel, call.from, "->", call.to ?? call.address);
    return Decision.connect(); // the dialled number's agent
  },
  onError: (error) => console.warn("call control:", error.message),
});

await channel.connect(); // resolves after the platform's hello
await channel.waitClosed(); // runs until you call channel.close()
```

**Python**

```python
import asyncio

from aurateam_sdk import AsyncAuraTeam
from aurateam_sdk.call_control import CallControl, Decision


async def on_incoming(call):
    print(call.call_id, call.channel, call.from_, "->", call.to or call.address)
    return Decision.connect()  # the dialled number's agent


async def main():
    aurateam = AsyncAuraTeam()  # AURATEAM_API_KEY, AURATEAM_BASE_URL
    async with CallControl.from_client(aurateam, on_incoming=on_incoming) as channel:
        await channel.wait_closed()  # runs until you cancel or call channel.close()


asyncio.run(main())
```

`onIncoming` / `on_incoming` is called for every `call.incoming` that has `decision_required: true` (it may be sync or
async), and its return value is sent as `{"type": "decision", "request_id": ..., "decision": ...}`. Return nothing (`undefined`,
`None`) to send no decision and let the default apply. Calls are handled concurrently: a slow handler never blocks the
connection or the next call, but answer inside `decision_timeout_ms` (the `call` carries it), or the platform has already
moved on and answers your late decision with `REQUEST_EXPIRED`.

Without a ready-made client, give the key and the base URL directly: `new CallControl({ apiKey, baseUrl, onIncoming })`
and `CallControl(api_key=..., base_url=..., on_incoming=...)`. The `wss://` URL is derived from the base URL (`callControlUrl`
/ `call_control_url`).

A handler that throws, or returns something that is not a decision, **never crashes the connection**: the error goes to
`onError` / `on_error` (as `CallControlHandlerError`, with the call and the original error) and the platform's default
decision applies to that call.

### The call

`call` has the fields of the `call.incoming` message with their wire names: `request_id`, `call_id`, `channel` (`phone` or
`sip`), `direction`, `to`, `address`, `default_agent` (`{id, name}`), `decision_required`, `decision_timeout_ms`,
`default_decision`, `at`, and the caller: `call.from` in TypeScript, `call.from_` in Python (`from` is a Python keyword).

### The four decisions

| Helper (TypeScript / Python) | Sends |
|---|---|
| `Decision.connect(agentId?, variables?)` / `Decision.connect(agent_id=None, variables=None)` | `{"decision": "connect", "agent_id": ..., "variables": {...}}`; without an agent, the dialled number's agent answers. `variables` is per-call data (text values), shown to the agent as quoted call data, never as instructions; over the platform's limits the decision is refused and the default applies |
| `Decision.reject("busy" \| "declined")` / `Decision.reject("busy")` | SIP 486 (`busy`, the default) or 603 (`declined`) |
| `Decision.playAndHangup({ text, language })` or `({ audioUrl })` / `Decision.play_and_hangup(text=..., language=...)` or `(audio_url=...)` | plays a message (`language` is `ar` or `en`), then hangs up; exactly one of text and audio URL |
| `Decision.forward(to)` / `Decision.forward(to)` | forwards to a number or a `sip:` address |

The helpers check their arguments (a wrong `reason`, both a text and an audio URL) and throw `TypeError` / `ValueError`
before anything is sent. The platform checks the rest (the agent is active and in this company, the forward destination is
allowed, the audio URL is an allowed https host); a refused decision is audited and the default decision applies.

### Examples

Refuse a call when the customer has no credit (`hasCredit` is yours: your own database or billing system):

```typescript
const channel = CallControl.fromClient(aurateam, {
  onIncoming: async (call) => {
    if (call.from && !(await hasCredit(call.from))) return Decision.reject("declined");
    return Decision.connect();
  },
});
```

```python
async def on_incoming(call):
    if call.from_ and not await has_credit(call.from_):
        return Decision.reject("declined")
    return Decision.connect()
```

Play a message after hours (here Riyadh time, Sunday to Thursday, 9 to 17):

```typescript
function isOpen(now = new Date()): boolean {
  const parts = new Intl.DateTimeFormat("en-US", { timeZone: "Asia/Riyadh", weekday: "short", hour: "numeric", hour12: false })
    .formatToParts(now);
  const weekday = parts.find((p) => p.type === "weekday")!.value;
  const hour = Number(parts.find((p) => p.type === "hour")!.value) % 24;
  return !["Fri", "Sat"].includes(weekday) && hour >= 9 && hour < 17;
}

const channel = CallControl.fromClient(aurateam, {
  onIncoming: () =>
    isOpen()
      ? Decision.connect()
      : Decision.playAndHangup({ text: "نحن مغلقون الآن. اتصل بنا من الأحد إلى الخميس من التاسعة إلى الخامسة.", language: "ar" }),
});
```

```python
from datetime import datetime
from zoneinfo import ZoneInfo


def is_open(now=None):
    now = now or datetime.now(ZoneInfo("Asia/Riyadh"))
    return now.weekday() not in (4, 5) and 9 <= now.hour < 17  # Friday and Saturday are closed


async def on_incoming(call):
    if is_open():
        return Decision.connect()
    return Decision.play_and_hangup(
        text="We are closed. Please call back Sunday to Thursday, 9 to 17.", language="en"
    )
```

Forward to a number (the forward destination rules of your platform apply; `966500000000` is a placeholder):

```typescript
onIncoming: () => Decision.forward("+966500000000"),
```

```python
async def on_incoming(call):
    return Decision.forward("+966500000000")
```

Choose the agent yourself, for example by who is calling:

```typescript
const SALES_AGENT = "<agent id>";
const SUPPORT_AGENT = "<agent id>";

onIncoming: async (call) => ((await isCustomer(call.from)) ? Decision.connect(SUPPORT_AGENT) : Decision.connect(SALES_AGENT)),
```

```python
SALES_AGENT = "<agent id>"
SUPPORT_AGENT = "<agent id>"


async def on_incoming(call):
    return Decision.connect(SUPPORT_AGENT if await is_customer(call.from_) else SALES_AGENT)
```

## Observers, pings, reconnects

- **Observer.** `observer: true` / `observer=True` joins with `?role=observer`. An observer receives `call.incoming` (with
  `decision_required: false`) and `call.decided`, never decides, and its `onIncoming` is not called. Use it for a dashboard
  or a log. Only one connection per company decides: the first to connect; the others are observers whatever they ask for
  (the `hello` message's `role` tells you which you are: `channel.hello.role`).
- **Events.** `onHello`, `onDecided` (every call's final decision and its `source`: `app`, `webhook` or `default`),
  `onMessage` (every parsed message, heartbeats and pongs included), `onClose` (the close code), `onError` / `on_error`.
  In Python all callbacks may be sync or async.
- **Ping.** `channel.ping()` sends `{"type": "ping"}`; the platform answers `{"type": "pong"}`, which `onMessage` sees.
- **Reconnect.** On by default: when an open connection drops, the channel reconnects with backoff (1 second, doubling, at
  most 30 seconds, 20% jitter; the count restarts after each successful connection). Configure it with
  `reconnect: { minDelayMs, maxDelayMs, factor, jitter, maxAttempts }` / `reconnect=ReconnectPolicy(min_delay=..., max_delay=...,
  factor=..., jitter=..., max_attempts=...)`, or switch it off with `reconnect: false` / `reconnect=False`; then a dropped
  connection ends the channel. Two cases are never retried: the **first** connection (`connect()` fails at once with
  `CallControlError`, so a wrong key or URL shows immediately) and a key the platform refuses (close codes 4401 and 4403).
  While the connection is down the platform's default decision answers the calls.
- **Close.** `channel.close()` (`await channel.close()` in Python) closes the connection and stops reconnecting. `waitClosed()` /
  `wait_closed()` returns when the channel has ended and throws if it ended because of a failure (a refused key, reconnect
  given up).

Other close codes: 4429 (too many connections for the company) and 1009 (message too large) are retried like any drop.

## Signed webhook fallback

When no app is connected, the platform can POST the same `call.incoming` event to a URL you set, and use the HTTP answer as
the decision. Set it once with the SDK:

```typescript
const state = await aurateam.voice.callControl.save({ webhook_url: "https://app.example.com/calls" });
console.log(state.webhook.secret); // shown once: store it in your secret store
```

```python
state = aurateam.voice.call_control.save(webhook_url="https://app.example.com/calls")
print(state["webhook"]["secret"])  # shown once: store it in your secret store
```

`aurateam.voice.callControl.webhookSecret.rotate()` / `aurateam.voice.call_control.webhook_secret.rotate()` replaces the
secret (the new one is shown once). The webhook is asked once, within the same timeout as the app.

Every request is signed like all AuraTeam webhooks: `X-AuraTeam-Signature: t=<unix>,v1=<hex>`, where `v1` is the
HMAC-SHA256 of `"<t>." + the raw body` with the webhook secret. Verify it **before** you trust anything in the body, using
the raw bytes, not a re-serialised JSON:

```typescript
import express from "express";
import { Decision, parseWebhookCall, verifyWebhookSignature, webhookResponse } from "@aurateam.ai/sdk";

const app = express();

app.post("/calls", express.raw({ type: "application/json" }), async (req, res) => {
  const body: Buffer = req.body;
  const header = req.header("X-AuraTeam-Signature");
  if (!(await verifyWebhookSignature(process.env.CALL_CONTROL_WEBHOOK_SECRET!, header, body))) {
    return res.status(401).end();
  }
  const call = parseWebhookCall(body); // the envelope's data is the call.incoming message
  const decision = call.from === "966500000000" ? Decision.reject("declined") : Decision.connect();
  res.type("application/json").send(webhookResponse(decision));
});

app.listen(3000);
```

```python
import os

from fastapi import FastAPI, HTTPException, Request, Response

from aurateam_sdk.call_control import Decision, parse_webhook_call, verify_webhook_signature, webhook_response

app = FastAPI()


@app.post("/calls")
async def calls(request: Request) -> Response:
    body = await request.body()  # the raw bytes
    header = request.headers.get("X-AuraTeam-Signature")
    if not verify_webhook_signature(os.environ["CALL_CONTROL_WEBHOOK_SECRET"], header, body):
        raise HTTPException(status_code=401)
    call = parse_webhook_call(body)  # the envelope's data is the call.incoming message
    decision = Decision.reject("declined") if call.from_ == "966500000000" else Decision.connect()
    return Response(webhook_response(decision), media_type="application/json")
```

| | TypeScript | Python |
|---|---|---|
| Verify | `await verifyWebhookSignature(secret, header, body, toleranceSeconds = 300)` returns `boolean` | `verify_webhook_signature(secret, header, body, tolerance_seconds=300)` returns `bool` |
| Answer | `webhookResponse(decision)` returns the JSON body | `webhook_response(decision)` returns the JSON body |
| Read the call | `parseWebhookCall(body)` | `parse_webhook_call(body)` |

`verifyWebhookSignature` is asynchronous in TypeScript (it uses WebCrypto) and synchronous in Python. Both compare in
constant time and return `false` (never throw) for a missing or malformed header, a wrong secret, a changed body, or a
timestamp more than `toleranceSeconds` (300 by default) from now, which stops replays. Answer with HTTP 200 and the
JSON body; anything else (a non-2xx, a body that is not a decision, a refused decision) applies the default decision.

## End a call

`aurateam.voice.calls.end` stops a live call by the `call_id` from `call.incoming`. An optional `reason` (for example
`no_credit`) is kept in the audit entry. It works while AuraTeam holds the call's audio, so after a `connect`; a call that
was rejected, played and hung up, or forwarded answers `409 CALL_NOT_LIVE`, and another company's call answers like an
unknown one.

```typescript
const result = await aurateam.voice.calls.end(callId, { reason: "no_credit" });
console.log(result.status); // "ending": the audio is being stopped
```

```python
result = aurateam.voice.calls.end(call_id, reason="no_credit")
print(result["status"])  # "ending": the audio is being stopped
```

## Read the setup

`aurateam.voice.callControl.get()` / `aurateam.voice.call_control.get()` returns whether an app is connected
(`connection.connected`, `connection.since`, `connection.connections`), the default decision and where it comes from
(`default_decision`, `default_decision_source`: `company` or `platform`), the decision timeout, and the webhook
(`webhook.url`, `webhook.configured`, `webhook.secret_hint`). `save` sets a company default decision
(`default_decision`: `connect`, `reject`, `play_and_hangup` or `forward`; `null` goes back to the platform's) and the
webhook; fields you leave out stay as they are.

## Errors

| Error | When |
|---|---|
| `CallControlError` | The channel cannot open (no key, a refused key with `closeCode` 4401 or 4403, `ws` or `websockets` missing, a timeout waiting for `hello`), or it gave up reconnecting. It is an `APIError`. |
| `CallControlServerError` | An `error` message from the platform: `BAD_MESSAGE`, `UNKNOWN_TYPE`, `NOT_DECIDER`, `REQUEST_EXPIRED` (`serverCode` / `server_code`, `requestId` / `request_id`). Goes to `onError`. |
| `CallControlHandlerError` | Your handler threw or returned an invalid decision (`call` and `cause`). Goes to `onError`. |

Close codes: 4401 unauthorized, 4403 forbidden (also a tenant-wide key), 4429 too many connections, 1009 message too large.
