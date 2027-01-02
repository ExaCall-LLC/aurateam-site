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

## Which credential to use

Your organization **governs**; the work happens inside one of its [companies](../more/companies.md). Every organization has a default company. So the kind of key decides which routes you can call.

| You want to | Use |
|---|---|
| Build and run agents: agents, messages, knowledge, memory, runs, calls, webhooks, workspaces | A **workspace key** (or a company key, where company keys are switched on) |
| Manage the organization: companies, organization settings and people, providers, keys, audit log, credit, phone numbers | A **tenant-wide key**, or a signed-in owner or admin |
| Work in one project only | A **project key** |

A tenant-wide key on a work route (for example `GET /v1/agents`) gets `403 TENANT_GOVERNS_ONLY`.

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

### Where you act

A user token alone acts for the organization (governance only). To work inside a company, send one more header, `X-AuraTeam-Context: <company id>`. `GET /v1/auth/contexts` lists the places you can choose, each with `kind` (`tenant` or `company`), `id` and `name`. This applies to password and single sign-on tokens alike. A signed-in person in a company has the permissions of their [company role](../more/company-members.md) there.

### What you are where you work

`GET /v1/auth/me` also returns `context`: what you are in the context you named. `role` beside it stays your role in the
organization.

```json
"context": {
  "kind": "company",
  "company_id": "…",
  "role": "builder",
  "access": "member",
  "per_workspace": false,
  "allows": { "owner": false, "admin": false, "builder": true, "organization": false },
  "scopes": ["agents:read", "agents:write", "…"]
}
```

- `kind` is `tenant` (the organization: only its own areas work there) or `company`.
- `role` is `owner`, `admin`, `builder` or `member`: the role that counts here. `access` is `organization` when it comes
  from being an owner or admin of the organization.
- `scopes` lists every right you hold here, one by one. `allows` says which role gates you pass; `allows.organization` is
  true for the organization's owners and admins, also while they work in a company: the organization's credit asks it (a
  company admin alone does not have it). Read your standing from here, not from `role`.

With single sign-on, a grant on one workspace or project can add rights there. `per_workspace: true` says so and that
none was named: ask again with `GET /v1/auth/me?workspace_id=…` (or `project_id=…`) and the answer is for that place
(404 when it is not yours to see). A screen that has a current workspace should always name it.

For a screen: offer an action when `scopes` has the scope its endpoint asks for and, where the endpoint also asks for a
role, `allows` says yes. These endpoints have a rule of their own:

| Endpoint | Rule |
|---|---|
| `/v1/credit`, `/v1/credit/statement`, `/v1/credit/ledger` | `allows.organization` |
| `/v1/runs/{run_id}/trace`, `/v1/runs/{run_id}/model-requests`, `/v1/runs/{run_id}/uncertain-effect` | `allows.admin` |
| `/v1/runs/{run_id}/approvals` | your own run, else `allows.admin` |
| `/v1/orgs/{org_id}` | `allows.admin` |
| `/v1/orgs/{org_id}/users/{user_id}` | changing another person takes `allows.admin` |
| `/v1/tenant-rules`, `/v1/tenant-rules/{rule_id}` | changed only at the organization (`kind: "tenant"`) |
| `/v1/companies/{company_id}/phone-account`, `/v1/companies/{company_id}/phone-account/numbers` | only at the organization |
| `/v1/company/limits/{area}` | changing them takes `allows.admin` |
| `/v1/companies/{company_id}/limits/{area}` | changed only at the organization, with `allows.admin` |

Some platforms narrow further by setting, and `context` does not say so: `projects.write_roles`,
`projects.secret_write_roles`, `mcp.write_roles` and `artifacts.data_write_roles`. Show the platform's refusal there. The
endpoint always decides; `context` only tells.
A change of role counts at the next call with a password sign-in, and within the provider's permission cache (30 seconds
by default) with single sign-on. API keys have no `/auth/me`.

## Create your first workspace key

A **company admin** does this, or your platform operator gives you a key. Sign in, find your company and workspace ids, then create the key:

```bash
export TOKEN="<data.access_token from the sign-in above>"
curl "$AURATEAM_BASE_URL/v1/auth/contexts" -H "Authorization: Bearer $TOKEN"
export COMPANY_ID="<id of the entry with kind company>"
curl "$AURATEAM_BASE_URL/v1/workspaces" \
  -H "Authorization: Bearer $TOKEN" -H "X-AuraTeam-Context: $COMPANY_ID"

curl -X POST "$AURATEAM_BASE_URL/v1/api-keys" \
  -H "Authorization: Bearer $TOKEN" -H "X-AuraTeam-Context: $COMPANY_ID" \
  -H "Content-Type: application/json" \
  -d '{"name": "support-backend", "workspace_id": "<workspace id>", "role": "member",
       "scopes": ["workspaces:read", "agents:read", "agents:write", "agents:run", "runs:read"]}'
```

The key is in `data.key`. Set it as `AURATEAM_API_KEY`. These scopes are enough for the [Quickstart](quickstart.md).

List the scopes you need: a signed-in company admin cannot grant `all:all`, so leaving `scopes` out answers `403 INSUFFICIENT_SCOPE`.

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

Create keys with `POST /v1/api-keys`. You need the `admin` or `owner` role, and a key also needs the `api_keys:admin` scope.

| Field | Meaning |
|---|---|
| `name` | Required. A label for the key. |
| `workspace_id` | Set it for a **workspace key**. |
| `company_id` | Set it for a **company key**: the key reaches that company only. Company keys are switched on by your platform operator; until then this answers `409 COMPANY_KEYS_DISABLED`. See [Company API keys](../more/companies.md#company-api-keys). |
| `project_id` | Set it for a **project key**, which reaches only that project. |
| `role` | `member` (default), `builder` or `admin`. A `builder` key passes where a company builder person does (publish versions, voice styles, voices, webhooks) and never where only `admin` or `owner` is accepted (keys, members, providers, guardrails, recording). |
| `scopes` | Default `["all:all"]`. See [Scopes](#scopes). |
| `description`, `expires_at` | Optional. Without `expires_at` the key never expires. |

With none of `workspace_id`, `company_id` and `project_id` you get a **tenant-wide key** (unless you are already acting in a company).

The response contains the full key in `data.key`. **It is shown only once.** Store it in your secret manager. Later reads return only `key_prefix`.

- `GET /v1/api-keys` lists keys. `DELETE /v1/api-keys/{key_id}` revokes one at once.
- A revoke also cancels the runs that act for the key and **have not started**: the key's own runs, the queued runs of
  the schedules, triggers and subscriptions made with it, and delegated tasks. Each is cancelled with the reason
  `the API key it acts for was revoked` and sends `run.cancelled` with that `reason` (a workflow run shows the reason in its `error`). A
  run that has started goes on to its end, also while it retries or waits for an approval. Deleting a project does the
  same for the project's keys. A key that expires, that `aurateam login` replaces, or that goes because its person was
  removed cancels nothing.
- You cannot create a key with a higher role than your own, and a key never has the `owner` role. Owner-only actions need a signed-in owner.
- A workspace key can only create keys for its own workspace (name it in `workspace_id`, or you get `403`), and a company key for its own company.
- API keys and personal access tokens made for sign-in (`qak_…`) are not accepted: `401 CREDENTIAL_TYPE_NOT_ACCEPTED`.

### Tenant-wide keys

- A **tenant-wide key** (no company, workspace or project) governs only: its scopes are limited to `org`, `companies`, `api_keys`, `providers`, `audit`, `credit` and `numbers`; when a signed-in owner or admin leaves `scopes` out, the key gets all of these. Creating one with a work scope is `422 INVALID_SCOPES`, and a tenant-level caller naming a company, workspace or project in the body gets `403 TENANT_GOVERNS_ONLY`. Work keys (company, workspace, project) are made inside a company: a company admin makes keys for their company ([Company API keys](../more/companies.md#company-api-keys)).
- A tenant-wide **key** with `api_keys:admin` may create a workspace key (or, where switched on, a company key), for example to set up customers automatically. List the work scopes by name: `all:all` (also the default) and the explicit scopes are refused with `403 INSUFFICIENT_SCOPE`. It cannot list workspaces, so you need the workspace id from elsewhere.

### Scopes

Every API key carries a list of **scopes**. Each route needs one, and a key without it gets `403` with the error code `INSUFFICIENT_SCOPE`. The message names the scope the route needs. Scopes narrow what a key may do; they never lift its role. A key still needs the right role (and workspace) as before.

A signed-in person in a company is limited by their company role there; the organization's own actions follow the organization role.

A scope is `<resource>:<action>`. List the whole catalogue with `GET /v1/api-keys/scopes` (keys need `api_keys:read`). It returns each resource, its actions and descriptions.

| Resource | Actions | Covers |
|---|---|---|
| `org` | `read`, `admin` | the organization, its users and org settings |
| `workspaces` | `read`, `write` | workspaces |
| `companies` | `read`, `write` | [companies](../more/companies.md) and their members (tenant-wide keys) |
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
| `providers` | `read`, `write` | model and voice providers (the model list `GET /v1/models` needs `agents:read`) |
| `credit` | `read` | the organization's [credit](../more/credit.md) |
| `numbers` | `read`, `write` | the organization's phone trunks and numbers |
| `trunks` | `read`, `write` | a company's SIP trunks |
| `nodes` | `read`, `admin`, `device` | [nodes](../more/nodes.md) and your own devices |
| `requests` | `read`, `answer` | requests waiting for an answer |
| `subscriptions` | `read`, `write` | [subscriptions](../more/subscriptions.md) |
| `transcriptions` | `read`, `write` | [transcriptions](../more/transcriptions.md) |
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
  - `secrets:write`: lets a key set and delete project secrets in any project it can reach, whatever its role (a project key only in its own project). Without it, a key follows the role rule (owners and admins by default). It does not let the key read values; that is `secrets:read`. To add it to a key that already exists, ask your platform operator.
  - `voice_gateway`: [bring-your-own voice gateways](../voice/mode-2-sessions.md) (`/v1/voice/sessions`) need it, because these calls return the agent's full instructions. Only a key that holds `voice_gateway` or `all:all` can grant it (a signed-in company admin cannot): otherwise ask your platform operator.
- Older keys may carry `*`. It still works like `all:all` and also grants `voice_gateway`. New keys can't use it.

In the Studio, **Settings → API keys** has a scope picker built from this catalogue: full access, or actions per
resource, with the explicit scopes in their own section. It shows each key's scopes in the list.

**Granting scopes.** `scopes` must come from the catalogue: an unknown scope (or `*`, or an empty list) is a `422` `INVALID_SCOPES`. Leaving `scopes` out asks for `["all:all"]`. You can only grant what you hold (`403` `INSUFFICIENT_SCOPE`), so a narrow key can't create a wider one. An admin key with `all:all` may also grant the explicit scopes. The one exception is the tenant-wide key above.

```bash
# With an admin workspace key
curl -X POST "$AURATEAM_BASE_URL/v1/api-keys" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"name": "chat-only", "workspace_id": "<workspace id>", "role": "member", "scopes": ["agents:read", "agents:run"]}'
```

Other rules stay as they were:

- **Project keys** reach only `/v1/projects` and `/mcp`, whatever their scopes.
- Denied requests are written to the [audit log](../more/audit-log.md) (`action` = `scope_denied`).

## Roles

People have an organization role (`owner`, `admin` or `member`) and, in each company they belong to, a company role (`admin`, `builder` or `member`, see [Company members](../more/company-members.md)). Keys have `admin`, `builder` or `member`.

| Role | Typical rights |
|---|---|
| `owner` | Everything, including managing other owners. |
| `admin` | Manage keys, users (except owners), workspaces, tools, skills, styles, voices, webhooks. |
| `builder` (keys, and company members) | A member who also builds: publishes versions, edits voice styles, voices and webhooks. Not keys, people, providers, guardrails or recording settings. Only an owner or admin creates a builder key. To turn an existing key into a builder key, ask your platform operator. |
| `member` | Use and build agents; read most resources. |

## Workspaces

- A **workspace key** always acts in its workspace. Naming another workspace returns `403`.
- A **company key**, or a **person working in a company**, has no fixed workspace. Pass `workspace_id` (as a query or body field) to act inside one, or leave it out for lists across the company. Creating an agent needs a `workspace_id`.
- A **tenant-wide key** has no access to workspaces (`403 TENANT_GOVERNS_ONLY`).
- There is no workspace header.

Manage workspaces with `/v1/workspaces`:

- `GET /v1/workspaces` and `GET /v1/workspaces/{workspace_id}`: any role. A workspace key sees only its own workspace.
- `PATCH /v1/workspaces/{workspace_id}`: admin or owner (a builder may rename, not change `settings`). A workspace key may update its own workspace.
- `POST /v1/workspaces` (also builders) and `DELETE /v1/workspaces/{workspace_id}`: a company key or a person working in a company, not a workspace key.
  A workspace that still holds API keys, agents, projects, workflows, schedules, triggers, run history, conversations,
  files, knowledge bases, active or paused subscriptions, devices (not revoked or expired), voice addresses or the like
  is not deleted: the answer is `409 WORKSPACE_NOT_EMPTY`, and the message and `data.blockers` name what is there with a
  count. Today some of these, such as run history, cannot be removed through the API, so such a workspace stays. Ended
  and cancelled subscriptions, transcriptions, requests, peer messages and version history are deleted with the
  workspace.

## Identifying your end users

If your app serves its own users, send their id in `X-AuraTeam-End-User` (1–255 printable characters). It is stored on sessions and runs, so you can filter by it later (`end_user_id`). AuraTeam never interprets it. A value that starts with `trigger:`, `schedule:` or `subscription:` is reserved for [trigger runs](../more/triggers.md#where-the-answers-appear) and [subscription runs](../more/subscriptions.md) and is refused (`422`).

## Users

Owners and admins acting for the organization, or a tenant-wide `admin` key, manage people with `/v1/orgs/{org_id}/users`. Workspace keys cannot. Only an owner can grant or remove the `owner` role. Organizations themselves are created by your platform operator; `POST /v1/orgs` is not available to customers.

A key that creates users, or changes a user's `role` or `email`, needs the `admin` role and full rights for its kind: a tenant-wide key with every governance scope (the default when you create one without `scopes`). A person's session is not limited by scopes, so a narrower key could otherwise widen itself.
