# Quickstart: your first agent

This guide creates an agent and talks to it, first with a single reply and then with a live stream. It takes about five minutes.

**You need:** a **workspace key** with the scopes `workspaces:read`, `agents:read`, `agents:write` and `agents:run` (see [Create your first workspace key](authentication.md#create-your-first-workspace-key)). A tenant-wide key does not work here: it answers `403 TENANT_GOVERNS_ONLY`.

```bash
export AURATEAM_BASE_URL="https://<your AuraTeam API host>"
export AURATEAM_API_KEY="at_…"
export WORKSPACE_ID="<workspace id>"
```

To find your workspaces:

```bash
curl "$AURATEAM_BASE_URL/v1/workspaces" -H "Authorization: Bearer $AURATEAM_API_KEY"
```

## 1. Create an agent

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/agents" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Customer Support Agent",
    "description": "Answers customer questions",
    "workspace_id": "'"$WORKSPACE_ID"'",
    "config": {
      "instructions": "You are a friendly support agent for Acme. Answer briefly."
    }
  }'
```

The response (`201`) contains the agent in `data`. Save `data.id`:

```bash
export AGENT_ID="<data.id from the response>"
```

We did not set `model_id`, so the agent uses the **platform default model**. To choose a model, see [Models and providers](../agents/models-and-providers.md).

## 2. Send a message and wait for the full reply

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID/messages" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"message": "What are your opening hours?", "stream": false}'
```

```json
{
  "success": true,
  "status": 200,
  "message": "Message processed",
  "data": {
    "run_id": "…",
    "session_id": "…",
    "agent_id": "…",
    "content": "We are open Sunday to Thursday, 9am to 5pm.",
    "tool_calls": [],
    "input_tokens": 184,
    "output_tokens": 15,
    "cost": 0.0008,
    "latency_ms": 1240.5,
    "status": "completed"
  },
  "meta": {"request_id": "req_…", "timestamp": "…", "duration_ms": 1251}
}
```

To continue the same conversation, send the returned `session_id` with the next message.

## 3. Stream the reply

Streaming is the default (`stream` is `true` unless you set it to `false`). The response is a stream of Server-Sent Events:

```bash
curl -N -X POST "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID/messages" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"message": "And on Fridays?", "session_id": "<session_id from step 2>"}'
```

```text
event: run_start
data: {"run_id": "…", "session_id": "…"}

event: content_delta
data: {"delta": "On Fridays "}

event: content_delta
data: {"delta": "we are closed."}

event: run_end
data: {"run_id": "…", "input_tokens": 220, "output_tokens": 7, "cost": 0.0009, "latency_ms": 900.1}
```

Join the `delta` values to build the reply. All event types are listed in [Send a message](send-a-message.md).

## Next steps

- Give the agent [tools](../agents/tools.md), [knowledge](../agents/knowledge.md) and [memory](../agents/memory.md).
- Get JSON answers with [structured output](../agents/structured-output.md).
- Put the agent [on the phone](../voice/overview.md).
- Try it in the [Studio](studio.md).
