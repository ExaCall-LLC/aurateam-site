# Nodes and developer node keys

A **node** is a runtime outside the platform's own process that runs agents for you and talks to AuraTeam over the node protocol: a developer's laptop today, hosted workers and devices later. A node never holds your organization's secrets: no provider keys, no vault values, no webhook secrets. Model and tool calls that need them are made by the platform on the node's behalf, and the platform checks policy and budget on every one of them.

A node signs in with a **node key**. In this release the only kind is the **developer node key**, for running a published agent version on your own laptop against a test environment.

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

## Errors

| Code | Status | Meaning |
|---|---|---|
| `DEV_KEYS_REFUSED_IN_PRODUCTION` | 403 | This is a production deployment: developer keys never work here. |
| `DEV_KEYS_DISABLED` | 403 | `node.dev_keys_enabled` is off. |
| `NODE_OWNER_MUST_BE_PERSON` | 403 | Sign in as a person to create a developer key. |
| `NODE_KEY_REQUIRED` | 401 | The token endpoint takes a node key, not a user token or API key. |
| `NODE_KEY_INVALID` | 401 | Not a valid node key. |
| `NODE_KEY_WRONG_ENVIRONMENT` | 401 | The key was issued in another environment. |
| `NODE_KEY_EXPIRED` | 403 | The key has expired; create a new one. |
| `NODE_REVOKED` | 403 | The node was revoked. |
| `NODE_OWNER_NOT_MEMBER` | 403 | The person the node acts as is no longer a member; the node is revoked. |
| `NODE_OWNER_NOT_ADMIN` | 403 | The person the node acts as is no longer an `owner` or `admin`; the node is revoked. |
| `RATE_LIMIT_EXCEEDED` | 429 | Too many token requests from this address, or too many wrong keys: wait for `Retry-After`. |
| `NODE_TOKENS_UNCONFIGURED` | 503 | This deployment has no node token signing key yet (an operator sets it). |

## Settings

Platform settings in the `node` category (admin portal → Settings → Nodes): `dev_keys_enabled`, `dev_key_max_days`, `token_ttl_seconds`, `token_refresh_ratio`, `session_max_seconds`, `token_rate_per_minute`, `token_backoff_after_failures`, `token_backoff_max_seconds`, `token_backoff_window_seconds`, `key_rotation_overlap_seconds`, `revocation_cache_seconds`, `device_lease_grace_seconds`.

The node protocol has its own settings in the same category (heartbeats, frame size, calls in flight, messages per second, the replay buffer, reconnect delays, the oldest runtime accepted, withdrawn protocol versions, how long call results are kept); they are advanced settings and rarely need changing.
