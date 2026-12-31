# Business apps through qLink (MCP connections)

Your agents can use business apps (Zoho Desk, Zoho CRM, HubSpot and others) through **qLink**. The company's connection to the app, and its credentials, live in qLink. AuraTeam stores only a reference: the connection id and a narrow qLink key that allows tool use of that one connection. It never holds the app's own password or token.

Each qLink connection has its own MCP endpoint, so an agent uses it like any other [MCP server](tools.md#add-an-mcp-server).

## Add a connection

Adding a connection needs the owner, admin or builder role (scope `tools:write`) and a workspace or company key.

In Studio, open **Tools › MCP**, choose **Add from a qLink connection**, enter the connection id and the qLink key, and save. The connection then appears in the agent's tools picker like any MCP server: attach it to the agents that should use it. **Tools** on the connection's card shows its state and tools. The same through the API:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/mcp-servers" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"display_name": "Zoho Desk", "workspace_id": "<workspace id>",
       "provider": "qlink", "provider_ref": "<qLink connection id>", "provider_key": "<narrow qLink key>"}'
```

`GET /v1/mcp/providers` lists the providers (today: `qlink`). The key is stored encrypted and is never returned. To replace it, `PATCH /v1/mcp-servers/{id}` with a new `provider_key`.

## State and tools

`GET /v1/mcp-servers/{id}/tool-details` returns the connection's tools (name, description and whether the tool only reads data) and its state:

| State | Meaning |
|---|---|
| `available` | The connection answers. Its tools are listed. |
| `mcp_not_enabled` | qLink answers 404: it has no such connection, or **MCP is not switched on** for it (qLink answers the same on purpose). Switch MCP on for the connection in qLink, and choose which tools it allows. Until then agents run without these tools. |
| `not_available` | qLink's MCP endpoint did not answer (down, timed out). The connection is saved and works again by itself. |
| `key_rejected` | qLink refused the key. Enter a key that allows this connection. |
| `not_configured` | The platform has no qLink address, or the connection id is not valid. |
| `blocked` | The platform's network rules refuse the address. |

A connection may allow only some tools in qLink: the agent gets exactly the tools qLink lists. An agent whose connection is not available still runs: the tools are left out and the run reports the warning `MCP_PROVIDER_NOT_AVAILABLE`. Add `?refresh=true` to check again at once instead of using the remembered answer.

## Which address is allowed

The platform decides which qLink addresses a connection may talk to. A qLink key is never sent anywhere else, not even after a redirect.

## Calls

On a phone call the agent can use these tools directly. See [MCP tools in calls](../voice/mcp-tools-in-calls.md). Tools that change data (create a ticket, add a note) can be made to wait for approval: see [Tool approvals](tool-approvals.md).
