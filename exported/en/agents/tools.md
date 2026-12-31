# Tools and MCP servers

Tools let an agent act: search the web, call your systems, read files. There are two sources:

1. **Tool instances**: a configured copy of a tool from the AuraTeam catalog, with your credentials.
2. **MCP servers**: any remote server that speaks the Model Context Protocol, either your own or one from the MCP catalog.

Both are attached to an agent the same way.

**Keys.** Use a workspace key or a company key. Creating tool instances and MCP servers needs the `tools:write` scope and the owner, admin or builder role; attaching them to an agent needs `agents:write`.

## Browse the tool catalog

- `GET /v1/tools`: list tools (filters `search`, `category`, `tool_type`, `provider`, `featured`, `tags`).
- `GET /v1/tools/{tool_id}` and `GET /v1/tools/{tool_id}/functions`: details and the functions a tool offers.
- `GET /v1/tools/categories`: categories with tool counts.

The catalog is managed by your platform operator. Some tools are visible only to org admins.

## Create a tool instance

An owner, admin or builder configures a tool for a workspace:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/tool-instances" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "tool_id": "<tool id>",
    "workspace_id": "'"$WORKSPACE_ID"'",
    "display_name": "Web search",
    "credential": "<the tool provider key>"
  }'
```

| Field | Meaning |
|---|---|
| `credential` / `credentials` | Secrets, stored encrypted and never returned. |
| `params` | Tool settings, checked against the tool's definition. |
| `enabled_functions` | Turn on only some functions. Empty = the tool's defaults. |
| `instructions_override` | A list of strings: extra guidance for the agent on how to use this tool. |

Check that an instance loads with `POST /v1/tool-instances/{instance_id}/probe`. It returns `ok`, and on failure an `error_code` such as `TOOL_DEP_MISSING` or `TOOL_UNAVAILABLE`.

> Custom HTTP API tools (`custom_api`) are not available yet and return `501 TOOL_CUSTOM_API_NOT_IMPLEMENTED`.

## Add an MCP server

Connect your own MCP server (owner, admin or builder):

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/mcp-servers" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "Internal CRM",
    "url": "https://mcp.example.com/mcp",
    "transport": "streamable-http",
    "workspace_id": "'"$WORKSPACE_ID"'",
    "headers": {"Authorization": "Bearer <token>"}
  }'
```

`transport` is `sse` (default) or `streamable-http`. `GET /v1/mcp-servers/{server_id}/tools` shows the tools the server offers.

The URL and the header values may hold `{{variables}}`, for example `"headers": {"Authorization": "Bearer {{secret__tool_token}}"}`. They are filled for each conversation, in chat and in [voice calls](../voice/mcp-tools-in-calls.md#variables-in-the-servers-address-and-headers). Name a credential `secret__…` so that no model sees it. In the host or port, only values your organization sets are accepted: see [Variables in tool addresses](../voice/call-variables.md#variables-in-tool-addresses).

### From a qLink connection

Business apps (Zoho Desk, Zoho CRM, HubSpot) are connected through qLink and used as an MCP server by reference: see [Business apps through qLink](mcp-connections.md).

### From the MCP catalog

`GET /v1/mcp/catalog` lists published MCP servers (filters `category`, `search`, `auth_type`, `featured`). Connect one to a workspace:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/mcp/catalog/<slug>/connect" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"workspace_id": "'"$WORKSPACE_ID"'", "credentials": {"token": "<token>"}}'
```

## Attach to an agent

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID/tools" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"source_type": "tool_instance", "source_id": "<instance id>", "instructions_override": ["Search before answering pricing questions."]}'
```

- `source_type` is `tool_instance` or `mcp_server`.
- `GET /v1/agents/{agent_id}/tools` lists attachments; `PATCH` or `DELETE /v1/agents/{agent_id}/tools/{link_id}` changes or removes one (removing an attachment that has an `approval` needs an org owner or admin).
- You can also send the attachments with the agent itself, in `config.tools` of `POST /v1/agents` or `PATCH /v1/agents/{agent_id}`: a list of `{source_type, source_id, params_override?, instructions_override?, approval?}`. The list **replaces** the agent's attachments, after the same checks as `POST .../tools` (the tool or MCP server must exist in the agent's own workspace; nothing is saved if one is refused). `[]` removes all of them, and leaving `tools` out of a `PATCH` keeps them. `GET /v1/agents/{agent_id}` shows the attachments in force in `config.tools`, so what you read is what you can send back. Within an entry, a key you leave out keeps the attachment's current value (`approval`, `params_override`, `instructions_override`); send `null` to clear one. Changing or clearing an `approval`, or removing an attachment that has one, needs an org owner or admin (403 otherwise); sending a read back unchanged is always accepted. Only the attachments a read shows are replaced. In manual publish mode a change of approval comes with a `publish_warning`: it is in the draft until you publish.
- Preview the exact guidance the agent will see with `POST /v1/tools/{tool_id}/guidance-preview`.
- To make some calls wait for a person's yes, set `approval` on the attachment. See [Tool approvals](tool-approvals.md).

## Behaviour to know

- If an attached tool cannot be loaded, the run fails with `TOOL_LOAD_FAILED`; the agent never runs silently without it.
- `config.settings.tool_call_limit` caps tool calls per run (default 25).
- An agent with many connected-app (MCP) tools can load them on demand: set `config.settings.tool_definitions_budget_chars`. When its tool definitions are larger than that many characters, the agent sees which apps are connected, looks up their tool names and loads the ones it needs before calling them. `0` sends every definition every time; leave it empty to use the platform's value (off unless your operator set one). The first use of a tool can take two more model requests (look up, then load), so on a phone call the caller waits longer for that answer. Each of them counts as a tool call against `tool_call_limit`.
- By default tools may reach only public internet addresses. Your platform operator controls this.
