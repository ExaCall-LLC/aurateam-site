# Onboarding a new organization

One action in the admin portal (or one API call) creates an organization that can start on its own. This page is for the platform operator.

## What one action creates

| What | Notes |
|---|---|
| The organization (tenant) | Name, slug and plan, as before. |
| Its own company | The organization's default company, named after the organization. Customer companies are made later and never sign in. |
| A default workspace | Where the starter agent lives. |
| A starter agent (`config.starter: true`) | Ready to talk to at once: prefilled instructions, a greeting that says the organization's name, and, for an Arabic-speaking admin, the Saudi speaking style. It speaks with GPT-Live and the voice `marin`, may end the call and press keypad digits, and has the automatic call briefing on (all from the starter template, below). Edit it in Studio. |
| The organization's org in the sign-in service | A direct child of AuraTeam's own org. Its `externalId` is the AuraTeam organization id, so a retry finds it and never makes a second one. |
| The trial credit | When prepaid credit is on, the organization starts with the trial credit loaded (`credit.trial_credit_sar`), once. |
| The first admin's invitation | Name, email, preferred language (Arabic or English) and an optional phone. The sign-in service emails the invitation. AuraTeam sends no email. |

The admin API key is **optional and off by default**: people sign in with single sign-on. Turn "Also create an admin API key" on only for scripts. That key holds the governance scopes only and reaches no company's data.

## In the admin portal

**Organizations › Create organization.** Fill in the name, slug, plan and the first admin. Every field has a proven default: the invitation is sent now, the admin's language is Arabic, no API key. Switch "Send the invitation now" off to send it later from the organization's **Overview** tab.

The **Overview** tab then shows:

- **Sign-in: Ready or Pending.** If the sign-in service is down or not set up when the organization is created, the organization is still created and marked **Pending**, with the reason. Nothing is half-made without being shown. The platform also retries it by itself, slower after each failure (`onboarding_retry_interval_seconds`, 300 s to start; `onboarding_retry_max_attempts`, 20; 0 turns it off). **Retry** runs the missing steps at once; it is safe to press twice.
- **Invitation: Not sent yet, Pending, Accepted or Cancelled**, with **Send**, **Resend** and **Cancel**. The sign-in service never gives AuraTeam the invitation link, so there is no link to copy: Resend makes the sign-in service email a new one (the old link stops working).

## In the API

`POST /admin/orgs` (platform admin only):

```json
{
  "name": "Al Noor Clinic",
  "slug": "al-noor",
  "plan": "pro",
  "first_admin": {"name": "Huda Alharbi", "email": "huda@alnoor.example", "language": "ar", "phone": "+966500000000"},
  "send_invitation": true,
  "create_admin_key": false
}
```

The answer keeps the organization fields at the top level of `data` and adds `onboarding` (the same object as `GET /admin/orgs/{id}/onboarding`). Without `first_admin` the organization, its company, workspace and starter agent are made and nothing else.

| Call | What |
|---|---|
| `GET /admin/orgs/{id}/onboarding` | Sign-in state (`ready`, `pending` with `reason`) and invitation state. |
| `POST /admin/orgs/{id}/onboarding/retry` | Run the missing steps again. |
| `POST /admin/orgs/{id}/invitation` | Send the invitation now (made with `send_invitation: false`, or cancelled). |
| `POST /admin/orgs/{id}/invitation/resend` | A new link for the pending invitation. |
| `DELETE /admin/orgs/{id}/invitation` | Withdraw the pending invitation. |

Errors: `409 SLUG_EXISTS`; `409 NO_FIRST_ADMIN` (this organization was made without one); `409 NO_PENDING_INVITATION`; `409 INVITATION_ACCEPTED`; `409 IDENTITY_UNAVAILABLE` (the sign-in service can't be reached: try again shortly).

## Closing an organization

`DELETE /admin/orgs/{id}` **closes** an organization. Nothing is deleted: usage records and the credit ledger are needed for the bill, and purging the data of a closed organization is not available yet.

Closing is refused while something live still belongs to the organization: phone numbers, phone or SIP trunks, voice addresses that take calls, the platform's own sign-in, unfinished runs, workflow runs or calls (a browser call counts until it has reported or its credential has expired), active or paused subscriptions, enabled schedules or triggers, running sandboxes, charges not yet booked, or a credit balance that is not zero (positive or negative). The answer is `409 ORGANIZATION_NOT_EMPTY`; the message and `data.blockers` name each kind with its count, and nothing is changed. A balance is settled by a platform admin's own credit entry; closing never forfeits or refunds money.

When it closes:

- Nobody of the organization gets in: sign-in, API keys and people signed in through single sign-on are refused.
- Its companies are suspended, so devices, pages and background work of those companies stop.
- Its API keys are revoked for good, and so are developer node keys and devices that were enrolled with an API key. A device enrolled by signing in is only refused while the organization is closed.
- Its sign-in links are retired.
- Its slug gets a suffix, so that a new organization can use the old one.

What goes on for a closed organization is the bill: data retention and usage reconciliation still cover it.

`POST /admin/orgs/{id}/reopen` undoes it: the status it had before, the companies, the sign-in links and the slug come back (`data.slug_restored` is `false` when another organization has taken the slug meanwhile). **Revoked keys and devices stay revoked: make new keys and enrol the devices again.** A sign-in link whose sign-in organization was linked elsewhere meanwhile, or whose company was linked to another one, is not restored; `data.sign_in_links_skipped` names each. A schedule, trigger or voice address that was switched on while the organization was closing is switched off. A password sign-in token made before closing works again on reopening until it expires.

A call that is admitted at the very instant of the close runs to its end, and its charge can leave a balance behind.

A platform admin cannot make an API key for a closed organization (`409 ORGANIZATION_CLOSED`). Signed download links issued before the close cannot be taken back and work until they expire: 15 minutes for a file link unless a longer one was asked for (at most 24 hours), 5 minutes for a recording link, and 1 hour for the recording link sent with a `call.analyzed` event (these are settings; the event link can be set up to 7 days).

Only a platform admin who may change platform settings can close or reopen, and both are recorded in the platform's audit events.

## Setting it up (once)

The three sign-in service settings are platform settings of category `identity`, set in the admin portal's Settings or through the admin settings API (never environment variables). The token is always stored encrypted, whatever the write says, and is never shown again:

- `qauth_base_url`: the sign-in service's address;
- `qauth_root_org_id`: AuraTeam's own top org in the sign-in service;
- `qauth_tenant_token`: a management token for the sign-in service (AuraTeam is its own tenant there) with three rights: `tenant.read` (find an organization, list invitations), `tenant.orgs` (create an organization, name its first admin) and `tenant.people`. Resending or withdrawing the first admin's invitation needs `tenant.orgs`. Tenant organizations stay directly under AuraTeam's own org.

Text and behaviour are settings too (**Settings › Sign-in › Onboarding**): the starter agent's name, instructions, greeting and Saudi style in both languages, and, as one JSON object, the whole **starter template** (`onboarding_starter_agent_template`; in the admin portal under Settings › Sign-in › Onboarding, with a preview in English and Arabic of the agent it would make): `name`, `instructions` and `greeting` per language (`{tenant}` and `{company}` become the organization's name), `dialect` per language (`ar-najdi` for Arabic), `voice_engine` (default `openai_live`; one of `openai_live`, `elevenlabs`, `openai`, `turn`, `cascade`), `voice` (default `marin`), and `end_call`, `keypad` and `briefing` (all on). A field the template leaves out falls back to the older per-language settings; a template that does not make a valid agent in both languages is refused (422) when saved. Starter agents that already exist are never changed, and the platform-wide `voice.default_engine` is not touched (`{company}` becomes the organization's name), and `onboarding_company_org` (`share_tenant` by default: the organization's own company works in the organization's sign-in organization, so the first admin, who is that org's Owner, gets Company Admin there; `none`; `own_org` makes the company's org under the organization's), `onboarding_send_admin_details` and the retry settings.

## Good to know

- **Who names the first admin (for now).** In the sign-in service a first admin becomes the organization's Owner, and the sign-in service lets only a signed-in tenant admin name an Owner; it refuses AuraTeam's token (`403`). So by default (setting `onboarding_first_admin_via_qauth` off) AuraTeam creates the organization in the sign-in service **without an admin**, and the **Overview** tab shows the invitation as **Awaiting the owner**: a tenant admin must name the first admin in the sign-in service. When that person signs in, the state turns to **Accepted**. Once the sign-in service lets the token do it, turn the setting on: the next retry sends the invitation through the sign-in service as described above. A `403` from the sign-in service on an invitation is this state, not an error to retry.
- **The Owner and the company.** When the tenant's company shares its sign-in organization, the tenant's **Owner** works in that company as its admin: after signing in they land in the company's default workspace, with the company switcher and the starter agent. This is only for a company that shares the tenant's organization (not one with an organization of its own). Other people of the tenant (admins, read-only, members) are company people only through the company role the sign-in service gives them.
- **Levels.** A new organization is created in AuraTeam's API (`qauth_api_id`) at the level `qauth_level_tenant` (Tenant); a company's own organization at `qauth_level_company` (Company). Without them the sign-in service would give it the level Company. An organization already in the sign-in service at another level is used as it is (organizations made before the level was sent are Company).
- The sign-in service sends every invitation as an app (the app's name, logo and sign-in address). Onboarding names it on every invitation (creating the organization with its admin, naming the first admin, and resending): the setting `onboarding_invite_app_id`, AuraTeam Studio's sign-in app by default, since new organizations' admins land in Studio. Left empty, the sign-in service picks the app itself.
- With `onboarding_send_admin_details` on, the sign-in service gets the admin's name, language (`ar` or `en`) and phone with the invitation, both when it creates the organization and when it invites into an existing one. The sign-in service greets the person by name and writes the email in their language. The phone is stored as not verified: no SMS or call is made. Phone numbers are normalised to international form (`+966500000000`; spaces, dashes and brackets are dropped); one that is not a valid number is `422`.
- If the person already has an account, the sign-in service keeps it as it is and says so: the organization's **Overview** tab shows the sign-in service's note under the invitation ("The sign-in service says: … not changed").
- Sending the same create request again (same slug, name and first admin's email) resumes that organization (`200`) instead of failing on the slug: the identity steps run again. The admin API key is shown once and is not made a second time.

- The sign-in service limits invitation calls to 30 an hour per token and 200 an hour per tenant. When it answers "too many requests" it says how long to wait, and the automatic retry waits at least that long; Resend and Cancel then ask you to try again shortly.
- The invitation's language is stored with the admin. The language, name and phone are kept in AuraTeam and sent to the sign-in service only when `onboarding_send_admin_details` is on (the sign-in service must accept them first); until then the sign-in service gets the email only.
- Customer companies never sign in. Only the organization's own company is linked to a sign-in organization, through the `onboarding_company_org` setting.
- The organization's sign-in organization must hold the Company level for the first admin to reach the company's workspace.
- Whether the first admin lands in the company's workspace depends on the company's access (see [Company members](company-members.md)).
