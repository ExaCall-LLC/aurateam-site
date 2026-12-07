# Companies

A **company** is an optional level inside your organization: organization → companies → workspaces. Use it when you
build a product on AuraTeam for your own customers and want each customer's workspaces grouped together. AuraTeam
gives a company no commercial meaning: it is a name, your own reference for it, a status and your metadata.

Every organization has one **default company**. All your existing workspaces and data are in it, and a workspace you
create without naming a company goes there too. If you never use companies, nothing changes for you.

> **What this release does, and what it does not.** Companies are now **separated in the database**: a call that acts
> in one company reads and changes only that company's data, and any other company's id answers `404`. API keys can
> be **limited to one company** ([Company API keys](#company-api-keys)). Sign-in for a company's own people, offering
> your resources to companies, suspending, exporting and deleting a company come in later releases. If you have only
> the default company, nothing changes.

## Which company a call acts in

Every call acts either in **one company** or, for tenant-level management, in **the whole organization**:

- **Organization-wide management** by an `owner` or `admin` (a person, or an `admin` key not limited to a
  workspace) sees every company: companies, API keys, organization settings and providers, people, the audit log,
  the workspace list, and the lists of agents, runs, knowledge bases, events, calls and requests when you name no
  workspace.
- **Everything else acts in one company:**
  - a company key: its company, always;
  - a workspace key: its workspace's company, always;
  - an `owner` or `admin`: the company you name in the `X-AuraTeam-Context` header (a company id), else the
    company of what the call names (the agent, workspace, session, run, knowledge base … in the path, or the
    `workspace_id` you pass), else the default company;
  - a `member` (person or key): the default company.
- Running an agent (messages, voice, workflows, tests, approvals, schedules, triggers, the MCP server) always acts in
  the agent's company, never across companies. A schedule or trigger made by an admin keeps running in its company,
  also after that admin's role changes.
- **Voice follows the same rule**, in both ways of running a call (AuraTeam's own voice agent and your own voice
  gateway on `/v1/voice/sessions`): a call can only start on an agent of a company the caller reaches, and every
  later step of the call (its tools, events, recording, the end of the call) checks it again. An agent, session,
  call or recording of another company answers `404` and names only what you asked for. A `member` reaches the
  default company's agents only; an `owner` or `admin` key that names a company in `X-AuraTeam-Context` reaches that
  company's only. The same holds for sandbox screens (VS Code, VNC, terminal, preview).
- While a company is **suspended**, the webhooks of endpoints it created wait (nothing is lost, no attempt is used)
  and are sent once it is active again; endpoints the organization created keep receiving. A company being
  **deleted** gets no more webhooks.

Naming a company in `X-AuraTeam-Context` narrows any call to it, a list too. A company of another organization, an
unknown id, or (for a workspace key) another company answers `404`. A row of another company named in the path
also answers `404`.

**Tenant-level rows.** A skill, knowledge base, rule, speaking style or voice can be created for the whole
organization rather than for a company: send `"company_id": null` in the create body. Only an `owner` or `admin` in
organization context may (anyone else gets `403 TENANT_LEVEL_ONLY`); no company sees such a row until you offer it
to companies (a later release). Such rows, and tenant-created webhook endpoints, are changed by an `owner` or `admin`
only (`403 TENANT_LEVEL_ONLY` otherwise).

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

- people with the role `owner` or `admin`;
- API keys with the role `admin` and the scope `companies:write` (to create and change) or `companies:read` (to list
  and read). `all:all` includes both.

A key pinned to a workspace or limited to a company, and a `member` key or person, get `403`. A company key may read
its own company only (`GET /v1/companies/{its company}`); any other company answers `404`.

## Company API keys

An API key can be limited to one company. Give your customer's backend (or your own service that acts for that
customer) a **company key**, and it can reach that company's data and nothing else.

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/api-keys" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"name": "Acme backend", "role": "admin", "company_id": "<company id>"}'
```

- **Which company the new key gets.** The `company_id` you send. Without it: the company you name in
  `X-AuraTeam-Context`, else the company of the `workspace_id` or `project_id` you send, else none (a **tenant key**,
  as before). Every key now shows its `company_id` (`null` for a tenant key).
- **What a company key reaches.** Only its company: every call acts in it, and any other company's id answers `404`,
  on every route. Lists show its company's rows only. The voice, sandbox and page tickets it makes are limited to its
  company too.
- **No wider key.** A company key creates keys for its own company only: a key with `"company_id": null` is `403`,
  another company's id is `404`, and a workspace or project of another company is `404`. As for any key, it can't
  give a new key a scope or a role it doesn't hold.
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

**qAuth credentials are not accepted.** AuraTeam's API takes AuraTeam keys (`at_…`) and people's sign-in tokens. A
qAuth API key or personal access token (`qak_…`) answers `401 QAUTH_CREDENTIAL_REFUSED`.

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

The answer is `201` with the company: `id`, `name`, `external_ref`, `status` (`active`), `is_default` (`false`),
`sign_in_status` (`none`), `metadata`, `created_at`, `updated_at`, and `created: true`.

**Safe to retry.** With an `external_ref`, sending the same body again returns the same company with `200` and
`created: false`, so a timeout or a retry never makes a second company. The same `external_ref` with a different
body (another name or metadata) is `409 EXTERNAL_REF_CONFLICT`. Without an `external_ref`, every call creates a new
company. After a `PATCH`, the same create with the company's new values is again a replay (`200`).

`external_ref` is unique per organization only: another AuraTeam customer may use the same string; they get their own
company and never see yours.

## List, read and change companies

- `GET /v1/companies`: your companies, the default one included. Query parameters: `external_ref` (find a company by
  your id), `status`, `page`, `limit` (at most 100), `order` (`asc` or `desc` by creation time).
- `GET /v1/companies/{company_id}`: one company. A company of another organization answers `404`.
- `PATCH /v1/companies/{company_id}`: change `name`, `external_ref` (or `null` to clear it) or `metadata` (replaced as
  a whole; send `{}` to empty it). An `external_ref` another company already has is `409 EXTERNAL_REF_EXISTS`.

Creating and changing companies is recorded in the [audit log](audit-log.md) (`company.created`,
`company.updated`, with old and new `external_ref`).

## Put a workspace in a company

Name the company when you create the workspace:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/workspaces" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"name": "Acme support", "slug": "acme-support", "company_id": "<company id>"}'
```

- Without `company_id`, the workspace goes into your default company, as before.
- A company of another organization, or an unknown id: `422 COMPANY_NOT_FOUND`.
- A company that is not `active`: `409 COMPANY_NOT_ACTIVE`.
- Every workspace now shows its `company_id`. A workspace cannot move to another company yet.

Everything created inside the workspace belongs to the workspace's company.

## Companies screen in Studio

Owners and admins can do all of this from AuraTeam Studio instead of the API: **Settings → Companies** at the bottom
of the sidebar.

- **Who sees it.** Owners and admins, while they work in the whole organization. Members don't see it. If you signed in
  with single sign-on and the context switcher at the top of the sidebar shows one company, switch back to your
  organization first; inside a company the screen says so instead of listing companies.
- **The list.** Every company with its name, your reference, its status (active, being set up, suspended, being
  deleted), how many workspaces it has and when it was created. The **Default** badge marks the default company: your
  existing workspaces are in it.
- **New company.** Give a name and, if you like, your reference for the customer. If a company already has that
  reference with the same name, Studio opens that company and says **it already exists**: nothing new is created. The
  same reference with a different name is refused, and Studio says which.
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
| `422 VALIDATION_ERROR` | An empty name or reference, a control character, an unknown field, or metadata over the limit. |
| `403` | A workspace key, a company key, a member, or a key without the `companies` scope. |
| `403` | A company key creating a tenant key, or changing the organization, its people, settings, providers or companies. |
| `409 COMPANY_NOT_READY` | A company key (or ticket) of a company that is still being set up. |
| `403 COMPANY_SUSPENDED` | A company key (or ticket) of a suspended company. |
| `403 COMPANY_NOT_ACTIVE` | A company key (or ticket) of a company being deleted. |
| `409 COMPANY_NOT_ACTIVE` | Create key: the company is not active. |
| `409 COMPANY_KEYS_DISABLED` | Create key: company keys are not switched on yet on this platform. |
| `401 QAUTH_CREDENTIAL_REFUSED` | A qAuth API key or personal access token (`qak_…`) sent to AuraTeam. |
| `403 TENANT_LEVEL_ONLY` | A tenant-level row asked for (`"company_id": null`) or changed by someone who is not an `owner` or `admin` in organization context. |
| `404` | A row of another company than the one the call acts in (a company key's included), an `X-AuraTeam-Context` naming a company that is not yours, or an attachment that would link two companies. |
