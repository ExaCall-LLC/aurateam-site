# Sign-in org links of a company

If your product has its **own sign-in tenant** (people sign in at your own sign-in address, not AuraTeam's), AuraTeam treats it as a second *identity provider*. The operator sets it up once and binds it to your tenant. After that, each of your customers' orgs in your sign-in tenant is linked to that customer's AuraTeam company, and people of that org reach exactly that company, nothing else.

Linking is a governance act of your tenant: it decides whose sign-in reaches a company; it gives the tenant admin no access to the company's data.

## Link a customer org to a company

Needs the tenant admin (or a tenant-wide key) with the `companies:write` scope.

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/companies/$COMPANY_ID/idp-links" \
  -H "Authorization: Bearer $TENANT_ADMIN_TOKEN" -H "Content-Type: application/json" \
  -d '{"provider_id": "<identity provider id>", "idp_org_id": "<the customer org id in your sign-in tenant>"}'
```

| Answer | Meaning |
|---|---|
| `201` | Linked. People of that org now sign in to this company. |
| `404 Company not found` | The company is not in your tenant. |
| `404 Identity provider not found` | The provider does not exist, is not bound to your tenant, or is not bound at all (those links are the operator's). |
| `409 PROVIDER_NOT_ACTIVE` | The operator has not switched the provider on. |
| `409 IDP_ORG_ALREADY_LINKED` | That org is linked already. |
| `409 COMPANY_HAS_MEMBERS` | The company has local members; see below. |
| `409 COMPANY_ALREADY_LINKED` | The company already has a link under this provider; retire it first. |
| `409 COMPANY_DELETING` | The company is being deleted. |
| `409 PROVIDER_BINDING` | This identity provider cannot be linked to this company. |

A linked company takes its people from the provider only: its local members (password users, people of another provider) are removed when you link it, and retiring the link later does not bring them back. That cannot be undone, so a company that has local members is refused with `409 COMPANY_HAS_MEMBERS` (the message gives the count). Add `"remove_local_members": true` to the body to link anyway.

## List and retire

`GET /v1/companies/{company_id}/idp-links` lists the links (`?status=active|retired`). `DELETE /v1/companies/{company_id}/idp-links/{link_id}` (optional body `{"reason": "..."}`) retires one: people of that org lose access at once, apart from an answer the platform cached for at most a minute. The retired row stays as history, and the org and the company can be linked again. Retiring a retired link is `409 LINK_NOT_ACTIVE`. The link to your tenant's own org (shared with the default company) is managed by the operator (`409 SHARED_LINK`).

Both actions are in the [audit log](audit-log.md) (`company.idp_link_created`, `company.idp_link_retired`). SDK: [Sign-in org links](../sdk/index.md#sign-in-org-links-of-a-company).
