# The Studio

The Studio is AuraTeam's web app. It lets product and operations people build, test and watch agents without writing code. Everything you do in the Studio uses the same API described in these docs.

## Signing in

Sign in with your AuraTeam email and password, or with **Sign in with single sign-on** when your organization uses it
(see [Single sign-on](authentication.md#single-sign-on)). With single sign-on, the **context switcher** in the sidebar
picks where you act: your organization, or one of its companies you belong to. Then pick the workspace you want to work
in from the workspace switcher; lists then show that workspace's items plus shared ones.

When your organization has turned passwords off, the password form refuses every password (as if it were wrong, so it
never confirms one): use the single sign-on button. Signing out of the Studio also ends its single sign-on session.

## What you can do

| Section | Use it to |
|---|---|
| Home | See an overview of your workspace. |
| Agents | Create agents, chat with them, and edit their settings, voice and tests. |
| Voice test | Talk to an agent from your browser. |
| Calls | Read call transcripts, play recordings, and see analysis and cost. |
| Speaking styles | Create styles from starter templates and review template updates. |
| Voices | Design custom voices and manage their versions and takes. |
| Workflows | Build, run and delete workflows. |
| Projects | Shared homes for agent sessions: instructions, memories, secrets, hired agents, a **Metadata** card, a **Files** tab (folders, upload, versions) and a **Knowledge** tab. Edits made by someone else meanwhile show a "changed by someone else" notice with Reload and Overwrite. |
| Schedules | Start agent runs on a cron schedule; run one now. See [Schedules](../more/schedules.md). |
| Triggers | Let other systems start agent runs with signed requests. See [Inbound triggers](../more/triggers.md). |
| Templates | Manage blueprints (agent templates). |
| Inbox | Review tasks queued for agents. |
| Runs | Inspect every agent run: tokens, cost, latency and tools. A paused run shows why it waits; owners and admins decide [uncertain effects](../agents/tool-approvals.md#uncertain-effects) there. |
| Providers | Add your own model provider (OpenAI, Anthropic, your own OpenAI-compatible server and more) when your organization may use its own keys. See [Your own model providers](#your-own-model-providers). |
| Tools, Skills | Configure tools and MCP servers; write skills. |
| Knowledge | Manage knowledge bases and uploaded files. |
| Memory | Browse and edit memory spaces and entries. |
| Settings → API keys | Owners and admins: create keys with a scope picker, see each key's scopes, revoke keys. See [Scopes](authentication.md#scopes). |
| Settings → Audit log | Owners and admins: who did what, with filters. See [Audit log](../more/audit-log.md). |
| Settings → Event log | Replay the workspace's events; owners and admins set how long they are kept. See [Event log](../more/event-log.md). |

## Your own model providers

By default your agents use AuraTeam's models and keys. If your organization may use its own keys, an owner or admin can
connect a model provider of its own in the Studio, so that agents call it with your key and the provider bills you
directly. Other members see the **Providers** page but cannot add or change providers.

1. Open **Providers** and choose **Add model provider**. The dialog is titled **Add a model provider**.
2. Choose the **Type**: **OpenAI-compatible server (your own address)**, **OpenAI**, **Anthropic**, **Google Gemini**,
   **OpenRouter**, **DeepSeek**, **xAI (Grok)**, **Together AI**, **Fireworks AI** or **DeepInfra**.
3. Enter a **Name** (a label for your team) and the **API key**.
4. For the OpenAI-compatible server, also enter the **Server address**, for example `https://llm.example.com/v1`.
   Other types use the provider's own address and have no such field.
5. Choose **Add provider**.

The API key is write-only: it is stored encrypted and never shown again, neither in the Studio nor through the API.
The Server address must be `https`. A private or local address is refused unless your platform operator's [egress policy](../settings.md) allows it.

To change a provider, open **Edit model provider**. There you can rename it, turn it off with the **On** switch, or
enter a new API key; leave the key blank to keep the saved one. Deleting a provider warns you that agents using its
models stop working until you choose another model for them.

Only one active own provider per type is used: the oldest. If you add a second active provider of the same type, the
Studio warns you that it is not used while the first stays on.

### When the Providers page shows a note

Two organization settings decide whether your own providers are used (see [Settings](../settings.md)):

| Setting | Who sets it | Meaning |
|---|---|---|
| `providers.own_keys_allowed` | Your platform operator | Lets your organization add its own provider keys. On for new organizations. While it is off, adding one fails with `403 PROVIDER_OWN_KEYS_NOT_ALLOWED`, and the page asks you to ask AuraTeam to allow own provider keys. |
| `providers.key_source` | An org admin | Whose keys your calls use: `managed` (AuraTeam's only), `own` (yours only) or `mixed` (both; where a new organization starts). On `mixed`, AuraTeam serves every provider type you have no key of, and a key you add is used at once for its type. While it is `managed`, providers you add are not used, and the page asks you to switch the key source to Own or Mixed. |

Adding a provider does not change `key_source` by itself (on `mixed` it needs no change). An admin changes `providers.key_source` through the API for
now ([Settings](../settings.md)); a Studio screen for it is planned.

### Using the model in an agent

In the new-agent dialog or in the agent's settings, choose **A model from my own provider…**. If you have more than
one provider, choose the **Provider**; then enter the **Model name**: the name your server knows the model by, for
example `medgemma-27b` (no spaces). The agent's model then becomes `<provider type>/<model name>`; with `key_source`
`own`, `aurateam/…` models are not available, and with `mixed` the prefix decides. See
[Models and providers](../agents/models-and-providers.md#bring-your-own-provider-key) for the API and the errors.

## What is API-only today

These tasks are not in the Studio yet; use the API:

- Users and roles: [Authentication](authentication.md#users)
- Organization settings, including `providers.key_source`: [Settings](../settings.md)

An agent's webhooks can be managed on the agent's page in the Studio, including the event picker (built from the event catalogue) and "Upgrade event format"; the full webhook API is in [Webhooks](../calls/webhooks.md).
