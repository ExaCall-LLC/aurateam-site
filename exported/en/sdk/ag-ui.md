# AG-UI stream

`POST /v1/agents/{agent_id}/ag-ui` streams a run as [AG-UI](https://docs.ag-ui.com/introduction) events. Use the official
`@ag-ui/client` (the platform's own TypeScript SDK does not wrap it: AG-UI clients already speak the protocol). The generated SDKs
expose the operation as `agents.ag_ui.run` (a server-sent-events operation like `runs.stream`; the body is AG-UI `RunAgentInput`, the
answer is the raw event stream). User guide: "Connect an AG-UI client"; example: `examples/ag-ui-client/client.mjs` in the repository.

```python
import httpx, json, uuid

body = {"threadId": str(uuid.uuid4()), "runId": str(uuid.uuid4()),
        "messages": [{"id": str(uuid.uuid4()), "role": "user", "content": "Hello"}]}
with httpx.stream("POST", f"{base}/v1/agents/{agent_id}/ag-ui", json=body,
                  headers={"Authorization": f"Bearer {key}"}, timeout=None) as r:
    for line in r.iter_lines():
        if line.startswith("data:"):
            print(json.loads(line[5:])["type"])
```

Not a breaking change: `POST /v1/agents/{agent_id}/messages` is unchanged.
