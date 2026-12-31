# Versions, aliases and rollback

Every agent has **versions**. A version is a saved copy of everything the agent runs: its instructions, model, settings, voice, variables, guardrails, and the tools, MCP servers, skills and knowledge bases attached to it. A version never changes once it exists.

An **alias** is a name that points at one version. The `live` alias always exists: it is what runs when you don't ask for anything else. You can add your own aliases, such as `staging`. Use aliases for environments; you don't need a second workspace for them.

What you edit (with `PATCH /v1/agents/{agent_id}`, the tool, skill and knowledge endpoints, and so on) is the agent's **draft**.

## Publishing

How the draft becomes a version depends on the **publish mode**:

| Mode | What happens when you save a change |
|---|---|
| `auto` (default) | The change is published at once as a new version, and `live` moves to it. The next run uses it. |
| `manual` | The change stays in the draft. Runs keep using the version `live` points to until you publish. |

The mode is chosen in this order: the agent's `config.publish_mode`, then the workspace setting `settings.versions.publish_mode`, then the platform setting `versions.publish_mode`.

Changing the publish mode, on the agent or on the workspace, needs an org **owner or admin**. When you create an agent, you may ask for `manual`, or for the mode the agent would get anyway; asking for `auto` where the effective mode is `manual` needs an owner or admin. Only an owner or admin can fix an agent to `auto`: for anyone else, including an agent created from a blueprint, it follows the workspace, so a later switch to `manual` applies to it too. A settings form that sends `config` without `publish_mode` keeps the agent's mode.

In `manual` mode, a save that changes a safety setting (guardrails, run traces or request recording, a tool's approval, a skill, or a detached tool) answers with a `publish_warning` field: the change is in the draft, and `live`, what runs, is unchanged until someone publishes.

Publish the draft yourself (owner, admin or builder; scope `agents:write`):

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID/versions" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"notes": "Shorter greeting"}'
```

The answer is `201` with the new version. If the draft is the same as the version `live` points to, nothing is published: the answer is `200` with `"created": false` and that version.

See the draft and whether it differs from `live` with `GET /v1/agents/{agent_id}/versions/draft`.

### Publish only what you checked

Publishing takes the draft as it is at that moment, so a change somebody saved after you looked goes live too. To prevent that, send the `content_hash` you got from `…/versions/draft`:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID/versions" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"expected_content_hash": "'"$CONTENT_HASH"'"}'
```

If the draft now has another hash, the answer is `409` `DRAFT_CHANGED`, `data.content_hash` is the draft's current hash and nothing is published. Read the draft again, check it, and publish with the new hash. Renaming a resource the agent uses changes the hash too, because resources are compared by name. Without the field, publishing works as before.

The hash describes what the agent does, not its bytes: a change only to spaces or line breaks in a text keeps the hash, and it covers a resource only by its type and name, plus the agent's own overrides and approval on that link. So replacing a tool or knowledge base with another of the same name keeps the hash, whatever the other's settings or content.

This check applies to publishing. In `auto` mode every save is published at once. Switching a `manual` agent to `auto` publishes its pending draft **immediately**, in the same request. When the mode comes from the workspace or platform setting and that setting changes to `auto`, the draft is published with the agent's next saved change, or by the sweep that runs after a platform update. Alias moves and rollbacks point at a version you name by number.

## Listing versions

- `GET /v1/agents/{agent_id}/versions` lists versions, newest first. Each one shows the aliases that point at it.
- `GET /v1/agents/{agent_id}/versions/{number}` returns one version with its full definition (`snapshot`). Secret variable defaults (`secret__*`) are masked.
- `GET /v1/agents/{agent_id}/aliases` lists the aliases and the version each one points to.
- `GET /v1/agents/{agent_id}/aliases/{alias}/history` lists every move of one alias, newest first.

Each version has a `content_hash`. Two versions with the same definition have the same hash, even in another workspace: resources are compared by name, not by id.

## Rolling back

Point `live` back at an earlier version. The next run uses it. Rolling back, publishing, and creating, moving or removing an alias need the **owner, admin or builder** role (an API key with the `admin` role or a builder key), and the `agents:write` scope. A member, or a member key, gets `403` whatever its scopes. Each one is written to the audit log (`agent_rollback`, `agent_alias_move`, `agent_alias_delete`, `agent_version_publish`).

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID/rollback" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"version": 3}'
```

- In `auto` mode, rolling `live` back also **resets the draft** to that version (`"draft_reset": true`). Your next save builds on the version you rolled back to, so it does not bring the bad change back.
- In `manual` mode the draft is left as it is.
- To roll back another alias, send `"alias": "staging"`.
- If the version uses a tool instance, MCP server, skill or knowledge base that no longer exists or is archived, the rollback is refused with `409 VERSION_REFERENCES_MISSING`. The answer's `data.missing` lists each one (`type`, `id`, `state`).

## Other aliases

- `PUT /v1/agents/{agent_id}/aliases/{alias}` with `{"version": 4}` creates the alias or moves it.
- `DELETE /v1/agents/{agent_id}/aliases/{alias}` removes it. `live` cannot be removed (`409 ALIAS_REQUIRED`).
- Alias names are 1 to 63 lower-case letters, digits or dashes, starting with a letter.
- An agent has at most 20 aliases, `live` included (platform setting `versions.max_aliases_per_agent`). One more answers `422 TOO_MANY_ALIASES`; moving an existing alias is always fine.
- An alias always points at a version of its own agent. The history of an alias is never changed or removed; it keeps the version numbers even if a version row is gone.

## Choosing what a message runs

`POST /v1/agents/{agent_id}/messages` runs `live` by default. You can ask for something else:

| You send | It runs |
|---|---|
| `"version": "4"` in the body, `?version=4`, or the header `AuraTeam-Agent-Version: 4` | Version 4 |
| `"alias": "staging"` in the body, or `?alias=staging` | The version `staging` points to |
| `"version": "draft"` | The draft |

Asking for anything but `live` needs the `agents:test` scope for an API key or a person signed in through your identity provider, and the owner or admin role for a person signed in to AuraTeam directly. Without it the answer is `403`. Everyone else always runs `live`, so a rollback stays in force for them. Asking for `"alias": "live"` is always allowed. For what this means for an agent's persistent sandbox, see [Sandboxes](sandboxes.md#testing-an-agent-with-a-persistent-sandbox).

A version that does not exist answers `404 VERSION_NOT_FOUND`, and an unknown alias `404 ALIAS_NOT_FOUND`. There is no fallback to `live`.

## What runs and sessions record

- Each run records the version it ran (`agent_version_id`) and how it was chosen (`resolved_via`: `alias:live`, `alias:staging`, `version:4` or `draft`).
- A background run (`"background": true`), a schedule, a trigger and a subscription pick their version when the run is accepted. Every retry of that run uses the same version.
- A paused run continues on the version it started on.
- Each session records the version it started on. When a later message runs another version (for example, `live` moved), the session opens a new **segment**. See them with `GET /v1/agents/{agent_id}/sessions/{session_id}/segments`.

## Voice calls

A call keeps one version from start to end, even if `live` moves during the call. The next call starts on the version `live` points to then. This holds for calls streamed to AuraTeam (mode 1) and for calls run by your own voice runtime (mode 2).

A voice request that names a session keeps that session's version only while its call is going on: the call is in progress on AuraTeam, or the session was active within the last `versions.repin_after_idle_minutes` (default 30). A request into an older session runs `live`, and the session opens a new segment (`repin`). Voice knowledge search (`search_knowledge`) searches the knowledge bases of the version the call runs.

### Try another version, or the draft, on a browser call

Ask for it when you get the stream ticket, with `version` in the body:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID/voice/stream-ticket" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"version": "draft"}'
```

```json
{"data": {"ticket": "vst_…", "expires_in": 60, "stream_path": "…", "version": "draft"}}
```

> **A draft call is a real call.** Until there is a test mode, its tools really act and webhooks fire, and it counts like any other call in transcripts, analytics, billing and limits. Leaving out `from`, `to` and `direction` does not make a phone call a test.

- `version` is the number of a published version, or `"draft"`. Without it, or with `"live"`, the call runs `live` as before.
- It needs the same permission as running a version from a message: the `agents:test` scope, or the owner or admin role for a person signed in to AuraTeam directly.
- It is for browser calls only. Together with `from`, `to` or `direction` it answers `422`. A phone call always runs `live`.
- **Your client must check that the ticket answer repeats `version`.** An older server ignores `version` and runs `live`, without an error. An answer without it means the choice was not taken: do not open that call.
- A ticket with a chosen version lives 2 minutes at most.
- The choice is made when the ticket is made. The whole call keeps it, and editing the draft during the call changes nothing for that call. It cannot be set or changed from the stream itself.
- The call, its record (`GET /v1/voice/calls`) and its `call.*` events carry `agent_version`: `"draft"` or the number. Other calls do not have the field.
- The session is not moved to that version: a later message or voice turn on the same session runs what it would have run anyway.
- Such a call is a test: it gets a [sandbox of its own](sandboxes.md#testing-an-agent-with-a-persistent-sandbox) and never touches the agent's persistent one.
- For a draft call AuraTeam keeps a copy of the draft, never listed as a version and never returned by the API. It is deleted 7 days after its last use (platform setting `versions.test_snapshot_retention_days`). What you remove from the draft, a secret included, stays in a copy already made until then. If a secret must stop working at once, change it where it was issued.

## Workspaces that share an agent

An agent shared into another workspace runs the same version there. That workspace's overrides are applied on top, one level deep: a section such as `voice` is merged key by key; any other value, lists included, replaces the agent's.

The scope's `effective_config` (shown when you share the agent) is the version `live` pointed to when you shared it, with the overrides merged the same way.

> **Changed in this release.** Before versions, a shared workspace's override replaced a whole top-level section (for example all of `voice`). Now only the keys the override names change.
