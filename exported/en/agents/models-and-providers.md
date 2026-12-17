# Models and providers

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

## The platform default model

If `config.model_id` is empty, the agent uses the platform default model chosen by your platform operator. This default can change, so set `model_id` when you need a specific model.

## Providers

`GET /v1/providers` lists where models come from:

- `aurateam`: models served and billed through AuraTeam.
- Your own provider keys (`owner: "org"`), if your org uses them.

## Bring your own provider key

If your platform operator has enabled own keys for your org (org setting `providers.own_keys_allowed`), an admin or owner can add a key. In the Studio, use **Providers → Add model provider**, where the API's `base_url` is the **Server address** of an OpenAI-compatible server (see [Your own model providers](../getting-started/studio.md#your-own-model-providers)); through the API:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/providers" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"type": "anthropic", "display_name": "Our Anthropic account", "api_key": "<your provider key>"}'
```

| Field | Meaning |
|---|---|
| `type` | One of: `anthropic`, `openai`, `google`, `deepseek`, `xai`, `perplexity`, `openrouter`, `fireworks`, `together`, `deepinfra` (language models), `elevenlabs`, `deepgram` (voice). |
| `display_name` | A label. |
| `api_key` | Stored encrypted and never returned. |
| `base_url` | Optional; a public `https` address. Empty = the provider's default. For an OpenAI-compatible server, use type `openai` with that server's address (the Studio's **Server address**). |
| `is_active` | Default `true`. |

Rotate or disable with `PATCH /v1/providers/{provider_id}`; remove with `DELETE`.

Then choose how your org uses keys with the org setting `providers.key_source` (see [Settings](../settings.md)):

| Value | Effect |
|---|---|
| `managed` (default) | Only AuraTeam models and keys. |
| `own` | Only your keys. `aurateam/…` model ids return `422 MODEL_NOT_AVAILABLE`. |
| `mixed` | The model id prefix decides: `aurateam/…` or `<type>/…`. |

To use an own provider's model, set the agent's `config.model_id` to `<provider type>/<model id>`, for example `openai/gpt-4o`: the model id is passed to the provider as you write it. Only one active own provider per type is used (the oldest). A key you added is used only when `providers.key_source` is `own` or `mixed`. If your org has no active key of that type, the run fails with `503 PROVIDER_NOT_CONFIGURED`.

Without permission for own keys you get `403 PROVIDER_OWN_KEYS_NOT_ALLOWED`.

## Related

- [Backup models](backup-models.md)
- [Call cost](../calls/call-cost.md)
