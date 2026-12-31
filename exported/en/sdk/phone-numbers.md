# Phone numbers and routing (SDK)

Tenant administrators manage phone trunks and numbers and assign numbers to companies and agents; a company reads its own
numbers. User guide: [Phone numbers and routing](../voice/phone-numbers.md). Reference: the
[OpenAPI spec](https://aurateam.ai/openapi.json).

> **Check your version.** `@aurateam.ai/sdk` 0.6.0, the version on npm, has none of `phoneTrunks`, `phoneNumbers`,
> `voice.numbers` or `voice.outboundCalls`: the TypeScript here **needs a release after 0.6.0**. Until then call the routes in the table with plain `fetch` ([below](#typescript)).

> **Python: the SDK cannot be installed yet** (`aurateam_sdk` is not published), so do not add it as a dependency.
> Today, call the REST API over HTTP from Python, for example
> `httpx.get(f"{base_url}/v1/workspaces", headers={"Authorization": f"Bearer {api_key}"}).json()["data"]`
> (`base_url` is `https://api.aurateam.ai` unless you were given another). The Python SDK examples show what the
> client will look like once it is published. The npm package `@aurateam.ai/sdk` can be installed today.

| Operation | Python | TypeScript |
|---|---|---|
| `GET /v1/phone-trunks` | `phone_trunks.list()` | `phoneTrunks.list()` |
| `POST /v1/phone-trunks` | `phone_trunks.create(...)` | `phoneTrunks.create({...})` |
| `GET/PATCH/DELETE /v1/phone-trunks/{id}` | `phone_trunks.get/update/delete(id)` | `phoneTrunks.get/update/delete(id)` |
| `POST /v1/phone-trunks/{id}/rotate-credentials` | `phone_trunks.rotate_secret(id)` | `phoneTrunks.rotateSecret(id)` |
| numbers on a trunk | `phone_trunks.numbers.list/add/update/delete` | `phoneTrunks.numbers.list/add/update/delete` |
| `GET /v1/phone-numbers` | `phone_numbers.list(...)` | `phoneNumbers.list(...)` |
| `POST /v1/phone-numbers` | `phone_numbers.add(provider="exacall", number=..., company_id=..., agent_id=...)` | `phoneNumbers.add({...})` |
| `GET /v1/phone-numbers/available` | `phone_numbers.available.list()` | `phoneNumbers.available.list()` |
| `PUT /v1/phone-numbers/{id}/assignment` | `phone_numbers.assignment.save(id, company_id=..., agent_id=...)` | `phoneNumbers.assignment.save(id, {...})` |
| `PUT /v1/phone-numbers/companies/{company_id}/default-outbound` | `phone_numbers.default_outbound.save(company_id, number_id=...)` | `phoneNumbers.defaultOutbound.save(companyId, {...})` |
| `GET /v1/phone-numbers/agents` | `phone_numbers.agents.list(company_id=...)` | `phoneNumbers.agents.list({ company_id })` |
| `GET /v1/voice/numbers` (a company) | `voice.numbers.list()` | `voice.numbers.list()` |

These routes are the tenant administrator's: a tenant key or a tenant owner or admin signed in at the tenant level (scopes
`numbers:read` / `numbers:write`). A company key calling them answers 403.

## Python

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
trunk = aurateam.phone_trunks.create(name="Riyadh PBX", method="ip", host="203.0.113.10", transport="tcp")
registered = aurateam.phone_trunks.create(name="Branch", method="password")
print(registered.username, registered.password)  # the password is shown once

added = aurateam.phone_trunks.numbers.add(trunk.id, numbers="966115062590\n966115062591\n1001", label="Riyadh office")
print(len(added.added), added.existing, added.problems)
print(added.added[0].routing.state, added.added[0].routing.reason)  # routed / not_routed and why

number = added.added[0]
aurateam.phone_numbers.assignment.save(number.id, company_id=company_id, agent_id=agent_id)
aurateam.phone_numbers.default_outbound.save(company_id, number_id=number.id)

company = AuraTeam(api_key=company_api_key)  # a company key: the tenant key gets 403 TENANT_GOVERNS_ONLY here
for n in company.voice.numbers.list():
    print(n.number, n.trunk_name, n.is_default_outbound)
```

An ExaCall number allotted to the organization needs no trunk of yours; one call gives it to a company's agent
([what the states mean](../voice/phone-numbers.md#add-an-exacall-number-one-request)):

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
free = [n.number for n in aurateam.phone_numbers.available.list()]
result = aurateam.phone_numbers.add(provider="exacall", number=free[0], company_id=company_id, agent_id=agent_id)
print(result.state, result.reason, result.who)  # ready / scheduled / needs_attention
```

## TypeScript

**Needs a release after 0.6.0.** Today, with a tenant key in `AURATEAM_API_KEY`:

```ts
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

```ts
await aura("POST", "/v1/phone-numbers", { provider: "exacall", number: "966115062590", company_id: companyId, agent_id: agentId });
```

With a later release:

```ts
// NEEDS AN SDK RELEASE AFTER 0.6.0: this does not work with @aurateam.ai/sdk 0.6.0, the version on npm.
const trunk = await aurateam.phoneTrunks.create({ name: "Riyadh PBX", method: "ip", host: "203.0.113.10", transport: "tcp" });
const added = await aurateam.phoneTrunks.numbers.add(trunk.id, { numbers: ["966115062590", "1001"], label: "Riyadh office" });
await aurateam.phoneNumbers.assignment.save(added.added[0].id, { company_id: companyId, agent_id: agentId });
await aurateam.phoneNumbers.defaultOutbound.save(companyId, { number_id: added.added[0].id });
const company = new AuraTeam({ apiKey: companyApiKey }); // a company key, not the tenant key
for await (const n of await company.voice.numbers.list()) console.log(n.number, n.trunk_name);
```

```ts
// NEEDS AN SDK RELEASE AFTER 0.6.0: this does not work with @aurateam.ai/sdk 0.6.0, the version on npm.
const result = await aurateam.phoneNumbers.add({ provider: "exacall", number: "966115062590", company_id: companyId, agent_id: agentId });
console.log(result.state, result.reason, result.who);
```

Errors are the usual `APIStatusError` with a `code`: `TRUNK_NAME_IN_USE`, `TRUNK_ADDRESS_IN_USE`, `TRUNK_LIMIT`,
`TRUNK_NUMBER_LIMIT`, `TOO_MANY_NUMBERS`, `NUMBER_ASSIGNED`, `TRUNK_HAS_ASSIGNED_NUMBERS`, `TRUNK_HAS_NO_PASSWORD`,
`NUMBER_NOT_ALLOTTED`, `NUMBER_OF_ANOTHER_COMPANY`. A
trunk of `kind: "integration"` answers 422 for now. There are no breaking changes: every operation is new.

## A company's phone operator account

The organization sets its key once (`providers.phone_operator_keys.save`), says which customer each company is
(`companies.phone_account.save`) and lists that customer's numbers (`companies.phone_account.numbers.list`). Giving a
number to an agent is the existing `POST /v1/phone-numbers`, which now takes `take_over` (the `destination_seen` the number was listed with); so does the assignment route.

```bash
curl -X PUT "$AURATEAM_BASE_URL/v1/providers/phone-operators/exacall" -H "Authorization: Bearer $AURATEAM_KEY" \
  -H "Content-Type: application/json" -d '{"api_key": "<telephony key>"}'
curl -X PUT "$AURATEAM_BASE_URL/v1/companies/$COMPANY/phone-account" -H "Authorization: Bearer $AURATEAM_KEY" \
  -H "Content-Type: application/json" -d '{"provider": "exacall", "customer_id": "YOUR_CUSTOMER_ID"}'
curl "$AURATEAM_BASE_URL/v1/companies/$COMPANY/phone-account/numbers" -H "Authorization: Bearer $AURATEAM_KEY"
```

`DELETE` on the same paths removes a key or an account. A company's own key is
`/v1/voice/phone-operators/{operator}/key`.

Calling out from such a number needs no new operation: start the call as usual (`voice.outbound_calls`), with
`caller_id` when the number's incoming calls go elsewhere. Until the way is ready the start answers
`OUTBOUND_PHONE_LINE_PENDING` or, for a minute after setup, `OUTBOUND_ROUTE_NOT_READY`; see
[Phone numbers](../voice/phone-numbers.md).
