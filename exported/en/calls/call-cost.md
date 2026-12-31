# Call cost

Every call record carries the full cost of the call, broken down by component, plus the cost per minute. All amounts are in US dollars and are **estimates based on list prices**, not an invoice.

## The cost object

On `GET /v1/voice/calls/{call_id}`:

```json
"cost": {
  "currency": "USD",
  "total": 0.25,
  "per_minute": 0.125,
  "voice": 0.2,
  "components": {"voice": 0.2, "agent": 0.04, "tools": 0.01, "waiting": 0.0, "analysis": 0.0, "storage": 0.0},
  "analysis": null,
  "breakdown": { }
}
```

| Field | Meaning |
|---|---|
| `total` | Sum of all components: the whole call. |
| `per_minute` | `total` divided by the call's length in minutes. `null` if the length is unknown. |
| `components.voice` | The voice engine: realtime minutes and tokens, or speech-to-text plus text-to-speech on the Pipeline. |
| `components.agent` | Your agent's runs during the call (lookups, delegations, Pipeline answers). |
| `components.waiting` | Generated waiting lines (waiting speech in `generated` mode, written by the waiting model). |
| `components.tools` | Tool runs such as knowledge searches. |
| `components.analysis` | The post-call analysis (and accent check). |
| `components.storage` | Storing the recording. |
| `components.other` | Present only if the engine reported cost not covered above. |
| `unpriced` | Present only when a part of the call ran without a price: its cost counts as 0, so `total` is too low. |
| `breakdown` | The engine's own detail: per stage on the Pipeline; realtime token usage on realtime engines. |

## What changed (November 2026)

- **New, additive:** `components.waiting`; in webhooks `schema_version`, `engine_total`; the browser call record accepts `usage.responses`.
- **Changed meaning:** on the Pipeline, `components.agent` no longer includes generated waiting lines; they are in `components.waiting`. On realtime calls with generated waiting lines, `components.voice` excludes them too. `components` are computed when you read the call, so older calls show the new split as well. Their sum, `total` (Calls API) and `call_total` (webhooks), does not change.
- **Unchanged:** the webhook `cost.total` (the engine total) and every other existing field.
- **Billing rules:** a call that could not start (engine refused or unavailable) costs 0. Token usage a gateway or browser reports is checked (whole numbers within limits; invalid items are skipped and counted as `engine_usage.rejected`), priced with the model the platform chose for the call, and capped at `voice.reported_token_cost_max_per_minute` per call minute (at least one minute) (`engine_usage.capped`). Such usage is marked `engine_usage.client_reported: true`.

## How it is calculated

- **Realtime engines:** connected minutes × the engine's per-minute price, plus token usage × the model's token prices. Eleven Realtime charges both; OpenAI Realtime charges tokens.
- **GPT-Live:** per-minute price.
- **Pipeline:** speech-to-text per minute and text-to-speech per 1,000 characters.
- **Agent and analysis:** the model prices from the [model catalog](../agents/models-and-providers.md).
- **Mode 2 and browser calls:** send the engine's token usage (the `usage` of each `response.done`) in `/complete` (`usage.<engine>.responses`) or in the browser call record (`POST /v1/agents/{id}/voice/calls`, `usage.responses`) so token cost can be priced; without it, only the per-minute price applies.
- **OpenAI browser calls on AuraTeam's key must report `usage`**, also when the call drops or the tab closes. A record without readable usage is marked (`usage_missing`). If the platform has set an estimated price per minute, the call is charged by it (also marked `usage_estimated`), only for the time between the first and last turn or tool call AuraTeam saw in it; a call with none is not charged. The platform may also mark a call whose reported usage is very low for its length (`usage_low`); this changes no charge. Count them with `GET /v1/voice/calls?usage_mark=usage_missing` (`pagination.total`). Calls on your own key are not affected.

Prices are set by your platform operator. There is no setting to fix your own cost per minute; `per_minute` is measured per call.

## In webhooks

Call webhooks carry the same view, plus older fields kept for existing integrations:

```json
"cost": {
  "schema_version": 2,
  "total": 0.25, "voice": 0.2, "delegation": 0.04, "tool": 0.01, "currency": "USD",
  "components": {"voice": 0.2, "agent": 0.04, "tools": 0.01, "waiting": 0.0, "analysis": 0.0, "storage": 0.0},
  "per_minute": 0.125,
  "call_total": 0.25,
  "engine_total": 0.25
}
```

- `schema_version` is the version of this cost object. Version 2 added `components`, `per_minute`, `call_total` and `engine_total`; no version-1 field changed meaning.
- `call_total` is the sum of `components`: use it for the whole call. It equals the Calls API's `cost.total`.
- `total` keeps its version-1 meaning: the engine total as stored (voice, agent hand-offs and tools; on the Pipeline, the run's cost). `engine_total` is the same number under a name that will keep this meaning. Read `engine_total` or `call_total` in new integrations: a future version may make `total` the whole call. `delegation` and `tool` may be `null` (for example on the Pipeline).
- At `call.ended` the analysis has usually not run yet, so `components.analysis` is often 0. The `call.analyzed` event carries the final figure.

## Agent test cost

Test runs report `cost` (the agent's conversations) separately from `harness_cost` (the judge, simulated caller and caller voice). See [Agent tests](../testing/agent-tests.md).
