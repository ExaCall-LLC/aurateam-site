# Organize and find your agents

Tag, filter, sort and move agents, see what each one has been doing, and save your own list views. These are the features behind the agent list in Studio; the API gives them to your own screens too. Use a workspace key or a company key.

## Tags and who created an agent

An agent has **tags**: free labels such as `sales` or `eu region`. Set them when you create the agent or change them later (they replace the old list; send `[]` to clear them, and `null` is refused with `422`). An agent may have at most 20 tags of 40 characters each: the platform settings `agents.max_tags` and `agents.max_tag_chars` change that. For example:

```bash
curl -X PATCH "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID" -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" -d '{"tags": ["sales", "EU region"]}'
```

Tags are lower-cased and tidied, at most 20 per agent and 40 characters each (`422` beyond that). Every agent also shows `created_by`: `{type: "user" | "key", id, name}`, the person or API key that created it. Agents created before this was recorded show `null`.

## Filter and sort the list

`GET /v1/agents` accepts these filters, all together:

| Parameter | Meaning |
|---|---|
| `model` | Agents using this model id |
| `provider` | Agents whose model is of this provider type (`anthropic`, `openai`, ...) |
| `voice_engine` | `config.voice.provider` (`openai`, `elevenlabs`, `cascade`, ...) |
| `channel` | Agents with runs on this channel in the last 30 days (`agents.channel_window_days`) (`voice_phone`, `voice_browser`, ...) |
| `has_phone` | `true`: has an enabled phone number or SIP address; `false`: has none |
| `tags` | Comma-separated: the agent has all of them |
| `created_by` | `user:<id>` or `key:<id>` |
| `source_mode` | `custom`, `subscribed` or `forked` |
| `workspace_id`, `status`, `search` | As before |
| `active_since`, `active_before` | The agent's last activity at or after / before a time (an agent with none counts as before). Give a time zone (`2026-12-01T00:00:00Z`); a time without one is `422` |
| `has_errors` | `true`: a failed run or call in the activity window (7 days) |

`sort` also takes `last_active_at` (agents that never ran come last) and `created_by`, next to `name`, `created_at`, `updated_at` and `status`.

## What agents have been doing

`GET /v1/agents/activity?agent_ids=a,b,c` answers for up to 100 agents in one call (`agents.activity_max_agents`), with no request per agent. `data` is a list:

```json
[{"agent_id": "a", "last_active_at": "2026-12-17T09:12:00Z", "runs_7d": 41, "calls_7d": 6, "errors_7d": 2}]
```

`runs_7d` counts runs, `calls_7d` voice calls, `errors_7d` the runs and calls that failed, over the activity window, 7 days by default (`agents.activity_window_days`). An id you cannot see is left out.

## Move an agent to another workspace

`PATCH /v1/agents/{id}` with `{"workspace_id": "<target>"}` moves the agent to another workspace **of its own company**. Its phone numbers, SIP address, published versions, aliases, test scenarios with their runs and results, and the webhook endpoints bound to it move with it, in the same transaction. Its conversations, runs and calls stay in the workspace where they happened. The move is audited (`agent.move`). If the agent is attached to a knowledge base, tool, MCP server or skill that belongs to its current workspace only, the move is refused with `409 AGENT_HAS_WORKSPACE_RESOURCES` and the answer's `data.resources` lists them (`{type, id, name}`): detach them first (organization-wide ones are fine). A live sandbox of the agent in its current workspace also refuses the move: stop it first. A configuration that names resources the target workspace cannot use is refused with `404`. A workspace of another company is refused with `409 COMPANY_MISMATCH` (or `404` when that company is not visible to you) and nothing changes. Moving needs the owner, admin or builder role and a caller that is not limited to one workspace (a company key or a person in the company): a workspace key gets `403`.

## Your own saved views

`/v1/me/preferences/{key}` keeps a small JSON value of your own (a saved filter, the layout you left the list in), per person and organization:

```bash
curl -X PUT "$AURATEAM_BASE_URL/v1/me/preferences/agent-list" -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" -d '{"value": {"layout": "grid", "tags": ["sales"]}}'
```

`GET` reads it (`404` when unset), `DELETE` removes it, `GET /v1/me/preferences` lists your keys. A key is 1 to 64 characters of lower-case letters, digits, `_`, `.` and `-`. A value is JSON up to 16 KB (`413 PREFERENCE_TOO_LARGE`), and you keep at most 100 keys (`409 PREFERENCE_LIMIT`). The platform settings `agents.preferences_max_key_chars`, `agents.preferences_max_value_bytes` and `agents.preferences_max_keys` change these limits. Only signed-in people have preferences: an API key gets `403`.
