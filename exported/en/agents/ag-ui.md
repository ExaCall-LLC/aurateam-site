# Connect an AG-UI client

[AG-UI](https://docs.ag-ui.com/introduction) is an open standard for streaming an agent's work to a screen: text as it is written, tool calls, approvals and errors. `POST /v1/agents/{agent_id}/ag-ui` runs your agent and streams AG-UI events, so any AG-UI client (the official `@ag-ui/client`, CopilotKit and others) can talk to it. It is the same run as [Send a message](../getting-started/send-a-message.md): the same sign-in, `agents:run` permission, workspace rules, credit, sessions, guardrails and [tool approvals](tool-approvals.md). The existing message endpoint is unchanged.

## Connect with `@ag-ui/client`

```bash
npm install @ag-ui/client
```

```javascript
import { HttpAgent } from "@ag-ui/client";

const agent = new HttpAgent({
  url: "https://api.aurateam.ai/v1/agents/AGENT_ID/ag-ui",
  headers: { Authorization: `Bearer ${process.env.AURATEAM_API_KEY}` },
  threadId: crypto.randomUUID(), // the conversation
});

let interrupts = [];
agent.addMessage({ id: crypto.randomUUID(), role: "user", content: "What can you do?" });
agent.subscribe({
  onTextMessageContentEvent: ({ event }) => process.stdout.write(event.delta),
  onRunErrorEvent: ({ event }) => console.error(event.code, event.message),
  onRunFinishedEvent: ({ event }) => {
    // a tool waiting for approval ends the run with interrupts (see Approvals below)
    interrupts = event.outcome?.type === "interrupt" ? event.outcome.interrupts : [];
  },
});
await agent.runAgent();
```

Keep your API key on your server. Do not put it in a web page.

## Conversations

`threadId` is the conversation: use the same one for every message and the agent remembers the earlier ones. A new id starts a new conversation (1 to 36 characters). You cannot use someone else's conversation: it answers 404. Send only the new user message; the agent's history lives on the server.

## What you receive

| Event | Meaning |
|---|---|
| `RUN_STARTED` | The run began (your `threadId` and `runId`) |
| `TEXT_MESSAGE_START`, `TEXT_MESSAGE_CONTENT`, `TEXT_MESSAGE_END` | The answer, in pieces |
| `REASONING_*` | The model's thinking, only if enabled (`forwardedProps.expose_thinking`, or the agent's setting) |
| `TOOL_CALL_START`, `TOOL_CALL_ARGS`, `TOOL_CALL_END`, `TOOL_CALL_RESULT` | A tool the agent used, with its arguments and result (secrets and credential-like text such as `password=…` are hidden) |
| `RUN_FINISHED` | Done. `outcome.type` is `success`, or `interrupt` when a person must answer. It carries token `usage` |
| `RUN_ERROR` | The run failed or was blocked (`code`, `message`) |
| `CUSTOM` | A tool that could not load (`name` is `tool_load_warning`) |

## Options

`forwardedProps` accepts `variables`, `version`, `alias`, `expose_thinking`, `output_schema` and `attachments`, with the same meaning as in [Send a message](../getting-started/send-a-message.md). Other values are ignored. `state`, `tools` and `context` are accepted and ignored for now: the agent runs its own tools.

## Approvals

When a tool needs a person's approval, the run ends with `RUN_FINISHED` and `outcome.type = "interrupt"`. Each interrupt names the tool, its masked arguments and when it expires. Answer on the same thread:

```javascript
// one entry for every interrupt of the run
await agent.runAgent({
  resume: interrupts.map((i) => ({ interruptId: i.id, status: "resolved", payload: { approved: true, note: "ok" } })),
});
```

Answering needs the permission to answer approvals (`runs:write`) as well as `agents:run`; without it the call answers 403. `payload.approved` must be `true` or `false`. `status: "cancelled"` rejects the call. For tools that ask for values or choices, add `values` or `selections` as described in [Tool approvals](tool-approvals.md). The run then continues and streams the rest of its answer. If a background worker continues the run, the stream ends at once with `RUN_FINISHED` and `result.continues_in_background = true`; follow it with `GET /v1/runs/{run_id}/stream` (scope `runs:read`), where `run_id` is `result.platform_run_id`, not the `runId` your client sent.

## Errors before the stream

Problems found before the run starts answer with a normal error and status (not a stream): 401 not signed in, 403 missing permission, 404 agent or conversation not found, 409 the conversation is busy, 422 bad input, 413 the request is too large (the limit is a platform setting), 429 too many requests.

Example: `examples/ag-ui-client/` in the repository.
