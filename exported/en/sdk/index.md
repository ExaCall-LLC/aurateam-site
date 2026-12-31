# SDK guide

AuraTeam ships two SDKs, generated from the API's OpenAPI spec:

| SDK | Package | What it is |
|---|---|---|
| Python | `aurateam_sdk` (cannot be installed yet) | **Named methods:** `AuraTeam` / `AsyncAuraTeam` (`aurateam.agents.create(...)`), with errors, retries and pages handled for you. Start with the [quickstart](quickstart.md); everything else is in the [Python guide](python.md). The 0.x per-route modules (`sync_detailed`, ...) still work; the examples below use them. |
| TypeScript | `@aurateam.ai/sdk` (on npm) | **Named methods:** `new AuraTeam({...})` (`aurateam.agents.create({...})`), with errors, retries and pages handled for you; see the [TypeScript guide](typescript.md). The typed raw client (`aurateam.raw.GET("/v1/…")`, or the 0.x `createAuraTeamClient`) still works; the examples below use it. |

> **Check your version before you copy an example.**
> - **TypeScript:** the published package, `@aurateam.ai/sdk` 0.6.0, does not have everything shown here. Sections
>   marked **needs a release after 0.6.0** do not compile with it (`aurateam.raw` does not know those routes or fields
>   either). Until that release, call the REST route with `fetch` (see [Set up](#set-up)).

> **Python: the SDK cannot be installed yet** (`aurateam_sdk` is not published), so do not add it as a dependency.
> Today, call the REST API over HTTP from Python, for example
> `httpx.get(f"{base_url}/v1/workspaces", headers={"Authorization": f"Bearer {api_key}"}).json()["data"]`
> (`base_url` is `https://api.aurateam.ai` unless you were given another). The Python SDK examples show what the
> client will look like once it is published. The npm package `@aurateam.ai/sdk` can be installed today.

## Method names

Every operation has a **method name** (`agents.create`, `agents.messages.send`), kept as data on the platform and
written into the spec as `x-aura-sdk`.

The named clients are `AuraTeam` (Python, `aurateam_sdk`) and `new AuraTeam({...})` (TypeScript,
`@aurateam.ai/sdk`). In examples the instance is always called `aurateam`:

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
import os

from aurateam_sdk import AuraTeam

aurateam = AuraTeam(api_key=os.environ["AURATEAM_API_KEY"])
aurateam.agents.messages.send(agent_id, message="Hi")
```

```typescript
import { AuraTeam } from "@aurateam.ai/sdk";

const aurateam = new AuraTeam({ apiKey: process.env.AURATEAM_API_KEY });
await aurateam.agents.messages.send(agentId, { message: "Hi" });
```

The TypeScript client is on npm as `@aurateam.ai/sdk` (from 0.5.0); the Python client cannot be installed yet. The table maps 0.x
calls (the Python module name, or the raw TypeScript call) to the named method; in TypeScript the names are
camelCase (`aurateam.agents.knowledgeBases.attach`).

| 0.x Python module / TypeScript call | Named method |
|---|---|
| `create_schedule_v1_schedules_post` / `client.POST("/v1/schedules")` | `aurateam.schedules.create(...)` |
| `send_message_v1_agents_agent_id_messages_post` with `stream: false` | `aurateam.agents.messages.send(agent_id, ...)` |
| the same route with `stream: true` | `aurateam.agents.messages.stream(agent_id, ...)` (coming with streaming) |
| `answer_run_approvals_v1_runs_run_id_approvals_post` | `aurateam.runs.approvals.answer(run_id, ...)` |
| `list_events_v1_events_get` (cursor `after`) | `aurateam.events.list(...)`, which pages for you |

**What happened to the old names.**
- Nothing broke: since 0.5.0 the operation ids are the method names, and the 0.x code below keeps working.
- Every 0.x Python module path is a **deprecated alias**. Importing it warns and names its replacement. In TypeScript,
  the raw `client.GET`/`client.POST` calls stay permanently, and `createAuraTeamClient` is a deprecated alias.
- The aliases stay for all of 1.x: at least 180 days after 1.0, as the
  deprecation policy requires.
- All 369 0.x ids are frozen with their routes. The aliases are generated from that list.

What each call does, its fields and its errors are explained in the [user docs](../index.md). This guide
shows how to make the calls from code.

To decide each incoming phone or SIP call from your app (a WebSocket channel with typed decisions, a signed webhook
fallback and ending a live call), see [Call control](call-control.md).

To manage a tenant's phone trunks and numbers and assign them to companies and agents, see
[Phone numbers and routing](phone-numbers.md).

## Set up

**Which key.** Work (agents, runs, files, voice and so on) needs a company key or a workspace key. A tenant-wide key
only governs: the organization with its people and settings, companies and their members, API keys, providers, the audit
log, credit, and the tenant's phone trunks and numbers. It gets `403 TENANT_GOVERNS_ONLY` elsewhere. Examples in this
guide that need a tenant-wide key say so; every other example needs a company key or a workspace key.

**Python**

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
import json
import os

from aurateam_sdk import AuthenticatedClient

client = AuthenticatedClient(base_url=os.environ["AURATEAM_BASE_URL"], token=os.environ["AURATEAM_API_KEY"])


def data(response):
    """The envelope's `data`, or an error naming the API's error code."""
    body = json.loads(response.content) if response.content else {}
    if not body.get("success"):
        error = body.get("error") or {}
        raise RuntimeError(f"{response.status_code} {error.get('code')}: {error.get('message')}")
    return body.get("data")
```

Use the `sync_detailed` functions: many routes return the plain envelope (typed as `Any`), and `sync` returns `None`
for status codes the generator did not list (for example `202` or `409`). `sync_detailed` always gives you the
status, headers and body.

**TypeScript**

```typescript
import { createAuraTeamClient } from "@aurateam.ai/sdk";

const client = createAuraTeamClient({
  baseUrl: process.env.AURATEAM_BASE_URL!,
  apiKey: process.env.AURATEAM_API_KEY, // at_... company or workspace key
});

// Every call returns { data, error, response }: `data` on 2xx, `error` (the error envelope) otherwise.
```

**Plain `fetch`**, for what 0.6.0 does not have yet. The sections below call this `aura`:

```typescript
async function aura(method: string, path: string, body?: unknown) {
  const res = await fetch(`${process.env.AURATEAM_BASE_URL}${path}`, {
    method,
    headers: { Authorization: `Bearer ${process.env.AURATEAM_API_KEY}`, "Content-Type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  const envelope = await res.json();
  if (!envelope.success) throw new Error(`${res.status} ${envelope.error?.code}: ${envelope.error?.message}`);
  return envelope.data;
}
```

## Project files and project knowledge

User docs: [Project files and project knowledge](../more/project-files.md).

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
from aurateam_sdk.api.project_files import (
    list_project_files_v1_projects_project_files_get as list_files,
    search_project_knowledge_v1_projects_project_knowledge_search_post as search_knowledge,
)
from aurateam_sdk.models import KnowledgeSearch

files = data(list_files.sync_detailed("my-project", client=client, folder="docs/"))
hits = data(search_knowledge.sync_detailed("my-project", client=client, body=KnowledgeSearch(query="refund policy")))
```

```typescript
const { data: files } = await client.GET("/v1/projects/{project}/files", {
  params: { path: { project: "my-project" }, query: { folder: "docs/" } },
});
const { data: hits } = await client.POST("/v1/projects/{project}/knowledge/search", {
  params: { path: { project: "my-project" } },
  body: { query: "refund policy" },
});
```

## Websites as knowledge

User docs: [Websites as knowledge](../agents/websites.md). Adding a website and "sync now" return `202`; the
sync runs in the background, so poll the source's `status`. The pages are documents with `source_id` and `url`.

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
from aurateam_sdk import AuraTeam

aurateam = AuraTeam()
source = aurateam.knowledge_bases.sources.create(kb_id, url="https://docs.example.com/", max_pages=25)
state = aurateam.knowledge_bases.sources.get(kb_id, source.id)          # status, page_count, last_sync
pages = aurateam.knowledge_bases.documents.list(kb_id, source_id=source.id)
aurateam.knowledge_bases.sources.sync(kb_id, source.id)                 # Sync now
aurateam.knowledge_bases.sources.delete(kb_id, source.id)               # pages and chunks go with it

# A project's knowledge base: the same calls under projects.knowledge.sources (plus .pages.list).
aurateam.projects.knowledge.sources.create("my-project", url="https://docs.example.com/")
```

```typescript
import { AuraTeam } from "@aurateam.ai/sdk";

const aurateam = new AuraTeam({ apiKey: process.env.AURATEAM_API_KEY });
const source = await aurateam.knowledgeBases.sources.create(kbId, { url: "https://docs.example.com/", max_pages: 25 });
await aurateam.knowledgeBases.sources.sync(kbId, source.id);
const pages = await aurateam.projects.knowledge.sources.pages.list("my-project", sourceId);
```

Errors: `403 TOOL_EGRESS_BLOCKED` (the URL points at a private address), `409 KB_IN_PROJECT` (use the project
routes for a project's knowledge base), `409 DOCUMENT_FROM_SOURCE` (a page is changed through its source), `422`
(`max_pages` / `max_depth` above the platform settings, or `allowed_hosts` without the URL's host).

**Changed:** a knowledge document's `file_id` can now be `null` (a page of a website source), and documents and search
results carry `source_id`, `url` and `title`. Code that assumed every document has a file should check `file_id`.

## Safe edits (`expected_version`, `409 VERSION_CONFLICT`)

User docs: [Safe concurrent edits](../getting-started/api-conventions.md#safe-concurrent-edits).
`memory_search` results carry a `snippet`, not the `body`; read the memory for the full text.

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
from aurateam_sdk.api.projects import save_memory_v1_projects_project_memories_name_put as save_memory
from aurateam_sdk.models import MemorySave

response = save_memory.sync_detailed(
    "my-project", "deploy-rules", client=client,
    body=MemorySave(body="Deploy API and workers together.", expected_version=3),
)
if response.status_code == 409:
    current = json.loads(response.content)["data"]["current_version"]  # reload, re-apply, resend with it
```

```typescript
const { error, response } = await client.PUT("/v1/projects/{project}/memories/{name}", {
  params: { path: { project: "my-project", name: "deploy-rules" } },
  body: { body: "Deploy API and workers together.", expected_version: 3 },
});
if (response.status === 409) {
  // error.error.code === "VERSION_CONFLICT"; the current version is in the envelope's data.current_version
}
```

## API key scopes and the audit log

User docs: [Scopes](../getting-started/authentication.md#scopes), [Audit log](../more/audit-log.md).
A key without the scope a route needs gets `403 INSUFFICIENT_SCOPE`; the message names the scope.

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
from aurateam_sdk.api.api_keys import (
    create_api_key_v1_api_keys_post as create_key,
    list_api_key_scopes_v1_api_keys_scopes_get as list_scopes,
)
from aurateam_sdk.api.audit import list_audit_log_v1_audit_get as list_audit
from aurateam_sdk.models import ApiKeyCreate

catalogue = data(list_scopes.sync_detailed(client=client))
key = data(create_key.sync_detailed(client=client, body=ApiKeyCreate(name="chat-only", scopes=["agents:read", "agents:run"])))
entries = data(list_audit.sync_detailed(client=client, action="scope_denied", limit=50))
```

```typescript
const { data: catalogue } = await client.GET("/v1/api-keys/scopes");
const { data: key } = await client.POST("/v1/api-keys", {
  body: { name: "chat-only", role: "member", scopes: ["agents:read", "agents:run"] },
});
const { data: audit } = await client.GET("/v1/audit", { params: { query: { action: "scope_denied", limit: 50 } } });
```

## Companies

User docs: [Companies](../more/companies.md). Named methods: `aurateam.companies.create`, `.list`, `.get`,
`.update`. Create is idempotent on `external_ref`: the same body again answers `200` with `created: false`; another
body with the same reference is `409 EXTERNAL_REF_CONFLICT`. Besides `name`, `external_ref` and `metadata`, a company takes `name_ar`, `name_en`, `default_language` (`ar` or `en`) and `time_zone` (an IANA name), all optional; left out they stay empty and follow the organization, and `effective` shows what the company uses. Results are the envelope's `data` ([Python guide](python.md)).

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
import os

from aurateam_sdk import AuraTeam

aurateam = AuraTeam()  # AURATEAM_API_KEY: a tenant key (governance scopes only: it manages companies, not their data)

company = aurateam.companies.create(name="Acme Clinic", external_ref="cust-1042", metadata={"region": "riyadh"})
again = aurateam.companies.create(name="Acme Clinic", external_ref="cust-1042", metadata={"region": "riyadh"})
assert again.id == company.id and again.created is False  # results are typed models
found = aurateam.companies.list(external_ref="cust-1042")
aurateam.companies.update(company.id, name="Acme Clinic KSA")
```

```typescript
// Here `client` is made with a tenant-wide key.
const { data: company, response } = await client.POST("/v1/companies", {
  body: { name: "Acme Clinic", external_ref: "cust-1042", metadata: { region: "riyadh" } },
});
// response.status: 201 (new) or 200 (the same body again: created === false)
const { data: found } = await client.GET("/v1/companies", { params: { query: { external_ref: "cust-1042" } } });
```

A workspace is the company's work, so a tenant-wide key cannot create one (`403 TENANT_GOVERNS_ONLY`): create it with
the company's key ([Company API keys](#company-api-keys)), or activate the company in one call.

**Activate a customer in one call** (a tenant key with `companies:write` and `api_keys:admin`): the company, its
workspace, an agent from your template and the company's key. The key is in the first answer only
([how to get a new one](../more/companies.md#activate-a-customer-in-one-request)).

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
company = aurateam.companies.create(
    name="Acme Clinic",
    external_ref="cust-1042",
    activation={"template_id": blueprint_id, "key": {"scopes": ["agents:read", "agents:write", "voice:write"]}},
)
store_secretly(company.activation.api_key.key)  # None on a repeat
```

```typescript
const { data: activated } = await client.POST("/v1/companies", {
  body: {
    name: "Acme Clinic",
    external_ref: "cust-1042",
    activation: { template_id: blueprintId, key: { scopes: ["agents:read", "agents:write"], role: "builder" } },
  },
});
```

### Company API keys

User docs: [Company API keys](../more/companies.md#company-api-keys). `api_keys.create` takes `company_id`
(new, optional) and every key carries `company_id` (`null` for a tenant key); `api_keys.list` filters by `company_id`.
A company key reaches its company only (any other company's id is `404`), creates keys for its company only (a tenant
key is `403`), and answers `403 COMPANY_SUSPENDED` / `409 COMPANY_NOT_READY` while its company is not active. Not a
breaking change for company, workspace and project keys. A tenant-wide key (no company, workspace or project) holds
governance scopes only (`org:read`, `org:admin`, `companies:read`, `companies:write`, `api_keys:read`, `api_keys:admin`,
`providers:read`, `providers:write`, `audit:read`, `credit:read`, `numbers:read`, `numbers:write`); creating one with a work scope is `422
INVALID_SCOPES`, and a tenant-level person naming a company, workspace or project in the key body is `403
TENANT_GOVERNS_ONLY`. Work uses a company key, which a company admin makes for their own company, or which a
tenant-wide API key with `api_keys:admin` makes for one of its companies (`POST /v1/api-keys` with `company_id`, role
up to its own, and an explicit list of work scopes: `all:all` and by-name scopes are `403 INSUFFICIENT_SCOPE`, and
`error.fields.scopes` names the refused scope; another tenant's company is `404`). The platform setting
`companies.company_keys_enabled` must be on. Example (onboarding automation):

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
# tenant_client: the AuthenticatedClient of "Set up", made with a tenant-wide key that holds api_keys:admin
key = data(create_key.sync_detailed(client=tenant_client, body=ApiKeyCreate(
    name="Acme backend", company_id=company_id, role="admin",
    scopes=["agents:write", "agents:run", "tools:write", "knowledge:write", "voice:write",
            "recordings:read", "runs:write", "requests:answer", "requests:read"])))
```

```typescript
const { data: key } = await client.POST("/v1/api-keys", {
  body: { name: "Acme backend", company_id: companyId, role: "admin", scopes: ["agents:write", "agents:run"] },
});
```

A tenant-wide key must list the new key's scopes: leaving them out means `all:all`, which it cannot grant.

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
acme_key = aurateam.api_keys.create(
    name="Acme backend", role="admin", company_id=company.id,
    scopes=["agents:write", "agents:run", "workspaces:write", "members:read", "members:admin"],
)
acme = AuraTeam(api_key=acme_key.key)  # acts in Acme only
ws = acme.workspaces.create(name="Acme support", slug="acme-support")
acme_keys = aurateam.api_keys.list(company_id=company.id)
```

```typescript
const { data: acmeKey } = await client.POST("/v1/api-keys", {
  body: {
    name: "Acme backend",
    role: "admin",
    company_id: company.data.id,
    scopes: ["agents:write", "agents:run", "workspaces:write", "members:read", "members:admin"],
  },
});
const { data: acmeKeys } = await client.GET("/v1/api-keys", { params: { query: { company_id: company.data.id } } });
```

### Company members

User docs: [Company members](../more/company-members.md). A person reaches a company only through a membership
(role `admin`, `builder` or `member`). A company admin manages their own company with `aurateam.company.members`
(`.list`, `.add`, `.update`, `.delete`; scopes `members:read` / `members:admin`; every role may list). A tenant admin
manages who may work in any company with `aurateam.companies.members` (same four methods, taking the company id first;
scopes `companies:read` / `companies:write`): a governance act that gives no access to the company's data. The tenant
admin's `.add` takes exactly one of `user_id` or `email`; a company admin's `.add` takes the exact `email` only (no
`user_id`) and returns the membership without the person's name or email; both take a `role` (default `member`). Errors:
`409 MEMBER_EXISTS`, `409 LAST_COMPANY_ADMIN` (the last admin cannot be removed or demoted), and `403 FIRST_ADMIN_ONLY` (a tenant-wide key adding anyone but the first
admin of a company with none). A tenant owner or admin works in every company without being added (and may add
themselves): name any company as the context. Find one with `GET /v1/companies?search=`; each company says
`can_enter` and, when false, `enter_blocked_reason`.

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
# The tenant admin gives a new company its first admin.
aurateam.companies.members.add(company.id, email="sara@acme.example", role="admin")

# A company admin (a person or a company key) manages their own company.
acme = AuraTeam(api_key=acme_key.key)
acme.company.members.add(email="omar@acme.example", role="builder")
for member in acme.company.members.list():
    print(member.email, member.role)
acme.company.members.update(member.user_id, role="member")
acme.company.members.delete(member.user_id)
```

> **TypeScript: needs a release after 0.6.0.** Neither `companies.members` nor `company.members` is in 0.6.0. With
> `aura` from [Set up](#set-up): ``aura("POST", `/v1/companies/${companyId}/members`, { email, role: "admin" })`` with the
> tenant key, and `GET` / `POST /v1/company/members`, `PATCH` / `DELETE /v1/company/members/{user_id}` with the
> company's key.

```typescript
// NEEDS AN SDK RELEASE AFTER 0.6.0: this does not work with @aurateam.ai/sdk 0.6.0, the version on npm.
import { AuraTeam } from "@aurateam.ai/sdk";

await aurateam.companies.members.add(company.data.id, { email: "sara@acme.example", role: "admin" });

const acme = new AuraTeam({ apiKey: acmeKey.key });
await acme.company.members.add({ email: "omar@acme.example", role: "builder" });
const members = await acme.company.members.list();
await acme.company.members.update(userId, { role: "member" });
await acme.company.members.delete(userId);
```

### Sign-in org links of a company

User docs: [Sign-in org links](../more/company-sign-in-links.md). When your product has its own sign-in tenant (a
second identity provider **bound to your tenant**, set up by the operator), link each customer's org to that customer's
company: `aurateam.companies.idp_links` (`.list`, `.create`, `.revoke`; scopes `companies:read` / `companies:write`;
tenant admin or tenant-wide key). People of that org then sign in to exactly that company. Errors:
`404` for a company that is not yours or a provider that is not bound to your tenant (one answer), `409 PROVIDER_NOT_ACTIVE`,
`409 IDP_ORG_ALREADY_LINKED`, `409 COMPANY_ALREADY_LINKED`, `409 COMPANY_HAS_MEMBERS` (linking removes the company's local members for good: pass `remove_local_members=True` to confirm); `revoke` (retires the link) answers `409 LINK_NOT_ACTIVE` / `409 SHARED_LINK`.

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
link = aurateam.companies.idp_links.create(
    company.id, provider_id=provider_id, idp_org_id=customer_org_id, remove_local_members=False
)
for item in aurateam.companies.idp_links.list(company.id, status="active"):
    print(item.idp_org_id, item.status)
aurateam.companies.idp_links.revoke(company.id, link.id, reason="customer left")
```

> **TypeScript: needs a release after 0.6.0.** Use `GET` / `POST /v1/companies/{company_id}/idp-links` and
> `DELETE /v1/companies/{company_id}/idp-links/{link_id}`.

```typescript
// NEEDS AN SDK RELEASE AFTER 0.6.0: this does not work with @aurateam.ai/sdk 0.6.0, the version on npm.
const link = await aurateam.companies.idpLinks.create(company.data.id, { provider_id, idp_org_id: customerOrgId });
await aurateam.companies.idpLinks.list(company.data.id, { status: "active" });
await aurateam.companies.idpLinks.revoke(company.data.id, link.id, { reason: "customer left" });
```

AuraTeam's API refuses sign-in credentials: an API key or personal access token made for sign-in (`qak_…`) answers
`401 CREDENTIAL_TYPE_NOT_ACCEPTED`.

## Browser sign-in for a program on someone's computer (`auth.device`)

A command-line program can get a person's own API key without anyone copying one. It starts a sign-in (no credential),
shows the code, sends the person to the approval page, and collects the key once they approve.

| Operation | Route | Who calls |
|---|---|---|
| `auth.device.codes.create` | `POST /v1/auth/device/code` `{host_name, client?}` | the program, no credential |
| `auth.device.tokens.create` | `POST /v1/auth/device/token` `{device_code}` | the program, no credential |
| `auth.device.requests.query` | `POST /v1/auth/device/lookup` `{user_code}` | a signed-in person |
| `auth.device.requests.confirm` | `POST /v1/auth/device/approve` `{user_code, workspace_id?}` | a signed-in person |
| `auth.device.requests.reject` | `POST /v1/auth/device/deny` `{user_code}` | a signed-in person |
| `auth.device.keys.list` | `GET /v1/auth/device/keys` | a person: their own connected computers |
| `auth.device.keys.revoke` | `DELETE /v1/auth/device/keys/{key_id}` | a person |

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
started = aurateam.auth.device.codes.create(host_name="build-box")
print(started.user_code, started.verification_uri)  # the person types the code there; never print device_code
# every started.interval seconds, until it stops answering AUTHORIZATION_PENDING / SLOW_DOWN:
made = aurateam.auth.device.tokens.create(device_code=started.device_code)  # made.key, once
```

```ts
const started = await aurateam.auth.device.codes.create({ host_name: "build-box" });
// the person approves in Studio; a signed-in client does the same with:
await studio.auth.device.requests.query({ user_code: started.user_code }); // what it will grant
await studio.auth.device.requests.confirm({ user_code: started.user_code });
const made = await aurateam.auth.device.tokens.create({ device_code: started.device_code });
await studio.auth.device.keys.list(); // revoke with studio.auth.device.keys.revoke(made.api_key.id)
await studio.auth.device.requests.reject({ user_code: "ANOT-HERC" }); // refuse one you did not start
```

Never put the user code into the page's address: the person types it (RFC 8628 §5.4). The lookup also returns
`approver_ip` and `address_match` (`same` | `different` | `unknown`). A new key for the same `host_name` revokes that
computer's earlier one; past the person's allowance, approval and collection answer `403 TOO_MANY_COMPUTERS`.
`tokens.create` answers `400 AUTHORIZATION_PENDING`, `429 SLOW_DOWN`, `403 ACCESS_DENIED`, `410 EXPIRED_TOKEN` or
`400 INVALID_GRANT` (unknown or already used). Approval answers `403 NO_CODING_PERMISSIONS` when the person holds none
of the key's scopes. New, additive: API keys gain `owner_user_id` (set for a person's own key); no breaking change.

## People signed in with single sign-on: the context header

SDK calls with an API key (`at_…`) need nothing new, and neither do AuraTeam's own user tokens. A **person's** token
from AuraTeam's single sign-on (`https://id.aurateam.ai`) must also name the context it acts in, in the
`X-AuraTeam-Context` header: a tenant (organization) id or a company id. Without it the call answers
`400 CONTEXT_REQUIRED` (`400 INVALID_CONTEXT` for a malformed value, `403 CONTEXT_FORBIDDEN` for a context that is not
yours). Send it with `extra_headers={"X-AuraTeam-Context": context_id}` (Python) or
`{ headers: { "X-AuraTeam-Context": contextId } }` (the last argument in TypeScript).

What a person may do comes from their permission keys for that context: a missing permission answers
`403 INSUFFICIENT_SCOPE`, no access in the context `403 IDENTITY_NO_ACCESS`, a session that ended `401`, and the sign-in service
unreachable `503 IDENTITY_PROVIDER_UNAVAILABLE` (retry). The contexts a person may name come from
`auth.contexts.list` (`GET /v1/auth/contexts`, no context header needed):

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
from aurateam_sdk import AuraTeam

aurateam = AuraTeam(api_key=person_access_token)  # sent as the bearer token
for context in aurateam.auth.contexts.list():
    print(context.kind, context.id, context.name)  # platform | tenant | company
    print(context.idp_org_id)  # the sign-in organization it is linked to; None for AuraTeam's own sign-in
```

```ts
const contexts = await aurateam.auth.contexts.list(); // [{ kind, id, name, tenant_id, default_company_id }]
```

## Workflow data between steps

User docs: [Data between steps](../more/workflows.md#data-between-steps). New workflows have `data_version` 2;
switch an existing one with `PATCH /v1/workflows/{id}` `{"data_version": 2}`. A rule on a condition node:

```python
node = {"id": "c", "name": "Large order", "type": "condition",
        "condition_rule": {"field": "steps.Order.output.total", "op": "greater_than", "value": 500}}
```

```ts
const node = { id: "c", name: "Large order", type: "condition" as const,
  condition_rule: { field: "steps.Order.output.total", op: "greater_than", value: 500 } };
```

A run's `step_results[]` items carry `content`, `data` (the parsed JSON), `input` and `missing_fields`.

## Delete a workflow

User docs: [Workflows](../more/workflows.md#delete-a-workflow).

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
from aurateam_sdk.api.workflows import delete_workflow_v1_workflows_workflow_id_delete as delete_workflow

response = delete_workflow.sync_detailed(workflow_id, client=client)
# 409 WORKFLOW_HAS_ACTIVE_RUNS while a run is queued, running, cancelling or paused; 404 once deleted
```

```typescript
const { error } = await client.DELETE("/v1/workflows/{workflow_id}", {
  params: { path: { workflow_id: workflowId } },
});
```

## Credit: balance and ledger

User docs: [Credit](../more/credit.md).

Amounts are decimal **strings** in SAR (exact, never floats). The organization's owners and admins and tenant-wide admin keys (`credit:read`) read; a company's people and keys get 403. In TypeScript, 0.6.0 has no `credit` methods (they need a release after 0.6.0): use `aura("GET", "/v1/credit")`, `/v1/credit/statement` and `/v1/credit/ledger`.

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
credit = aurateam.credit.get()                      # balance, credit_line, available, level (0 fine .. 3 nothing left)
print(credit.balance, credit.credit_line, credit.available, credit.currency, credit.level)
statement = aurateam.credit.statement.get(month="2026-12")   # used in the month, per company; current month if omitted
print(statement.used, [(c.company_name, c.used) for c in statement.companies])
for entry in aurateam.credit.ledger.list(kind="deduction", limit=20):   # newest first
    print(entry.amount, entry.balance_after, entry.ref_kind, entry.ref_id)
```

When nothing is left (the balance, plus the credit line an organization billed monthly may have, is zero or less), AuraTeam-served work is refused with `402 CREDIT_EXHAUSTED`. `at_zero` in `credit.get()` says what happens: `stop`, or `fall_back_to_own_keys` (your own provider key serves it).

## Model access lists

User docs: [Models and providers](../agents/models-and-providers.md#which-models-you-may-use-and-show).

AuraTeam sets which AuraTeam models an organization may use; the organization's admins choose which models each provider shows. `GET /v1/models` lists only allowed models, and an agent whose model is outside the lists is refused when it runs (`422 MODEL_NOT_ALLOWED`).

> **TypeScript: needs a release after 0.6.0.** `providers.modelAccess` and `providers.previewModelAccess` are not in 0.6.0: use
> `GET /v1/providers/model-access` and `POST /v1/providers/model-access/preview`.

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
# The organization (owner or admin): what can be shown or hidden, then set its lists (org setting providers.model_lists).
access = aurateam.providers.model_access.get()
for provider in access.providers:
    print(provider.provider_id, provider.restricted, [m.model_id for m in provider.models if m.shown])
# Set the list with PATCH /v1/settings/providers/model_lists, e.g. {"value": {"aurateam": ["aurateam/gpt-4.1"]}};
# {"value": null} removes it. A provider with a list only runs the ids it lists, typed ids included;
# providers.custom_model_ids_allowed (default true) lets a provider with no list take typed ids.
# An own provider can instead keep every catalog model and add names: {"openai": {"mode": "all_plus", "extra": ["openai/medgemma-27b"]}}
# (provider.list_mode is "all", "closed" or "all_plus"; a typed id the list names comes back with custom=True).

# Save safely: access.lists_version is the version of the stored lists. PATCH /v1/settings/providers/model_lists also takes
# "expected_version": access.lists_version (409 MODEL_LISTS_CHANGED if the lists changed since you read them; the answer's
# "version" is the new one) and "merge": true (only the providers in value change, null removes one; absent = full replace,
# no check, as before). Both are for providers.model_lists only.

# Check a change before saving it (tenant level): how many agents, per company, use a model the change would stop allowing.
preview = aurateam.providers.preview_model_access(model_lists={"openai": ["openai/gpt-4o"]})
for model in preview.models:
    print(model.model_id, model.reason, model.agent_count, [(c.company_name, c.agent_count) for c in model.companies])
```

## Model routing

User docs: [Model routing](../agents/model-routing.md).

One model can have several sources (AuraTeam's account, your own keys or servers). A preference order and custom rules (model > set > family > preference) say who serves it first; a request fails over only on a real failure of a source (timeout, 5xx, 429, rejected key, context too long), never on its own fault, and only before the first token. AuraTeam joins an organization's order only after `providers.allow_aurateam_backup`. Needs the org's admin or owner.

> **TypeScript: needs a release after 0.6.0.** `providers.routing` is not in 0.6.0: use the routes listed below this code.

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
overview = aurateam.providers.routing.overview.get()
print(overview.has_choice, [(s.ref, s.health.state) for s in overview.sources])

# The preference order: own key first, AuraTeam as backup (needs providers.allow_aurateam_backup).
aurateam.providers.routing.preference.save(source_order=[f"own:{provider_id}", "aurateam"])

# A custom rule: for one model, a set of models or a family. One source = no failover.
rule = aurateam.providers.routing.rules.create(
    name="Claude on my key first", target_kind="family", target="Claude",
    sources=[f"own:{provider_id}", "aurateam"], failure_classes=["timeout", "server_error", "rate_limit"],
)

# What serves a model, and why; which runs failed over.
view = aurateam.providers.routing.models.get("aurateam/claude-sonnet-5-5")
print(view.reason, [s.ref for s in view.sources])
for run in aurateam.providers.routing.failovers.list():
    print(run.run_id, run.served_by, run.failovers)

# Test a model's sources (AuraTeam's account is billed: confirm it) and simulate an outage (calls nothing).
result = aurateam.providers.routing.test(model="aurateam/claude-sonnet-5-5", confirm_billed=True)
what_if = aurateam.providers.routing.simulate(down=[f"own:{provider_id}"])
```

> **TypeScript: needs a release after 0.6.0.** 0.6.0 has no `providers.routing`; call the routes listed below.

```typescript
// NEEDS AN SDK RELEASE AFTER 0.6.0: this does not work with @aurateam.ai/sdk 0.6.0, the version on npm.
const overview = await aurateam.providers.routing.overview.get();
await aurateam.providers.routing.preference.save({ source_order: [`own:${providerId}`, "aurateam"] });
const rule = await aurateam.providers.routing.rules.create({
  name: "Claude on my key first", target_kind: "family", target: "Claude", sources: [`own:${providerId}`, "aurateam"],
});
const sim = await aurateam.providers.routing.simulate({ down: [`own:${providerId}`] });
```

Routes: `GET /v1/providers/routing/overview`, `GET/PUT /v1/providers/routing/preference`, `GET/POST /v1/providers/routing/rules`, `GET/PATCH/DELETE /v1/providers/routing/rules/{rule_id}`, `GET /v1/providers/routing/models[/{model_id}]`, `GET/POST /v1/providers/routing/sources` (+ `PATCH`/`DELETE` by id: what your own server calls a model), `GET /v1/providers/routing/health`, `GET /v1/providers/routing/failovers`, `POST /v1/providers/routing/test`, `POST /v1/providers/routing/simulate`. Errors: `409 ROUTING_BACKUP_NEEDS_CONSENT`, `409 ROUTING_BACKUP_NOT_ALLOWED`, `409 ROUTING_RULE_NAME_TAKEN`, `409 ROUTING_RULE_TARGET_TAKEN`. Each run records `runs.metadata.routing` (`served_by`, `failovers`).

## Agent versions, aliases and rollback

Every saved change to an agent is a new version in `auto` publish mode (the default), and runs use the version the
`live` alias points to. User guide: [Versions, aliases and rollback](../agents/versions.md).

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
aurateam.agents.versions.list(agent_id)                          # newest first, each with its aliases
v = aurateam.agents.versions.get(agent_id, 3)                    # one version and its snapshot
aurateam.agents.versions.publish(agent_id, notes="Shorter greeting")  # manual mode: publish the draft
draft = aurateam.agents.drafts.get(agent_id)                     # the draft, and whether it differs from live
aurateam.agents.versions.publish(agent_id, expected_content_hash=draft.content_hash)  # only what you checked
aurateam.agents.versions.restore(agent_id, version=3)            # roll live back to version 3
aurateam.agents.aliases.save(agent_id, "staging", version=4)     # create or move an alias
aurateam.agents.aliases.list(agent_id)
aurateam.agents.aliases.history.list(agent_id, "live")
aurateam.agents.aliases.delete(agent_id, "staging")
aurateam.agents.messages.send(agent_id, message="Hi", version="4")   # or alias="staging" / "draft": needs agents:test
aurateam.agents.sessions.segments.list(agent_id, session_id)    # which versions a session ran on
```

> **TypeScript: needs a release after 0.6.0.** Only `expected_content_hash` is missing from 0.6.0; to use it call
> `POST /v1/agents/{agent_id}/versions` with `{ "expected_content_hash": ... }`.

```typescript
// NEEDS AN SDK RELEASE AFTER 0.6.0: this does not work with @aurateam.ai/sdk 0.6.0, the version on npm.
const draft = await aurateam.agents.drafts.get(agentId);
await aurateam.agents.versions.publish(agentId, { expected_content_hash: draft.content_hash });
await aurateam.agents.versions.restore(agentId, { version: 3 });
await aurateam.agents.aliases.save(agentId, "staging", { version: 4 });
await aurateam.agents.messages.send(agentId, { message: "Hi", alias: "staging" });
```

Errors: `404 VERSION_NOT_FOUND` / `ALIAS_NOT_FOUND` (no fallback to `live`), `409 VERSION_REFERENCES_MISSING` (the
version uses a resource that no longer exists or is archived; `data.missing` lists them), `409 ALIAS_REQUIRED`
(deleting `live`), `409 DRAFT_CHANGED` (publishing with `expected_content_hash` while the draft has another hash;
`data.content_hash` is the current one), `422 INVALID_VERSION` / `INVALID_ALIAS` / `TOO_MANY_ALIASES`. Runs carry `agent_version_id` and
`resolved_via`. Publishing, alias moves and rollback need the owner, admin or builder role (a member key gets 403 whatever its scopes);
running any version but `live` (a number, `draft`, a non-live alias, the `AuraTeam-Agent-Version` header) needs
`agents:test`, else 403 `INSUFFICIENT_SCOPE`. In manual mode, a safety save's answer carries `publish_warning`.
Not breaking: existing calls run `live`, which is the agent as last saved.

## Saves that are now refused, and new warnings

| Save | Refused now (422) |
|---|---|
| agent `config.voice.humain_voice` | a new or changed id that is not offered (an unchanged one is still saved) |
| agent `config.voice.transfer.targets`, transfer targets | a new or changed destination that the platform's filled allow-lists refuse |
| agent `config.voice.elevenlabs_phone_turn_detection` | unknown keys or values (the whole key was dropped before; empty = not set) |
| workflow node `on_reject: "else_branch"` on an agent, team, function or webhook step | a new or changed one: a step has no else branch |

Saved with a warning instead: a transfer target of a kind the platform has not switched on
(`TRANSFERS_NOT_ENABLED`) or one kept as it was (`transfer_target_warnings` on an agent, `warning` on
`voice.transfer_targets.create` / `update`), and a workflow step that already had `else_branch` (`on_reject_warnings`).

- Call control: a refused connection is accepted and then closed with its code. A client of your own restarts its
  reconnect back-off on `hello`, not on open; repeated refusals from one address are closed more slowly.
- `run.completed` events carry `cost` and `usage` (`input_tokens`, `output_tokens`, `reasoning_tokens`) on dated
  webhook versions only; `v1` bodies are unchanged.
- A streamed message that cannot start (an unavailable model, say) now ends with an `error` event instead of an empty
  answer.
- The agent settings `chat_message_on_paused_session` and `job_message_on_paused_session` are now kept when saved.
- `/openapi.json` no longer lists the platform operators' routes (`/admin` and tool registration).

## Nodes and developer node keys

A node runs agents outside the platform and talks to it over the node protocol: a developer's laptop, or a person's
device (below). **Developer node keys are refused on the hosted platform** (`403 DEV_KEYS_REFUSED_IN_PRODUCTION`). User guide: [Nodes and developer node keys](../more/nodes.md). New operations, all new
(nothing breaks):

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
created = aurateam.nodes.create(name="My laptop", workspace_id=ws_id, expires_in_days=7)  # a signed-in person only
node_key = created.key                                       # shown once: keep it in the keychain
aurateam.nodes.list(include_revoked=False)
aurateam.nodes.get(node_id)
aurateam.nodes.rotate_secret(node_id, reason="routine")         # or "compromise": old key and tokens stop at once
aurateam.nodes.revoke(node_id, reason="retired")                # DELETE /v1/nodes/{id}; the row stays, revoked
```

```typescript
const { key } = await aurateam.nodes.create({ name: "My laptop", workspace_id: wsId });
await aurateam.nodes.revoke(nodeId, { reason: "compromise" });
```

`POST /v1/nodes/token` (a node key exchanged for a node session token) has no SDK method: the node runtime calls it
with its node key, and user tokens and API keys are refused there. Errors: `403 DEV_KEYS_REFUSED_IN_PRODUCTION`
(always in production), `403 DEV_KEYS_DISABLED`, `403 NODE_OWNER_MUST_BE_PERSON` (an API key cannot create one),
`404` for another workspace's or org's node. Scopes: `nodes:read`, `nodes:admin`.

### Device nodes (the desktop app)

The desktop app enrols its install as the person's own **device node**: owner-only, one per install, allowed in
production. All new operations (nothing breaks). Callable by the signed-in person, or by the person's own login key
(`aurateam login`; it needs the `nodes:device` scope); any other API key gets `403 DEVICE_OWNER_MUST_BE_PERSON`.

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
enrolled = aurateam.nodes.devices.create(
    name="Salma's MacBook", install_id=install_id, os="macOS 15.2", app_version="0.1.0"
)
device_key = enrolled.key                  # shown once: keep it in the OS keychain
aurateam.nodes.devices.list()              # MY devices only: name, online, last_seen_at
aurateam.nodes.devices.revoke(device_id)   # key and tokens stop at once, the socket closes, its runs end
```

> **TypeScript: needs a release after 0.6.0.** `nodes.devices` is not in 0.6.0: use `POST` / `GET /v1/nodes/devices` and
> `DELETE /v1/nodes/devices/{node_id}`.

```typescript
// NEEDS AN SDK RELEASE AFTER 0.6.0: this does not work with @aurateam.ai/sdk 0.6.0, the version on npm.
const { key } = await aurateam.nodes.devices.create({ name: "Salma's MacBook", install_id: installId });
await aurateam.nodes.devices.revoke(deviceId);
```

Enrolling an install that already has a live device node revokes the old one. Errors: `403 DEVICE_NODES_DISABLED`,
`403 DEVICE_NODES_NOT_ENABLED_FOR_ORG`,
`403 NODE_LOGIN_KEY_REVOKED` / `NODE_OWNER_NOT_MEMBER` / `COMPANY_SUSPENDED` (token exchange), `409 DEVICE_LIMIT_REACHED`, `429` (enrolment rate limit), `404` for a device
that is not yours. Users guide: [Nodes](../more/nodes.md#device-nodes-the-desktop-app).

## Background messages

User docs: [Run in the background](../getting-started/send-a-message.md#run-in-the-background). Nothing changes for existing calls (`background` defaults to `false`).

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
import time

from aurateam_sdk.api.messages import send_message_v1_agents_agent_id_messages_post as send_message
from aurateam_sdk.api.observe import get_run_v1_runs_run_id_get as get_run
from aurateam_sdk.models import SendMessageRequest

accepted = send_message.sync_detailed(
    agent_id,
    client=client.with_headers({"Idempotency-Key": "weekly-report-2026-48"}),
    body=SendMessageRequest(message="Summarise this week's tickets", background=True),
)
queued = data(accepted)  # 202: {"run_id", "session_id", "status": "queued", "duplicate"}
# 409 SESSION_BUSY: in-request messages to this session wait for the run; 422 VALIDATION_ERROR: an option that
# background does not take (attachments, output_schema, inspect, trace, stream: true, another user_id);
# 429 QUEUE_FULL: too many queued runs in the org
while (run := data(get_run.sync_detailed(queued["run_id"], client=client)))["status"] in ("queued", "running"):
    time.sleep(2)
# run["status"]: completed | failed | paused | cancelled; the reply is in the session's messages
```

```typescript
const { data: queued } = await client.POST("/v1/agents/{agent_id}/messages", {
  params: { path: { agent_id: agentId } },
  headers: { "Idempotency-Key": "weekly-report-2026-48" },
  body: { message: "Summarise this week's tickets", background: true },
});
const { data: run } = await client.GET("/v1/runs/{run_id}", { params: { path: { run_id: queued!.data.run_id } } });
```

With the named clients this is `aurateam.agents.messages.send(agent_id, message=..., background=True)` and
`aurateam.runs.get(run_id)`.

## Background runs: cancel

User docs: [Background runs and cancelling](../more/observability.md#background-runs-and-cancelling).

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
from aurateam_sdk.api.observe import cancel_run_v1_runs_run_id_cancel_post as cancel_run

result = data(cancel_run.sync_detailed(run_id, client=client))  # {"run_id": ..., "status": "cancelled" | "cancelling" | ...}
```

```typescript
const { data: cancelled } = await client.POST("/v1/runs/{run_id}/cancel", { params: { path: { run_id: runId } } });
```

## Paused runs: approvals and uncertain effects

User docs: [Tool approvals and paused runs](../agents/tool-approvals.md).

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
from aurateam_sdk.api.approvals import (
    answer_run_approvals_v1_runs_run_id_approvals_post as answer,
    decide_uncertain_effect_v1_runs_run_id_uncertain_effect_post as decide,
    get_run_approvals_v1_runs_run_id_approvals_get as get_approvals,
)
from aurateam_sdk.models import ApprovalAnswer, ApprovalDecision, UncertainEffectDecision, UncertainEffectDecisionAction

waiting = data(get_approvals.sync_detailed(run_id, client=client))
if waiting["pause_reason"] == "approval":
    decisions = [ApprovalDecision(tool_call_id=p["tool_call_id"], approved=True) for p in waiting["pending"]]
    response = answer.sync_detailed(run_id, client=client, body=ApprovalAnswer(decisions=decisions, stream=False))
    # 200: a chat run's answer; 202: a background run, queued for a worker
    # 409 RUN_NOT_PAUSED / APPROVAL_EXPIRED / RUN_NOT_CONTINUABLE; 422 VALIDATION_ERROR (a decision missing or incomplete)
elif waiting["pause_reason"] == "uncertain_effect":
    response = decide.sync_detailed(
        run_id, client=client,
        body=UncertainEffectDecision(action=UncertainEffectDecisionAction.MARK_DONE, result={"refund_id": "rf_123"}),
    )
```

```typescript
const { data: waiting } = await client.GET("/v1/runs/{run_id}/approvals", { params: { path: { run_id: runId } } });
await client.POST("/v1/runs/{run_id}/approvals", {
  params: { path: { run_id: runId } },
  body: { decisions: [{ tool_call_id: "call_1", approved: true }], stream: false },
});
await client.POST("/v1/runs/{run_id}/uncertain-effect", {
  params: { path: { run_id: runId } },
  body: { action: "retry", note: "Payment system shows no charge" },
});
```

### Everything waiting for an answer (`requests.list`)

User docs: [the requests list](../agents/tool-approvals.md#everything-waiting-for-you-the-requests-list).
`GET /v1/requests` lists the open requests the caller may answer across runs: paused runs' tool calls and workflow
gates. It is cursor-paged (`cursor`), and the named clients walk the pages for you. Answer a run's calls as one batch
with `runs.approvals.answer` (every pending call of the run).

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
import os

from aurateam_sdk import AuraTeam

aurateam = AuraTeam(api_key=os.environ["AURATEAM_API_KEY"])
by_run: dict[str, list] = {}
for req in aurateam.requests.list(status="open", kind=["approval", "input", "choice"]):  # typed models
    if req.run_id:  # an agent's tool call; gates have workflow_run_id instead
        by_run.setdefault(req.run_id, []).append(req)
for run_id, calls in by_run.items():
    print(calls[0].sender.name, [(c.subject.tool, c.subject.arguments) for c in calls])
    waiting = aurateam.runs.approvals.list(run_id)  # the run's full pending list: decide every call at once
    aurateam.runs.approvals.answer(
        run_id, decisions=[{"tool_call_id": p.tool_call_id, "approved": True} for p in waiting.pending]
    )
```

```typescript
const page = await aurateam.requests.list({ status: "open", kind: ["approval", "input", "choice"], task_id: taskId });
for await (const req of page) console.log(req.id, req.title, req.expires_at);
```

Filters: `kind` (repeatable), `run_id`, `workflow_run_id`, `task_id`, `workspace_id`; `status` is `open` (default),
`answered`, `expired` or `cancelled` (any other value is a 422). A key needs `requests:read`. Ids stay the same while
a request is open.

### Read answered requests (`requests.list(status=...)`, `requests.get`)

User docs: [requests already answered](../agents/tool-approvals.md#requests-already-answered). Closed
requests (agents' tool calls) are read from the stored record: `outcome`, `response` (secret values masked) and
`answered_by` (`{kind: "person" | "application", id}`). `GET /v1/requests/{request_id}` returns one request in any
status; a request the caller may not see is a 404 that names only the request. Same visibility as the open list.

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
for req in aurateam.requests.list(status="answered", run_id=run_id):
    print(req.subject.tool, req.outcome, req.answered_by.id, req.answered_at)
one = aurateam.requests.get(request_id)
print(one.status, one.outcome)
```

```typescript
for await (const req of await aurateam.requests.list({ status: "answered", run_id: runId })) {
  console.log(req.subject.tool, req.outcome, req.answered_by?.id);
}
const one = await aurateam.requests.get(requestId);
```

### Answer one request (`requests.answer`)

User docs: [answer one request](../agents/tool-approvals.md#answer-one-request). `POST
/v1/requests/{request_id}/answer` answers one tool call; the run goes on when its last call is answered (through this
route or `runs.approvals.answer`). A background run answers `202` (`run.status: "queued"`); a chat run is continued in
the request (`200`, `run.result`). A second answer is `409 REQUEST_NOT_OPEN`. Keys need `requests:answer` (or
`runs:write`); only people and applications answer an agent's request.

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
for req in aurateam.requests.list(status="open", kind=["approval"]):
    out = aurateam.requests.answer(req.id, outcome="approved")
    print(out.request.status, out.run.status, out.run.continued)
aurateam.requests.answer(input_request_id, outcome="answered", response={"values": {"to": "a@b.c"}})
aurateam.requests.answer(other_id, outcome="rejected", note="Not this customer")
```

```typescript
const out = await aurateam.requests.answer(requestId, { outcome: "approved" });
if (out.run?.continued && out.run.result) console.log(out.run.result.content);
```

`runs.approvals.answer` still answers a whole run at once: every call still open needs a decision, and a call already
answered through `requests.answer` may be left out or sent with the identical decision (a different one is `409
REQUEST_NOT_OPEN`).

**Workflow human gates** are answered the same way. The workflow run goes on at once: `202`, with
`workflow_run` (`workflow_run_id`, `workflow_id`, `status: "queued"`, `continued: true`) in place of `run`. An
approval gate takes `approved` or `rejected`; an input gate takes `answered` with `response.values`, or `rejected`.
Keys need `requests:answer` (`runs:write` is not enough for a gate). User docs:
[Human in the loop](../more/workflows.md#human-in-the-loop).

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
for req in aurateam.requests.list(status="open", workflow_run_id=run_id):
    out = aurateam.requests.answer(req.id, outcome="approved")
    print(out.workflow_run.status)  # queued: a worker continues the run
```

```typescript
const out = await aurateam.requests.answer(gateRequestId, { outcome: "answered", response: { values: { account: "acme" } } });
console.log(out.workflow_run?.status); // "queued"
```

The workflow step routes (`…/steps/{step_id}/confirm|reject|input`, then `…/resume`) answer the same request:

- **The same answer again** is accepted, and nothing changes.
- **A different answer** gets `409 REQUEST_NOT_OPEN`. Before, the second answer was appended and
  ignored.
- **`…/input` with empty `data`** (`{}`), or values longer than the platform allows, gets `422`.
- **An answer of the wrong kind** gets `422`: `…/input` on a confirmation step, `…/confirm` on an
  input step. `…/reject` works on both.
- **`…/pending`** items carry their `request_id`.
- **Workflow nodes** take two new fields, `review_timeout_seconds` and `on_timeout` (`cancel`, `skip` or `approve`).
  Past the timeout, the gate's request is `expired` and the run follows `on_timeout`.

## Stream a background run (from any server)

User docs: [Watch a background run live](../more/observability.md#watch-a-background-run-live). The route is
`GET /v1/runs/{run_id}/stream` (Server-Sent Events). The generated Python client buffers responses, so read the
stream with `httpx` directly; keep the last `id` to resume.

```python
import json

import httpx

last_id, text = None, ""
with httpx.stream(
    "GET",
    f"{base_url}/v1/runs/{run_id}/stream",
    headers={"Authorization": f"Bearer {api_key}", **({"Last-Event-ID": last_id} if last_id else {})},
    timeout=None,
) as response:
    event = None
    for line in response.iter_lines():
        if line.startswith("id: "):
            last_id = line[4:]
        elif line.startswith("event: "):
            event = line[7:]
        elif line.startswith("data: "):
            payload = json.loads(line[6:])
            if event == "run.resumed":
                text = ""  # a new attempt: the earlier partial answer is superseded
            elif event == "content_delta":
                text += payload["delta"]
            elif event == "run_end":
                break
```

```typescript
const res = await fetch(`${baseUrl}/v1/runs/${runId}/stream`, {
  headers: { Authorization: `Bearer ${apiKey}`, ...(lastId ? { "Last-Event-ID": lastId } : {}) },
});
// read res.body as text/event-stream; on "run.resumed" clear the text shown so far; stop at "run_end"
```

The named clients do not stream yet; read the stream directly as above.

## Event log and webhook event formats

User docs: [Event log](../more/event-log.md), [Event formats and versions](../calls/webhooks.md#event-formats-and-versions).

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
from aurateam_sdk.api.events import list_events_v1_events_get as list_events
from aurateam_sdk.api.webhooks import update_webhook_v1_webhooks_webhook_id_patch as update_webhook
from aurateam_sdk.models import WebhookUpdate

after = None
while True:  # replay oldest first
    body = json.loads(list_events.sync_detailed(client=client, type_="run.*", after=after or None, limit=200).content)
    for event in body["data"]:
        ...  # de-duplicate on event["event_id"]
    after = (body.get("pagination") or {}).get("next_cursor")
    if not after:
        break

data(update_webhook.sync_detailed(webhook_id, client=client, body=WebhookUpdate(api_version="2026-12-01")))
```

```typescript
const { data: page } = await client.GET("/v1/events", { params: { query: { type: "run.*", limit: 200 } } });
await client.PATCH("/v1/webhooks/{webhook_id}", {
  params: { path: { webhook_id: webhookId } },
  body: { api_version: "2026-12-01" },
});
```

### Completed calls, transcript and tool calls

`call.completed` is one event per call ([which event to use](../calls/webhooks.md#which-call-event-to-use));
`include` adds the transcript and tool calls to an endpoint's call events (needs `voice:read`).

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
from aurateam_sdk import AuraTeam

aurateam = AuraTeam()
aurateam.webhooks.create(
    url="https://hooks.example.com/calls",
    workspace_id=workspace_id,
    events=["call.completed"],
    include=["transcript", "tool_calls"],
)
aurateam.webhooks.update(webhook_id, include=[])  # turn the content off
```

```typescript
await client.POST("/v1/webhooks", {
  body: {
    url: "https://hooks.example.com/calls",
    workspace_id: workspaceId,
    events: ["call.completed"],
    include: ["transcript", "tool_calls"],
  },
});
```

## Inbox tasks: runs, delegation, questions for people

User docs: [Inbox](../more/blueprints-rules-inbox.md#inbox). When the platform has inbox task runs switched on
and the agent has `settings.inbox_run_tasks` on, creating a task starts
its run (with an API key, only one that has `agents:run`); the response has `status: "picked_up"` and
`run_id`. New item fields: `run_id`, `error`, `parent_item_id`, `depth`, `assignee_user_id`; `agent_id` is `null` for a
question to a person; new status `failed`. New routes: `GET /v1/inbox`, `PATCH /v1/inbox/{item_id}`.

These two routes have no 0.x module: in Python use the named methods.

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
import os

from aurateam_sdk import AuraTeam

aurateam = AuraTeam(api_key=os.environ["AURATEAM_API_KEY"])

task = aurateam.agents.inbox_items.create(agent_id, title="Refund", instruction="Refund order 7")
# task.status == "picked_up" and task.run_id when the agent works on its tasks; read it later for result / error
for question in aurateam.inbox_items.list():
    aurateam.inbox_items.answer(question.id, status="completed", result="Yes")
```

```typescript
const questions = await aurateam.inboxItems.list();
for await (const question of questions) {
  await aurateam.inboxItems.answer(question.id, { status: "completed", result: "Yes" });
}
```

Raw routes: `aurateam.raw.GET("/v1/inbox")` and `aurateam.raw.PATCH("/v1/inbox/{item_id}", ...)` in TypeScript.

## Schedules

User docs: [Schedules](../more/schedules.md).

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
from aurateam_sdk.api.schedules import (
    create_schedule_v1_schedules_post as create_schedule,
    run_schedule_now_v1_schedules_schedule_id_run_post as run_now,
)
from aurateam_sdk.models import ScheduleCreate, Target

schedule = data(create_schedule.sync_detailed(client=client, body=ScheduleCreate(
    name="Morning summary", cron="0 8 * * 1-5", timezone="Asia/Riyadh",
    target=Target(agent_id=agent_id), input_template="Write the summary for {{due_at}}.",
    workspace_id=workspace_id,
)))
data(run_now.sync_detailed(schedule["id"], client=client))
```

```typescript
const { data: schedule } = await client.POST("/v1/schedules", {
  body: {
    name: "Morning summary",
    cron: "0 8 * * 1-5",
    timezone: "Asia/Riyadh",
    target: { type: "agent", agent_id: agentId },
    input_template: "Write the summary for {{due_at}}.",
    workspace_id: workspaceId,
    enabled: true,
  },
});
```

## Subscriptions

User docs: [Subscriptions](../more/subscriptions.md). New in this release: `subscriptions.create`, `.list`,
`.get`, `.update` and `.cancel`. Nothing changed for existing methods. There is no `wait` method: a subscription fires
on the server, so nothing in your app has to stay open.

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
from aurateam_sdk import AuraTeam

aurateam = AuraTeam(api_key=os.environ["AURATEAM_API_KEY"])  # an admin key with subscriptions:write, events:read, agents:run
sub = aurateam.subscriptions.create(
    name="Review every finished draft",
    workspace_id=workspace_id,
    event_types=["run.completed"],
    data_match={"agent_id": drafting_agent_id},
    action={
        "type": "start_run",
        "target": {"type": "agent", "agent_id": reviewer_agent_id},
        "input_template": "Review the draft of run {{event.data.run_id}}.",
    },
    mode="every",
)
aurateam.subscriptions.update(sub.id, status="paused")  # whoever changes it is who it acts for from now on
for row in aurateam.subscriptions.list(status="active"):
    print(row.id, row.event_types, row.fire_count, row.last_error)
aurateam.subscriptions.cancel(sub.id)
# A timer instead of events: fire once at a time.
aurateam.subscriptions.create(fire_at="2027-06-01T08:00:00Z", action={"type": "start_run", "target": {"type": "agent", "agent_id": reviewer_agent_id}})
```

```typescript
const sub = await aurateam.subscriptions.create({
  name: "Review every finished draft",
  workspace_id: workspaceId,
  event_types: ["run.completed"],
  data_match: { agent_id: draftingAgentId },
  action: {
    type: "start_run",
    target: { type: "agent", agent_id: reviewerAgentId },
    input_template: "Review the draft of run {{event.data.run_id}}.",
    session: "new",
  },
  mode: "every",
});
await aurateam.subscriptions.cancel(sub.id);
```

Errors: `422 VALIDATION_ERROR` (an unknown event, a field you may not set such as `source_kind` or a `resume_run`
action), `422 EVENT_RESERVED`, `403 INSUFFICIENT_SCOPE`, `409 SUBSCRIPTION_LIMIT`, `409 SUBSCRIPTION_NOT_LIVE` and
`409 SUBSCRIPTION_NOT_EDITABLE` (a subscription the platform made, such as an agent's wait).

## Transcriptions

User docs: [Transcriptions](../more/transcriptions.md). New in this release: `transcriptions.create`,
`.upload` and `.get`. Nothing changed for existing methods. A job runs on the server, so poll `.get` until it ends (or
subscribe a webhook to `transcription.completed`). The key needs `transcriptions:write` to send and
`transcriptions:read` to read.

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
import os
import time

from aurateam_sdk import AuraTeam

aurateam = AuraTeam(api_key=os.environ["AURATEAM_API_KEY"])  # a key with transcriptions:write and transcriptions:read
job = aurateam.transcriptions.create(  # from a link (https; a presigned link is fine, it is fetched once)
    audio_url="https://recordings.example.com/call-1234.wav?X-Amz-Signature=...",
    language_hints=["ar", "en"],
    diarize=True,
    channels="auto",  # auto | mono | stereo-split
    workspace_id=workspace_id,  # not needed with a workspace key
)
# or from a file (language_hints is a comma-separated string and metadata a JSON string in a multipart body):
# aurateam.transcriptions.upload(file=open("call-1234.wav", "rb"), language_hints="ar,en", diarize=True)
while job.status in ("queued", "processing"):
    time.sleep(3)
    job = aurateam.transcriptions.get(job.id)
if job.status == "completed":
    for s in job.segments:
        print(s.speaker, s.start_ms, s.end_ms, s.text)
    print(job.usage.audio_seconds, job.usage.provider, job.usage.model, job.usage.cost)  # cost in USD
else:
    print(job.error.code, job.error.message)
```

> **TypeScript: needs a release after 0.6.0.** `transcriptions` is not in 0.6.0. With `aura` from [Set up](#set-up):
>
> ```typescript
> let job = await aura("POST", "/v1/transcriptions", { audio_url: audioUrl, diarize: true, workspace_id: workspaceId });
> while (job.status === "queued" || job.status === "processing") {
>   await new Promise((r) => setTimeout(r, 3000));
>   job = await aura("GET", `/v1/transcriptions/${job.id}`);
> }
> ```
>
> A file goes to `POST /v1/transcriptions/uploads` (multipart); speaker roles to
> `POST /v1/transcriptions/{transcription_id}/speaker-roles`. The code below is for the later release.

```typescript
// NEEDS AN SDK RELEASE AFTER 0.6.0: this does not work with @aurateam.ai/sdk 0.6.0, the version on npm.
let job = await aurateam.transcriptions.create({
  audio_url: "https://recordings.example.com/call-1234.wav?X-Amz-Signature=...",
  language_hints: ["ar", "en"],
  diarize: true,
  channels: "auto",
  workspace_id: workspaceId,
});
while (job.status === "queued" || job.status === "processing") {
  await new Promise((r) => setTimeout(r, 3000));
  job = await aurateam.transcriptions.get(job.id);
}
if (job.status === "completed") {
  for (const s of job.segments ?? []) console.log(s.speaker, s.start_ms, s.end_ms, s.text);
  console.log(job.usage?.cost);
}
```

**Speaker roles.** New: `transcriptions.speaker_roles.create` and the `speaker_roles` field on `create` and `upload`
(JSON string on upload), and `speaker_roles` on the job. Nothing else changed. A cheap model labels each diarized speaker
with one of your roles; read `job.speaker_roles` (`status` `pending`, `completed` or `failed`, `items`, `model`, `usage`,
`error`) or subscribe to `transcription.speaker_roles.completed` / `.failed`. Needs `transcriptions:write`.
Errors: `409 TRANSCRIPTION_NOT_LABELLABLE` (not completed, or segments gone), `409 SPEAKER_ROLES_PENDING` (one is
already running), `429 SPEAKER_ROLES_QUEUE_FULL`, `422 SPEAKER_ROLES_DISABLED`, `422 SPEAKER_ROLES_MODEL_NOT_AVAILABLE`.

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
# at creation:
job = aurateam.transcriptions.create(
    audio_url=url, diarize=True, speaker_roles={"roles": ["agent", "customer"], "hints": {"agent": "greets first"}}
)
# or for a job that is already completed (no second transcription):
job = aurateam.transcriptions.speaker_roles.create(job_id, roles=["agent", "customer"], hints={"agent": "greets first"})
while job.speaker_roles and job.speaker_roles.status == "pending":
    time.sleep(2)
    job = aurateam.transcriptions.get(job.id)
for item in job.speaker_roles.items:
    print(item.speaker, item.role, item.confidence)
print(job.speaker_roles.usage.cost)  # USD, apart from job.usage (speech-to-text)
```

> **TypeScript: needs a release after 0.6.0.** 

```typescript
// NEEDS AN SDK RELEASE AFTER 0.6.0: this does not work with @aurateam.ai/sdk 0.6.0, the version on npm.
let job = await aurateam.transcriptions.speakerRoles.create(jobId, { roles: ["agent", "customer"] });
while (job.speaker_roles?.status === "pending") {
  await new Promise((r) => setTimeout(r, 2000));
  job = await aurateam.transcriptions.get(job.id);
}
console.log(job.speaker_roles?.items, job.speaker_roles?.usage?.cost);
```

Pass `extra_headers={"Idempotency-Key": "rec-1234"}` (Python) or an `Idempotency-Key` header (TypeScript) with a retried
create to get the job you already made. Errors: `422 VALIDATION_ERROR`
(a bad option, an unknown model, `diarize` on a model without it, a link that is not allowed), `422 AUDIO_TOO_LONG`,
`413 AUDIO_TOO_LARGE`, `429 TRANSCRIPTION_QUEUE_FULL`, `503 PROVIDER_NOT_CONFIGURED`, `403 INSUFFICIENT_SCOPE` and
`404 RESOURCE_NOT_FOUND` (also for a job of another organization or workspace).

## Inbound triggers

User docs: [Inbound triggers](../more/triggers.md). Create and manage triggers with the SDK; send the
inbound request with plain HTTP, because the signature covers the exact body bytes (the SDK would serialise the body
itself). The trigger page has curl, Node and Python senders.

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
from aurateam_sdk.api.triggers import create_trigger_v1_triggers_post as create_trigger
from aurateam_sdk.models import Target, TriggerCreate

trigger = data(create_trigger.sync_detailed(client=client, body=TriggerCreate(
    name="New order", target=Target(agent_id=agent_id),
    input_template="A new order arrived: {{body.order_id}}", workspace_id=workspace_id,
)))
secret = trigger["secret"]  # shown once: store it for the sending system
```

Read what the trigger's runs answered: `triggers.runs.list` (newest first, with the start of each run's
input and answer) and `triggers.runs.messages.list` (one run's whole conversation, read-only). These conversations
belong to the trigger, so they are not in `agents.sessions.list`. (A conversation an inbox task's run started is
there, with `title` and `task` (`id`, `title`) naming the task; other sessions have both null.) A key needs `triggers:read` in the trigger's
workspace. A failed run's `error` and `include=tool_calls` are returned only to owner and admin keys (and people);
member keys see the status and the messages.

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
from aurateam_sdk import AuraTeam

aurateam = AuraTeam(api_key=api_key)
for run in aurateam.triggers.runs.list(trigger_id, limit=20):
    print(run.started_at, run.status, run.input_, "->", run.output)  # Python names the `input` field `input_`
    if run.status == "completed":
        for message in aurateam.triggers.runs.messages.list(trigger_id, run.id):
            print(message.role, message.content)
```

```typescript
for await (const run of await aurateam.triggers.runs.list(triggerId, { limit: 20 })) {
  console.log(run.started_at, run.status, run.input, "->", run.output);
  if (run.status === "completed") {
    for await (const message of await aurateam.triggers.runs.messages.list(triggerId, run.id as string)) {
      console.log(message.role, message.content);
    }
  }
}
```

```typescript
const { data: trigger } = await client.POST("/v1/triggers", {
  body: {
    name: "New order",
    target: { type: "agent", agent_id: agentId },
    input_template: "A new order arrived: {{body.order_id}}",
    workspace_id: workspaceId,
    enabled: true, // the generated types list fields that have defaults as required
  },
});
```

## Workflow runs in the background

User docs: [Workflows](../more/workflows.md#run-it). Changed: a run started without `stream` answers
`201` with `status: "queued"` (it used to say `running`) and a worker runs it; it survives restarts and deploys
without re-running finished steps. Cancel answers `cancelling` for a running run until its step has stopped; a run
that completes first keeps `completed`. Team steps may repeat after a restart.

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
import time

from aurateam_sdk.api.workflow_hitl import cancel_run_v1_workflows_workflow_id_runs_run_id_cancel_post as cancel_run
from aurateam_sdk.api.workflow_runs import (
    get_run_v1_workflows_workflow_id_runs_run_id_get as get_run,
    start_run_v1_workflows_workflow_id_run_post as start_run,
)
from aurateam_sdk.models import WorkflowRunRequest

run = data(start_run.sync_detailed(workflow_id, client=client, body=WorkflowRunRequest(input_="order 7")))
while run["status"] in ("queued", "running", "cancelling"):
    time.sleep(2)
    run = data(get_run.sync_detailed(workflow_id, run["id"], client=client))
# run["status"]: completed | failed | paused (answer the step, then resume) | cancelled
# A failed run's error starts with uncertain_effect (a step's effectful call may have run), approval_required (a
# step's agent asked for an approval: not supported inside workflow steps yet) or router_choice_changed; those are
# never retried or skipped.
# To stop it: data(cancel_run.sync_detailed(workflow_id, run["id"], client=client))["status"] -> cancelled | cancelling
```

```typescript
const { data: started } = await client.POST("/v1/workflows/{workflow_id}/run", {
  params: { path: { workflow_id: workflowId } },
  body: { input: "order 7" },
});
await client.POST("/v1/workflows/{workflow_id}/runs/{run_id}/cancel", {
  params: { path: { workflow_id: workflowId, run_id: started!.data.id } },
});
```

With the named clients these are `aurateam.workflows.runs.create(...)`, `aurateam.workflows.runs.get(...)` and
`aurateam.workflows.runs.cancel(...)`.

## Health, readiness and deprecation headers

User docs: [API conventions](../getting-started/api-conventions.md#health-and-readiness).

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
from aurateam_sdk.api.default import ready_ready_get as ready

response = ready.sync_detailed(client=client)  # 200 ready; 503 MIGRATIONS_PENDING / NOT_READY
sunset = response.headers.get("Sunset")  # set on any route that is going away; also Deprecation and Link
```

```typescript
const { response } = await client.GET("/ready");
const sunset = response.headers.get("Sunset"); // also Deprecation and Link
```

## Breaking changes in the 11-24/25 releases

From now on breaking changes ship as a new dated version (see
[Deprecated routes](../getting-started/api-conventions.md#deprecated-routes)). These releases were the
exception and changed the following in place:

- `memory_search` / `POST /v1/projects/{project}/memory-search` results no longer contain `body`: use `snippet`, and
  read the memory for the full text.
- API keys reach only the routes their scopes allow (`403 INSUFFICIENT_SCOPE`). New keys must name catalogue scopes
  (`422 INVALID_SCOPES`); `*` is no longer accepted on new keys. `agents:run` is needed to send messages.
- `DELETE /v1/workflows/{workflow_id}` is a soft delete and answers `409 WORKFLOW_HAS_ACTIVE_RUNS` while a run is
  active.
- `GET /health` answers `503` when a dependency is unhealthy (it used to always answer `200`).
- Webhook `v1` bodies are unchanged; the dated format is opt-in per endpoint.

**Workflow runs as jobs: new statuses clients must accept.** Workflow run `status` has two new values,
shipped in place (new values of an existing field, no dated version): `queued` (waiting for a worker:
`POST /v1/workflows/{workflow_id}/run` without `stream` now answers it, where it used to answer `running`) and
`cancelling` (a running run that was cancelled, until its step has stopped). Treat any unknown status as "not
finished yet"; code that waits while `status == "running"` should wait while it is `queued`, `running` or
`cancelling`.

## Response timing (`Server-Timing`)

Responses to signed-in admins may have a `Server-Timing` header (`app;dur=…, db;dur=…, dbq;desc="n statements"`; never for anonymous calls, errors or sign-in routes), and browsers may read it (it is in `Access-Control-Expose-Headers`). The SDKs expose response headers as the HTTP client does; no SDK method changed.

## Start a workflow from an event, a webhook or a schedule

User docs: [Start it automatically](../more/workflows.md#start-it-automatically). New: the target
`{"type": "workflow", "workflow_id": ...}` on `subscriptions`, `triggers` and `schedules`; `workflows.get` lists
`start_points`; a run has `start`, and `workflows.runs.list` takes `started_by` and `start_id`. New error:
`409 WORKFLOW_HAS_START_POINTS` from `workflows.delete`. A `target` in a response is now one of two shapes: check
`type` before reading `agent_id`.

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
aurateam.subscriptions.create(
    event_types=["call.ended"],
    mode="every",
    action={"type": "start_run", "target": {"type": "workflow", "workflow_id": workflow_id}},
)
for point in aurateam.workflows.get(workflow_id).start_points or []:
    print(point.kind, point.name, point.enabled)
```

> **TypeScript: needs a release after 0.6.0.** The `workflow` target and `started_by` are not typed in 0.6.0: use
> `aura("POST", "/v1/subscriptions", {...the same body})` and
> ``aura("GET", `/v1/workflows/${workflowId}/runs?started_by=event`)``.

```ts
// NEEDS AN SDK RELEASE AFTER 0.6.0: this does not work with @aurateam.ai/sdk 0.6.0, the version on npm.
await aurateam.subscriptions.create({
  event_types: ["call.ended"],
  mode: "every",
  action: { type: "start_run", target: { type: "workflow", workflow_id: workflowId } },
});
const runs = await aurateam.workflows.runs.list(workflowId, { started_by: "event" });
```
