# Nodes and developer node keys

A **node** is a runtime outside the platform's own process that runs agents for you and talks to AuraTeam over the node protocol: a developer's laptop today, hosted workers and devices later. A node never holds your organization's secrets: no provider keys, no vault values, no webhook secrets. Model and tool calls that need them are made by the platform on the node's behalf, and the platform checks policy and budget on every one of them.

A node signs in with a **node key**. There are two kinds: the **developer node key**, for running a published agent version on your own laptop against a test environment, and the **device node**, which the AuraTeam desktop app creates for the person who signed in to it (see [Device nodes](#device-nodes-the-desktop-app)).

## Developer node keys

- Only where the platform setting `node.dev_keys_enabled` is on. It is off by default.
- **Never in production.** A production deployment refuses developer keys whatever that setting says: issuing one, exchanging one for a token, and every call a developer node makes.
- Issued by an org `owner` or `admin`, signed in as a person. The node acts as that person, so an API key cannot create one (`403 NODE_OWNER_MUST_BE_PERSON`).
- Every developer key expires, after at most `node.dev_key_max_days` days (14 by default).
- The key is shown **once**. Keep it in your system keychain.

A key looks like `atn_stg_3f9a1c2b7d4e_…`. The part after `atn_` names the environment it was issued in (`prd`, `stg` or `dev`), then a public key id. A key only works in the environment that issued it. Node keys are not API keys: they work only at `POST /v1/nodes/token`.

### Create a key

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/nodes" \
  -H "Authorization: Bearer $AURATEAM_USER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name": "My laptop", "workspace_id": "ws_123", "expires_in_days": 7}'
```

The answer (`201`) holds `node` (its id, `key_prefix`, owner, expiry) and `key`, the full key. You will not see `key` again.

| Field | Meaning |
|---|---|
| `name` | A name you will recognise. |
| `workspace_id` | The workspace the node works in. A workspace key always uses its own. |
| `expires_in_days` | Optional. 1 to `node.dev_key_max_days` (the default). |

### List, inspect, rotate, revoke

| Request | What it does |
|---|---|
| `GET /v1/nodes` | The workspace's nodes, newest first. Add `include_revoked=true` to see revoked ones too. |
| `GET /v1/nodes/{node_id}` | One node. |
| `POST /v1/nodes/{node_id}/rotate-key` | A new secret for the same key id; the new key is in the answer once. `reason: "routine"` keeps the old key working for `node.key_rotation_overlap_seconds`. `reason: "compromise"` stops the old key at once and ends every token the node holds. |
| `DELETE /v1/nodes/{node_id}?reason=…` | Revoke the node (`compromise`, `retired`, `owner_left` or `other`). Its key and every token it holds stop working at once, on every server, and every run it was running ends (see [Runs on a node](#runs-on-a-node)). The node stays listed as revoked; it is never deleted. Revoking twice changes nothing. |

All of these need an org `owner` or `admin` (or an `admin` API key with `nodes:admin`; reading needs `nodes:read`). Another workspace's node, or another organization's, answers `404`.

## Device nodes (the desktop app)

When you sign in to the AuraTeam desktop app, it connects your computer as a **device node**. A device acts only as you: it is never offered anyone else's work, and it has your permissions, not more. Unlike developer keys, devices work in production.

- **One per app install, in each company.** Installing the app again (or signing in again on the same install) replaces the old node of that install, whose key stops working.
- **It lasts only as long as your access.** A device stops at once when you are removed from the company, or when the sign-in key that connected it is removed (disconnecting that computer, or signing in again on it). It pauses while the company is suspended.
- **You manage your own.** In Studio, open your settings → **My devices**: each device shows its name, operating system, app version, whether it is online and when it was last seen. **Revoke** disconnects it at once and ends any run it was doing. Nobody else sees your list; an admin can revoke a device of someone who has left, but cannot see or rotate its key.
- **The key** is created by the app when it enrols, shown to the app once, and kept in your system keychain. It expires after `node.device_key_days` days (365 by default); the app then asks you to sign in again.
- **If you sign in with your organization's single sign-on** and your company is not connected to it for this, the key lasts `node.device_unlinked_key_days` days (7 by default), then you sign in again. In a connected company, the platform asks your sign-in service each time the device renews its connection: if you were removed there, the device stops. If that service cannot be reached, a device it recently allowed keeps working for `node.device_qauth_grace_seconds` (one hour by default).
- **Limits.** At most `node.device_max_per_person` devices per person in each company (10) and `node.device_enrol_per_hour` enrolments an hour (10).
- **Switching it on.** Device nodes are **off** until a platform administrator turns on `node.device_nodes_enabled`; and names your organization in `node.device_nodes_org_ids` (`*` allows every organization; an empty list allows none). When off, no device can enrol and existing ones are refused.

### Enrol (for app builders)

The signed-in person, or the person's own key from `aurateam login` (it needs the `nodes:device` scope), calls the following. A device enrolled with a login key expires no later than that key.

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/nodes/devices" \
  -H "Authorization: Bearer $AURATEAM_USER_TOKEN" -H "Content-Type: application/json" \
  -d '{"name": "Salma'"'"'s MacBook", "install_id": "3f9a1c2b7d4e5a6b", "os": "macOS 15.2", "app_version": "0.1.0"}'
```

The answer (`201`) holds `device` and `key`, shown once. `GET /v1/nodes/devices` lists your devices (`?include_revoked=true` adds revoked ones). `DELETE /v1/nodes/devices/{id}` revokes one of yours. A device exchanges its key for tokens at `POST /v1/nodes/token`, like any node.

| Code | Status | Meaning |
|---|---|---|
| `DEVICE_OWNER_MUST_BE_PERSON` | 403 | Use your own sign-in (or your own login key), not another API key. |
| `DEVICE_NODES_DISABLED` | 403 | `node.device_nodes_enabled` is off. |
| `DEVICE_NODES_NOT_ENABLED_FOR_ORG` | 403 | Your organization is not on `node.device_nodes_org_ids`. |
| `DEVICE_LIMIT_REACHED` | 409 | Too many devices: remove one in My devices. |
| `DEVICE_KEY_NOT_ROTATABLE` | 403 | A device's key is replaced by its owner enrolling again. |
| `NODE_OWNER_NOT_MEMBER` | 403 | You are no longer a member of the device's company. |
| `NODE_LOGIN_KEY_REVOKED` | 403 | The sign-in key that connected the device was removed: sign in again. |
| `COMPANY_SUSPENDED`, `COMPANY_NOT_ACTIVE` | 403 | The company is suspended or not active. The device is not revoked. |

## Node tokens

A node exchanges its key for a short-lived **node token**:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/nodes/token" -H "Authorization: Bearer $AURATEAM_NODE_KEY"
```

The answer holds `token`, `expires_in` (seconds, `node.token_ttl_seconds`, 900 by default), `refresh_after_seconds` (ask again after this), `session_max_seconds` and the node's id and workspace. A node token is not a user token: it is refused on every other endpoint, and user tokens and API keys are refused here (`401 NODE_KEY_REQUIRED`).

Each exchange checks the node again: not revoked, not expired, developer keys allowed here, and its owner still an `owner` or `admin` of the organization (and of the node's company). If the owner has left or is no longer an owner or admin, the token is refused and **the node is revoked** (`owner_left`); giving the person the role back does not bring the node back: create a new key.

### Limits and backoff

- At most `node.token_rate_per_minute` requests a minute (10 by default) from one client address, whatever the key; more get `429`.
- Wrong keys from one address for one key id: after `node.token_backoff_after_failures` (3 by default), each further wrong key is answered `429` with a `Retry-After` that doubles from 1 second up to `node.token_backoff_max_seconds` (5 minutes). Wrong keys are forgotten after `node.token_backoff_window_seconds` (15 minutes).
- **Nothing is ever locked.** The right key is always accepted, even from an address that is backing off. A key id is public, so no one can shut your node out by sending wrong keys for it.
- An unknown key and a wrong secret get exactly the same answer.

Every issue, rotation, revocation, token issued and token refused is written to the [audit log](audit-log.md) (`resource_type` `node`), with the client address.

## Runs on a node

When a developer node starts a run, the platform checks it as it checks a message sent to the agent's API:

- the organization's message rate limit (`limits.message_rate_limit_per_minute`), shared with messages sent over the API;
- the node's owner is still an `owner` or `admin`, and the node's company is active;
- the conversation is not busy: while a node runs a conversation, a message to that conversation answered in the request gets `409 SESSION_BUSY`, and a background message waits until the node run has finished. In the same way, a node cannot start a run in a conversation that is being answered;
- a run slot: a node run counts towards `runtime.max_concurrent_runs_per_org` and `runtime.max_concurrent_runs_per_agent`, like a background run.

If the node loses its connection (a laptop closed, a network cut), its run waits for it for `node.device_lease_grace_seconds` (5 minutes by default). A node that comes back in time carries on. After that the run ends as **`interrupted`**: it is not failed and it is not started again elsewhere. Revoking a node ends its runs at once: `interrupted`, or `failed` and kept for review when the reason is `compromise`.

While a run is on a node, its answer and tool steps appear in the run's live stream, and, when the agent has tracing on, its steps appear in the run's trace (marked as reported by the node). For an agent with output guardrails the live stream does not show the answer or what the tools returned. A very long run stops streaming after `node.run_stream_max_bytes` of live output or `node.run_stream_max_events` events; the run itself carries on. Tool output, error text and trace text from a node are masked the way they are for a run in the cloud (credential-like fields and secret variables). A computer can upload `node.trace_uploads_per_minute` trace batches a minute; more are refused for a while, and a span whose time is far outside the run is refused.

## Running a chat on your device

When the desktop app is connected it tells AuraTeam how many chats it can take at once (one, unless you set `"concurrent_runs"` to 2, 3 or 4 in the app's `device.json`). A chat you place on your device (below) is then taken by the app, which runs the agent on your computer:

- The agent's model is called through AuraTeam: there is no model key on your computer, and the agent never uses one it finds there. The agent sees the **name** of your folder and can use only the device tools of your folder (next section); nothing else of your computer, no environment variable and no path, is given to it. The agent's own platform tools, skills and knowledge are not run on a device yet.
- Anything that changes a file or runs a command asks you first; the run waits for your answer. Declining tells the agent so and the run goes on.
- The answer streams to Studio as for any chat, and the run has its trace when the agent traces its runs.
- **Stop** ends the run on your computer, and so does closing the app (the chat ends as interrupted and is not started again). If your connection drops, the app waits for it and the run goes on; after `device_lease_grace_seconds` without your device the run ends as interrupted.
- The device's health (`state`, `active_runs`) is read by the app on the local address it starts the sidecar with; there is nothing to set up.

## The local tools of a device

A **device** node (the AuraTeam desktop app on your computer) can give an agent local tools: read, list and search files, edit files, run commands and use git, always inside **one folder you choose in the app**. The folder is set only on your computer; an agent, a run or the platform cannot change it. The **file tools** cannot reach outside it (a link inside the folder that leads out of it is refused too). **A command can**: it runs as you, so it can reach anything you can on your computer, including files outside the folder. The approval for a command says so.

- Reading, listing and searching run without asking.
- Writing, editing, moving or deleting a file, running a command and changing a git repository **ask you first**. Nothing runs until you answer; if you decline, the agent is told so.
- Files such as `.env`, private keys and the `.git` folder itself are hidden from the file tools.
- Results are cut at 64 KB, a file larger than 4 MB is read in parts, and a command is stopped after at most 10 minutes. A command gets only a few environment variables (no AuraTeam key or token).
- A command is not sandboxed or limited to the folder: it can do what you can do on your computer. Read what you approve.
- Git works only when the folder itself is a repository (it has a `.git` of its own).
- The agent reads git through a few fixed operations (status, history, differences, one commit, who changed each line, branches). They leave out the files that are hidden from the file tools, by name, in old commits too. If someone saved a copy of a secret in a file with an ordinary name, the agent can read that copy.
- If the repository's own git settings include one that can run a program or send git somewhere else (a filter, for example), the agent cannot read it this way and is told which setting. It can still ask you to run the git command.
- A project that uses Git LFS is read without running Git LFS, so a large file may show as changed. The agent is told this.
- When a git command would take in files that are hidden from the agent (with add, commit or stash), or could delete or overwrite them (any git command that changes files already there, such as checkout, switch, merge, rebase, pull, clean, reset --hard or rm), the question says so, names the hidden files when it can list them, says when its list is incomplete, and always asks. A command counts as harmless only when every option in it is spelled exactly as on a short list; an abbreviation, a `--no-` form or combined flags always get the warning. Git commands that would print file content (such as `commit -v`, `stash show`, `commit -p` or `rebase --show-current-patch`) are not available. A repository whose remote has its own fetch or push setting is shown that setting and always asks.
- Where "always allow" is offered, remember: files the agent writes may run later, when you build or test the project.
- From your personal git settings only your name, email and ignore list are used. If the project needs a filter that is set up only in your personal settings (such as Git LFS), the approval says it will not run.
- When you are asked to approve a command, every part of it is on its own numbered line, and characters that could hide or reorder text are written as codes such as `\u{202e}`. For a git command you also see the repository's settings that git may use to run programs.
- Only you can approve what runs on your computer, signed in as yourself: not another admin of your organization, and not an API key (not even yours). The question appears in your requests list and in Studio; an answer from anyone else is refused (`APPROVAL_OWNER_ONLY`, 403) and never reaches your computer. A question nobody answers within `node.approval_wait_seconds` (24 hours by default) is denied.
- "Always" never covers files that can run code or change how git behaves (package files, build and CI files, shell start-up files, git settings files and the like): those ask every time.

## Errors

| Code | Status | Meaning |
|---|---|---|
| `DEV_KEYS_REFUSED_IN_PRODUCTION` | 403 | This is a production deployment: developer keys never work here. |
| `DEV_KEYS_DISABLED` | 403 | `node.dev_keys_enabled` is off. |
| `NODE_OWNER_MUST_BE_PERSON` | 403 | Sign in as a person to create a developer key. |
| `NODE_KEY_REQUIRED` | 401 | The token endpoint takes a node key, not a user token or API key. |
| `NODE_KEY_INVALID` | 401 | Not a valid node key. |
| `NODE_KEY_WRONG_ENVIRONMENT` | 401 | The key was issued in another environment. |
| `NODE_KEY_EXPIRED` | 403 | The key has expired: create a new one (a device: sign in to the app again). |
| `SIGN_IN_AGAIN` | 403 | Enrolling a device: the sign-in behind this login key is too old. Sign in again. |
| `NODE_NOT_ALLOWED_BY_ORGANIZATION` | 403 | Your organization's sign-in service no longer allows this device. |
| `NODE_SIGN_IN_CHECK_NOT_SET_UP` | 403 | The company is connected to single sign-on but not set up to check devices; ask your administrator. |
| `NODE_SIGN_IN_CHECK_UNAVAILABLE` | 503 | The sign-in service can't be reached: try again shortly. |
| `NODE_REVOKED` | 403 | The node was revoked. |
| `NODE_OWNER_NOT_MEMBER` | 403 | The person the node acts as is no longer a member; the node is revoked. |
| `NODE_OWNER_NOT_ADMIN` | 403 | The person the node acts as is no longer an `owner` or `admin`; the node is revoked. |
| `RATE_LIMIT_EXCEEDED` | 429 | Too many token requests from this address, or too many wrong keys: wait for `Retry-After`. |
| `NODE_TOKENS_UNCONFIGURED` | 503 | This deployment has no node token signing key yet (an operator sets it). |

## Settings

Platform settings in the `node` category (admin portal → Settings → Nodes): `dev_keys_enabled`, `dev_key_max_days`, `token_ttl_seconds`, `token_refresh_ratio`, `session_max_seconds`, `token_rate_per_minute`, `token_backoff_after_failures`, `token_backoff_max_seconds`, `token_backoff_window_seconds`, `key_rotation_overlap_seconds`, `revocation_cache_seconds`, `device_lease_grace_seconds`, `approval_wait_seconds`, `approval_max_open_per_run`, `run_stream_max_bytes`, `run_stream_max_events`, `trace_uploads_per_minute`, `trace_max_spans`, `trace_max_bytes`, `model_run_token_budget`, `model_run_cost_budget`, `max_concurrent_jobs`, and for devices `device_nodes_enabled`, `device_nodes_org_ids`, `device_key_days`, `device_unlinked_key_days`, `device_qauth_grace_seconds`, `device_qauth_throttle_grace_seconds`, `device_qauth_per_person_per_minute`, `device_qauth_per_company_per_minute`, `device_max_per_person`, `device_enrol_per_hour`.

A run on a developer's device calls its model **through AuraTeam**: the provider key stays on the platform, the cost is added to the run like any other run, and the run's budget is enforced here: `model_run_token_budget` (tokens) and `model_run_cost_budget` (USD) cap what one device run may spend in total (0 = no limit); past either, the next model call is refused. `model_call_max_output_tokens` caps one answer. There is also a limit per day (the last 24 hours) for each device (`model_device_daily_cost_budget`) and for each company's devices together (`model_company_daily_cost_budget`). A model with no price in the catalogue cannot be used on a device while a cost limit is set.

A run started in Studio on a developer's device is **offered to that device only**: if the device is offline or full the run is refused; Cancel in Studio stops it on the device (a device that does not stop is not waited for: the run ends as cancelled after a few seconds and the device can no longer do anything for it); and if the device stays away longer than `device_lease_grace_seconds` the run ends as `interrupted` and is never started again elsewhere.

**Running a chat on your own device.** Send a message with `placement: {"this_device": true}` (or `{"node": "<your device id>"}`) and it runs on your computer instead of in the cloud. The answer is `202` with the run id; follow it with `GET /v1/runs/{run_id}/stream` and stop it with `POST /v1/runs/{run_id}/cancel`. Only you can do this, signed in as yourself, and only on your own device: an API key, another person's `user_id` or someone else's device is refused (`403 PLACEMENT_FORBIDDEN`, or `404` for a device that is not yours). It does nothing while device nodes are off (`403 DEVICE_NODES_DISABLED`). If your device is not connected the answer is `409 NODE_OFFLINE` and nothing is started. If it goes away during the run, the run waits `device_lease_grace_seconds` for it, then ends as `interrupted`; it is never started again in the cloud or on another device. A device that rejected its last three runs is left alone for five minutes (`409 NODE_REJECTING`). Send an `Idempotency-Key` header to retry safely: a repeated key with the same message returns the run already placed (`duplicate: true`) and makes nothing new; the same key with another message is `409 IDEMPOTENCY_KEY_REUSED`. A conversation made for a request that your device then refuses is not kept. Your device receives the agent's instructions and that one conversation, because it runs the agent; members of the workspace can already read an agent's instructions through the agent API. A conversation remembers where its last message ran: `GET /v1/agents/{id}/sessions` (and the single-session read) returns `placement` (`device` or `cloud`), `node_id` and `node_name` (the device's name when the message was placed), so Studio shows "This Mac" in every browser. The desktop app also reports the name of the folder it works in (never the path), which `GET /v1/nodes/devices` returns as `folder`.

The node protocol has its own settings in the same category (heartbeats, frame size, calls in flight, messages per second, the replay buffer, reconnect delays, the oldest runtime accepted, withdrawn protocol versions, how long call results are kept); they are advanced settings and rarely need changing.
