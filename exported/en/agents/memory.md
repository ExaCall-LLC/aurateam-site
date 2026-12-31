# Memory

Memory lets agents remember facts across conversations: a customer's preferences, past decisions, account details. Memory is stored in **memory spaces**, which you attach to agents.

## Memory spaces

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/memory/spaces" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"name": "Customer preferences", "workspace_id": "'"$WORKSPACE_ID"'", "scope": "per_user"}'
```

| Field | Values | Meaning |
|---|---|---|
| `scope` | `per_user`, `per_agent`, `per_workspace`, `global` (default) | Whose memory it is. |
| `inject_policy` | `always`, `index` (default), `recall`, `never` | How entries reach the agent (below). |
| `inject_budget_tokens` | default 400 | Max tokens this space may add to a run. |
| `access_grants` | list of `{principal_type, principal_id, permissions}` | Who may `read`, `write` or `review`. `principal_type`: `role`, `user`, `agent` or `end_user`; `principal_id` `*` = any. Leave it out for the platform default; `[]` = managers only. Org owners and admins manage every space. |
| `settings.retention` | `permanent` (default), `session`, `30d`, `90d`, `custom` | How long entries are kept. With `custom`, also send `settings.custom_retention_days`. |

`workspace_id` is required unless you use a workspace key. Creating a space needs the `memory:write` scope and the owner, admin or builder role (workspace or company key); searching needs `memory:read`; attaching to an agent needs `agents:write`.

Inject policies:

- `always`: pinned entries are added to every run, plus the index and recall.
- `index`: entries appear in a short topic index, and relevant ones are recalled per message.
- `recall`: only entries relevant to the current message are added.
- `never`: entries are found only when the agent searches memory.

## Entries

- Add: `POST /v1/memory/spaces/{space_id}/entries` with `content`, optional `tags`, `confidence` (0–1), `level` (`core`, `active`, `stored`), `pinned`, `valid_from`/`valid_to`.
- Edit in place: `PATCH …/entries/{entry_id}` (history is kept: `GET …/entries/{entry_id}/history`).
- Replace a fact that changed: `POST …/entries/{entry_id}/supersede`. The old entry stays queryable for that past time with `as_of`.
- Confirm a fact is still true: `POST …/entries/{entry_id}/verify`.
- Search: `POST /v1/memory/search` (across spaces) or `POST /v1/memory/spaces/{space_id}/search`.
- Preview what an agent would see: `GET /v1/memory/bootstrap?agent_id=…`.

## Attach a space to an agent

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID/memory/spaces" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"space_id": "<space id>", "access": "read_write"}'
```

`access` is `read_write` (default), `read_only` or `write_only`. The space must be in the agent's workspace.

## Agentic memory

When a space is attached and `config.settings.enable_agentic_memory` is on (the default), the agent gets two tools: `search_memory` and `save_memory`. It decides itself when to look something up or write something down. An agent with no memory space attached (or with this setting off) is not told to search its memory.

## Automatic learning

With automatic learning, the platform reads each finished conversation in the background and saves useful facts, without slowing down the reply.

Turn it on per space by setting `learning_mode` to `automatic` in the agent's `config.memory_spaces`. Optional `learning_instructions` tell the platform what to keep and where:

```json
"memory_spaces": [
  {
    "space_id": "<space id>",
    "access": "read_write",
    "learning_mode": "automatic",
    "learning_instructions": "Keep the customer's language, preferred contact time and product interests."
  }
]
```

> The attach endpoint above stores only `space_id` and `access`. To turn on learning, update the agent's full `config` (see [Configure an agent](configure-an-agent.md#updating-an-agent)).

The model that extracts facts is chosen by your platform operator and runs through the platform's providers.

## Fixed memory budget

Memory never makes runs slower over time. Each run receives a fixed, small amount of memory (about 2,000 tokens in total), whether a space holds ten entries or ten thousand. Pinned entries, the topic index and recalled entries share that budget.

## Rules

Org and workspace rules (policies every agent must follow) are a related feature. See [Rules](../more/blueprints-rules-inbox.md#rules).
