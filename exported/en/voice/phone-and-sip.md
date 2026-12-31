# Phone numbers and SIP addresses: call an agent

Every agent can answer calls from your phone system. There are two ways to dial it:

- a **SIP address**, for example `sip:48213@65012k.sip.aurateam.ai`: the agent's **number**, then your company's SIP host. **Every agent has one automatically.** <!-- leak-scan: ok -->
- a **phone number** that your phone provider routes to AuraTeam.

Both are called **voice addresses**. An address takes calls only after you **turn it on**; it is off until then. Your phone system sends each incoming call to AuraTeam (through a trunk, below); AuraTeam finds the agent, answers the call and connects the audio to it. A call to an address nobody answers is hung up.

## Call an agent by SIP

Open the agent: **Call this agent** shows its SIP address. Through the API it is the agent's `sip_uri`.

- **Calls are off until you turn them on.** Creating an agent, or setting the SIP domain, opens no agent to callers. Turn it on for one address: `PATCH /v1/voice/addresses/{id}` with `{"enabled": true}` (find it with `GET /v1/voice/addresses?agent_id=...&kind=sip`). The agent's `sip_calls_enabled` says whether calls are answered.
- The part before `@` is the agent's **number**: digits only, 1 to 32 of them, made for you when the agent is created (5 random digits). Leading zeros count (`007` and `7` are different numbers). You can change it: `PATCH /v1/voice/addresses/{id}` with a new `value`. **Changing a number stops calls to the old number at once**, so change it only when you are ready to update your phone system. Two agents of one company cannot have the same number; two companies can.
- The part after `@` is your company's **SIP host** (for example `65012k`) followed by the platform's **SIP domain**. AuraTeam makes the host for your company the first time it is needed; it never changes and you cannot choose it. **While no SIP domain is set, SIP addresses are off**: agents show no SIP address and SIP calls are hung up. Ask your administrator to set `voice.sip_domain`.
- Deleting the agent frees its number. To give an agent more than one number, create more with `POST /v1/voice/addresses` (`"kind": "sip"`, a `value` of digits).

## Route a phone number to an agent

```bash
curl -X POST https://api.aurateam.ai/v1/voice/addresses \
  -H "Authorization: Bearer $AURATEAM_KEY" -H "Content-Type: application/json" \
  -d '{"kind": "number", "value": "+966 11 510 2635", "agent_id": "<agent id>", "label": "Riyadh support", "enabled": true}'
```

Creating, changing and deleting an address needs an admin or owner of the company.

Write the number the way your gateway sends it: spaces, dashes, a leading `+` or `00` are ignored, so `+966 11 510 2635` and `00966115102635` are the same number. A local form (`0115102635`) and the international form are **different** numbers.

## How a call is routed

1. A call whose address is on your SIP domain is a **SIP-address call**. It must carry your company's own SIP host, and the **technical prefix** of one of your trunks followed by the agent's number (see the trunk section). AuraTeam checks the host, the prefix and the number; a call that fails any of them is hung up. Only the address that was dialled counts, never the text a caller writes in a header.
2. Any other call is routed by its **dialled number**: the agent of that number answers. A dialled number you haven't registered is hung up.
3. Otherwise the call is hung up.

An address is used only while it is **enabled** and its agent is active. Each address belongs to one workspace: a key of another workspace never reaches it. It also belongs to one company: when you work in a company, an address of another company is answered exactly like an id that does not exist (404), on every read, list and change; you also cannot create an address in another company's workspace. An address is in its agent's own workspace, also when the agent is shared with other workspaces.

## Changing an address

Giving an address to another agent (or to none) **turns its calls off**, so the new agent is not live by accident. Turn it on again when you are ready, or send `"enabled": true` in the same request as the new `agent_id`. Deleting or archiving an agent turns its addresses off, however you archive it (`DELETE` or `"status": "archived"`). A restored agent stays off until you turn its addresses on again. Pausing an agent does not change its addresses: calls resume when it is active again. After a `DELETE`, the agent's SIP number is removed and phone numbers are detached.

Creating, changing, turning on or off and deleting an address are written to the [audit log](../more/audit-log.md).

## Connect your phone system with a SIP trunk

A **trunk** lets your own phone system (a PBX) send calls straight to your agents' SIP addresses. You create it once for your **company**; every workspace of the company can then be reached through it, and only your company's agents. Creating a trunk needs an admin or owner of the company, with a company-level key (a key limited to one workspace gets 403 `TRUNKS_ARE_COMPANY_LEVEL`).

```bash
curl -X POST https://api.aurateam.ai/v1/voice/trunks \
  -H "Authorization: Bearer $AURATEAM_KEY" -H "Content-Type: application/json" \
  -d '{"name": "Riyadh PBX", "method": "password", "max_calls": 10}'
```

- **A username and a password (`"method": "password"`, the stronger way).** AuraTeam makes the username and a strong password and returns them once, in `credentials`, in the answer that creates the trunk. **Copy the password then: it cannot be read again.** Enter the username, the password and `connection.sip_domain` (your company's host and the platform's domain) in your phone system as its SIP registration. It works from any address, has no technical prefix (your phone system dials just `<agent number>@<company SIP host>.<SIP domain>`; a leading `+`, as carriers send numbers in E.164, is accepted and means the same number) and needs no address. If you lose the password, or it leaked, `POST /v1/voice/trunks/{id}/rotate-credentials` makes a new one (shown once); the old one stops working at once, so update your phone system. Rotations count with prefix replacements toward the daily limit (only a replacement that worked counts). If a replacement fails and AuraTeam cannot confirm which password is in force, the trunk shows `error` and another `rotate-credentials` fixes it. Answers that carry a password are never cached. Over `udp`, a password trunk is available only if your platform turns on `voice.trunk_allow_udp_password`. **Be careful when you enter it:** repeated wrong attempts from one address can make the telephony provider block that address for every call; if that happens, contact support.
- **Recognised by its address (`"method": "ip"`, or give a `host`).** `host` is the **public IPv4 address** your phone system sends calls from, `port` the port it uses (1024 to 65535). Names, IPv6, private, loopback and reserved addresses are refused (422). Other companies may use the same address (for example when you share a commercial SIP provider); inside your company an address belongs to one trunk, whatever the port: otherwise you get 409 `TRUNK_ADDRESS_IN_USE`. There is no approval step.
- **The technical prefix.** Every trunk has a **technical prefix** of 8 digits. Company admins and owners see it in `connection.technical_prefix`; other people see only that one exists. Your phone system dials `<technical prefix><agent number>@<company SIP host>.<SIP domain>`, for example `sip:48291348213@65012k.sip.aurateam.ai`. A call without the prefix, or with another one, is refused (the telephony provider answers "not found"). To change the prefix, `POST /v1/voice/trunks/{id}/replace-prefix`: the old prefix stops working **at once** and is never given out again, so update your phone system first or right after. You can replace it up to 10 times a day per company. If your phone system shares an address with other customers of the same SIP provider, the host name and the prefix together are a convenience, not a password: for stronger protection use a trunk with a username and password. If calls from a shared address are blocked by the telephony provider because of other customers' traffic, ask support to allow that address; an allowed address is never blocked automatically, so use this only for a provider that many customers share. <!-- leak-scan: ok -->
- **Be aware of what the prefix protects (address trunks).** The host and the prefix identify your company; they are **not secrets**. Anyone who sends calls from the same commercial SIP address as yours (a shared provider) and knows your host and prefix can call your agents. Over `tcp` and `udp` the prefix also crosses the network unencrypted. A trunk with a username and password is the stronger choice.
- **Transport.** `transport` is one of the transports your platform offers (`voice.trunk_transports`, `tcp` by default). **`tcp` and `udp` are not encrypted**: the call set-up and the caller's details cross the network in the clear. The trunk's `connection.note` says so. **`tls` is encrypted** and is the safer choice when your platform offers it and your phone system supports it. Each transport has its own port: use the `connection.port` of your trunk (for example `5061` for `tls`, `5060` for `tcp` and `udp`), not a fixed number. `udp` is off unless an administrator turns it on, because a UDP source address can be forged.
- **What to type in your phone system.** `GET /v1/voice/trunks/{id}` returns `connection`: the SIP domain (your company's host and the platform's domain), the port, the transport, the technical prefix and how to dial. The agent's number must be turned on (see above).
- **Status.** `status` is `provisioning` while it is being set up, then `active`, or `error` with `last_error` (`{code, message}`) when the setup was refused. Fix the cause and run `POST /v1/voice/trunks/{id}/sync`. `enabled: false` (`status: off`) stops its calls without deleting it.
- `POST /v1/voice/trunks/{id}/replace-prefix` gives the trunk a new technical prefix.
- `PATCH` changes the name, address (address trunks), transport, `max_calls` and `enabled`. `DELETE` removes the trunk. A company can have up to `voice.trunks_per_company` trunks (20); more is 409 `TRUNK_LIMIT`.

Creating, changing, turning on or off, replacing the prefix of and deleting a trunk are written to the [audit log](../more/audit-log.md).

## What is refused

A call is hung up, and nothing else happens, when:

- its address is not one of your **enabled** addresses, or the agent is not active;
- it comes through a trunk of another company: a trunk reaches only the agents of its own company;
- the trunk is off (`enabled: false`) or its setup is in `error`;
- the prefix is missing or wrong, or the call is for another company's host;

A trunk's address is checked when you create it: a private, loopback or reserved address, a name instead of an IPv4 address, or an address another trunk of your company already uses is refused (see the errors below). Incoming calls are limited per company each minute (`voice.rate_limit_per_minute`), so one company's calls never use up another's.

## Settings (administrators)

| Setting | Meaning |
|---|---|
| `voice.sip_domain` | The domain of the SIP addresses. Empty = SIP addresses off. Each organization can have its own. |
| `voice.telephony_sample_rate` | Audio quality asked from the gateway (default 24000 Hz). |
| `voice.trunk_transports` | Transports a SIP trunk may use (default `tcp`; `tcp` and `udp` are not encrypted, `tls` is). |
| `voice.trunk_allow_udp_password` | Allow a trunk with a username and password to use `udp` (default off: wrong passwords from a forged UDP source could get someone else's address blocked). |
| `voice.trunk_allow_udp_ip` | Allow a trunk recognised by its address to use `udp` (default off: a UDP source address can be forged). |
| `voice.trunk_key_renew_days` | The platform renews a company's call key this many days before it expires (default 30). |
| `voice.trunk_sync_max_attempts` | How many times the platform retries a trunk stuck in setup (default 5). |
| `voice.trunk_maintenance_interval_seconds` | How often renewals and retries run (default 300; 0 = off). |
| `voice.trunk_max_calls` | Highest `max_calls` of one trunk (default 100). |
| `voice.trunks_per_company` | Trunks one company may have (default 20). |
| `voice.trunk_reserved_addresses` | Extra addresses no trunk may claim. |
| `voice.telephony_stream_base_url` | The public `wss://` address of AuraTeam for call audio. **Required**: while it is empty, calls to your agents fail (503). |

## Errors

| Code | Meaning |
|---|---|
| `VOICE_ADDRESS_TAKEN` (409) | This number or SIP address isn't available. |
| `VALIDATION_ERROR` (422) | A value is not valid: for example a SIP domain that is not a host name, or a trunk address that is not allowed. |
| `TRUNK_ADDRESS_IN_USE` (409) | Another trunk of your company already uses this address. |
| `TRUNK_NAME_TAKEN` (409) | Another trunk of your company has that name. |
| `TRUNKS_NOT_AVAILABLE` (503) | SIP trunks are not set up on this platform yet; nothing was saved. |
| `TRUNK_CREDENTIALS_NOT_CHANGED` (502) | The password could not be replaced; the old one still works. |
| `TRUNK_CREDENTIALS_UNCONFIRMED` (502, trunk `error`) | The password could not be confirmed after a failed replacement; replace it again. |
| `TRUNK_CREDENTIALS_CHANGED` (trunk `error`) | The password was changed outside AuraTeam; replace it with `rotate-credentials`. |
| `TRUNK_CREDENTIALS_REQUIRED` (trunk `error`) | The trunk was lost on the telephony side and its password cannot be recovered; replace it with `rotate-credentials`. |
| `TRUNK_HAS_NO_PASSWORD` / `TRUNK_HAS_NO_PREFIX` (409) | Only a password trunk has a password; only an address trunk has a technical prefix. |
| `TRUNK_LIMIT` (409) | The company has reached its trunk limit. |
| `TRUNKS_ARE_COMPANY_LEVEL` (403) | Trunks belong to the company: use a company-level key. |
| `TELEPHONY_STREAM_URL_NOT_CONFIGURED` (503) | A call reached an agent, but `voice.telephony_stream_base_url` is empty. |
