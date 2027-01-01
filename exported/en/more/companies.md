# Companies

A **company** is an optional level inside your organization: organization → companies → workspaces. Use it when you
build a product on AuraTeam for your own customers and want each customer's workspaces grouped together. AuraTeam
gives a company no commercial meaning: it is a name, your own reference for it, a status and your metadata.

Every organization has one **default company**, the organization's own company: it is created with the organization and
cannot be deleted. It is a company like any other. The organization (the tenant) only governs; **the work happens
inside a company**, the default one included.

> **What this release does, and what it does not.** Companies are now **separated in the database**: a call that acts
> in one company reads and changes only that company's data, and any other company's id answers `404`. API keys can
> be **limited to one company** ([Company API keys](#company-api-keys)). Offering
> your resources to companies, suspending, exporting and deleting a company come in later releases.

## The tenant governs, companies work

The organization level (the tenant) **governs**. Work (workspaces, agents, sessions, memory, knowledge, runs, calls,
artifacts, tools, models) happens inside a company. An **owner or admin of the organization works in every company of
the organization**, without being added to it: see [Who can do what where](#who-can-do-what-where).

- **What the tenant level does** (a tenant admin signed in, or a tenant-wide API key): create and change
  companies and see their status; manage the companies' members ([Company members](company-members.md));
  manage the tenant's own administrators and keys; manage model and voice providers; organization settings and
  sign-in; the organization's [credit](credit.md), phone trunks and numbers
  ([Phone numbers](../voice/phone-numbers.md)) and tenant rules; the [audit log](audit-log.md). These are the routes
  `/v1/orgs`, `/v1/settings`, `/v1/companies`, `/v1/api-keys`, `/v1/audit`, `/v1/providers`, `/v1/credit`,
  `/v1/phone-trunks`, `/v1/phone-numbers`, `/v1/tenant-rules`, the voice catalogue `/v1/voice/catalog` and your own
  profile `/v1/auth/me`.
- **What it does not do.** In the organization context every other route answers `403 TENANT_GOVERNS_ONLY`: no agents,
  no workspaces, no sessions. To work, name a company. `/v1/workspaces` is work, so it belongs to a company too. The
  model catalogue `/v1/models` needs `agents:read` (a company scope), not `providers:read`.
- **Who gets into a company.** Its members (role `admin`, `builder` or `member`; see
  [Company members](company-members.md)), and the organization's owners and admins, who act there as a company admin.
  Nobody else: not another organization, not a plain member of your organization, not a tenant API key.
- **Signing in with a password.** The person names the company in the `X-AuraTeam-Context` header (a company id).
  Naming a company they can't enter answers `404 Company not found`: the header never grants access.
- **Signing in with single sign-on.** For a member, the company's own linked sign-in organization answers. For an
  owner or admin of the organization, the organization's sign-in does: they need no role in the company's.
- **What a role may do.** An `admin` has every company scope; a `builder` everything except administration (and passes
  the builder routes: skills, tools, webhooks, memory and the like); a `member` reads and runs agents, without API keys
  and nodes. Each is also limited by the allow-list of scopes a company may ever hold.
- **The stronger role wins.** An owner of the organization who is a `member` of a company acts there as its admin.
- **The default company can use the tenant's own sign-in organization.** Your tenant's default company (for example
  ExaCall) may work in the same sign-in organization as the tenant, which then holds both levels. Which view you get
  depends on the permissions you hold there, not on the organization alone: **Tenant** permissions open the tenant view
  (governance only) and **Company** permissions open the company. Someone with Company permissions only (a company admin
  such as Hesham) sees only the company in the switcher, and the tenant view answers `403 TENANT_GOVERNS_ONLY`. Someone
  as the organization's owner or admin also works in the company; other Tenant permissions alone open no company.
  Someone with both (a tenant admin who is also a company admin) sees both in the switcher. Only the default company can
  share the tenant's organization; every other company has an organization of its own.

Every call therefore acts in **one company** (or is governance):

- a company key: its company, always;
- a workspace or project key: its workspace's company, always;
- a person: the company they name in `X-AuraTeam-Context` and may enter; with no company named, a person in the
  organization context gets `403 TENANT_GOVERNS_ONLY` on work routes.
- Running an agent (messages, voice, workflows, tests, approvals, schedules, triggers, the MCP server) always acts in
  the agent's company, never across companies. A schedule or trigger made by an admin keeps running in its company,
  also after that admin's role changes.
- **Voice follows the same rule**, in both ways of running a call (AuraTeam's own voice agent and your own voice
  gateway on `/v1/voice/sessions`): a call can only start on an agent of the company the caller works in, and every
  later step of the call (its tools, events, recording, the end of the call) checks it again. An agent, session,
  call or recording of another company answers `404` and names only what you asked for. The same holds for sandbox
  screens (VS Code, VNC, terminal, preview).
- While a company is **suspended**, the webhooks of endpoints it created wait (nothing is lost, no attempt is used)
  and are sent once it is active again; endpoints the organization created keep receiving. A company being
  **deleted** gets no more webhooks.

A company of another organization, an unknown id, or (for a workspace key) another company answers `404`. A row of
another company named in the path also answers `404`.

**Tenant-level rows.** A skill, knowledge base, rule, speaking style or voice with `"company_id": null` belongs to the
whole organization, and no company sees it until it is offered to companies (a later release). Because the tenant
level only governs, nobody creates such a row through the work routes today: a company caller gets
`403 TENANT_LEVEL_ONLY` and a tenant-level caller `403 TENANT_GOVERNS_ONLY`.

## Who can do what where

| Who | Organization (governance) | Any company of the organization | A company they are a member of |
|---|---|---|---|
| Organization **owner or admin** (a person) | Yes | Yes, as company admin, while the company is active | The stronger of the two roles: company admin |
| Company `admin` | No | No | Everything in the company, its people and keys included |
| Company `builder` | No | No | Builds and runs; no people, keys or company settings |
| Company `member` | No | No | Reads and runs agents |
| Other organization roles (member, operator) | What their role allows | No | Their company role |
| **Tenant API key** | Yes (governance scopes) | No: `403 TENANT_GOVERNS_ONLY` | Not a member |
| **Company API key** | Reads its own company only | No | Its company, with its scopes and role |
| **Workspace or project API key** | No | No | Its workspace or project only |
| **Your own key** from `aurateam login` | No | No | What you may do in its company |

**Keep a tenant key like a tenant admin.** A tenant API key with all governance scopes is as powerful as a tenant
admin: it can make keys that reach any company's data, and it can create an owner or admin, who then works in every
company. Guard it accordingly. An owner or admin made or promoted by a key is written to the audit log as
`user.admin_made_by_key`, with the key's id and name.

Who is an owner or admin of the organization: with single sign-on, the holder of the organization administration
permission in your organization; with password sign-in, a person whose organization role is `owner` or `admin`.
Taking that role away ends the access to companies (with single sign-on, within about a minute). Companies of another
organization are never reachable.

Because they work in every company, owners and admins of the organization can see the companies' data, calls,
recordings and memory included.

**Your own key.** With single sign-on, `aurateam login` works in the default company that uses your organization's own
sign-in. In any other company that you enter only through the organization role it needs **keys that follow their
owner's rights** (below), which your platform switches on; until then it answers `403 ORGANIZATION_ACCESS_NO_KEY`. With
password sign-in it works everywhere.

**Keys that follow their owner's rights.** When this is on, a key from `aurateam login` never holds more than its owner
may do in its company now:

- the role is lowered (company admin to builder): the key holds less, and a refused call says to run `aurateam login`
  again. The role given back restores it, never beyond what the key was made with;
- the owner can no longer work in the company (removed, deactivated, no role): after two checks that agree (at most
  about 30 minutes with single sign-on; at once with password sign-in) the key is suspended and answers `401` with the
  same advice. If the rights come back, so does the key; after 7 days of checks that all say the same it is over;
- if many people of your organization would lose their keys at once, the change is held and your platform's operator is
  alerted, because that can mean a wrong answer; if every check says the same for 7 days, the keys are suspended. Revoke
  a key to end it at once;
- if a key's owner can't be checked, nothing changes at first and the operator is alerted daily; after 7 days the key is
  suspended until a check confirms its owner;
- the changes are in the [audit log](audit-log.md) (`api_key.to_be_ended`, `api_key.suspended`, `api_key.narrowed`,
  `api_key.restored`, `api_key.held`, `api_key.ended`). To end a key at once, revoke it.

Company and workspace keys that have no owner are not affected.

## Work in a company of your organization

**In Studio: the switcher.** Owners and admins of a tenant can work in every active company of the tenant without
being added to it. Use **Acting in**, at the top of the menu, to change where you work. Each tenant is listed with its
companies under it, and the companies you used recently come first. If there are many companies, search by name, your
reference or id (at least 2 characters). After you switch, you stay in the same section where the new place has it.

**Tabs.** Each browser tab stays in the company it shows, even if you switch in another tab. If you reload a tab and it
opens a different company, you are told, and you can go back. If you can no longer work in a company, the page stops and
asks you to choose another.

**The button.** In **Companies**, or on a company's page, press **Work in this company** to go to its dashboard. If you
can't enter a company, the reason is shown instead. While you work in a company as a tenant admin, a line at the top
says so; press **Back to the tenant** to return.

**People.** **People**, on a company's page, lists who works in the company and with which role: Admin, Builder or
Member. You can add a person who is already in your tenant by email, change their role or remove them. "Already in your
tenant" means they were invited to it and have signed in to it once, which needs a role in the tenant at that time;
working in the company afterwards needs no tenant role. A company keeps at least one admin once it has one. If a company
has its own single sign-on, manage its people in **Team** inside that company.

**Through the API.**

```bash
# 1. Find the company (at least 2 characters).
curl "$AURATEAM_BASE_URL/v1/companies?search=acme" \
  -H "Authorization: Bearer $TOKEN" -H "X-AuraTeam-Context: <organization id>"

# 2. Work in it: name it in the context header.
curl "$AURATEAM_BASE_URL/v1/agents" \
  -H "Authorization: Bearer $TOKEN" -H "X-AuraTeam-Context: <company id>"
```

(With password sign-in, leave the header out in step 1.) Each company in the list has `can_enter` and, when that is
`false`, `enter_blocked_reason`:

| Reason | Meaning |
|---|---|
| `COMPANY_NOT_READY` | It is still being set up. |
| `COMPANY_SUSPENDED` | It is suspended. |
| `COMPANY_NOT_ACTIVE` | It is being deleted or otherwise not active. |
| `NOT_A_MEMBER` | You are not a member and not an owner or admin of the organization. |
| `API_KEY_CANNOT_ENTER` | A tenant API key governs only; use a company key. |

`GET /v1/auth/contexts` answers `access` on every entry (`member` or `organization`), and on your organization's entry
`companies_total` and `companies_listed`. Any company of the organization can be named, listed or not (at most the
platform setting `companies.contexts_organization_companies`, 20 by default, are listed through the organization role).

**Notices.** When something goes wrong in a workspace of a company that has no admin of its own, the organization's
owners and admins are told in that company's inbox. A company with its own admins tells them only.

**Keys you make inside a company belong to the company.** A company API key or a node key that you create while working
in a company is the company's, not yours: it keeps working if you lose your role or leave. Each API key shows
`created_by` and `created_via_organization`. A key made by another key keeps the person the first one started from, and
names that key in `created_by_key_id`. When somebody leaves, list what they made and revoke what you don't want:
`GET /v1/api-keys?created_by=<their person id>`, and for node keys `GET /v1/audit?actor_id=<their person id>&resource_type=node`.

**What stays open a little longer.** A voice or screen ticket already made lasts its short time (60 seconds by default); a
sandbox screen that is already open lasts while it is used, up to two hours after the last request; a call that is
running, and a live run stream that is open, continue to their end.

**What is recorded.** Working in a company through the organization role writes `company.entered_by_organization` to
the [audit log](audit-log.md): who, which company and when, once per person, company and day
(`companies.organization_entry_audit_seconds`). The organization sees these entries in its audit log.
What you do inside is recorded under your own name, as always.

## Links stay inside a company

When you attach something to an agent, or put a row under another one, both belong to the same company. The
database itself checks this, also for an `owner` or `admin` acting for the whole organization:

- A tool connection (a tool instance or an MCP server), a memory space, a project, or an extra workspace for an
  agent (its workspace scope) of another company cannot be attached: `404`.
- A skill, knowledge base or template of another company, or a tenant-level one, can be linked only when it is
  offered or shared to the agent's company **for use**: `subscribed` for skills and templates, `use` for knowledge
  bases. A template offered only to fork can be copied, not subscribed to. A revoked offer, or an offer your company
  is excluded from, cannot be linked either: `404`.
- AuraTeam's platform-wide skills and public templates stay available to every company.
- A workspace that holds anything stays in its company.

Offering and sharing come in a later release; until then a link stays within its company. The upgrade checks first
that no existing link crosses companies.

## Who can manage companies

Companies are managed at the organization level:

- people with the role `owner` or `admin`, acting in the organization;
- tenant-wide API keys with the scope `companies:write` (to create and change, and to add or change a company's
  members) or `companies:read` (to list and read). Tenant keys hold governance scopes only, so `all:all` on one means
  the governance scopes.

A key pinned to a workspace or limited to a company, and a `member` key or person, get `403`. A company key may read
its own company only (`GET /v1/companies/{its company}`); any other company answers `404`.

## Company API keys

An API key can be limited to one company. Give your customer's backend (or your own service that acts for that
customer) a **company key**, and it can reach that company's data and nothing else.

**Tenant keys govern only.** A key with no company, workspace or project (a **tenant-wide key**) holds governance
scopes only (`org`, `companies`, `api_keys`, `providers`, `audit`, `credit:read`, `numbers`), enforced when the key authenticates. Creating one
with a work scope such as `agents:run` is `422 INVALID_SCOPES`. A tenant-level caller that names a `company_id`,
`workspace_id` or `project_id` in the key body gets `403 TENANT_GOVERNS_ONLY`: work keys are made inside the company
(the exception is a tenant-wide API key, below).
The org admin key a platform operator creates with a new organization is governance-only too, and the new
organization starts with no people: the customer's first step is adding people. Create them, then make the first one
`admin` of the default company with `POST /v1/companies/{company_id}/members` (a tenant-wide key may add exactly that:
the first admin of a company that has no admin). See [Company members](company-members.md).

**Making keys for your companies (automation).** A tenant-wide API key that holds `api_keys:admin` can make the
working key of one of its own companies, so onboarding a customer can be fully automated: create the company, then
create its key. Governing stays with the tenant key; the work is done by the company key.

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/api-keys" \
  -H "Authorization: Bearer $TENANT_KEY" -H "Content-Type: application/json" \
  -d '{"name": "Acme backend", "company_id": "<company id>", "role": "admin",
       "scopes": ["agents:write", "agents:run", "tools:write", "knowledge:write", "voice:write",
                  "recordings:read", "runs:write", "requests:answer", "requests:read"]}'
```

- **Name the scopes.** List the work scopes the key needs. `all:all`, a governance scope (`providers:write`, `org:admin`, ...) and a scope granted only by name (such as
  `secrets:read`) are refused with `403 INSUFFICIENT_SCOPE`, and the answer's `fields.scopes` names the refused scope.
- **Limits.** The role can't be higher than the tenant key's own. The company (or workspace or project) must belong to
  your organization, or the answer is `404`. A key with no company, workspace or project still holds governance scopes
  only: asking for any work scope on it is `422 INVALID_SCOPES`. A suspended or deleting company (also for a workspace or project in it) gets `409 COMPANY_NOT_ACTIVE`. A tenant-level *person* still can't do this.
- **Audit and logs.** Creating the new key is written to the audit log like any other. Refusals are written to the service log only (`api_key_create_refused`), not to the audit log.

**A company admin makes keys for their company**, from inside it:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/api-keys" \
  -H "Authorization: Bearer $COMPANY_ADMIN_TOKEN" -H "X-AuraTeam-Context: <company id>" \
  -H "Content-Type: application/json" \
  -d '{"name": "Acme backend", "role": "admin"}'
```

- **In Studio.** A company admin makes one under **Settings → API keys → New key** while working in the company. Each
  key in the list shows the company it is limited to.
- **Which company the new key gets.** The company the caller works in (a company admin's, or a company key's own),
  else the company of the `workspace_id` or `project_id` you send. Every key shows its `company_id` (`null` for a
  tenant key).
- **What a company key reaches.** Only its company: every call acts in it, and any other company's id answers `404`,
  on every route. Lists show its company's rows only. The voice, sandbox and page tickets it makes are limited to its
  company too.
- **No wider key.** A company key creates keys for its own company only: a tenant key is `403`, another company's id
  is `404`, and a workspace or project of another company is `404`. As for any key, it can't give a new key a scope
  or a role it doesn't hold.
- **Its own keys only.** A company key lists and revokes its company's keys only; tenant keys and other companies'
  keys are not shown, and revoking one answers `404`.
- **No tenant-level changes.** A company key can't change the organization, its people, settings, providers or
  companies (`403`). It may create workspaces, in its own company.
- **A company that is not active.** While the company is being set up the key answers `409 COMPANY_NOT_READY`; while
  it is suspended `403 COMPANY_SUSPENDED`; while it is being deleted `403 COMPANY_NOT_ACTIVE`. The same holds for
  workspace keys of that company and for its tickets. A suspended company gets no new key (`409 COMPANY_NOT_ACTIVE`).
- **List one company's keys:** `GET /v1/api-keys?company_id=<company id>`.
- **Switched on by the platform.** Company keys can be created once the platform setting
  `companies.company_keys_enabled` is on; until then creating one answers `409 COMPANY_KEYS_DISABLED`. Workspace
  keys and tenant keys are not affected.

**Sign-in credentials are not accepted.** AuraTeam's API takes AuraTeam keys (`at_…`) and people's sign-in tokens. A
sign-in API key or personal access token (`qak_…`) answers `401 CREDENTIAL_TYPE_NOT_ACCEPTED`.

## Create a company

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/companies" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"name": "Acme Clinic", "external_ref": "cust-1042", "metadata": {"region": "riyadh"}}'
```

| Field | Required | Meaning |
|---|---|---|
| `name` | yes | Display name, 1 to 255 printable characters. |
| `external_ref` | no | **Your** id for this customer (from your CRM or billing system). AuraTeam never interprets it. Unique within your organization. |
| `metadata` | no | Any JSON object you want to keep with the company. At most 16 KB and 8 levels of nesting (platform settings `companies.metadata_max_bytes` and `companies.metadata_max_depth`). |
| `name_ar`, `name_en`, `default_language`, `time_zone` | no | See [Basic fields](#basic-fields-names-language-time-zone). |

The answer is `201` with the company in `data`: `id`, `name`, `external_ref`, `status` (`active`), `is_default` (`false`),
`sign_in_status` (`none`), `metadata`, `created_at`, `updated_at`, and `created: true`.

**Safe to retry.** With an `external_ref`, sending the same body again returns the same company with `200` and
`created: false`, so a timeout or a retry never makes a second company. The same `external_ref` with a different
body (another name or metadata, or a `name_ar`, `name_en`, `default_language` or `time_zone` that differs from the
company's) is `409 EXTERNAL_REF_CONFLICT`. Without an `external_ref`, every call creates a new
company. After a `PATCH`, the same create with the company's new values is again a replay (`200`).

`external_ref` is unique per organization only: another AuraTeam customer may use the same string; they get their own
company and never see yours.

## Activate a customer in one request

`POST /v1/companies` with `activation` leaves a customer **ready to work**: the company, its default workspace, an
agent made from one of your templates, and an API key limited to that company. It is all there or none of it is: if
any step fails, nothing is kept.

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/companies" \
  -H "Authorization: Bearer $TENANT_KEY" -H "Content-Type: application/json" \
  -d '{"name": "Acme Clinic", "external_ref": "cust-1042",
       "activation": {
         "template_id": "<blueprint id>",
         "agent": {"name": "Acme reception", "language": "ar"},
         "key": {"scopes": ["agents:read", "agents:write", "voice:read", "voice:write", "recordings:read"]}
       }}'
```

Like every answer of the API, the result is inside `data` (for example `data.activation.api_key.key`):

```json
{"success": true, "data": {"id": "<company id>", "created": true, "status": "active",
 "activation": {
   "template_id": "<blueprint id>",
   "workspace": {"id": "<workspace id>", "created": true},
   "agent": {"id": "<agent id>", "created": true},
   "api_key": {"id": "<key id>", "key_prefix": "at_1a2b3c4d", "role": "builder",
               "scopes": ["agents:read", "agents:write", "voice:read", "voice:write", "recordings:read"],
               "created": true, "key": "at_..."},
   "outbound_calls": {"ready": false, "missing": [
     {"code": "NO_NUMBER", "who": "organization_admin", "message": "This company has no phone number yet. Add one of your organization's allotted numbers ..."}]}}}}
```

The other fields of the company are shown above only in part.

**Who may call it.** A **tenant-wide API key** that holds `companies:write` and `api_keys:admin`. A person can't, and
neither can a company, workspace or project key, or a person's own sign-in key. Company keys must be switched on
(`companies.company_keys_enabled`).

**What this gives the caller.** The answer contains a **company key that reads and changes the company's data**, within
its scopes and role. This is also true for a company that existed before, whatever it already holds. So a tenant key
with `companies:write` and `api_keys:admin` can reach a company's data through activation: keep it as carefully as that.
The tenant key itself still can't call work routes (`403 TENANT_GOVERNS_ONLY`), and the rest of the answer holds ids and
variable names, not contents.

| Field | Required | Meaning |
|---|---|---|
| `external_ref` | yes | Your id for the customer. A repeat finds the company by it. |
| `activation.template_id` | yes | A **private** blueprint of your organization's default company. Another company's, a public or a system blueprint is `404`. |
| `activation.agent.name` | no | Left out, the template's name. |
| `activation.agent.instructions` | no | Replaces the template's instructions. |
| `activation.agent.language` | no | The caller's language (`ar`, `en`). |
| `activation.agent.voice` | no | A voice of the template's voice engine. |
| `activation.key.scopes` | yes | What the app needs (1 to 50), from the platform setting `companies.activation_key_scopes`; by default: `agents:read`, `agents:run`, `agents:write`, `runs:read`, `runs:write`, `requests:read`, `requests:answer`, `voice:read`, `voice:write`, `recordings:read`, `knowledge:read`, `knowledge:write`, `tools:read`, `tools:write`, `files:read`, `files:write`, `webhooks:read`, `webhooks:write`, `events:read`. Each must be a scope your key may give. |
| `activation.key.role` | no | `builder` (default) or `member`. A `member` key can read, run and edit agents, but **can't place calls**, delete agents or manage webhooks. The scopes limit both. |
| `activation.phone_account` | no | Which [customer of your ExaCall telephony account](../voice/phone-numbers.md#numbers-from-your-exacall-telephony-account) the company is: `{"provider": "exacall", "customer_id": "..."}` (letters, digits, `-` and `_`, at most 64). Your tenant key then also needs `numbers:write`. Another company with this id is `409 PHONE_CUSTOMER_IN_USE`; another id than the company already has is `409 ACTIVATION_CONFLICT`. The numbers are read after the answer. |

The other fields of [Create a company](#create-a-company) (`metadata`, `name_ar`, `name_en`, `default_language`,
`time_zone`) work here too. A new company starts with your organization's
[starting call limits](../voice/outbound-calls.md#starting-values-for-all-your-companies), else the platform's.

**The agent** is a copy of the template (`source_mode: forked`): changing the template later does not change agents
already made. Its attached tools are not copied (attach tools inside the company). A template is refused with
`422 TEMPLATE_NOT_PORTABLE` when it names a skill, memory space, saved speaking style, custom voice added in AuraTeam,
or pinned phone system or helpdesk account that the new company may not use. A voice given as the voice provider's own
id is not checked against companies. A template that is not a valid agent config is `422 TEMPLATE_INVALID`.

**Secrets are not copied.** The template's `secret__*` defaults stay out of the new agent, because whoever holds the
company key could make the agent send them anywhere. `activation.secrets_left_out` lists the **names** of those
variables (never the values), on a repeat too. Give the agent the customer's own values (`PATCH /v1/agents/{id}`,
`config.variables`) or send them with each call.

**The key is shown once**, in the answer that made it. If that answer is lost, revoke the key and send the same request
again; a new key is made, and no unused key stays behind:

```bash
curl "$AURATEAM_BASE_URL/v1/api-keys?company_id=<company id>" -H "Authorization: Bearer $TENANT_KEY"
curl -X DELETE "$AURATEAM_BASE_URL/v1/api-keys/<key id>" -H "Authorization: Bearer $TENANT_KEY"
# then the same POST /v1/companies again
```

If you don't know the company id, send the same request first: it answers `200` with the ids (`key` is `null`).
Revoking a key also stops the automations made with it.

**Repeating the request** makes only what is missing and answers `200` when there was nothing to make:

| Found | What the repeat does |
|---|---|
| The company only (made earlier without `activation`) | Makes the workspace, agent and key. |
| Everything | Answers the same ids (`workspace` is the agent's own); `key` is `null`. |
| No phone account yet, and the repeat sends `activation.phone_account` | Sets it. |
| The key revoked or expired | Makes a new key. |
| The agent archived or deleted | Makes a new one from `template_id`. |
| Another `template_id` or `agent` values while the agent exists | `409 ACTIVATION_CONFLICT`. |
| Another `name` or `metadata` | `409 EXTERNAL_REF_CONFLICT`. |
| The company suspended or being deleted | `409 COMPANY_NOT_ACTIVE`; nothing is made. |

A repeat does not change the scopes or role of the key that is already there (the answer shows what it holds).

**What is still missing to call out.** `activation.outbound_calls.missing` lists it, each entry with `code`, `who`
(`organization_admin` or `platform_operator`) and `message`: for example no phone number (`NO_NUMBER`; see
[Add an ExaCall number](../voice/phone-numbers.md#add-an-exacall-number-one-request)), outbound calls off
(`OUTBOUND_OFF`), the agent's outbound switch off (`AGENT_OUTBOUND_OFF`), no credit (`CREDIT_EXHAUSTED`), or a phone
account still being read (`PHONE_ACCOUNT_PENDING`). There are other codes: handle any code and show its `message`.

## Basic fields: names, language, time zone

A company has three fields the platform itself uses; everything else (country, address, CR/VAT, contacts, plan, industry,
logo) stays in `metadata`, as key/value pairs in Studio. AuraTeam models no commercial concepts.

| Field | What it does |
|---|---|
| `name_ar`, `name_en` | The display name in Arabic and in English: what agents and voice say and Studio shows. Left out = `name`. |
| `default_language` | `ar` or `en`: the language of an agent that has none of its own. Left out = the organization's `preferences.language`, else the platform setting `companies.default_language` (Arabic). |
| `time_zone` | An IANA name such as `Asia/Riyadh`: schedules, business hours and timestamps. Left out = the organization's `preferences.timezone`, else `conversations.default_timezone`. A wrong name is `422`. |

A field left out stays empty: the company follows the organization, and keeps following it when the organization's
value changes. The answer also has `effective`: what the company really uses (its own value, else the organization's;
when a company's own field is empty, `effective` shows the organization's language and time zone, also to the company's
own key). Forms prefill from `effective` and send only what the person changed.
Send `null` for one of them in a `PATCH` to send it back to following the organization; `name` itself can't be
emptied. Names are normalised (NFC, trimmed) and must be 1 to 255 characters, with no
control, invisible (zero-width, byte order mark), direction-changing or line-separator characters (`422`).

**What agents use.** The language of an agent is, in order: its own `voice.language` (or `stt_language`), its company's
`default_language`, the organization's, the platform's. The pipeline and turn-based voice engines and the call's
spoken language follow it. The call variables `company_name` (in the company's language) and `company_language` are
available to instructions. The time zone is the agent's own `timezone`, then the company's `time_zone`, then the
organization's.

**Who can change them.** Only the organization's admins (and the platform admin); a company's own key reads its company
and cannot create or change companies.

## List, read and change companies

- `GET /v1/companies`: your companies, the default one included. Query parameters: `search` (part of the name in any
  language, of your reference or of the id; at least 2 characters), `external_ref` (find a company by your id), `status`, `page`, `limit` (at most 100), `order` (`asc` or `desc` by creation time).
- `GET /v1/companies/{company_id}`: one company. A company of another organization answers `404`.
- `PATCH /v1/companies/{company_id}`: change `name`, `name_ar`, `name_en`, `default_language`, `time_zone`, `external_ref` (or `null` to clear it) or `metadata` (replaced as
  a whole; send `{}` to empty it). An `external_ref` another company already has is `409 EXTERNAL_REF_EXISTS`.

Creating and changing companies is recorded in the [audit log](audit-log.md) (`company.created`,
`company.updated`, with old and new `external_ref`).

## Put a workspace in a company

Name the company when you create the workspace:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/workspaces" \
  -H "Authorization: Bearer $COMPANY_KEY" -H "Content-Type: application/json" \
  -d '{"name": "Acme support", "slug": "acme-support", "company_id": "<company id>"}'
```

- A workspace is work, so it is created inside a company: send `company_id` (it must be the company the caller works
  in), or let a company caller's own company apply. A tenant-level caller gets `403 TENANT_GOVERNS_ONLY`.
- A company of another organization, or an unknown id: `422 COMPANY_NOT_FOUND`.
- A company that is not `active`: `409 COMPANY_NOT_ACTIVE`.
- A `slug` is unique within its company. A second workspace with the same slug in the same company is refused with
  `409 SLUG_EXISTS`, also when both requests arrive at the same moment, so a create repeated after a timeout does not
  make a second workspace. Another company can use the same slug.
- Every workspace now shows its `company_id`. A workspace cannot move to another company yet.

Everything created inside the workspace belongs to the workspace's company.

## The default workspace of a company

Each company has one **default workspace**: the one Studio opens after sign-in and after switching to the company. A company's first workspace is its default. An admin of the company can choose another:

```
POST /v1/workspaces/{workspace_id}/default
```

The answer is the workspace (`is_default: true`); the company's previous default stops being one. A company never has two, and the change is written to the audit log as `workspace.default_changed`. A member, a workspace key or a project key gets `403`; a workspace of another company gets `404`. When the default workspace is deleted, the company's oldest remaining workspace becomes the default.

## Companies screen in Studio

Owners and admins can do the governance part of this from AuraTeam Studio instead of the API: **Settings → Companies** at the bottom
of the sidebar.

- **Who sees it.** Owners and admins, while they work in the whole organization. Members don't see it. If you signed in
  with single sign-on and the context switcher at the top of the sidebar shows one company, switch back to your
  organization first; inside a company the screen says so instead of listing companies.
- **The list.** Every company with its name, your reference, its status (active, being set up, suspended, being
  deleted), how many workspaces it has and when it was created. The **Default** badge marks the default company: your
  existing workspaces are in it.
- **New company.** Give a name and, if you like, your reference for the customer. If a company already has that
  reference and the same name (Studio sends no metadata, so a company that has metadata never matches), Studio opens
  that company and says **it already exists**: nothing new is created. The same reference with anything else
  different, such as another name, is refused, and Studio explains why.
- **A company's page.** Click a company to rename it or change its reference (empty the field to remove the
  reference), to see its workspaces, and to create a workspace in it with **New workspace** (name, slug, optional
  description). The slug follows the name until you change it, and can't be changed later. Creating a workspace here
  does not move you into it. New workspaces can be created only while the company is active.
- **Switch to this company.** After you create a company, Studio offers to switch the context to it when your sign-in
  lists that company. A new company gets its own sign-in in a later release; until then Studio says that switching
  isn't available yet. Password sign-in has no context switch.
- Suspending, deleting, the company's own sign-in and inviting its people are not on this screen yet.

## Errors

| Code | When |
|---|---|
| `409 EXTERNAL_REF_CONFLICT` | Create: this `external_ref` exists with another body. |
| `409 EXTERNAL_REF_EXISTS` | Change: another company already has this `external_ref`. |
| `422 COMPANY_NOT_FOUND` | Create workspace: the company is not one of your organization's. |
| `409 COMPANY_NOT_ACTIVE` | Create workspace: the company is not active. |
| `409 SLUG_EXISTS` | Create workspace: the company already has a workspace with this `slug`. |
| `409 ACTIVATION_CONFLICT` | Activate: the company was activated with another template or other agent values, or already has another phone `customer_id`. |
| `409 PHONE_CUSTOMER_IN_USE` | Activate: another company already has this phone `customer_id`. |
| `409 COMPANY_NOT_ACTIVE` | Activate: the company is suspended or being deleted. |
| `409 DEFAULT_COMPANY_NOT_ACTIVATABLE` | Activate: the reference is your own default company's. |
| `409 AGENT_NAME_EXISTS` | Activate: the company already has another agent with this name; send another `agent.name`. |
| `422 TEMPLATE_NOT_PORTABLE` | Activate: the template uses something the new company may not use. |
| `422 TEMPLATE_INVALID` | Activate: the template is not a valid agent config. |
| `422 INVALID_SCOPES` | Activate: a scope that an activation key may not have. |
| `403 TENANT_GOVERNS_ONLY` | Activate: the caller is not a tenant-wide API key. |
| `422 VALIDATION_ERROR` | An empty name or reference, a control character, an unknown field, or metadata over the limit. |
| `403` | A workspace key, a company key, a member, or a key without the `companies` scope. |
| `403` | A company key creating a tenant key, or changing the organization, its people, settings, providers or companies. |
| `409 COMPANY_NOT_READY` | A company key (or ticket) of a company that is still being set up. |
| `403 COMPANY_SUSPENDED` | A company key (or ticket) of a suspended company. |
| `403 COMPANY_NOT_ACTIVE` | A company key (or ticket) of a company being deleted. |
| `409 COMPANY_NOT_ACTIVE` | Create key: the company is not active. |
| `409 COMPANY_KEYS_DISABLED` | Create key: company keys are not switched on yet on this platform. |
| `401 CREDENTIAL_TYPE_NOT_ACCEPTED` | An API key or personal access token made for sign-in (`qak_…`) sent to AuraTeam. |
| `403 TENANT_GOVERNS_ONLY` | A tenant-level caller (a tenant admin acting in the organization, or a tenant-wide key) called a work route, or named a company, workspace or project when creating a key. Work inside a company you are a member of. |
| `422 INVALID_SCOPES` | Creating a tenant-wide key with a scope that is not a governance scope. |
| `409 MEMBER_EXISTS` | Add member: the person is already a member of the company (also when two calls race). |
| `403 FIRST_ADMIN_ONLY` | A tenant-wide key added someone other than the first admin of a company that has no admin. |
| `409 MEMBERS_MANAGED_EXTERNALLY` | Add a member to a company that signs in through its own sign-in organization: manage its people on Studio's Team page. |
| `409 LAST_COMPANY_ADMIN` | Remove or demote the last admin of a company. |
| `403 TENANT_LEVEL_ONLY` | A tenant-level row asked for (`"company_id": null`) by a company caller, or a tenant-level row or tenant-created webhook endpoint changed by one. |
| `404` | A row of another company than the one the call acts in (a company key's included), an `X-AuraTeam-Context` naming a company that is not yours, or an attachment that would link two companies. |
