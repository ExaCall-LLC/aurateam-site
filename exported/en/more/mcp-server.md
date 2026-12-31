# Use AuraTeam from MCP clients

AuraTeam is also a remote **MCP server**. MCP-compatible assistants and IDEs can search and write your memory, search knowledge, talk to your agents and read runs, using an AuraTeam API key.

- Endpoint: `POST /mcp` on your AuraTeam API host (Streamable HTTP, JSON-RPC).
- Auth: `Authorization: Bearer <API key>` (or a user token). Optional `X-AuraTeam-End-User`.
- It is on by default.

Example with an MCP client that supports HTTP servers:

```bash
claude mcp add --transport http aurateam "$AURATEAM_BASE_URL/mcp" --header "Authorization: Bearer $AURATEAM_API_KEY"
```

## Tools

| Group | Tools |
|---|---|
| Platform | `whoami` |
| Memory | `list_memory_spaces`, `list_memory_entries`, `search_memory`, `add_memory_entry`, `update_memory_entry`, `delete_memory_entry`, `supersede_memory_entry`, `memory_entry_history`, `bootstrap_context` |
| Knowledge | `list_knowledge_bases`, `search_knowledge`, `list_kb_documents`, `add_text_document`, `delete_kb_document` |
| Agents | `list_agents`, `get_agent`, `send_message`, `list_sessions` |
| Artifacts | `artifact_list`, `artifact_publish`, `artifact_read`, `artifact_data_get`, `artifact_data_set`, `artifact_data_update`, `artifact_data_delete`, `artifact_data_query`, `artifact_data_batch` |
| Runs | `list_runs`, `get_run` |
| Projects | `project_list`, `project_open`, `project_update`, `doc_get`, `doc_save`, `memory_index`, `memory_search`, `memory_get`, `memory_save`, `memory_delete`, `secret_list`, `secret_get`, `file_list`, `file_read`, `file_upload`, `file_upload_url`, `file_move`, `file_delete`, `file_index`, `project_search_knowledge`, `project_knowledge_status`, `peer_register`, `peer_list`, `peer_status`, `peer_send`, `peer_inbox`, `peer_ack`, `role_list`, `role_save` — see [Projects](projects.md), [Project files](project-files.md) and [Peer messaging](peer-messaging.md) |

## Access

- Use a company, workspace or project key, or a person working in a company. A company key sees its company; a workspace key sees its workspace (plus company-wide knowledge bases, read-only). A tenant-wide key is refused with `403 TENANT_GOVERNS_ONLY`.
- Limit a key to some groups with scopes `mcp:memory`, `mcp:knowledge`, `mcp:agents`, `mcp:runs`, `mcp:platform`, `mcp:projects`, `mcp:artifacts`. Scopes `all:all`, `*` and `mcp:*` give every group. Groups are coarse: `mcp:memory` also writes memory, `mcp:knowledge` adds documents and `mcp:agents` runs agents (writes still follow roles and the MCP write-roles setting). The REST scopes (such as `memory:read`) don't open MCP groups, and `mcp:` scopes don't open REST routes. See [Scopes](../getting-started/authentication.md#scopes).
- Memory writes follow the space's access grants.
- A project key (an API key with a `project_id`) sees only the project tools, the artifact tools and `whoami`, for its own project.

## Limits

These are the defaults; the platform operator can change them.

- 120 tool calls per minute per key or user (`RATE_LIMIT_EXCEEDED`).
- List and search tools return at most 50 items per call (the memory index and the peer and secret lists have their own caps). Results are cut at 20,000 characters: a long list drops its last items and says so.

## Errors

Before the MCP protocol starts, errors use the normal envelope: `401` for bad credentials, `403 TENANT_GOVERNS_ONLY` for a tenant-wide key, `404 MCP_DISABLED` if your platform has turned the MCP server off.
