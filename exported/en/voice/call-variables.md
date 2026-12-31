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

One exception: the built-in names below (and `company_name`, `company_language`) cannot be overridden by a ticket, a start message, a session or the initiation webhook. Their values there are ignored.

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

## Variables in tool addresses

Tool settings and MCP server addresses may hold variables, for example `https://{{tenant}}.example.com/mcp/{{region}}`. A request to that address carries your stored credential, so what a variable may change depends on who set it.

| Part of the address | Who may fill it | What the value may be |
|---|---|---|
| Scheme, user name, host, port (also a database host or port) | **Your organization only**: an agent default, your initiation webhook's answer, `company_name`, `company_language`, `timezone`, `now`, `date`, `time`, `day_of_week` | Host: letters, digits and hyphens; dots only when one variable is the whole host. Port: 1 to 65535. Scheme: `http` or `https` |
| Path | Any source | Encoded. `/` stays, so `a/b` is two steps. A value cannot add a `.` or `..` step |
| Query (`?name={{v}}`) and fragment | Any source | Encoded as one value: `&`, `=`, `#` and `+` stay part of it |
| Headers that steer routing: `Host`, `X-Forwarded-Host`, `Forwarded`, `X-Original-Host`, `X-Host`, `X-Forwarded-Server`, `X-HTTP-Host-Override`, `X-Original-URL`, `X-Rewrite-URL`, `X-Forwarded-Proto`, `X-Forwarded-Port`, `X-Forwarded-Prefix`, `:authority` | Your organization only | A host name, with a port if needed, for the host headers |
| Database tools (`db_url`, and every other setting: `user`, `schema`, database name, …) | Your organization only | As above |

- A stream ticket, a start message, a request's `variables`, an outbound call's `variables`, `caller_number`, `called_number`, `call_id`, `channel`, `engine` and `direction` come from outside: they never fill the server part.
- If a caller sends a different value for a variable you defaulted, the caller's value is used and the server part is refused. A value equal to yours stays yours.
- If your initiation webhook returns, for a variable the caller also sent, a value that equals, contains or is contained in the caller's (ignoring case, outer spaces and full-width forms), it counts as the caller's.
- One variable that is the whole host may carry the port too, for example `https://{{server}}/mcp` with `server` = `internal.example.com:8443`.
- A tool setting is treated as an address when the catalog marks it as one or when it is exactly one URL with no spaces; other text is filled as written. Do not copy what a caller sent into a variable that names a server: choose it from your own records.
- The address must start with a written `http://` or `https://`: a single variable cannot be the whole address.
- Put a `/` between the host and a path variable: in `https://api.example.com{{path}}` the variable counts as part of the host. A variable in the query is one value: it cannot add several parameters.
- A part already percent-encoded (`%20`) is not encoded twice.
- A line break or control character in a value used in an address or a header is refused.

When a value is refused, the tool or MCP server is left out of that conversation (the conversation goes on). Chat lists a `TOOL_URL_VARIABLE_REFUSED` warning that names the tool or server and the variable, never the value.

You can save a server or tool address with a variable in the host; it is checked against the network rules each time it is filled. Its tool list cannot be shown while you set it up, because only a conversation says where the server is.

## Missing values

`variables_unknown` (on the agent) decides what happens when a placeholder has no value:

- `empty` (default): remove it.
- `keep`: leave `{{name}}` in the text.
- `refuse`: refuse the call. On a stream call you get an `error` event `VARIABLES_MISSING`, the socket closes with `4422`, and the call is stored as failed.

## Limits

By default up to 50 variables per call (extra ones are dropped), and each value is cut at 500 characters. In call records and webhooks, phone numbers are masked (for example `+9665•••678`); the model always gets the full number.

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

Answer quickly: AuraTeam waits 1.5 seconds by default (your endpoint's `timeout_ms` can change this, from 100 to 60000 ms). On a timeout, an error status, invalid JSON or an answer over 64 KB, the call goes ahead with its defaults. The outcome is shown in the call record's `initiation` field and in the webhook's delivery log.

Verify the signature as described in [Webhooks](../calls/webhooks.md#verify-the-signature). Test with `POST /v1/webhooks/{webhook_id}/test`, which sends a sample request with `test: true`.
