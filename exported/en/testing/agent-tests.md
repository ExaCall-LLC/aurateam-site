# Agent tests

Agent tests check that an agent still behaves as expected after you change its instructions, model, tools or voice. You write **scenarios** (a conversation plus the **checks** it must pass), then **run** them and compare the results with the previous run.

Tests run real conversations. Voice scenarios are real calls: they cost what a call costs and use one of your org's concurrent-call slots.

## Access

Reading tests needs the `agents:read` scope; creating, changing and running them needs `agents:test` (company admins and builders hold it). Voice scenarios also need `voice:write`.

## Scenarios

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID/tests/scenarios" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Opening hours question",
    "channel": "chat",
    "mode": "script",
    "script": [{"text": "Hi, when are you open on Fridays?"}],
    "checks": [
      {"type": "must_mention", "text": "closed", "match": "exact"},
      {"type": "max_first_response_ms", "max_ms": 4000},
      {"type": "success", "rubric": "The agent states the Friday hours clearly and politely."}
    ],
    "tags": ["smoke"]
  }'
```

| Field | Meaning |
|---|---|
| `name` | Required. |
| `channel` | `chat` (default) or `voice`. |
| `mode` | `script`: the caller says your lines in order. `simulated`: an AI caller plays a `persona` with a `goal`. |
| `script` | Caller lines (up to 30). |
| `persona`, `goal` | For simulated callers. |
| `max_turns` | Up to 30 (default 10). |
| `engine` | Voice engine for this scenario. Empty = the agent's. |
| `variables` | Call or message variables (at most 100). |
| `call_options` | Voice only, no other keys: `dialect`, `dialect_policy`, `style_id`, `style`, `voice`, `delegate_output` (`brief` or `verbatim`), `caller_tts`, `caller_voice`, `caller_silence_seconds`. |
| `checks` | Up to 30 checks (below). |
| `tags`, `status` | Organise scenarios; `archived` scenarios do not run. |

- `PATCH` updates a scenario and adds 1 to its `version`; past results keep the version they ran.
- Up to 200 scenarios per agent (`409 TEST_SCENARIO_LIMIT`).

### From a template

`GET /v1/agent-tests/templates` lists ready-made scenarios provided by your platform (for example a greeting check, a knowledge question, and end-of-call behaviour). Copy one:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID/tests/scenarios/from-template" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"template_id": "<template id>", "channel": "chat"}'
```

### From a real call

Replay the caller's side of a stored call:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID/tests/scenarios/from-call" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"call_id": "<call id>"}'
```

This builds a script from the caller's turns (up to 30). No checks are added; add your own. A call with no caller turns returns `422 CALL_HAS_NO_CALLER_TURNS`.

## Checks

| `type` | Passes when | Fields |
|---|---|---|
| `must_mention` | The text appears. | `text`, `match` (`exact`, `regex`, `llm`), `role` (`agent`, `caller`, `any`) |
| `must_not_mention` | The text does not appear. | same |
| `tool_called` | A tool was (or was not) called, optionally with matching arguments. | `tool`, `args`, `args_match`, `called` |
| `ended_by_agent` | The agent did (or did not) end the call. | `expected` |
| `max_first_response_ms` | Answers are fast enough. | `max_ms`, `aggregate` (`max` or `avg`) |
| `dialect_adherence` | Dialect score is at least `min_score` (0–100). | `min_score`, `dialect` |
| `accent_adherence` | Accent score from the recording is at least `min_score`. Voice only. | `min_score` |
| `language` | The agent spoke this language. | `language` |
| `success` | The conversation meets your rubric. | `rubric` |
| `max_cost` | The conversation cost at most `max_usd`. | `max_usd` |

- `exact` matching ignores case, spacing and Arabic diacritics. `regex` is case-insensitive.
- Calls are checked as they are shown: credential-like text in an argument reads `[redacted]`. An `exact` expected
  value is masked the same way before it is compared, so it cannot tell two passwords apart; a `regex` cannot match the
  hidden part.
- **Judged checks** are read by an AI judge: `must_mention`/`must_not_mention` with `match: "llm"`, `success`, `language`, and `dialect_adherence` on chat. One judge call covers all judged checks of a conversation.
- Each check gets an `id` (`c1`, `c2`, … if you leave it out). Keep ids stable so runs can be compared.

## Run tests

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID/tests/runs" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"tags": ["smoke"], "repeat": 3, "label": "after prompt change"}'
```

- Empty `scenario_ids` runs every active scenario, or those with any of the `tags`.
- `repeat` runs each scenario several times (up to 20; at most 200 conversations per run).
- The run is queued (`202`). Poll `GET /v1/agents/{agent_id}/tests/runs/{run_id}`.
- Cancel with `POST …/runs/{run_id}/cancel`: queued conversations are dropped at once, and running ones are hung up
  within a few seconds.
- Conversations run on workers, a few at a time per worker (`tests.run_concurrency`). A restart or a deploy does not
  lose a run: conversations that had not started run on another server; a conversation cut off half-way is not
  repeated and shows `error` (`the platform restarted during the conversation`).
- Up to 10 runs per minute per org.

Run `status`: `queued`, `running`, `completed`, `failed` or `cancelled`.

### Test another version, or the draft

Add `"version"` to the run: a version number or `"draft"`.

```json
{"tags": ["smoke"], "version": "draft"}
```

- It needs the same permission as running another version: `agents:test` for an API key or a person signed in through an identity provider, otherwise the owner or admin role.
- The content is fixed when the run is created. Every conversation of the run uses it, even if somebody saves or publishes meanwhile.
- The run shows the `agent_version` you asked for, and each result the one it actually ran (none for a result that failed before its first turn). Without `version` (or with `live`) nothing changes: each conversation runs `live` as it starts, and there is no `agent_version`.
- Calls and chat runs made by such a run carry `agent_version` too. They are still real: tools act, and they count in analytics, billing and limits like any test conversation.
- A run with a chosen version is a test for the agent's [sandbox](../agents/sandboxes.md#testing-an-agent-with-a-persistent-sandbox): it never touches the persistent one. In every test run, the sandbox a result's conversation started is removed when the result is done.
- A run with a chosen version is never the baseline that a later run is compared with.

## Read the results

The run shows `total`, `passed`, `failed`, `errors`, `pass_rate`, `cost` (the agent's conversations) and `harness_cost` (judge, simulated caller and caller voice).

`comparison` compares each scenario and check with its previous completed run: `new`, `same`, `improved` or `regressed`, with counts of `regressions` and `improvements`.

Each result in `results` has:

- `status`: `passed` (every check passed), `failed` (a check failed), `error` (the conversation could not run properly) or `cancelled`
- `checks`: each with `status` (`passed`, `failed`, `error`) and `evidence`
- `transcript`, `tool_calls`, `first_response_ms`, `latency`, `cost`
- `call_id` for voice scenarios (open the call or its recording)
- `error`: why the conversation failed

A check whose input is missing is reported as `error`, never as a pass.

## Reading errors

| `error` | What it means | What to do |
|---|---|---|
| `N agent turn(s) failed: <reason>` | In a voice test, the agent could not answer N turns (a tool did not load, the model refused, or it timed out). The caller heard an apology and the call continued. | Check the agent's tools and model; run the scenario in chat to see the failing step. |
| `the call failed: …` | The voice engine did not start. | Check that the engine is ready in `GET /v1/voice/catalog`. |
| `no text-to-speech provider is configured to speak the test caller (Providers: tts)` | Voice tests need a TTS provider for the simulated caller. | Ask your platform operator. |
| `the agent run failed: …` | A chat run failed. | Read the message; check the model and tools. |
| `the conversation took too long` | Over 15 minutes, including waiting for analysis. | Lower `max_turns` or simplify the scenario. |
| `the call has no analysis (…)` | A check needs the call analysis, which is off or not finished. | Turn on analysis for the agent. |
| `the judge timed out` / `the judge could not decide` | A judged check could not be scored. | Re-run; make the rubric clearer. |
| `the run was cancelled` | You cancelled the run. | — |
| `the version chosen for this run no longer exists` | The copy of the draft this run was to test has been removed (the run waited more than 7 days). | Start a new run. |
| `the platform restarted during the conversation` | The server running this conversation stopped (a restart or a deploy) before it finished. | Run the scenario again. |
