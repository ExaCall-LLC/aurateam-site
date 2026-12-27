# Model routing

One model can be served by more than one **source**: AuraTeam's account, your own key at a vendor, or your own server. **Model routing** decides which source serves a model, in what order, and what happens when one of them fails. An agent picks a *model*; routing decides *who serves it*.

Routing is separate from an agent's [backup models](backup-models.md). A backup model is a *different* model the agent falls back to. Routing is about the *same* model on another source. Order of a run: the agent's model through its sources, then its first backup model through that model's sources, and so on.

You see routing only when a model has two or more sources. With one provider there is nothing to set.

## The preference order

The simple layer is one short list of your sources, for example *My Anthropic key, then AuraTeam*. It covers every model: a model served by several sources is tried in that order, and a source that does not offer the model is skipped. A source you add later joins at the end.

```bash
curl -X PUT "$AURATEAM_BASE_URL/v1/providers/routing/preference" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"source_order": ["own:<provider id>", "aurateam"]}'
```

Sources are named `aurateam` (AuraTeam's account) and `own:<provider id>` (one of your own providers, from `GET /v1/providers`). `GET /v1/providers/routing/overview` lists them with their health and says whether routing has anything to show (`has_choice`).

### Which of your own keys back a model up

With nothing set for a model, a request runs on one key of yours: the one its model id resolves to (for `anthropic/...`, your Anthropic key). A plain model id is AuraTeam's model when your key source is `mixed`, so AuraTeam serves it.

If you allow AuraTeam as a backup, every key of yours that has the model under the id asked for is tried first (two keys at one vendor: the older, then the newer), then AuraTeam.

Another of your keys or servers also takes over when you set something for that model:

- a rule that matches the model (only the sources it lists, in its order),
- your preference order (the sources it lists, then your other keys that have the model in the catalogue),
- a model source of your own for the model (that provider; see [Your own servers](#your-own-servers)).

A rule for another model or a rule that is switched off adds no key. AuraTeam's own setup never adds one of your keys.

A model id that names a provider (`anthropic/...`) is not moved to AuraTeam's account unless you allow AuraTeam as a backup. Without a key for that provider the request is refused, unless a matching rule or your preference order names another of your keys that serves the model: that key serves it.

### AuraTeam as a backup

AuraTeam's account is billed to your organization, so it joins your order only when you switch on the org setting `providers.allow_aurateam_backup` ("Allow AuraTeam as backup"). Until then a model that your own key serves never falls over to AuraTeam, and a preference or rule that names `aurateam` is refused with `409 ROUTING_BACKUP_NEEDS_CONSENT`. It needs `providers.key_source` to be `mixed`; with `own` (your keys only) AuraTeam can never be a source (`409 ROUTING_BACKUP_NOT_ALLOWED`), and the key source cannot become `own` while the consent is on. With `managed` AuraTeam is the only source.

## Custom rules

A custom rule gives its own order to one model, a hand-picked set of models, or a family (Claude, GPT, Gemini, ...). Everything else follows the preference order. The most specific rule wins: **model, then set, then family, then the preference order**.

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/providers/routing/rules" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"name": "Claude on my key first", "target_kind": "family", "target": "Claude",
       "sources": ["own:<provider id>", "aurateam"], "failure_classes": ["timeout", "server_error", "rate_limit"]}'
```

| Field | Meaning |
|---|---|
| `target_kind` / `target` | `model` and a model id; `set` and a list of model ids; `family` and a family name. One rule per model and per family; sets may overlap (the one named first wins). |
| `sources` | The only sources used for these models, in order. A source a rule does not list is not used, so **a rule with one source means "only this source"**: no failover. |
| `failure_classes` | Optional. What moves a request to the next source (below). Default: the platform setting. |
| `is_enabled` | Switch a rule off without deleting it. |

A source that no longer exists is ignored when a model runs; deleting a provider removes it from your order and rules.

## What counts as a failure

A request moves to the next source only on a real failure of the source: no answer in time (`timeout`), a server error (`server_error`, 5xx), a rate limit (`rate_limit`, 429), the source rejecting your key (`auth`, 401/403), or a request too long for that source (`context_length`). It never moves on the request's own fault (400, a content policy): every source would refuse it too, and it would multiply the cost.

**When AuraTeam's account cannot serve a model.** If AuraTeam's account for a model is temporarily unable to serve it, the request moves to your next source or backup model, in the same cases as a rejected key (`auth`). If the provider answered that with a 429, a rule that moves on for `rate_limit` moves on too. With nothing left to move to, the run fails with the code `MODEL_TEMPORARILY_UNAVAILABLE`: "This model is not available at the moment. Choose another model or try again later." A model served by your own key is not affected: you see your vendor's own message.

**Health memory.** After a few failures in a row a source is skipped for a cool-down, so the next requests do not wait for a dead provider; then one trial request tests it and, if it answers, re-opens it. A source is `closed` (serving), `open` (skipped) or `half_open` (one trial). A source that cannot serve a request (the model access lists forbid it, its context window is too small, it lacks tools or vision that the request needs) is left out of that request's order.

**Streaming and voice.** A request fails over only *before the first token*. Once an answer has started, nothing switches (it would show two answers); the run ends with the error. A voice call picks its source when the turn starts, with a much shorter time limit than text. Realtime speech-to-speech engines (OpenAI Realtime, GPT-Live, Eleven Realtime) follow the same sources and order; see [Routing for realtime voice](../voice/routing.md).

**Time budget.** One budget covers a request across the sources of the model and its backup models, so three sources times three backup models never keeps a caller waiting. When it is spent the run stops with the last error. The limits are platform settings (category `routing`, in the admin portal), not fixed numbers.

## See what happens

- `GET /v1/providers/routing/models` lists each model with the order of its sources and why (`Follows the preference order` or `Custom rule: <name>`); `?only_choice=true` shows models with more than one source, `?search=` filters. `GET /v1/providers/routing/models/{model_id}` shows one.
- Every run records which source served it and each failover in its metadata: `runs.metadata.routing` = `{served_by, failovers: [{source, class, status, ms, at}]}`. `GET /v1/providers/routing/failovers` lists your latest runs that failed over. AuraTeam's own accounts always appear as `aurateam`.
- `GET /v1/providers/routing/health` shows each source's health and last failure.
- **Test** (`POST /v1/providers/routing/test`, body `{"model": "...", "confirm_billed": false}`) sends a tiny request through each source and shows the result per source. AuraTeam's account is billed, so it is called only with `"confirm_billed": true`; otherwise it is listed as `needs_confirmation`. A source that answers a test is open again (an organization's Test never changes the shared health of AuraTeam's accounts). A Test is limited per organization (platform setting `routing.test_rate_limit_per_minute`, default 6 a minute), caps the answer length, and is recorded as a run of your organization, because AuraTeam's account is billed to it. Errors of AuraTeam's accounts are reported by class only (`error_class`, `error_status`).
- **Simulate outage** (`POST /v1/providers/routing/simulate`, body `{"down": ["own:<provider id>"]}`) shows what would serve each model if those sources were down. Nothing is called.

## Reason codes (for your own screens)

Every model view (`GET /v1/providers/routing/models`, `.../models/{model_id}`, and the platform's `/admin/routing/...`) says why its sources are in their order twice: `reason`, an English sentence for SDK users, and `reason_code` with `reason_params`, for a client that shows its own text (Arabic included). Translate the code and fill in the params.

| `reason_code` | Params | Meaning |
|---|---|---|
| `preference_order` | none | The sources follow the preference order |
| `custom_rule` | `rule`: the rule's name | A custom rule decided the order |
| `one_source` | none | The model has one source; routing decided nothing |
| `no_source_up` | none | Every source is down (shown by Simulate outage) |

A source left out of the order (`skipped[].reason`) is also a code: `health` (cool-down), `access` (the model access lists forbid it), `context_window`, `capability` (tools or vision missing), `consent` (AuraTeam is not allowed as a backup), `inactive`.

`GET /v1/providers/routing/overview` also returns `key_source` (`managed`, `own` or `mixed`) and `families` (the family names a custom rule can target). A source in a model view carries `price`: AuraTeam's catalogue price of the model (the figures your model catalogue shows: `input_per_mtok`, `output_per_mtok` and, when the model has one, `reasoning_per_mtok`) on the `aurateam` source, and `null` on your own sources, which your vendor bills directly.

## Two people editing at once

The preference and every rule carry a `version` (also `overview.preference.version` and `overview.rules_version`, which changes whenever a rule is added, changed or removed). Send the version you read back as `expected_version`: in the body of `PUT /v1/providers/routing/preference` and `PATCH .../rules/{id}`, as a query parameter on `DELETE .../rules/{id}`. If someone changed the same thing meanwhile, the write is refused with `409 ROUTING_CHANGED` and the answer's `data.current_version` says what it is now: reload, look, apply your change again. Leave `expected_version` out to overwrite, as before. The platform's `/admin/routing/...` routes work the same way.

## Your own servers

Your own server can serve a model that the catalogue does not know, or under another name. Tell routing what it is called there with a model source: `POST /v1/providers/routing/sources` with `{"model_key": "medgemma-27b", "provider_id": "<your provider id>", "native_model_id": "med-27b", "context_window": 8000}`. Two servers of one model (two regions) are two sources in one rule.

## Errors

| Error | Meaning |
|---|---|
| `409 ROUTING_BACKUP_NEEDS_CONSENT` | Switch on `providers.allow_aurateam_backup` first. |
| `409 ROUTING_BACKUP_NOT_ALLOWED` | The key source is `own`. |
| `409 ROUTING_RULE_NAME_TAKEN`, `ROUTING_RULE_TARGET_TAKEN` | A rule with that name, or for that model or family, exists. |
| `409 ROUTING_TEST_NOT_METERED` | A Test of AuraTeam's account is recorded as a run, and your organization has no workspace to record it in. |
| `503 ROUTING_TEST_UNAVAILABLE` | Tests are limited per minute and the counter cannot be read: no Test is made (it never calls a billed source unchecked). |
| `422` | A source (a Test, or a simulated outage, names only `aurateam` and your own `own:<provider id>`) that is not one of your providers, an unknown failure class, or a rule without a target. |

The model access lists still gate everything: a source the lists do not allow is never tried. See [Models and providers](models-and-providers.md).

## Platform operators: routing for AuraTeam's own accounts

Platform operators set the order of AuraTeam's upstream accounts in the admin portal under **Providers & models → Routing**. The page shows each account's health, one preference order (drag a row, or use the arrows), custom rules for a model, a hand-picked set or a family, and the order that serves each model and why. **Test** sends one tiny request through each account of a model; AuraTeam's accounts are billed, so it asks a second time before running. **Simulate outage** shows which account would serve each model if some were down, and calls nothing. Organizations never see these accounts: for them they are one source, AuraTeam.

### Backup accounts for a model

A model can be backed up by a second account at the same provider, and then by another provider that offers it. Nothing changes for organizations: the model stays once in their pickers and costs the same, whichever account serves it. In the admin portal, open **Providers & models**.

1. **Name the first account.** On **Providers**, press **Manage** on the account that already has the model, then **Name, key & endpoint**, give it a clear **Display name** (for example `Main account`) and save. Leave it active: it is where the model is listed and priced.
2. **Add the second account.** Press **Add provider**, choose the same **Provider type**, a clear **Display name** (`Backup account`), its **API key**, then **Register provider**. Add no models to it.
3. **Add the other provider** the same way, with its own **Provider type**. If you already have an account there, use it. Otherwise add one, and add no models to it. A model that account already offers under its own id (for example `vendor/model-name`) stays a second entry in the pickers: leave it while agents use it.
4. **Say what the other provider calls each model.** On **Routing**, open **Model ids by provider** and press **Add id**: **Model** is the id organizations pick, **Provider type** is the other provider, **Id at that provider** is its own name for the model. Save. Add one for each model.
5. **Set the order for these models.** Under **Custom rules**, press **Add rule**: give it a **Name**, choose **Model family** under **Applies to** and type the family (for example `Claude`), then add the accounts under **Sources, in order**: main, backup, other provider. Press **Save rule**. An account serves a model without models of its own only when a rule or the saved order names it, and a rule changes nothing outside its family.

   To back up every model instead, use **Preference order** and press **Save order** (also when nothing moved). This names **every** account on the page, so check each one's position first: an account of a provider type then serves that type's models in its place in the list, including an account you keep for something else.
6. **Check.** **Models and who serves them** lists the three accounts for each model. **Test** sends one small, billed request through each. **Simulate outage** shows who serves when an account is down.

**Do not switch the first account off**, even when it is empty: the model is listed and priced there, so switching it off removes the model from every picker and its agents stop, whatever backups exist. An empty account is skipped by itself.

An account that runs out of credit is skipped before anything is sent to the reader, for whole answers, streams and an agent's spoken turns, and the operator is alerted with the account's name. When every account fails, the run says `MODEL_TEMPORARILY_UNAVAILABLE`. An account that does not have the model, or may not use it, is passed over the same way, and the operator is alerted. When a tool has already run and a later account fails, the answer stops there instead of starting over, so the tool never runs twice. This covers agent runs; the platform's own helper calls (such as summaries and call analysis) use the first account only.

## Related

- [Models and providers](models-and-providers.md)
- [Backup models](backup-models.md)
