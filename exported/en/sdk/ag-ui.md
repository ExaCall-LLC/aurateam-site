# AG-UI stream

`POST /v1/agents/{agent_id}/ag-ui` streams a run as [AG-UI](https://docs.ag-ui.com/introduction) events. Use the official
`@ag-ui/client` or plain HTTP: AuraTeam's own SDKs have no named method for this route (AG-UI clients already speak the
protocol). The body is an AG-UI `RunAgentInput` and the answer is the event stream. The key needs `agents:run`. User guide:
[Connect an AG-UI client](../agents/ag-ui.md).

```python
import json
import os
import uuid

import httpx

base, key = os.environ["AURATEAM_BASE_URL"], os.environ["AURATEAM_API_KEY"]
agent_id = "YOUR_AGENT_ID"

body = {"threadId": str(uuid.uuid4()), "runId": str(uuid.uuid4()),
        "messages": [{"id": str(uuid.uuid4()), "role": "user", "content": "Hello"}]}
with httpx.stream("POST", f"{base}/v1/agents/{agent_id}/ag-ui", json=body,
                  headers={"Authorization": f"Bearer {key}"}, timeout=None) as r:
    for line in r.iter_lines():
        if line.startswith("data:"):
            print(json.loads(line[5:])["type"])
```

Not a breaking change: `POST /v1/agents/{agent_id}/messages` is unchanged.
