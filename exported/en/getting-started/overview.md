# Platform overview

AuraTeam is a platform for building AI agents that chat, call, use tools and remember. You configure an agent once and reach it over a REST API, a voice stream, or the Studio web app.

## The building blocks

- **Organization (org).** Your company's account. Users, API keys, settings and billing belong to the org. Orgs are created by your platform operator.
- **Workspace.** An isolated area inside an org, for example one per team, product or environment. Most resources (agents, knowledge bases, memory spaces, webhooks) live in one workspace. A resource with no workspace is *org-wide* and is shared with every workspace.
- **Users and roles.** People sign in with email and password. Each user has one role: `owner`, `admin` or `member`.
- **API keys.** Keys for your servers. A key is either org-wide or pinned to one workspace. See [Authentication](authentication.md).
- **Agent.** An AI assistant with instructions, a model, and the tools, skills, knowledge and memory you attach. One agent can serve chat and voice.
- **Session.** One conversation with an agent. Messages in the same session share history.
- **Run.** One answer from the agent: the model call, the tools it used, the tokens and the cost.

## What you can build

| Area | What it gives you | Start here |
|---|---|---|
| Chat agents | Instructions, models, backup models, JSON output | [Configure an agent](../agents/configure-an-agent.md) |
| Capabilities | Tools, MCP servers, skills, knowledge bases, memory, sandboxes | [Tools](../agents/tools.md) |
| Voice | Phone and browser calls on four engines, styles, custom voices | [Voice overview](../voice/overview.md) |
| Calls | Call records, cost, recordings, analysis, webhooks | [Calls API](../calls/calls-api.md) |
| Quality | Automated agent tests with checks and run comparison | [Agent tests](../testing/agent-tests.md) |
| Automation | Workflows, MCP server access, blueprints | [Workflows](../more/workflows.md) |

## How isolation works

- A workspace API key can only see and change its own workspace, plus read org-wide resources.
- Asking for a resource in another workspace returns `404`, as if it did not exist.
- A resource you attach to an agent (a tool, knowledge base, memory space, style) must be in the agent's workspace or be org-wide.

## Next steps

1. [Authenticate](authentication.md) and get an API key.
2. Follow the [Quickstart](quickstart.md) to create an agent and send it a message.
3. Read [API conventions](api-conventions.md) to understand responses and errors.
