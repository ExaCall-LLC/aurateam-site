# Glossary

**Actor** — Who takes part in a conversation or a request and speaks: a person, an agent, an application (an API key), an automation (a trigger or a schedule), a workflow or an external party. An actor never holds rights; the *principal* does. A trigger's run speaks as the trigger.

**Agent** — An AI assistant with instructions, a model and attached capabilities. Serves chat and voice.

**API key** — A secret starting with `at_` that your servers use to call AuraTeam. A workspace, company, tenant-wide (governance only) or project key. See [Authentication](getting-started/authentication.md#which-credential-to-use).

**Approval** — A person's yes or no to a tool call that waits before it runs. See [Tool approvals](agents/tool-approvals.md).

**Audit log** — The record of who did what in your org. See [Audit log](more/audit-log.md).

**Background run** — A run that waits in a queue and runs on a worker, started by a schedule, a trigger or a message sent with `background: true`. It survives restarts and can be cancelled. See [Observability](more/observability.md#background-runs-and-cancelling).

**Backup model** — A model tried when the agent's own model fails. See [Backup models](agents/backup-models.md).

**Blueprint** — A reusable agent template ("Templates" in the Studio).

**Call record** — The stored result of a voice call: transcript, cost, recording, analysis.

**Check** — One condition an agent test must meet, such as "mentions the price" or "answers within 4 seconds".

**Check-in** — A short line the agent says when the call goes quiet ("Are you still there?").

**Company** — An optional level inside an org that groups workspaces, usually one per customer of yours. Every org has a default company. The org only governs; the work happens inside a company. See [Companies](more/companies.md).

**Company member** — A person who works in a company, with the role `admin`, `builder` or `member`. Company access comes only from a membership. See [Company members](more/company-members.md).

**Custom voice** — A voice designed for your org from a description. Each provider gets its own version.

**Dated version** — A webhook event format named by its date (such as `2026-12-01`), chosen per endpoint with `api_version`. See [Webhooks](calls/webhooks.md#event-formats-and-versions).

**Dead line** — A call where the caller has gone silent; the agent says goodbye and hangs up.

**Engine** — The voice technology that runs a call: Eleven Realtime, OpenAI Realtime, GPT-Live, Pipeline or Turn-based.

**Envelope** — The common JSON shape of every API response (`success`, `data`, `error`, `meta`, …).

**Event catalogue** — The list of event types, with their status (active, reserved, deprecated). See [Webhooks](calls/webhooks.md#the-event-catalogue).

**Event log** — Every event AuraTeam sent, kept for replay. See [Event log](more/event-log.md).

**Initiation webhook** — Your endpoint that AuraTeam asks for variables and overrides at the start of a call.

**Judged check** — A test check scored by an AI judge, such as `success` or `language`.

**Knowledge base** — A searchable collection of your documents.

**Memory space** — A store of facts that agents read and write across conversations.

**Mode 1 / Mode 2** — Two ways to connect calls: AuraTeam carries the audio (mode 1), or your own voice runtime carries it (mode 2).

**Opening** — What the agent says when a call starts.

**Org (organization)** — Your company's account in AuraTeam.

**Pause** — A run waiting for a person, for an approval or an uncertain effect. See [Tool approvals](agents/tool-approvals.md).

**Pipeline** — The voice engine that chains speech-to-text, your agent and text-to-speech.

**Principal** — Whose rights a call or a run uses: a person, an API key or the platform. It is never decided by who speaks (the *actor*): an agent working a task you gave it acts with your rights, not its own.

**Project** — A shared home for agent sessions: instructions, memories, secrets, files and knowledge. See [Projects](more/projects.md).

**Realisation** — The API's name for one provider's version of a custom voice.

**Request inspector** — Records the exact HTTP requests a run sent to its model, for debugging. See [Observability](more/observability.md).

**Run** — One answer from an agent, with its tokens, cost and tool calls.

**Sandbox** — An isolated computer an agent can use for shell, files, code and browsing.

**Scenario** — A scripted or simulated conversation used in agent tests.

**Schedule** — Starts an agent run at times set by a cron expression. See [Schedules](more/schedules.md).

**Scope** — What an API key may reach, such as `agents:read`. See [Scopes](getting-started/authentication.md#scopes).

**Session** — One conversation with an agent; messages in a session share history.

**Skill** — A written procedure the agent loads only when needed.

**Speaking style** — How an agent speaks on calls: dialect, vocabulary, tone, pronunciation.

**Stale version** — A custom voice version made from text that has since changed.

**Starter template** — A ready-made speaking style provided by the platform.

**Structured output** — Answers returned as JSON that follow your schema.

**Subscription** — When an event happens (or a time comes), start a run or run one operation. See
[Subscriptions](more/subscriptions.md).

**Superseded** — An approval that expired because the same person sent a newer message in the conversation.

**Take** — An alternative version of a custom voice, kept next to the one in use.

**Tool instance** — A configured copy of a catalog tool with your credentials.

**Trace** — A run's span tree: the agent run, its model calls and tool calls, with timings. See [Observability](more/observability.md).

**Trigger** — An address another system calls, with a signed request, to start an agent run. See [Inbound triggers](more/triggers.md).

**Uncertain effect** — A tool call that may or may not have happened because its server was lost mid-call; an owner or admin decides. See [Tool approvals](agents/tool-approvals.md#uncertain-effects).

**Version (`ETag`)** — The number a project, doc or memory carries so two people cannot overwrite each other's changes. See [API conventions](getting-started/api-conventions.md#safe-concurrent-edits).

**Workspace** — An isolated area inside an org. Most resources belong to one workspace.
