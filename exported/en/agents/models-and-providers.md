# Models and providers

Choose the model an agent runs on, decide which models your organization may use, and add your own provider keys.

**Which key.** Models and agents belong to a company's work: list models and set `config.model_id` with a workspace key or a company key (a tenant-wide key gets `403 TENANT_GOVERNS_ONLY`). Changing the model lists and adding, changing or removing providers is organization management: use a tenant-wide key or an organization owner or admin (a company key gets `403 TENANT_LEVEL_ONLY`). For keys, the settings calls need the `org:admin` scope and provider changes `providers:write`.

## Choosing a model

List the models available to your org:

```bash
curl "$AURATEAM_BASE_URL/v1/models?search=sonnet" -H "Authorization: Bearer $AURATEAM_API_KEY"
```

Filters: `search`, `provider_id`, `capability` (for example `vision`), `sort`, `order`. Each model shows:

- `model_id`: the id to put in `config.model_id`
- `capabilities`: `vision`, `tool_use`, `streaming`, `audio_input`, `audio_output`, `native_thinking`, `context_window`, `max_output_tokens`, and more
- `pricing`: price per million input, output and reasoning tokens

`GET /v1/models/{model_id}` returns one model. Pass the list item's `id` (the catalog entry id), not its `model_id` string. An unknown id returns `404 RESOURCE_NOT_FOUND`.

When a run starts, an agent whose `config.model_id` is unknown or not available to your org fails with `400 MODEL_NOT_FOUND`.

### Model ids

- Models served by AuraTeam are listed as `aurateam/<id>`. The bare `<id>` also works.
- Models on your own provider key are listed as `<provider type>/<id>`, with empty `pricing`, because the provider bills you directly.

## Which models you may use and show

Two lists decide which models appear in `GET /v1/models` and which an agent may run. By default there is no list: every model is available.

| Setting | Who changes it | Effect |
|---|---|---|
| `providers.aurateam_models_allowed` | Your platform operator, per organization | The AuraTeam models (`aurateam/<id>`) your org may use. Empty = every exposed model; a list = only those; `[]` = none. Ask your platform operator to change it. |
| `providers.model_lists` | An org owner or admin | Per provider, the models shown to your agents: `{"aurateam": ["aurateam/claude-sonnet-4-6"], "openai": ["openai/gpt-4o"]}`. A provider without an entry shows all its models. An entry is either a **closed list** (a plain list of ids: only those work, including ids you type that are not in the catalog, for example `openai/medgemma-27b`) or, for your own providers, **all plus extras**: `{"mode": "all_plus", "extra": ["openai/medgemma-27b"]}`. All plus extras hides nothing: every catalog model of the provider works, including models added to the catalog later, and the extra names work too (even while `custom_model_ids_allowed` is off). An AuraTeam model must be on both lists, and its entry is always a closed list. |
| `providers.custom_model_ids_allowed` | An org owner or admin | On by default: a provider with no list also takes ids you type that are not in the catalog (for example a fine-tuned model). Off: catalog models only. A provider with a list ignores it. |

`"merge": true` changes only the providers you name. Without it, `value` replaces the lists of **all** providers.

```bash
curl -X PATCH "$AURATEAM_BASE_URL/v1/settings/providers/model_lists" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"value": {"aurateam": ["aurateam/claude-sonnet-4-6", "aurateam/gpt-4.1"]}, "merge": true}'
```

Write each id as `GET /v1/models` shows it: `aurateam/<id>` or `<provider type>/<id>`. An id that already starts with its provider name keeps it twice, for example OpenRouter's `openrouter/auto` is `openrouter/openrouter/auto`. An entry that does not start with the provider name gets it added. Each list holds at most 500 ids of at most 200 characters (`422` otherwise).

For your own provider, to keep every model and add one that is not in the catalog:

```bash
curl -X PATCH "$AURATEAM_BASE_URL/v1/settings/providers/model_lists" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"value": {"openai": {"mode": "all_plus", "extra": ["openai/medgemma-27b"]}}, "merge": true}'
```

Send `{"value": null}` to remove the lists. `GET /v1/providers/model-access` (owners and admins) shows, for each provider, its `list_mode` (`all` = no entry, `closed`, or `all_plus`), every model you can choose from and whether your list shows it. A typed id your list names that is not in the catalog comes back as a model with `custom: true`, so saving back what you see keeps it.

### Save safely: a version and partial updates

`GET /v1/providers/model-access` returns `lists_version`, a version of the stored `providers.model_lists`. Two optional fields of `PATCH /v1/settings/providers/model_lists` use it:

- `expected_version`: send the `lists_version` you read. If the lists changed since (someone else saved, or your read failed and you are working from stale data), nothing is written and the answer is `409 MODEL_LISTS_CHANGED`, with `current_version` and `expected_version` in `data`. Reload and apply your change again. The PATCH answer carries the new `version`.
- `merge`: `true` = a partial update. Only the providers in `value` change (a list, or `{"mode": "all_plus", ...}`; `null` removes that provider's entry) and every other provider keeps its list. `false` or absent = `value` replaces all the lists, as before.

Leave both out and the PATCH behaves exactly as it always did (full replace, no check). Both fields are for `providers.model_lists` only (`422` on any other setting).

```bash
curl -X PATCH "$AURATEAM_BASE_URL/v1/settings/providers/model_lists" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"value": {"openai": {"mode": "all_plus", "extra": ["openai/medgemma-27b"]}}, "merge": true, "expected_version": "<lists_version>"}'
```

### Check a change before you save it

`POST /v1/providers/model-access/preview` (owners and admins) takes the settings you plan to save (`model_lists`, `custom_model_ids_allowed`; a field you leave out stays as it is) and saves nothing. It answers which models would stop being allowed and, for each, how many agents use it (as their model or a backup model), counted per company: company id, company name and a number. The tenant level governs and reaches no company's data, so no agent or workspace is named. Only a tenant-level caller can use it: a company API key gets `403 TENANT_LEVEL_ONLY`.

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/providers/model-access/preview" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"model_lists": {"openai": ["openai/gpt-4o"]}}'
```

A model an agent already uses that is refused today is not listed: the change is not what stops it. Archived agents are left out.

The answer is capped: at most 200 models (most used first) and 200 companies per model, and at most 10 000 agents are read (`truncated`, `companies_truncated` and `scan_truncated` say when a cap was hit; `models_total` and `agents_total` stay exact for what was read). The preview is advisory: it reads your lists and agents as they are at that moment and is not atomic with the save. An agent can change between the preview and the save, so a model can stop being allowed for agents the preview did not show.

A model outside the lists is refused when an agent runs it, with `422 MODEL_NOT_ALLOWED`, not only hidden from the list. An agent already saved on a model that is no longer allowed keeps its settings and is refused at its next run; the platform never switches its model for you. Choose another model for the agent, or ask for the model to be allowed again. Backup models that are not allowed are skipped. The platform default model (used when an agent has no `model_id`) and the models the platform picks for its own helper work are not checked against your lists: post-call analysis and waiting lines on calls when set by the platform, agent test judging, memory learning and summaries, and speaker roles. A model named in an agent's own configuration is checked, including its backup models and its own analysis or waiting model.

The lists cover language models and the turn-based voice models only. Embeddings, realtime voice engines and moderation are outside them.

### Choose which models your agents can use (Providers → Models)

Owners and admins open **Providers → Models** in the Studio (organisation level; a company does not have this tab).
The page lists every model your agents can use, once, with the providers that offer it as chips on the row.

- The switch on a row shows or hides the whole model for your agents. A hidden model is no longer offered in the model picker.
- Click a provider chip under a model to stop (or start) that one provider serving it. A dashed chip means "not serving".
- Search by name or id, filter by shown/hidden, family, capability or provider, and use **Show all / Hide all** on the results
  (with a provider filter on, you choose between hiding the models and stopping only that provider).
- **Add a model by name** adds a model id your provider has that is not in its catalog (for example `openai/medgemma-27b`).
  It hides nothing else, and later catalog models still appear.
- **Allow typing other model names** controls whether a provider without a list also accepts names outside its catalog.
- When you hide the first model of a provider, that provider becomes a **closed list**: only the models shown work, and typed names are rejected there.
- Changes are saved together. **Review and save** lists what changes (models hidden or shown again, models added by name, lists that
  become closed or open, and the typing switch) and, before anything is saved, how many agents in each company would stop working
  because they use a model that is no longer allowed. You must tick the box to continue. The count is advisory (see above), and a
  note says when it may be a lower bound because more agents or models matched than could be scanned or listed.
- If the agent check fails, Review and save says so and offers a different box: **Apply anyway. I understand some agents may stop
  working if they use a model that is no longer allowed.** Tick it to apply the change without the count.
- A provider's list holds at most 500 model names; the review refuses a change that would list more (show more models there, or hide fewer).
- If Studio cannot read the current lists, the page shows **Can't read the current model lists; reload** with a **Reload** button and
  does not let you edit, so a failed read can never overwrite the stored lists.
- Saving sends only the providers you changed (`merge: true`) together with the `lists_version` you read (`expected_version`). If someone
  else changed the lists meanwhile (`409 MODEL_LISTS_CHANGED`), Studio reloads what is stored now and drops your edits: make them again.
  If only part of the change was saved, it reloads and says so; check the list.

API: `GET /v1/providers/model-access`, `POST /v1/providers/model-access/preview` (what a change would stop),
`PATCH /v1/settings/providers/model_lists` (a list of ids = closed; `{"mode": "all_plus", "extra": [...]}` = all plus these names)
and `PATCH /v1/settings/providers/custom_model_ids_allowed`.

A model name you type must be printable characters only: no spaces, tabs, line breaks or control characters (`422` otherwise).

## The platform default model

If `config.model_id` is empty, the agent uses the platform default model chosen by your platform operator. This default can change, so set `model_id` when you need a specific model.

## Providers

`GET /v1/providers` lists where models come from:

- `aurateam`: models served and billed through AuraTeam.
- Your own provider keys (`owner: "org"`), if your org uses them.

## Bring your own provider key

An admin or owner can add a key while own keys are allowed for your org (org setting `providers.own_keys_allowed`, on for new organizations; your platform operator sets it). A new organization starts on the key source `mixed`, so **a key you add is used at once** for its provider type, and AuraTeam goes on serving the types you have no key of. In the Studio, use **Providers → Add model provider**, where the API's `base_url` is the **Server address** of an OpenAI-compatible server (see [Your own model providers](../getting-started/studio.md#your-own-model-providers)); through the API:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/providers" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"type": "anthropic", "display_name": "Our Anthropic account", "api_key": "<your provider key>"}'
```

| Field | Meaning |
|---|---|
| `type` | One of: `anthropic`, `openai`, `google`, `deepseek`, `xai`, `perplexity`, `openrouter`, `fireworks`, `together`, `deepinfra` (language models), `elevenlabs`, `deepgram`, `humain` (voice). |
| `display_name` | A label. |
| `api_key` | Stored encrypted and never returned. |
| `base_url` | Optional; a public `https` address. Empty = the provider's default. For an OpenAI-compatible server, use type `openai` with that server's address (the Studio's **Server address**). |
| `is_active` | Default `true`. |

Rotate or disable with `PATCH /v1/providers/{provider_id}`; remove with `DELETE`.

Then choose how your org uses keys with the org setting `providers.key_source` (see [Settings](../settings.md)):

| Value | Effect |
|---|---|
| `managed` | Only AuraTeam models and keys. |
| `own` | Only your keys. `aurateam/…` model ids return `422 MODEL_NOT_AVAILABLE`. |
| `mixed` (new organizations) | The model id prefix decides: `aurateam/…` or `<type>/…`. A type you have no key of is AuraTeam's, so an id that is also in AuraTeam's catalogue (such as `openai/gpt-4o`, served through OpenRouter) means the catalogue model until you add a key of that type. Removing your key returns such an id to AuraTeam, billed by AuraTeam; switching the key off does not. |

To use an own provider's model, set the agent's `config.model_id` to `<provider type>/<model id>`, for example `openai/gpt-4o`: the model id is passed to the provider as you write it. Only one active own provider per type is used (the oldest). A key you added is used only when `providers.key_source` is `own` or `mixed`. If your key of that type is switched off, or you have none and AuraTeam does not serve the id, the run fails with `503 PROVIDER_NOT_CONFIGURED`.

Without permission for own keys you get `403 PROVIDER_OWN_KEYS_NOT_ALLOWED`.

## Related

- [Model routing](model-routing.md): several sources for one model, and failover between them
- [Backup models](backup-models.md)
- [Call cost](../calls/call-cost.md)
