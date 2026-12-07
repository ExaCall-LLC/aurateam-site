# The Studio

The Studio is AuraTeam's web app. It lets product and operations people build, test and watch agents without writing code. Everything you do in the Studio uses the same API described in these docs.

## Signing in

Sign in with your AuraTeam email and password, or with **Sign in with single sign-on** when your organization uses it
(see [Single sign-on](authentication.md#single-sign-on)). With single sign-on, the **context switcher** in the sidebar
picks where you act: your organization, or one of its companies you belong to. Then pick the workspace you want to work
in from the workspace switcher; lists then show that workspace's items plus org-wide ones.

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
| Tools, Skills | Configure tools and MCP servers; write skills. |
| Knowledge | Manage knowledge bases and uploaded files. |
| Memory | Browse and edit memory spaces and entries. |
| Settings → API keys | Owners and admins: create keys with a scope picker, see each key's scopes, revoke keys. See [Scopes](authentication.md#scopes). |
| Settings → Audit log | Owners and admins: who did what, with filters. See [Audit log](../more/audit-log.md). |
| Settings → Event log | Replay the workspace's events; owners and admins set how long they are kept. See [Event log](../more/event-log.md). |

## What is API-only today

These tasks are not in the Studio yet; use the API:

- Users and roles: [Authentication](authentication.md#users)
- Organization settings and your own provider keys: [Settings](../settings.md), [Models and providers](../agents/models-and-providers.md)

An agent's webhooks can be managed on the agent's page in the Studio, including the event picker (built from the event catalogue) and "Upgrade event format"; the full webhook API is in [Webhooks](../calls/webhooks.md).
