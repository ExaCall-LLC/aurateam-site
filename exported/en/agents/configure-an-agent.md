# Configure an agent

An agent is a stored configuration: its instructions, model, settings and the resources it may use. Manage agents with:

- `POST /v1/agents`: create (`name` and `workspace_id` are required)
- `GET /v1/agents`, `GET /v1/agents/{agent_id}`: read (filter by `status`, `workspace_id`, `search`)
- `PATCH /v1/agents/{agent_id}`: update `name`, `description`, `status` (`active`, `paused`, `archived`) or `config`
- `DELETE /v1/agents/{agent_id}`: archive the agent (owner, admin or builder). Its live sandboxes are destroyed.

Agent names must be unique among a company's agents that are not archived (`409 AGENT_NAME_EXISTS`).

**Keys.** Use a workspace key or a company key: a tenant-wide key gets `403 TENANT_GOVERNS_ONLY`. Reading needs the `agents:read` scope, creating, updating and deleting need `agents:write`, and sending a message needs `agents:run`.

## The `config` object

| Field | What it does | Details |
|---|---|---|
| `instructions` | The agent's system prompt. | May contain `{{variables}}`. |
| `model_id` | The model id from `GET /v1/models`. | Empty = the platform default model. [Models and providers](models-and-providers.md) |
| `backup_models` | Models to try when the main one fails. | [Backup models](backup-models.md) |
| `output_schema` | Always answer with JSON in this shape. | [Structured output](structured-output.md) |
| `settings` | Run behaviour. | [See below](#settings) |
| `memory_spaces` | Memory the agent reads and writes. | [Memory](memory.md) |
| `skills` | Skill ids (also attachable separately). | [Skills](skills.md) |
| `tools` | The agent's tool attachments. | [Tools](tools.md#attach-to-an-agent) |
| `guardrails` | Checks on messages and answers. | [Guardrails](guardrails.md) |
| `publish_mode` | `auto` or `manual`: whether a save goes live at once. | [Versions](versions.md#publishing) |
| `sandbox` | An isolated computer for the agent. | [Sandboxes](sandboxes.md) |
| `voice` | Everything about calls. | [Voice overview](../voice/overview.md) |
| `variables`, `variables_unknown` | Placeholders and how to treat missing values. | [See below](#variables) |
| `timezone` | IANA time zone, e.g. `Asia/Riyadh`. | Empty = the company's time zone, else org `preferences.timezone`, else the platform default (`UTC`). |

A key that is not a field of `config` (or of `config.settings`) is **ignored without an error**: check the spelling, and read the agent back after a save.

Knowledge bases are attached with their own endpoint, not through `config`. Tools can be attached either way: `config.tools` replaces the agent's tool attachments (left out of a `PATCH` it keeps them). See [Tools](tools.md) and [Knowledge](knowledge.md).

## Updating an agent

> **Important:** `PATCH /v1/agents/{agent_id}` **replaces** the whole `config`. Fields you leave out go back to their defaults (for example `memory_spaces` becomes empty and `instructions` is cleared). These are the exceptions, which keep their value when you leave them out: `sandbox`, `tools`, `guardrails`, `publish_mode`, `starter`, `settings.rules` and `settings.organizer_incoming_calls`. A new organization may come with a ready-made starter agent (`config.starter: true`); edit it like any other.

**Two people saving at once.** `GET /v1/agents/{agent_id}` returns an `ETag` header. Send it back as `If-Match` on the `PATCH` (or send the agent's `updated_at` as `expected_updated_at` in the body, which is what the SDKs do). If the agent changed since you read it, nothing is saved and the answer is `409 AGENT_CHANGED` with the current agent in `data.agent`: reload, apply your change again and retry. Of two saves made from the same version, one wins and the other gets the `409`, so neither silently overwrites the other. Without `If-Match` and `expected_updated_at` the save is unchecked, as before; `If-Match: *` also skips the check. The ETag is weak (`W/"…"`) and made of the agent's `updated_at`. It must be exactly what `GET` returned (a date alone, a time without a zone or anything else is `422`; the same instant written in another time zone is accepted; a list of tags uses the first one). The `409` shows `data.agent` only to a caller who may read agents. **What it covers:** the agent row (name, description, `config`, `status`, tags and workspace). A change to its tool attachments (attach, edit or detach through `/tools`, or `config.tools`) moves it too, with no new version of its own; changes to its skills and knowledge attachments, its sandbox and its memory settings do not move it and are not checked yet. **In a read-modify-write, leave `config.tools` out of the `PATCH` (the attachments then stay as they are) or send `expected_updated_at` / `If-Match`**: a copy of `config.tools` read earlier would otherwise replace a tool attached in between. A `PATCH` that changes nothing (an empty body, or the same values again) saves nothing and keeps the version.

**Who may change the status.** Pausing, archiving or restoring an agent (`status`) needs the owner, admin or builder role, the same as `DELETE`; a member's `PATCH` that changes `status` is `403`. A `PATCH` that repeats the current status, or changes anything else, is not a status change.

Safe update pattern:

```bash
# 1. Read the current config
curl "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID" -H "Authorization: Bearer $AURATEAM_API_KEY" > agent.json

# 2. Edit data.config in agent.json, then send the complete config back
#    (without tools: the attachments then stay as they are)
curl -X PATCH "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d "{\"config\": $(jq '.data.config | del(.tools)' agent.json)}"
```

Tools, skills and knowledge bases attached through their own endpoints are not affected by a config replace. Memory spaces live inside `config`, so they are.

Short examples in these docs show only the fields that matter for the topic. In real updates, send the full config.

Each saved change becomes a new version of the agent, and the next run uses it (unless the agent's publish mode is `manual`). To go back to an earlier version, see [Versions, aliases and rollback](versions.md).

## Settings

`config.settings` controls how each run behaves:

| Setting | Default | Meaning |
|---|---|---|
| `rules` | `all` | Which [business rules](../more/blueprints-rules-inbox.md#rules) the agent is given: `all`, or `mandatory_only` (see below). |
| `add_history_to_context` | `true` | Include earlier turns of the session. |
| `num_history_runs` | `5` | How many earlier runs to include. |
| `markdown` | `true` | Allow Markdown formatting in replies. |
| `add_datetime_to_context` | `true` | Tell the agent the current date and time. |
| `organizer` | `false` | Give the agent its [Organizer](organizer.md): its own tasks, notes, planned actions and a brief at the start of every run. |
| `enable_agentic_memory` | `true` | Give the agent memory tools when memory spaces are attached. |
| `search_knowledge` | `true` | Give the agent a knowledge search tool when knowledge bases are attached. |
| `expose_thinking` | `false` | Stream the model's reasoning as `thinking_delta` events. |
| `trace_runs` | `false` | Store a trace of every run ([Tracing](../more/observability.md#tracing)). |
| `inspect_requests` | `false` | Record the exact model requests of every run ([Request inspector](../more/observability.md#request-inspector)). |
| `tool_call_limit` | `25` | Max tool calls in one run (1–200). |
| `max_tool_calls_from_history` | `5` | Earlier tool calls kept in context (0–100). |
| `tool_definitions_budget_chars` | empty | Above this many characters of tool definitions, connected-app tools are [loaded on demand](tools.md#behaviour-to-know) (`0` = never; empty = the platform's value). |
| `organizer_incoming_calls` | `true` | Whether an incoming phone call has the agent's Organizer ([details](organizer.md#incoming-phone-calls)). |
| `inbox_tools` | `false` | Give the agent tools to hand tasks to other agents of the workspace, finish its own tasks and ask a person a question in their Inbox. Not on voice calls. |
| `inbox_run_tasks` | empty (off) | Let the agent work by itself on the tasks put in its inbox. The platform must have this switched on too. |
| `serves_end_users` | empty | Set `true` for an agent that talks to your customers. Its runs then count as end-user runs: they do not write project memory. An agent with a `voice` config always counts. |
| `session_summaries` | empty | Keep a running summary of each conversation. Empty = the platform's value (off by default). |
| `session_summary_in_context` | empty | Give that summary to each run. Empty = the platform's value (on by default). |

Set `rules` to `mandatory_only` for an agent that judges other agents or people instead of serving customers, such as a call reviewer: it then gets the platform's own rules and every **mandatory** rule, and no other rule. Nothing can switch a mandatory rule off, this setting included. The agent's effective rules (`GET /v1/agents/{agent_id}/rules/effective`) list every left-out rule as `ignored` with the reason `agent_mandatory_only`. The setting is changed by whoever may change the agent's instructions, is part of the agent's version, and each change is in the audit log. An update that does not send it keeps it.

There is no agent-level `temperature` or `max_tokens` for chat.

## Variables

Use `{{name}}` placeholders in instructions and other agent text. Declare them in `config.variables`:

```json
{
  "variables": [
    {"name": "company", "default": "Acme", "description": "Company name"},
    {"name": "plan", "default": null}
  ]
}
```

- Declare up to 100 variables; names match `^[A-Za-z_][A-Za-z0-9_]{0,63}$` and must be unique.
- One conversation carries at most 50 values by default (platform setting `conversations.variables_max_count`), counting declared defaults, the platform's own variables and the values you send. Values past the limit are left out without an error.
- Send values per message in `variables`, or per call (see [Call variables](../voice/call-variables.md)).
- Values are inserted as data, not as instructions.
- Only `{{name}}` is a placeholder. Text in single braces (`{name}`) and `$` signs reach the model exactly as written, in instructions, values and messages. An agent running on your own computer does so from the desktop app build that carries device runtime 0.1.1; an earlier build still changes `$$` and fills single braces until you update it.
- To put something about the person in the text, such as their id, declare your own variable (for example `{{user_id}}`) and send its value in `variables`.
- Variables whose names start with `secret__` never reach the model. Use them for tool credentials in URLs or headers.
- `variables_unknown` decides what happens to a placeholder with no value: `empty` (remove it; the default), `keep` (leave the `{{name}}` text), or `refuse` (refuse the call).

## Pausing an agent

Set `status` to `paused`. Messages then fail with `AGENT_PAUSED` (`400`; on a streamed message, an `error` event) until you set it back to `active`.

## Sharing an agent with another workspace

A company key, or a person signed in to the company, can make an agent available in another workspace of the company (a workspace key cannot; scope `agents:write`):

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/workspaces/$OTHER_WORKSPACE_ID/agents" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"agent_id": "'"$AGENT_ID"'"}'
```

`GET /v1/workspaces/{workspace_id}/agents` lists shared agents and `DELETE /v1/workspaces/{workspace_id}/agents/{agent_id}` removes a share.

## Start from a template

You can create agents from [blueprints](../more/blueprints-rules-inbox.md#blueprints) (shown as Templates in the Studio).
