# Settings: platform, organization and agent

Settings come from three places:

1. **Platform settings.** Defaults and limits chosen by your platform operator: the default model, voice defaults, prices, rate limits. You cannot see or change them, but you feel them as "the default" throughout these docs.
2. **Organization settings.** A small set your org can read, and partly change, at `/v1/settings`.
3. **Agent configuration.** Everything in an agent's `config`. Where an agent field is empty, the platform default applies.

There is no general rule that "org overrides platform for everything". Each setting has its own chain:

| What | Order (first one set wins) |
|---|---|
| Model | agent `model_id` → platform default model |
| Backup models | agent `backup_models` → platform default list |
| Time zone | agent `timezone` → company time zone → org `preferences.timezone` → platform default |

| Missing variable handling | agent `variables_unknown` → platform default (`empty`) |
| Voice behaviour | agent `config.voice.*` → platform voice defaults (numbers are kept within platform limits) |
| Per-call voice options | call or initiation webhook → agent → platform |

(The date and time an agent sees in its prompt follow the platform's default time zone, `conversations.default_timezone`, not the server's.)

## Organization settings

```bash
# AURATEAM_ORG_KEY: a tenant-wide key (see Authentication)
curl "$AURATEAM_BASE_URL/v1/settings" -H "Authorization: Bearer $AURATEAM_ORG_KEY"
```

Each item shows `category`, `key`, `value`, `default`, `is_default`, `can_view`, `can_edit` and a `description`. A secret value is never returned: `value` is `****` when one is stored and `null` when not, and sending `****` back keeps the stored secret. `GET /v1/settings/{category}` filters by category; `GET /v1/settings/{category}/{key}` reads one.

Reading needs a key with `org:read`: use a tenant-wide key. Changing needs a **tenant-wide key** (`org:admin`, role `admin`) or a signed-in owner or admin: a workspace key or company key gets `403`. Change one (if `can_edit` is true for your role):

```bash
curl -X PATCH "$AURATEAM_BASE_URL/v1/settings/preferences/timezone" \
  -H "Authorization: Bearer $AURATEAM_ORG_KEY" -H "Content-Type: application/json" \
  -d '{"value": "Asia/Riyadh"}'
```

Values are type-checked (`422` on a mismatch). Settings cannot be created or deleted.

### Settings that take effect today

| Setting | Who can change it | Effect |
|---|---|---|
| `preferences.timezone` | admin | Default time zone for agents in the org (IANA name). |
| `preferences.language` | admin | Default language (`ar` or `en`) of your organization and its companies. |
| `webhooks.notify_admins` | admin | Tell owners and admins in their Studio inbox when a webhook endpoint keeps failing. |
| `transcriptions.*` | platform operator | Your limits and options for [transcriptions](more/transcriptions.md). |
| `providers.key_source` | admin | `managed`, `own` or `mixed` (new organizations start on `mixed`). See [Models and providers](agents/models-and-providers.md#bring-your-own-provider-key). |
| `providers.own_keys_allowed` | platform operator | Allows your org to add its own provider keys (on for new organizations). |
| `providers.allow_aurateam_backup` | admin | Lets AuraTeam's account serve a model your own key also serves (billed to you). Off by default. See [Model routing](agents/model-routing.md#aurateam-as-a-backup). |
| `providers.aurateam_models_allowed` | platform operator | Which AuraTeam models your org may use. Empty = all. See [Models and providers](agents/models-and-providers.md#which-models-you-may-use-and-show). |
| `providers.model_lists` | admin | Which models each provider shows to your agents. Empty = all. A provider with a list only runs the ids it lists. |
| `providers.custom_model_ids_allowed` | admin | Whether a provider with no list takes model ids typed by hand (default on). |
| `features.sandbox_enabled` | platform operator | Turns on [sandboxes](agents/sandboxes.md). |
| `tools.egress_policy`, `tools.egress_allow_hosts`, `tools.egress_allow_cidrs` | platform operator | Which addresses tools, [website sources](agents/websites.md) and your own model providers' server addresses may reach. |
| `guardrails.defaults` | admin | [Guardrails](agents/guardrails.md) for agents that set none of their own. |
| `providers.company_own_types` | admin | Which provider types your companies may connect with their own key. |
| `voice.outbound_guards` | owner | An upper bound over your companies' outbound call limits. |
| `voice.stream_playout` | owner | Audio buffers on your stream calls. |
| `auth.password_login` | owner | Password sign-in on or off. See [Turning passwords off](getting-started/authentication.md#turning-passwords-off). |
| `voice.max_concurrent_calls_per_org` | platform operator | Your [calls at once](limits.md#calls-at-once). |
| `events.retention_days` | admin | How long the [event log](more/event-log.md) keeps your events. `0` = the platform's value (30 days); it can only shorten it. |
| `limits.message_rate_limit_per_minute` | platform operator | Your org's agent message limit per minute. Empty = the platform's value (60). |
| `approvals.default_mode`, `approvals.expire_minutes`, `approvals.voice_policy` | admin | Defaults for [tool approvals](agents/tool-approvals.md) when an attachment does not set its own. |

Some other keys in the list are only recorded and do not change behaviour yet; their `description` or `ui.help` says so where they are, otherwise ask your platform operator.

### Showing a setting in Arabic

Each listed setting has a `ui` object for building a screen: `label`, `help`, `group`, `empty_means` (and for tables `item_fields`, for choices `options`) in English, with the category's `category_label` and `category_help`. The same text in Arabic is in `ui.i18n.ar`: `label`, `help`, `group`, `empty_means`, `category_label`, `category_help`, and `item_fields` and `options` as `{name or value: text}`, `unit` (the word after the number: seconds, tokens, ...) and `options_from`, the choices a setting reads from another setting, as `{value: {label, note}}`. Show `ui.i18n.ar` when the screen is Arabic; every registered setting has it. A setting that is not registered has no `ui` at all. The platform's own settings list (admin) has the same shape.

## Agent configuration

Most of what you control lives on the agent. What a new message does while an approval is waiting is a platform setting, not an agent setting (see
[Tool approvals](agents/tool-approvals.md#expiry-and-new-messages)). See [Configure an agent](agents/configure-an-agent.md) and the voice pages, which list each field with its platform default.
