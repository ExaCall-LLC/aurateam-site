# Phone connections: choose how calls reach AuraTeam

A phone call can reach your agents in several ways. Pick the row that matches what you have, then follow the link. In the Studio, the **Phone connections** area groups them.

| You have | Use | Page |
|---|---|---|
| Nothing yet, you want to try an agent by phone | The agent's **SIP address**: any SIP phone or softphone can call it | [Phone numbers and SIP addresses](phone-and-sip.md) |
| A phone number from a carrier | **Route the number** to an agent | [Phone numbers and SIP addresses](phone-and-sip.md#route-a-phone-number-to-an-agent) |
| A company phone system (PBX) | A **SIP trunk**: the PBX sends calls to your agents' addresses | [Connect your phone system with a SIP trunk](phone-and-sip.md#connect-your-phone-system-with-a-sip-trunk) |
| Your own telephony that streams the audio to AuraTeam | **Your own voice gateway**, below | this page |
| An app that must decide each incoming call (hours, holidays, credit) | **Call control** | [Call control](call-control.md) |

## Your own voice gateway

Use this when you run your own telephony and stream the call's audio to AuraTeam over a WebSocket ([mode 1](mode-1-stream.md)). Calls on AuraTeam's own phone network do not need it.

The gateway is how AuraTeam asks **your** system to do things only your telephony can do. Today that is **transfer**: when an agent transfers a call, AuraTeam sends your gateway a signed request with the call ids, the target and the mode (blind or warm), and your system answers `{"accepted": true}` or `{"accepted": false, "message": "..."}` within `voice.call_control_timeout_seconds`.

To set it up, open **Phone connections → Your own voice gateway** in the Studio, or use the API:

```bash
curl -X PUT https://api.aurateam.ai/v1/voice/own-gateway \
  -H "Authorization: Bearer $AURATEAM_KEY" -H "Content-Type: application/json" \
  -d '{"url": "https://pbx.example.com/aurateam", "secret": "<a long random secret>", "actions": ["transfer"]}'
```

- The address must be **https**, and it is checked against your organization's outbound rules when you save and on every request.
- AuraTeam signs each request with your secret (`X-AuraTeam-Signature`, the same scheme as [webhooks](../calls/webhooks.md)). Check the signature before you act. The secret is at least 8 characters and write-only: it is never shown again. Send `"enabled": false` to turn the gateway off.
- `GET /v1/voice/own-gateway` shows which gateway applies and where it comes from (`company`, `tenant`, or `none`). `DELETE` clears your company's own.

### Two levels

| Level | Who sets it | How |
|---|---|---|
| **Company** | An admin or owner of the company | `PUT /v1/voice/own-gateway` |
| **Tenant default** | The tenant's administrators | `PUT /v1/providers/voice-gateway` (company-level keys get 403 `TENANT_LEVEL_ONLY`) |

A company with its own gateway uses it. A company with none **inherits the tenant default**. Clearing a company's own gateway returns it to the default. **Turning it off** means that company has no gateway; it does not fall back to the default. A company sees that a default applies, but never its address. Only admins and owners see the address and the actions of a gateway.
