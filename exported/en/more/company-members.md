# Company members

Your organization (the tenant) governs; the work happens inside a company ([Companies](companies.md)). A person works
in a company when they are a **member** of it, or an owner or admin of the organization (who works in every company
without being added; see [Who can do what where](companies.md#who-can-do-what-where)). This page explains the three company roles and how to add,
change and remove members.

## Roles

| Role | What the person can do |
|---|---|
| `admin` | Everything in the company, including its people, its API keys and its workspaces. |
| `builder` | Builds and runs: everything except administration. |
| `member` | Uses and runs: reads, and runs agents. Does not see API keys or developer nodes (it holds neither `api_keys:read` nor `nodes:read`); it can see who works in the company (`members:read`). |

A `builder` passes every route that its scopes cover (skills, tools, webhooks, memory and the rest of what is built, run
and tested), even where the route is an admin route for people with AuraTeam's own sign-in; it never manages members,
API keys or company settings. A person's scopes come from their role, limited by the set of scopes a company may ever hold. A person can hold an
organization role and a company role at once; the stronger wins, so an owner or admin of the organization acts as
`admin` in every company.

## How people become members

- **Local sign-in (password).** A member row is kept by the company's admins, or by a tenant
  admin. The person then names the
  company in the `X-AuraTeam-Context` header. Naming a company you are neither a member of nor an owner or admin of the organization for answers `404 Company not found`;
  it never grants access.
- **Single sign-on, company with its own link.** The company's own linked sign-in organization alone decides, at
  every sign-in: the person's role comes from that answer and AuraTeam writes and reads **no** member row for it. The
  company's members are managed through single sign-on (a row you add here for such a company grants nothing).
  Adding a person to such a company answers `409 MEMBERS_MANAGED_EXTERNALLY`; a row left from before the link is ignored.
- **A company with no sign-in link of its own** (the default company on an installation that predates company links): the
  person is first verified in the tenant's sign-in organization, and a member row of that company (kept here, as for
  password sign-in) then grants access with the role's scopes. Once the company has its own link, only that
  organization's answer counts: a row alone grants nothing.
- **The default company on the tenant's own organization.** The default company may share the tenant's sign-in
  organization instead of having one of its own. It then counts as a company with its own link: single sign-on alone decides
  and AuraTeam keeps no member rows for it (the ones it had are removed when an operator links it). Only your
  **Company** permissions in that organization count in the company; your **Tenant** permissions count only in the tenant
  view. Make sure each company admin holds a Company role (Company Admin) before the company is linked this way.
  The same organization may also hold the **Platform** level (the operators of the admin portal): a Platform permission opens
  the admin portal only, never the tenant view or a company, and Tenant or Company permissions never open the portal.
- **The company switcher.** `GET /v1/auth/contexts` lists the companies the caller can enter: for a password sign-in,
  the companies they are a member of (plus a few more for an owner or admin of the organization); for single sign-on, the companies whose own sign-in organization lists them, plus
  the companies with no link of their own where they hold a member row. The two lists are merged without repeats. When
  the default company shares the tenant's organization, the tenant is listed if you hold a Tenant permission there, and
  the default company if you hold a Company permission, each with its own id.
- **One person, two organizations.** A person who is in both the tenant's sign-in organization and a company's has one
  AuraTeam person, found by their sign-in identity (never by email), so their history stays together.
- **On upgrade**, every tenant `owner` and `admin` became an `admin` of the default company (`local`), and every tenant
  person with the role `member` became a `member` of it, so nobody loses access.

## People in Studio

**People**, on a company's page, lists who works in the company and with which role: Admin, Builder or Member. You can
add a person who is already in your tenant by email, change their role or remove them. "Already in your tenant" means
they were invited to it and have signed in to it once, which needs a role in the tenant at that time; working in the
company afterwards needs no tenant role. A company keeps at least one admin once it has one. If a company has its own
single sign-on, manage its people in **Team** inside that company.

## A company admin manages their own company

| Call | Scope | Who |
|---|---|---|
| `GET /v1/company/members` | `members:read` | every role |
| `POST /v1/company/members` | `members:admin` | company admin |
| `PATCH /v1/company/members/{user_id}` | `members:admin` | company admin |
| `DELETE /v1/company/members/{user_id}` | `members:admin` | company admin |

A tenant-level caller gets `403 TENANT_GOVERNS_ONLY` here: use the tenant routes below.

```bash
# Add an existing person of your organization, by their exact email.
curl -X POST "$AURATEAM_BASE_URL/v1/company/members" \
  -H "Authorization: Bearer $COMPANY_ADMIN_TOKEN" -H "X-AuraTeam-Context: <company id>" \
  -H "Content-Type: application/json" \
  -d '{"email": "omar@acme.example", "role": "builder"}'

# Change a role.
curl -X PATCH "$AURATEAM_BASE_URL/v1/company/members/<user id>" \
  -H "Authorization: Bearer $COMPANY_ADMIN_TOKEN" -H "X-AuraTeam-Context: <company id>" \
  -H "Content-Type: application/json" -d '{"role": "member"}'
```

| Field | Meaning |
|---|---|
| `email` | Required. The exact email of a person of your organization; the match is case-insensitive. A company admin does not add by `user_id`. |
| `role` | `admin`, `builder` or `member`. Default `member`. |

An email nobody has, a person known only in another company and an email two people share all answer the same `404`, so
the call tells you nothing about who exists. The answer to an add is the membership only (`user_id`, `company_id`,
`role`, dates), without the person's name or email. An invitation flow for people not yet in your
organization is a follow-up. A member in a list answers `user_id`, `company_id`, `name`, `email`, `role`,
`created_at` and `updated_at`; the list takes `page`, `limit` and `role`.

## A tenant admin manages who may work in any company

| Call | Scope |
|---|---|
| `GET /v1/companies/{company_id}/members` | `companies:read` |
| `POST /v1/companies/{company_id}/members` | `companies:write` |
| `PATCH /v1/companies/{company_id}/members/{user_id}` | `companies:write` |
| `DELETE /v1/companies/{company_id}/members/{user_id}` | `companies:write` |

This is how a new company gets its first admin. The calls work like the ones above, except that the add takes
`user_id` or `email` (exactly one).

- Somebody who manages members with `companies:write` but is not an owner or admin of the organization can neither
  add or change **their own** membership (`403 SELF_ADD_REFUSED`) nor make anybody a company `admin`
  (`403 ORGANIZATION_ROLE_REQUIRED`).
- A tenant owner or admin **may add themselves**. They don't need to: they already work in every company. A membership
  matters if they lose the organization role later.
- A **tenant-wide key** adds a person only as the first `admin` of a company that has no admin; anything else is
  `403 FIRST_ADMIN_ONLY`.
- A new organization starts with no people: the first step is adding people (create them, then make the first one
  `admin` of the default company here). See [Companies](companies.md).

## Access to one workspace or one project (companies with their own sign-in link)

In a company that has its own sign-in organization, a person can have a role on **one workspace** or **one project**
instead of (or on top of) a company role. Single sign-on decides it; AuraTeam keeps no copy of who has access. Rights flow
**down** and never up:

| Where the person holds the role | What it covers |
|---|---|
| The company (a company role) | Every workspace and every project of the company. |
| A workspace (`Workspace admin`, `Workspace builder`, `Workspace member`) | That workspace, its agents and the rest of its data, and every project in it. |
| A project (`Project admin`, `Project builder`, `Project member`) | That project only. |

Each record role holds the same permissions as the company role of the same name (admin, builder, member), limited
to that workspace or project. You give and take these roles in Studio (the access tab of the workspace or project in Studio).

- **What the person sees.** `GET /v1/workspaces` and `GET /v1/projects` list only the workspaces and projects single sign-on
  allows them (pages of ids). A person with no role anywhere sees empty lists.
- **A workspace or project they cannot reach answers `404`**, naming only the one asked for, so nobody learns that
  it exists. When they can read it but the role lacks what the call needs (a `member` changing a project), the answer
  is the usual `403 INSUFFICIENT_SCOPE`.
- **Only workspace and project routes are served by these roles.** A role on a workspace or project works with that workspace or project and what lives in it: the workspace itself, its agents and sessions, its projects (docs, files, memories, secrets, pages) and its schedules. It never reaches company-wide things: company members, API keys, company settings, skills, knowledge bases, rules, voices, webhooks and blueprints, or lists across workspaces. There the answer is the usual `403`. Everything the call names (an agent, a knowledge base, a project) must belong to that workspace (or project); anything else, including a company-level item, answers `404`. A workspace role holds only workspace-level permissions, and a project role only project-level ones (projects, pages, secrets).
- **Changes are live within about 30 seconds** (answers are kept that long per person and record, and dropped
  when single sign-on says the session ended).
- **Schedules and triggers** a person creates through a workspace role keep that workspace: they act with the role the
  person held when they saved them, and they never fire on an agent outside it.
- **API keys (`at_...`) are not part of this.** A key keeps the company, workspace or project it was made for;
  Single sign-on is never asked about a key.
- Companies with no sign-in link of their own, and installations without single sign-on, keep today's rule: a company role
  covers every workspace of the company.

After linking a company or switching this on, ask AuraTeam to register the existing workspaces and projects for access control; until a workspace or project is registered, a person with only a role on it gets `404`. A change of the setting takes up to 30 seconds to be seen.

This is switched on per organization by AuraTeam (the organization setting `companies.record_access_enabled`, off by
default); until it is on, nothing above applies.

## Your team in Studio: people and roles follow single sign-on

For an organization or company that signs in through single sign-on, the **Team** page in Studio shows the people screens of your account: an
**Owner** or an admin adds people (an invitation by email), gives or changes their roles, and removes them there. Single sign-on
decides who may manage which organization, and nobody can give a role they do not hold. AuraTeam keeps no separate list for
these people:

- **Added or given a role:** the person has the matching access on their next request after the permission check (at most a
  minute), with no step in AuraTeam.
- **Role changed or removed:** the new access, or none, applies the same way. A person who is no longer a member gets
  `403 IDENTITY_NO_ACCESS`, and an ended sign-in is `401`.
- **Personal API keys** (made by `aurateam login`), **enrolled nodes and devices** and **open run streams** stop for a person
  who is no longer a member of any of your sign-in organizations; AuraTeam checks about every 15 minutes (setting **Member check
  interval**; open streams every minute, **Stream access re-check**), and they work again if the person is added back or signs
  in again.
- A company **without** its own sign-in organization still uses the member list on this page (a person added through single sign-on does not
  reach it): link the company to its own organization, or have it share your tenant organization, so single sign-on alone decides.

## Rules and errors

- A company always keeps at least one admin: removing or demoting the last one is `409 LAST_COMPANY_ADMIN`. Make
  someone else an admin first. A tenant admin can repair a company that has none.
- Adding someone who is already a member is `409 MEMBER_EXISTS` (also when two calls race); change their role instead.
- `403 FIRST_ADMIN_ONLY`: see the tenant routes above.
- A person who is not in your organization, or a company that is not yours, is `404`. On the tenant routes, if two people share an email, add the person by `user_id` (`422`).

## From the SDK

```python
aurateam.companies.members.add(company_id, email="sara@acme.example", role="admin")  # tenant admin
acme.company.members.add(email="omar@acme.example", role="builder")                 # company admin (exact email)
for member in acme.company.members.list():
    print(member.email, member.role)
```

See the [SDK guide](../sdk/index.md#company-members).
