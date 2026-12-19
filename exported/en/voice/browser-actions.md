# Call actions in a browser: end call, keypad, hold, transfer, sounds

Every AuraTeam voice call, including one from a voice widget on your website, goes through the agent's voice stream (a WebSocket, see [Mode 1](mode-1-stream.md)). The same call actions work there as on a phone line. Your page tells the stream **which actions it can carry out**, and the agent only offers those.

## One contract

In the first message (`start`), list what the page supports:

```json
{"event": "start", "format": "s16le", "sampleRate": 16000, "channel": "browser", "from": "browser",
 "call_control": ["transfer", "dtmf", "play"]}
```

| Action | Who | What happens on the socket |
|---|---|---|
| **End call** | The agent (`end_call`) or the page | The agent says goodbye and the stream sends `{"event":"stop","reason":"…"}`. The page sends `{"event":"stop"}` to hang up. Always available. |
| **Keypad from the page** | The caller | Send `{"event":"dtmf","digit":"5"}` for each key of an on-screen keypad: one character of `0-9`, `*`, `#`, `A-D` (a number 0-9 is accepted too), at most `voice.client_dtmf_max_per_minute` a minute; anything else is ignored. The agent receives it like a phone key. Always available. |
| **Hold** | The page | `{"event":"hold"}` puts the call on hold; `{"event":"resume"}` takes it off. The stream answers `{"event":"hold_state","on":true}`. While held, nothing of the caller's reaches the agent or the recording and the silence checks pause; a call on hold is still billed, so a hold ends the call after the platform's hold limit (`voice.hold_max_seconds`, default 10 minutes) and all the holds of one call together after `voice.hold_total_max_seconds` (default 30 minutes). Always available. |
| **Transfer** (`"transfer"`) | The agent | After its announcement the stream sends `{"event":"transfer","request_id":"cc_…","target":{"name":"sales"},"mode":"blind"}`: **the target's name only**, never its number, kind or the agent's reason (a page is untrusted). Your page maps the name to its own people and hands the caller to a person (another browser agent, or a phone through your own phone system) and answers `{"event":"action_result","request_id":"cc_…","accepted":true}`, or `false` with a `message`: the agent then offers something else. |
| **Keypad from the agent** (`"dtmf"`) | The agent | `{"event":"send_dtmf","request_id":"cc_…","digits":"12#"}`: send those tones to the line your page bridged. Answer with `action_result` once: a second answer to the same request is ignored, and only the first few refusals of a call are passed on to the agent. |
| **Play a sound** (`"play"`) | The agent | `{"event":"play","request_id":"cc_…","sound":{"name","url","loop"}}`: fetch and play it. The address is one of the agent's own sounds on a host your platform allows. Answer with `action_result`. |

The agent's tools follow the declaration: a page that declares nothing is offered none of `transfer_call`, `send_dtmf` and `play_audio`; declaring `["play"]` offers only the sound tool. Destinations, limits and the platform's safety rules are the same as on a phone ([Call actions](call-actions.md)): a transfer target is the agent's or the company's **named** target, a number or SIP address must pass the platform's allowed prefixes and hosts, and the agent never types a destination. A browser connection never uses your company's phone-system call control: transfers reach only the page on that socket, Whether a connection is a phone call is decided by the platform when it mints the stream ticket, never by the start message: a ticket from `POST …/voice/ticket` is always a browser connection, even if the page leaves out `channel`, and the `call_id` you send there is only a label of your own, never used to steer a phone call. When the page's side declines a transfer, the agent is told only that it was declined; the page's `message` is not passed on. Keypad digits are counted on the call record, never stored.

## Try it: the test page

`docs/examples/voice-actions-test.html` in this repository is a single page that connects to a stream, speaks and listens through the browser, and has a button for every action above (end call, a keypad, hold and resume) and a log that shows each event the agent sends. Create a stream ticket on your server (`POST /v1/agents/{agent_id}/voice/stream-ticket` with your API key: never put a key in a page), paste the stream URL and connect. Tick the actions to declare and watch the agent's tools change.

## A minimal widget

```js
const ws = new WebSocket(streamUrl);                       // wss://…/v1/agents/<id>/voice/stream?ticket=<ticket>
ws.onopen = () => ws.send(JSON.stringify({
  event: "start", format: "s16le", sampleRate: 16000, outputSampleRate: 16000, channels: 1,
  channel: "browser", from: "browser", call_control: ["transfer", "dtmf", "play"],
}));
ws.onmessage = ({ data }) => {
  if (typeof data !== "string") return playPcm(data);      // the agent's voice: 16-bit PCM frames
  const ev = JSON.parse(data);
  const reply = (accepted) => ws.send(JSON.stringify({ event: "action_result", request_id: ev.request_id, accepted }));
  if (ev.event === "transfer") { handToHuman(ev.target); reply(true); }
  if (ev.event === "send_dtmf") { sendTones(ev.digits); reply(true); }
  if (ev.event === "play") new Audio(ev.sound.url).play().then(() => reply(true), () => reply(false));
};
const press = (digit) => ws.send(JSON.stringify({ event: "dtmf", digit }));
const hold = (on) => ws.send(JSON.stringify({ event: on ? "hold" : "resume" }));
const hangUp = () => ws.send(JSON.stringify({ event: "stop" }));
```

## Same on a phone

The actions are one contract on both paths. A phone call carried by AuraTeam's phone network carries them out itself (transfer, keypad digits, sounds: see [Call actions](call-actions.md)); a gateway or a page declares what it can do and receives events. Hold and an on-screen keypad are a caller's actions on a page; on a phone the caller's own keypad is the keypad.
