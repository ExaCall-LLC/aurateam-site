# Call variables and the initiation webhook

Variables let you personalise each call: greet the caller by name, pass their plan, or give a tool the right account id.

## Placeholders

Write `{{name}}` in the agent's instructions, persona, opening, waiting messages, end-call farewell, recording notice, or tool parameters. Declare the variables on the agent with defaults (see [Configure an agent](../agents/configure-an-agent.md#variables)).

## Where values come from

Later sources win:

1. The agent's defaults (`config.variables`)
2. Built-in system variables
3. The stream ticket's `variables` ([mode 1](mode-1-stream.md))
4. The start message's `variables` (mode 1) or the session's `variables` ([mode 2](mode-2-sessions.md))
5. Your [initiation webhook](#initiation-webhook)'s answer

## Built-in variables

| Variable | Value |
|---|---|
| `caller_number`, `called_number` | Phone numbers of the call. |
| `call_id`, `direction`, `channel`, `engine` | Call details. |
| `now` | Current time, ISO 8601. |
| `date`, `time`, `day_of_week` | For example `2026-11-24`, `14:05`, `Tuesday`. |
| `timezone` | The time zone used for the values above. |
| `company_name`, `company_language` | The agent's company: its display name (in the company's default language) and that language (`ar` or `en`). |

Times use the agent's `timezone`, else the company's `time_zone`, else your org's `preferences.timezone`, else UTC. Empty variables are left out.

## How values are inserted

- In text the model reads (instructions, generated openings), values are marked as data so a caller cannot inject instructions through them.
- In text that is spoken as written (fixed openings, farewells, notices), the plain value is used.
- Variables named `secret__…` never reach the model or any stored copy. Only tool URLs, headers and similar parameters receive them, including the URL and headers of [MCP servers](../agents/tools.md#add-an-mcp-server), in chat and in [voice calls](mcp-tools-in-calls.md#variables-in-the-servers-address-and-headers).

## Missing values

`variables_unknown` (on the agent) decides what happens when a placeholder has no value:

- `empty` (default): remove it.
- `keep`: leave `{{name}}` in the text.
- `refuse`: refuse the call. On a stream call you get an `error` event `VARIABLES_MISSING`, the socket closes with `4422`, and the call is stored as failed.

## Limits

Up to 50 variables per call; each value is cut at 500 characters. In call records and webhooks, phone numbers are masked (for example `+9665•••678`); the model always gets the full number.

## Initiation webhook

An initiation webhook lets your system set variables and overrides at the start of each call (and each new chat session), before the agent speaks.

Create it with `kind: "initiation"` (one per agent):

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/webhooks" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"kind": "initiation", "agent_id": "'"$AGENT_ID"'", "url": "https://hooks.example.com/aurateam/initiation"}'
```

AuraTeam sends a signed `POST` (header `X-AuraTeam-Event: call.initiation`) with:

```json
{"agent_id": "…", "call_id": "…", "caller_number": "+966500000001", "called_number": "+966110000000",
 "channel": "voice_phone", "direction": "inbound", "variables": {}}
```

Your answer may contain:

```json
{
  "variables": {"first_name": "Sara", "plan": "gold"},
  "overrides": {
    "opening": {"mode": "fixed", "message": "Welcome back, {{first_name}}!", "speaks_first": true},
    "style_id": "<style id>",
    "voice": "<voice>",
    "language": "ar"
  }
}
```

`overrides.opening` can also be a plain string (a fixed line).

Answer quickly: AuraTeam waits 1.5 seconds by default (your endpoint's `timeout_ms` can change this, from 100 to 10000 ms). On a timeout, an error status, invalid JSON or an answer over 64 KB, the call goes ahead with its defaults. The outcome is shown in the call record's `initiation` field and in the webhook's delivery log.

Verify the signature as described in [Webhooks](../calls/webhooks.md#verify-the-signature). Test with `POST /v1/webhooks/{webhook_id}/test`, which sends a sample request with `test: true`.
