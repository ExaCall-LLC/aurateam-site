# Sandboxes

A sandbox is an isolated computer an agent can use to run shell commands, edit files, write code and browse the web. Sandboxes are off by default; your platform operator turns them on for your org (org setting `features.sandbox_enabled`). Without it, sandbox calls return `403 SANDBOX_DISABLED`.

## Give an agent a sandbox

Use a workspace key or a company key with the `sandboxes:write` scope.

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID/sandbox" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "template": "coding",
    "lifecycle": "per_session",
    "timeout_minutes": 120,
    "resources": {"cpu": 2, "memory_gb": 4},
    "setup_commands": ["pip install pandas"]
  }'
```

| Field | Default | Meaning |
|---|---|---|
| `template` | `general` | `general`: shell, files and a browser. `coding`: shell, files, code execution and code intelligence. List them with `GET /v1/sandbox-templates`. |
| `lifecycle` | `per_session` | `per_session`: one sandbox per conversation. `persistent`: reused across conversations. |
| `timeout_minutes` | `60` | Idle time before the sandbox expires (1–1440). |
| `resources` | 2 CPU, 4 GB | Larger requests are lowered to the platform maximum (4 CPU, 8 GB by default). |
| `setup_commands` | `[]` | Commands to run when the sandbox starts. |

The sandbox starts automatically when the agent first needs it, and its tools are added to the agent. If it cannot start, the run fails with `SANDBOX_START_FAILED`. On voice calls, the sandbox starts when the call starts, and a per-session sandbox is released when the call ends.

A per-session sandbox is also removed as soon as nobody can come back to it:

- A **workflow** agent step (team members and the router's agent too) removes the sandbox it started when the step ends: done, failed or cancelled. A run waiting for an approval holds none, and a later step starts a new one, so keep what you need in the step's output or in the project's files. You can still continue a step's conversation from the agent's history; it gets a new, empty sandbox.
- A run started by a **trigger**, by a **subscription** that names no session, or by a **schedule** whose creator has left removes it when the run ends (not while it waits for an approval).
- If you opened such a sandbox yourself (the links of `GET /v1/sandboxes/{sandbox_id}/connect`, or a screen with a ticket), you **lose it when the step or run ends**.

Runs you can continue keep theirs until the idle time: chats, background API runs, the schedules of a current member and tasks handed to an agent. Persistent sandboxes are never removed this way.

`GET /v1/agents/{agent_id}/sandbox` shows the configuration. The same object is `config.sandbox`.

### Testing an agent with a persistent sandbox

A test is a run on the draft or on a version you choose by number, the live one included. It never touches the persistent sandbox: it gets a new, empty sandbox of its own for that conversation, so the files of the persistent sandbox are not there, and what the test writes does not reach it. The response says so (`load_warnings`, or the `tool_load_warning` event, code `SANDBOX_TEST_ISOLATED`). The test's sandbox is removed with the session (or with the call, or when an [agent test](../testing/agent-tests.md) result is done), else after a short idle time (15 minutes unless the platform operator changes it, never longer than `timeout_minutes`). The run stays a test after an approval, and so does a task it hands to another agent.

Only the run itself decides this: a plain message later in the same conversation is not a test.

An [alias](versions.md) other than `live`, such as `staging`, is real use. It shares the persistent sandbox while its template is the same as the live version's. With another template it gets a persistent sandbox of its own, and the live one is left as it is. A run that started before `live` or the alias moved to another version never replaces the sandbox they use now.

## Manage sandboxes directly

- `POST /v1/sandboxes` creates one (`workspace_id` required; optional `template`, `agent_id`, `resources`, `timeout_minutes`).
- An agent with a persistent sandbox has one per workspace. `POST /v1/sandboxes` naming that agent while it has one (starting or up) answers `409 AGENT_SANDBOX_EXISTS` with its id: use that one, or delete it first.
- `GET /v1/sandboxes?workspace_id=…` lists them (filter by `status`, `template`, `agent_id`, `session_id`).
- `GET /v1/sandboxes/{sandbox_id}` shows status and which services (`shell`, `vscode`, `vnc`) are ready.
- `DELETE /v1/sandboxes/{sandbox_id}` destroys it.

Status values: `creating`, `ready`, `active`, `stopped`, `failed`, `expired`. A new sandbox has 90 seconds to become ready.

## Watch or take over

- `GET /v1/sandboxes/{sandbox_id}/connect` returns links for the code editor, the remote desktop, the terminal and port previews.
- `POST /v1/sandboxes/{sandbox_id}/ws-ticket?screen=vscode|vnc|terminal` returns a single-use ticket valid for 60 seconds, for opening those screens from a browser.

## Limits

- At most **10 live sandboxes per org** by default. Beyond that: `429 SANDBOX_LIMIT_REACHED`, for a run too (a chat or a message to an agent used to answer `409 TOOL_LOAD_FAILED` there). Delete sandboxes you no longer need (`GET /v1/sandboxes` lists them), or wait for idle ones to expire. A workflow step or a background run that meets the limit (also one resumed after an approval) fails at once, without retries, and its error starts with `SANDBOX_LIMIT_REACHED`. The step's `on_error` still decides what follows: by default a failed step is skipped and the run goes on, with the error kept in that step's result; set `fail` to stop the run.
- Not ready yet: `400 SANDBOX_NOT_READY`.
