# Guardrails

Guardrails are checks the platform runs on every message to an agent and, if you want, on the agent's answer. They are built on Agno's guardrails and run before the model sees the message (input) and after the answer is complete (output).

## The checks

| Type | What it finds | Options |
|---|---|---|
| `pii` | ID numbers (SSN), card numbers, email addresses, phone numbers | `action`: `block` (refuse) or `mask` (replace each match with `*`); `ssn`, `credit_card`, `email`, `phone` turn each kind on or off |
| `prompt_injection` | Known attempts to override the agent's instructions ("ignore previous instructions") | `patterns`: your own phrases (replaces the built-in list) |
| `moderation` | Harmful content, judged by OpenAI's moderation model | `categories`: only these flagged categories block (empty = any) |

Every check has `stages` (`["input"]` by default; add `"output"` to check the answer) and `voice` (empty = automatic, `true` = always on voice calls, `false` = never).

## Where the list comes from

1. The agent's `config.guardrails`. `[]` turns guardrails off for this agent.
2. Else the organization's `guardrails.defaults` setting (an org admin can set `[]` to opt out).
3. Else the platform's `guardrails.defaults`.

Only an **owner or admin** (user role or API key role) can set, change or remove an agent's guardrails. A config update that does not send `guardrails` keeps the agent's list.

## Example

`PATCH` **replaces** the whole `config`, so read the agent first and send everything back with your change, as below ([how](configure-an-agent.md#updating-an-agent)). The key needs `agents:read`, `agents:write` and the owner or admin role.

```bash
# Read the agent, change only the guardrails, send the whole config back (needs jq)
curl -sf "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID" -H "Authorization: Bearer $AURATEAM_API_KEY" -o agent.json &&
curl -X PATCH "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d "$(jq '{config: (.data.config | del(.tools) | .guardrails = [{type: "pii", action: "mask"}, {type: "prompt_injection"}]), expected_updated_at: .data.updated_at}' agent.json)"
```

## When a check fires

- **Sync message:** `422 GUARDRAIL_BLOCKED`; `error.fields` names the guardrail and the stage.
- **Streamed message:** an `error` event with `code: GUARDRAIL_BLOCKED`, then `run_end` with `status: "blocked"`.
- **Masking:** the model sees `****` in place of each match; what is stored is the masked text.
- **Output checks on a stream:** the answer is held until it is checked, then sent at once. A blocked answer is never sent.
- **Answers in several parts:** when the agent writes, uses a tool and writes again, the output check reads the parts apart from each other (the pattern checks also read them joined), and a mask hides the match in each part.
- **Runs:** a blocked run has status `blocked` and the reason in `metadata.guardrail` (`name`, `stage`, `trigger`). Filter them with `GET /v1/runs?status=blocked`, or the Status filter in Studio.

If a check cannot run (for example the moderation provider is down), input checks block by default and output checks let the answer through. Both are platform settings (`guardrails.on_error`, `guardrails.output_on_error`).

## Voice calls

On voice calls, slow checks (moderation, by default) and output checks are skipped so the call stays fast, unless the entry has `voice: true`.

## Where guardrails do not run

All-in-one realtime voice (what the realtime model itself hears and says), Teams, and text returned by tools. A realtime call's `ask_agent` delegation is checked like a text message.

## Moderation provider

The moderation check uses your organization's OpenAI provider. If that provider's address does not offer OpenAI's moderation API, every check fails and, with the default settings, every message to an agent with moderation on is blocked.
