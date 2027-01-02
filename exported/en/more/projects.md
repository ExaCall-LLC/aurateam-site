# Projects: a shared home for your agent sessions

A **project** keeps what your agent sessions need, in AuraTeam instead of on one machine or one account:

- **Instructions**: Markdown documents every session loads at start (like a `CLAUDE.md`). Versioned.
- **Memories**: one fact per memory, each with a name, a short title and a one-line description. Sessions read an
  **index** of memories and fetch only the ones they need (like `MEMORY.md`). Versioned, searchable.
- **Secrets**: values your sessions may need (tokens, passwords). Stored encrypted. A value is shown only through an
  audited read: by an owner or admin (in Studio, over the API or through MCP), by an API key with the `secrets:read`
  scope (setting one needs an owner, an admin or a key with `secrets:write`), or by an admin key that may also change the project (see [Secrets](#secrets)).
- **Agents**: the sessions working in the project (Claude Code, Codex, any MCP client — "peers") and AuraTeam agents
  you **hire** into it. Every change records who made it.

Sessions in a project can see who else is working and message each other: see [Peer messaging](peer-messaging.md).

Projects belong to a workspace. Examples use `$AURATEAM_BASE_URL` and `$AURATEAM_API_KEY`.

## Create a project and a key for it

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/projects" -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"slug": "my-project", "name": "My project", "workspace_id": "<workspace id>"}'

curl -X POST "$AURATEAM_BASE_URL/v1/api-keys" -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"name": "Laptop session", "project_id": "<project id>", "role": "member"}'
```

A **project key** works only for that project: `/v1/projects/...` for it and the MCP project tools. Every other
call answers `403`. Deleting the project deletes its keys.

- **Metadata:** `metadata` is a free-form JSON object (up to 10,000 characters) on create and on
  `PATCH /v1/projects/{project}`. A `PATCH` replaces the whole object, so read it, change your keys and send it
  back with `expected_version`. The Studio edits it in the **Metadata** card on the project's Overview.
- **What you may do:** `GET /v1/projects/{project}` returns `data.permissions` (`edit`, `delete`, `set_secrets`,
  `read_secrets`, `hire_agents`, `manage_hires`, `toggle_agent_access`, `toggle_end_user_read`, `add_peers`,
  `manage_peers`), worked out by the same rules the API enforces. Use it to show only the actions the caller can take.

## Connect a session (MCP)

```bash
claude mcp add --transport http my-project "$AURATEAM_BASE_URL/mcp" --header "Authorization: Bearer <project key>"
```

At session start the agent calls `project_open` (and `peer_register` once with a label such as
`Claude Code · laptop`). It gets:

- the memory index first — one line per memory: `- [title](name) — description`, pinned first, grouped by
  `section` (it is never shortened to make room for docs),
- the instruction docs (a doc that does not fit is cut, and `notes` says to read it with `doc_get`),
- the bodies of **pinned** memories only.

Other memories are read on demand with `memory_get` (it also returns the memory's `[[name]]` links) or found with
`memory_search`. When the index is longer than its limit, it ends with "N more memories — use memory_search".

Write a good **description**: it is the only line a session sees before deciding whether to read the memory.

## Memories

```bash
curl -X PUT "$AURATEAM_BASE_URL/v1/projects/my-project/memories/deploy-rules" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"title": "Deploy rules", "description": "How and when to deploy the API and workers",
       "body": "Deploy API and workers together. See [[release-checklist]].", "type": "feedback", "section": "Rules"}'
```

- `PUT` with an existing name replaces the memory; the old text stays as a version
  (`GET .../memories/{name}/versions`, `POST .../restore` with `{"version": n}`).
- `type`: `user`, `feedback`, `project` or `reference`. `pinned: true` puts the body in every session start.
  `position` orders the index after pinned memories.
- Search: `POST /v1/projects/{project}/memory-search` with `{"query": "..."}` (meaning and keywords). Results give
  name, title, description and a short `snippet` around the match — **not the whole body** (changed in this
  release: read a body with `GET .../memories/{name}` or `memory_get`).
- Safe edits: send `"expected_version": <the version you read>` (or the header `If-Match: "<version>"`). If someone
  changed it meanwhile you get `409 VERSION_CONFLICT` with the current version in `data.current_version`; reload and
  apply your change again. Without it, edits work as before. The same works for project `PATCH`, doc `PUT` and both
  restores, and every read or write returns the version in an `ETag` header. See
  [Safe concurrent edits](../getting-started/api-conventions.md#safe-concurrent-edits).
- Index: `GET /v1/projects/{project}/memory-index`.

## Instructions

`PUT /v1/projects/{project}/docs/{name}` with `{"body": "...", "title": "...", "position": 0}`. All docs load at
every session start, lowest `position` first. Versions and restore work like memories.

## Secrets

- Set: `PUT /v1/projects/{project}/secrets/{name}` with `{"value": "..."}`, and delete: `DELETE` on the same path. Needs a
  signed-in owner or admin (the `projects.secret_write_roles` setting), or an API key with the **`secrets:write`** scope
  (`all:all` does not include it), whatever the key's role. A project key works only in its own project. Every set and
  delete is recorded in the audit log with the key. Writing a secret does not let a key read it back.
- List: `GET /v1/projects/{project}/secrets` — names and descriptions only.
- Read a value: `GET /v1/projects/{project}/secrets/{name}` or MCP `secret_get`. Needs a signed-in owner/admin, an
  API key with the **`secrets:read`** scope (`all:all` does not include it), or an admin key that may also change the
  project (`projects:write`, `mcp:projects` or `all:all`). Every read is recorded in the audit log.

**In Studio** (the project's Secrets screen), owners and admins can reveal a value:

1. Choose **Reveal** on the secret. A confirm step says that the read is recorded in the audit log, with your name
   and the time. Nothing is read until you confirm.
2. The value opens **masked**. Use **Show** to see it (and **Hide** to mask it again), or **Copy** to put it on the
   clipboard.
3. A countdown runs: after 30 seconds Studio clears the value. It is also cleared when you close the dialog or leave
   the page. Revealing it again is a new read, with a new audit entry.

- **Copied values stay on your clipboard.** Studio can't clear the clipboard: paste over it, or clear it yourself,
  when you are done.
- **Reveal** shows only for people who may read secret values (`permissions.read_secrets`: owners and admins). If your
  role changed since the page loaded, the dialog says that you can't reveal secrets in this project.
- This is for secrets **you** stored in a project. Secrets that AuraTeam issues itself (API keys, webhook signing
  secrets, trigger secrets) are still shown **once**, when they are created or rotated, and can't be shown again. If
  you lose one, create a new API key (and revoke the old one), or rotate the webhook's or trigger's secret.

## Hire an AuraTeam agent

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/projects/my-project/agents" -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" -d '{"kind": "aurateam", "agent_id": "<agent id>", "role": "lead"}'
```

The agent must be in the project's workspace. Hiring needs an owner or admin. Its runs then get the project's instructions and memory index
(within a fixed budget) and the tools `project_memory_search` and `project_memory_get`. With `"can_write": true` it
also gets `project_memory_save`, for its own unpinned memories only, and never in runs for an end user. A memory that
somebody else edited is no longer the agent's to change. It never gets secret values.

It also gets the file tools: `project_file_list`, `project_file_read` and `project_knowledge_search`, and with
`"can_write": true` `project_file_write`, `project_file_move` and `project_file_delete`, for files it wrote itself.
An agent with a sandbox also gets `copy_to_sandbox` and, with `can_write`, `save_from_sandbox`. Each call checks the
hire again: a right you take away, an archived project or a closed organization holds from the agent's next call.

**Runs for end users** (calls, a web widget, anything with `X-AuraTeam-End-User`, and every run of an agent whose
`settings.serves_end_users` is on or that has a voice config) get **no** project instructions, memory or project
tools, unless an owner or admin sets `"end_user_read": true` on the hire (the response then carries a warning in
`data.warnings`). They never get `project_memory_save` or a tool that writes files. Work such a run hands on stays a
run for an end user: a delegated task, and a wake-up or reminder it plans, whichever agent does it. Hiring an agent that serves end users defaults to
`"can_read": false`.

## Limits

Defaults your operator may change: 50 instruction docs (100,000 characters each), 5,000 memories (20,000 characters
each), 100 secrets, 100 peers per project; memory index at session start 12,000 characters; 50 versions kept.
