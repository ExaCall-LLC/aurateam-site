# Sandboxes

A sandbox is an isolated computer an agent can use to run shell commands, edit files, write code and browse the web. Sandboxes are off by default; your platform operator turns them on for your org (org setting `features.sandbox_enabled`). Without it, sandbox calls return `403 SANDBOX_DISABLED`.

## Give an agent a sandbox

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

`GET /v1/agents/{agent_id}/sandbox` shows the configuration. The same object is `config.sandbox`.

## Manage sandboxes directly

- `POST /v1/sandboxes` creates one (`workspace_id` required; optional `template`, `agent_id`, `resources`, `timeout_minutes`).
- `GET /v1/sandboxes?workspace_id=…` lists them (filter by `status`, `template`, `agent_id`, `session_id`).
- `GET /v1/sandboxes/{sandbox_id}` shows status and which services (`shell`, `vscode`, `vnc`) are ready.
- `DELETE /v1/sandboxes/{sandbox_id}` destroys it.

Status values: `creating`, `ready`, `active`, `stopped`, `failed`, `expired`. A new sandbox has 90 seconds to become ready.

## Watch or take over

- `GET /v1/sandboxes/{sandbox_id}/connect` returns links for the code editor, the remote desktop, the terminal and port previews.
- `POST /v1/sandboxes/{sandbox_id}/ws-ticket?screen=vscode|vnc|terminal` returns a single-use ticket valid for 60 seconds, for opening those screens from a browser.

## Limits

- At most **10 live sandboxes per org** by default. Beyond that: `429 SANDBOX_LIMIT_REACHED`. Delete sandboxes you no longer need, or wait for idle ones to expire.
- Not ready yet: `400 SANDBOX_NOT_READY`.
