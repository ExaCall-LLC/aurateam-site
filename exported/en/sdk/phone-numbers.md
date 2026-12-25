# Phone numbers and routing (SDK)

Tenant administrators manage phone trunks and numbers and assign numbers to companies and agents; a company reads its own
numbers. User guide: [Phone numbers and routing](../voice/phone-numbers.md). Reference: `docs/openapi.public.json`.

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
trunk = aurateam.phone_trunks.create(name="Riyadh PBX", method="ip", host="203.0.113.10", transport="tcp")
registered = aurateam.phone_trunks.create(name="Branch", method="password")
print(registered.username, registered.password)  # the password is shown once

added = aurateam.phone_trunks.numbers.add(trunk.id, numbers="966115062590\n966115062591\n1001", label="Riyadh office")
print(len(added.added), added.existing, added.problems)
print(added.added[0].routing.state, added.added[0].routing.reason)  # routed / not_routed and why

number = added.added[0]
aurateam.phone_numbers.assignment.save(number.id, company_id=company_id, agent_id=agent_id)
aurateam.phone_numbers.default_outbound.save(company_id, number_id=number.id)

for n in aurateam.voice.numbers.list():  # as a company
    print(n.number, n.trunk_name, n.is_default_outbound)
```

An ExaCall number allotted to the organization needs no trunk of yours; one call gives it to a company's agent
([what the states mean](../voice/phone-numbers.md#add-an-exacall-number-one-request)):

```python
free = [n.number for n in aurateam.phone_numbers.available.list()]
result = aurateam.phone_numbers.add(provider="exacall", number=free[0], company_id=company_id, agent_id=agent_id)
print(result.state, result.reason, result.who)  # ready / scheduled / needs_attention
```

## TypeScript

```ts
const trunk = await aurateam.phoneTrunks.create({ name: "Riyadh PBX", method: "ip", host: "203.0.113.10", transport: "tcp" });
const added = await aurateam.phoneTrunks.numbers.add(trunk.id, { numbers: ["966115062590", "1001"], label: "Riyadh office" });
await aurateam.phoneNumbers.assignment.save(added.added[0].id, { company_id: companyId, agent_id: agentId });
await aurateam.phoneNumbers.defaultOutbound.save(companyId, { number_id: added.added[0].id });
for await (const n of aurateam.voice.numbers.list()) console.log(n.number, n.trunk_name);
```

```ts
const result = await aurateam.phoneNumbers.add({ provider: "exacall", number: "966115062590", company_id: companyId, agent_id: agentId });
console.log(result.state, result.reason, result.who);
```

Errors are the usual `AuraTeamError` with a `code`: `TRUNK_NAME_IN_USE`, `TRUNK_ADDRESS_IN_USE`, `TRUNK_LIMIT`,
`TRUNK_NUMBER_LIMIT`, `TOO_MANY_NUMBERS`, `NUMBER_ASSIGNED`, `TRUNK_HAS_ASSIGNED_NUMBERS`, `TRUNK_HAS_NO_PASSWORD`,
`NUMBER_NOT_ALLOTTED`, `NUMBER_OF_ANOTHER_COMPANY`. A
trunk of `kind: "integration"` answers 422 for now. There are no breaking changes: every operation is new.

## A company's phone operator account

The organization sets its key once (`providers.phone_operator_keys.save`), says which customer each company is
(`companies.phone_account.save`) and lists that customer's numbers (`companies.phone_account.numbers.list`). Giving a
number to an agent is the existing `POST /v1/phone-numbers`, which now takes `take_over` (the `destination_seen` the number was listed with); so does the assignment route.

```bash
curl -X PUT "$AURATEAM_URL/v1/providers/phone-operators/exacall" -H "Authorization: Bearer $AURATEAM_KEY" \
  -H "Content-Type: application/json" -d '{"api_key": "<telephony key>"}'
curl -X PUT "$AURATEAM_URL/v1/companies/$COMPANY/phone-account" -H "Authorization: Bearer $AURATEAM_KEY" \
  -H "Content-Type: application/json" -d '{"provider": "exacall", "customer_id": "<customer id>"}'
curl "$AURATEAM_URL/v1/companies/$COMPANY/phone-account/numbers" -H "Authorization: Bearer $AURATEAM_KEY"
```

`DELETE` on the same paths removes a key or an account. A company's own key is
`/v1/voice/phone-operators/{operator}/key`.

Calling out from such a number needs no new operation: start the call as usual (`voice.outbound_calls`), with
`caller_id` when the number's incoming calls go elsewhere. Until the way is ready the start answers
`OUTBOUND_PHONE_LINE_PENDING` or, for a minute after setup, `OUTBOUND_ROUTE_NOT_READY`; see
[Phone numbers](../voice/phone-numbers.md).
