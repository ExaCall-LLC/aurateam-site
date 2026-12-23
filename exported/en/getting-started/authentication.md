# Authentication and access

Every request to `/v1` carries one header:

```text
Authorization: Bearer <token>
```

The token is either a **user token** (for a signed-in person) or an **API key** (for your servers). API keys start with `at_`.

In these docs, examples use two environment variables:

```bash
export AURATEAM_BASE_URL="https://<your AuraTeam API host>"
export AURATEAM_API_KEY="at_…"
```

## User tokens

Exchange an email and password for a token:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/auth/token" \
  -H "Content-Type: application/json" \
  -d '{"email": "you@example.com", "password": "…"}'
```

The response `data` holds `access_token`, `token_type` (`"bearer"`), `expires_in` (seconds; one hour by default) and the `user`. There is no refresh endpoint: when the token expires, request a new one.

- `GET /v1/auth/me` returns the signed-in user.
- `PATCH /v1/auth/me` updates your own profile (`name`, `job_title`, `department`, `bio`, `preferences`).

## Single sign-on

When your organization uses single sign-on (AuraTeam's sign-in service), people sign in to the Studio with **Sign in
with single sign-on** instead of a password. Calls then carry the sign-in service's token and one more header naming
where you act: `X-AuraTeam-Context: <your organization id, or a company id>`. `GET /v1/auth/contexts` lists the places
you can choose.

**Your existing account carries over.** The first time you sign in with single sign-on, AuraTeam links it to the
password account with the same email in your organization, so your conversations, memory and history stay yours. It
links only when:

- the sign-in service says your email is **verified**;
- your role there is the same as, or above, your role in AuraTeam;
- exactly one account of your organization has that email, and no other sign-in has taken it.

| Answer | Meaning | What to do |
|---|---|---|
| `403 IDENTITY_LINK_PENDING` | Your account can't be linked yet | Verify your email at the sign-in service, or ask your administrator for the same role as before |
| `403 IDENTITY_LINK_CONFLICT` | Another sign-in already uses that account, or two accounts share the email | Your administrator has been alerted; ask them to sort it out |

A sign-in through a **company's** own sign-in organization never links by email. If the same person (the same sign-in
identity) already has an account in your organization, they get that same account, so their history stays together;
otherwise they are a person of that company only. A company sign-in never gives access to another company or to
organization-level governance.

### Turning passwords off

The org setting `auth.password_login` (on by default) turns password sign-in off for your organization only. Off:

- `POST /v1/auth/token` refuses your organization's people with the same `401` as a wrong password (so it never confirms a password);
- tokens from password sign-in stop working within a minute (`401 PASSWORD_LOGIN_OFF`);
- single sign-on, API keys and other organizations are not affected.

Only the organization's **owner, signed in with single sign-on**, can turn it off, and only once every password account
has signed in with single sign-on once (`409 PASSWORD_LOGIN_UNLINKED_USERS` says how many have not). Turning it back on
works for 30 days: passwords are kept that long after the switch.

```bash
curl -X PATCH "$AURATEAM_BASE_URL/v1/settings/auth/password_login" \
  -H "Authorization: Bearer $SSO_TOKEN" -H "X-AuraTeam-Context: $ORG_ID" \
  -H "Content-Type: application/json" -d '{"value": false}'
```

## API keys

Create keys with `POST /v1/api-keys`. You need the `admin` or `owner` role.

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/api-keys" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"name": "support-backend", "workspace_id": "<workspace id>", "role": "member"}'
```

| Field | Meaning |
|---|---|
| `name` | Required. A label for the key. |
| `workspace_id` | Set it for a **workspace key**. Leave it empty for a **tenant-wide key**, which holds governance scopes only (see below). |
| `company_id` | Set it for a **company key**: the key reaches that company only. See [Company API keys](../more/companies.md#company-api-keys). |
| `role` | `member` (default), `builder` or `admin`. A `builder` key passes where a company builder person does (publish versions, voice styles, voices, webhooks) and never where only `admin` or `owner` is accepted (keys, members, providers, guardrails, recording). |
| `scopes` | Default `["all:all"]`. See [Scopes](#scopes). |
| `description`, `expires_at` | Optional. Without `expires_at` the key never expires. |

The response contains the full key in `data.key`. **It is shown only once.** Store it in your secret manager. Later reads return only `key_prefix`.

- `GET /v1/api-keys` lists keys. `DELETE /v1/api-keys/{key_id}` revokes one at once.
- A revoke also cancels the runs that act for the key and **have not started**: the key's own runs, the queued runs of
  the schedules, triggers and subscriptions made with it, and delegated tasks. Each is cancelled with the reason
  `the API key it acts for was revoked` and sends `run.cancelled` with that `reason` (a workflow run shows the reason in its `error`). A
  run that has started goes on to its end, also while it retries or waits for an approval. Deleting a project does the
  same for the project's keys. A key that expires, that `aurateam login` replaces, or that goes because its person was
  removed cancels nothing.
- You cannot create a key with a higher role than your own.
- A workspace key can only create keys for its own workspace, and a company key for its own company.
- API keys and personal access tokens made for sign-in (`qak_…`) are not accepted: `401 CREDENTIAL_TYPE_NOT_ACCEPTED`.
- A **tenant-wide key** (no company, workspace or project) governs only: its scopes are limited to `org`, `companies`, `api_keys`, `providers` and `audit`. Creating one with a work scope is `422 INVALID_SCOPES`, and a tenant-level caller naming a company, workspace or project in the body gets `403 TENANT_GOVERNS_ONLY`. Work keys (company, workspace, project) are made inside a company: a company admin makes keys for their company ([Company API keys](../more/companies.md#company-api-keys)).
- A key never has the `owner` role. Owner-only actions need a signed-in owner.

### Scopes

Every API key carries a list of **scopes**. Each route needs one, and a key without it gets `403` with the error code `INSUFFICIENT_SCOPE`. The message names the scope the route needs. Scopes narrow what a key may do; they never lift its role. A key still needs the right role (and workspace) as before.

User tokens are not scope-checked: a signed-in person's role decides.

A scope is `<resource>:<action>`. List the whole catalogue with `GET /v1/api-keys/scopes` (keys need `api_keys:read`). It returns each resource, its actions and descriptions.

| Resource | Actions | Covers |
|---|---|---|
| `org` | `read`, `admin` | the organization, its users and org settings |
| `workspaces` | `read`, `write` | workspaces |
| `companies` | `read`, `write` | [companies](../more/companies.md) and, for a tenant admin, their members (tenant-wide keys) |
| `members` | `read`, `admin` | [company members](../more/company-members.md) of the caller's own company |
| `api_keys` | `read`, `admin` | API keys and the scope catalogue |
| `audit` | `read` | the [audit log](../more/audit-log.md) |
| `agents` | `read`, `write`, `run`, `test` | agents, blueprints, sessions and what is attached to an agent; `run` sends messages (`POST /v1/agents/{id}/messages`); `test` creates and runs agent tests |
| `files` | `read`, `write` | uploaded files |
| `tools` | `read`, `write` | tools, tool instances, MCP servers and the MCP catalogue |
| `skills` | `read`, `write` | skills |
| `runs` | `read`, `write` | runs, traces and metrics; `write` answers paused tool calls, cancels background runs and decides uncertain effects |
| `memory` | `read`, `write` | memory spaces, entries, memory search and rules |
| `knowledge` | `read`, `write` | knowledge bases, documents and knowledge search |
| `projects` | `read`, `write` | projects, their docs, memories, peers, files and knowledge |
| `artifacts` | `read`, `write` | project pages and their data |
| `workflows` | `read`, `write` | workflows and their runs |
| `sandboxes` | `read`, `write` | sandboxes; `write` is needed to open a sandbox screen (editor, terminal, desktop, preview) |
| `inbox` | `read`, `write` | agent inbox items |
| `providers` | `read`, `write` | LLM providers and models |
| `voice` | `read`, `write` | voice conversations, calls, speaking styles and voices |
| `recordings` | `read` | call recording audio (`GET /v1/voice/calls/{id}/recording`) |
| `webhooks` | `read`, `write` | webhook endpoints and deliveries |
| `events` | `read` | the [event log](../more/event-log.md) (`GET /v1/events`) |
| `schedules` | `read`, `write` | [schedules](../more/schedules.md); creating one, changing its agent and running it now also need `agents:run` |
| `triggers` | `read`, `write` | managing [inbound triggers](../more/triggers.md) (creating one or changing its agent also needs `agents:run`); the inbound call itself is signed, not keyed |
| `mcp` | one per tool group: `memory`, `knowledge`, `agents`, `runs`, `platform`, `projects`, `artifacts` | [MCP server](../more/mcp-server.md) tool groups |
| `secrets` | `read` | reading project secret values |

Reads (`GET`) need `read`; changes need `write` (or `admin` where the table says so). A few searches sent as `POST` (memory, knowledge and project search, artifact data queries) need only `read`.

How scopes combine:

- `all:all` (the default) grants everything except the explicit scopes below. Existing keys with `all:all` work as before.
- `<resource>:*` grants every action of that resource, for example `agents:*`.
- `admin` includes `write` and `read`; `write` includes `read`. `agents:run` and `agents:test` are separate: `agents:write` doesn't include them.
- **Explicit scopes** are granted only by name, never by `all:all` or a wildcard:
  - `secrets:read`: a member key or a project key needs it to read a project secret's value. An admin key needs it too, unless the key may also change the project (`projects:write`, `mcp:projects` or `all:all`).
  - `secrets:write`: lets a key set and delete project secrets in any project it can reach, whatever its role (a project key only in its own project). Without it, a key follows the role rule (owners and admins by default). It does not let the key read values; that is `secrets:read`. To add it to a key that already exists, an operator runs `python -m aurateam.manage api-key-scopes add <key_prefix> secrets:write`.
  - `voice_gateway`: [bring-your-own voice gateways](../voice/mode-2-sessions.md) (`/v1/voice/sessions`) need it, because these calls return the agent's full instructions.
- Older keys may carry `*`. It still works like `all:all` and also grants `voice_gateway`. New keys can't use it.

In the Studio, **Settings → API keys** has a scope picker built from this catalogue: full access, or actions per
resource, with the explicit scopes in their own section. It shows each key's scopes in the list.

**Creating keys.** `scopes` must come from the catalogue: an unknown scope (or `*`, or an empty list) is a `422` `INVALID_SCOPES`. Leaving `scopes` out gives `["all:all"]`. An API key can only grant scopes it holds itself, so a narrow key can't create a wider one (`403` `INSUFFICIENT_SCOPE`). An admin key with `all:all` may also grant the explicit scopes. People (owner or admin) may grant any scope.

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/api-keys" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"name": "chat-only", "role": "member", "scopes": ["agents:read", "agents:run"]}'
```

Other rules stay as they were:

- **Project keys** reach only `/v1/projects` and `/mcp`, whatever their scopes.
- Denied requests are written to the [audit log](../more/audit-log.md) (`action` = `scope_denied`).

## Roles

| Role | Typical rights |
|---|---|
| `owner` | Everything, including managing other owners. |
| `admin` | Manage keys, users (except owners), workspaces, tools, skills, styles, voices, webhooks. |
| `builder` (keys only) | A member who also builds: publishes versions, edits voice styles, voices and webhooks. Not keys, people, providers, guardrails or recording settings. Only an owner or admin creates a builder key. To make an existing key a builder key, an operator runs `python -m aurateam.manage api-key-role <key_prefix> builder`. |
| `member` | Use and build agents; read most resources. |

## Workspaces

- A **workspace key** always acts in its workspace. Naming another workspace returns `403`.
- A **user token** or **org-wide key** has no fixed workspace. Pass `workspace_id` (as a query or body field) to act inside one, or leave it out to act org-wide.
- There is no workspace header.

Manage workspaces with `/v1/workspaces`:

- `GET /v1/workspaces` and `GET /v1/workspaces/{workspace_id}`: any role. A workspace key sees only its own workspace.
- `PATCH /v1/workspaces/{workspace_id}`: admin or owner. A workspace key may update its own workspace.
- `POST /v1/workspaces` and `DELETE /v1/workspaces/{workspace_id}`: admin or owner, and not available to workspace keys.
  A workspace that still holds API keys, agents, projects, workflows, schedules, triggers, run history, conversations,
  files, knowledge bases, active or paused subscriptions, devices (not revoked or expired), voice addresses or the like
  is not deleted: the answer is `409 WORKSPACE_NOT_EMPTY`, and the message and `data.blockers` name what is there with a
  count. Today some of these, such as run history, cannot be removed through the API, so such a workspace stays. Ended
  and cancelled subscriptions, transcriptions, requests, peer messages and version history are deleted with the
  workspace.

## Identifying your end users

If your app serves its own users, send their id in `X-AuraTeam-End-User` (1–255 printable characters). It is stored on sessions and runs, so you can filter by it later (`end_user_id`). AuraTeam never interprets it. A value that starts with `trigger:` or `subscription:` is reserved for [trigger runs](../more/triggers.md#where-the-answers-appear) and [subscription runs](../more/subscriptions.md) and is refused (`422`).

## Users

Admins manage people with `/v1/orgs/{org_id}/users`. Only an owner can grant or remove the `owner` role. Organizations themselves are created by your platform operator; `POST /v1/orgs` is not available to customers.

An API key that creates users, or changes a user's `role` or `email`, needs `all:all` (on top of the `admin` role): a person's session is not limited by scopes, so a narrower key could otherwise widen itself.
