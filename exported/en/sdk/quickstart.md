# Quickstart (Python)

Create an agent, talk to it, list agents, handle an error and archive the agent, with the named Python client.

## Install

The TypeScript SDK is published on npm (Node 20.3 or newer); see the [TypeScript guide](typescript.md):

```bash
npm install @aurateam.ai/sdk
```

> **Python: the SDK cannot be installed yet** (`aurateam_sdk` is not published), so do not add it as a dependency.
> Today, call the REST API over HTTP from Python, for example
> `httpx.get(f"{base_url}/v1/workspaces", headers={"Authorization": f"Bearer {api_key}"}).json()["data"]`
> (`base_url` is `https://api.aurateam.ai` unless you were given another). The Python SDK examples show what the
> client will look like once it is published. The npm package `@aurateam.ai/sdk` can be installed today.

For example, with `curl`:

```bash
curl "$AURATEAM_BASE_URL/v1/workspaces" -H "Authorization: Bearer $AURATEAM_API_KEY"
```

The [user quickstart](../getting-started/quickstart.md) walks through creating an agent and sending it a message
this way. The rest of this page shows the same steps with the Python client, so you can see what it will look like
when it is published.

## Configure

| Variable | What it is |
|---|---|
| `AURATEAM_API_KEY` | An API key (`at_...`): a **workspace key or a company key** with role `builder` and the scopes `workspaces:read`, `agents:read`, `agents:write` and `agents:run`. A `member` key cannot do the last step (archiving the agent). A tenant-wide key only governs and answers `403 TENANT_GOVERNS_ONLY`. |
| `AURATEAM_BASE_URL` | The API's address. Default: `https://api.aurateam.ai`. |
| `AURATEAM_MODEL_ID` | Optional: the model the new agent uses. Without it the agent gets the platform default. |

The client reads the first two by itself: `AuraTeam()` is enough. You can also pass them:
`AuraTeam(api_key="at_...", base_url="https://...")`.

## The code

This is the SDK's quickstart example. It is run against a real API on every change to `main`, every night and on
demand.

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
"""AuraTeam Python SDK quickstart: create an agent, talk to it, list agents, handle an error, archive the agent.

Run it with AURATEAM_API_KEY (a workspace or company key: role builder; scopes
workspaces:read, agents:read, agents:write, agents:run) and, for a local API, AURATEAM_BASE_URL. AURATEAM_MODEL_ID picks
the agent's model (optional).
"""

import os

from aurateam_sdk import AuraTeam, NotFoundError

aurateam = AuraTeam()  # reads AURATEAM_API_KEY and AURATEAM_BASE_URL

# Agents live in a workspace: use the org's first one.
workspace = aurateam.workspaces.list(limit=1).data[0]

agent = aurateam.agents.create(
    name="Quickstart assistant",
    workspace_id=workspace.id,
    config={
        "instructions": "You are a friendly assistant. Answer in one sentence.",
        "model_id": os.environ.get("AURATEAM_MODEL_ID"),
    },
)
print("created agent", agent.id)

reply = aurateam.agents.messages.send(agent.id, message="Hello! What can you do?")
print("agent says:", reply["content"])

# Lists come back a page at a time; iterating walks every page.
names = [a.name for a in aurateam.agents.list(limit=20)]
print("agents in the org:", len(names))

# Errors are exceptions with the API's status, code and request id.
try:
    aurateam.agents.get("agt_does_not_exist")
except NotFoundError as err:
    print("not found:", err.status, err.code)

aurateam.agents.delete(agent.id)  # archives the agent
print("archived agent", agent.id)
```

Save it as `quickstart.py` and run it with `python quickstart.py`.

You see something like:

```text
created agent 3f6c...
agent says: Hello! I can answer questions about ...
agents in the org: 4
not found: 404 RESOURCE_NOT_FOUND
archived agent 3f6c...
```

## Next

- [Python guide](python.md): client options, errors, retries, pages, auth per route, end users, raw responses and
  the async client.
- [User docs](../index.md): what each call does, its fields and its errors.
