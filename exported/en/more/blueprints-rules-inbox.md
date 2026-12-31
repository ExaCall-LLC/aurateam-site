# Blueprints, rules and inbox

## Blueprints

A blueprint is a reusable agent template (shown as **Templates** in the Studio).

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/blueprints" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"agent_slug": "support-agent", "name": "Support agent", "config": {"instructions": "You are a helpful support agent."}, "visibility": "private"}'
```

Create an agent from it:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/blueprints/$BLUEPRINT_ID/instantiate" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"name": "Support agent (KSA)", "workspace_id": "'"$WORKSPACE_ID"'", "overrides": {"instructions": "You are a helpful support agent for Saudi customers."}}'
```

- The blueprint's `config` is copied into the new agent; each top-level key in `overrides` replaces the copied one.
- Later changes to the blueprint do not update agents already created from it.
- `POST /v1/agents` with `blueprint_id` does the same.
- `visibility` is `private` (the default): only your organization sees the blueprint. `public` blueprints are visible to every organization and are published by the platform only; sending `"visibility": "public"` on create or update returns `403`. You can still edit a public blueprint your organization already has, or set it back to `private`.
- `secret__*` variable defaults are copied only from your organization's own private blueprints. A copy of a public or system blueprint gets those defaults empty; set your own values on the new agent.

- A private blueprint of your default company can also be the **template of a new customer**: one request makes the
  company, its workspace, an agent from the template and the company's key
  ([Activate a customer in one request](companies.md#activate-a-customer-in-one-request)).

## Rules

Rules are policies your agents must follow, such as "Never promise a refund before checking the order". They are added to the agent's context automatically, highest `priority` first.

They apply in chat and on [voice calls](../voice/overview.md#business-rules-on-calls); a changed rule applies from the next run or call.

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/rules" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"title": "Refund promises", "body": "Never promise a refund before checking the order status.", "effective_from": "2026-12-01T00:00:00Z", "priority": 10}'
```

- Leave out `workspace_id` for a rule of the whole company (the whole organization, if it has no other companies).
  A policy for every company is a **tenant rule**: `POST /v1/tenant-rules` with `title`, `body` and `effective_from`
  (and `mandatory`), sent by an owner or admin of the organization with a tenant-wide key; `GET` lists them.
- `mandatory: true` (default `false`; owners and admins only) makes a rule that is never cut by a size limit and that
  a lower level cannot override or switch off.
- `PATCH /v1/rules/{rule_id}` creates a new version (`body`, `scope`, `effective_to`, `priority`); the title cannot change. `GET /v1/rules/{rule_id}/versions` shows the history.
- Every rule that applies is added, mandatory ones first, unless a size limit is set, so keep rules short and use `priority` for the most important ones.
- An agent can be set to follow only the mandatory rules (`config.settings.rules`: `mandatory_only`), for an agent that judges others instead of serving customers. See [Configure an agent](../agents/configure-an-agent.md#settings).

## Inbox

Each agent has an inbox: a queue of tasks for it, such as "Call back customer 4412".

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID/inbox" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"title": "Follow up on order 77", "instruction": "Check the delivery status and summarise it."}'
```

- Items move from `pending` to `picked_up` to `completed`, or to `dismissed` (`PATCH` with `status` and `result`). Other moves return `400 INVALID_TRANSITION`. A task whose run failed shows `failed`.
- `GET …/inbox/{item_id}/events` shows the item's history.
- Item fields also include `run_id` (the run working on it), `error` (why it failed), `parent_item_id` and `depth`
  (when another agent handed it on) and `assignee_user_id` (a question for a person, below).

### Agents that work on their tasks

Two switches, both needed: the platform setting `inbox.run_tasks` is the **master switch** (off by default; while it is
off no task runs anywhere, whatever an agent says), and `config.settings.inbox_run_tasks` turns it on for one agent.
With both on, every task put in that agent's inbox runs at once as a [background run](observability.md#background-runs-and-cancelling)
of that agent:

- A task created with an API key runs only when the key may start agent runs (`agents:run`, as sending a message
  needs); with `inbox:write` alone it stays `pending`.
- An agent's run lists (`my_tasks`) and completes (`complete_task`) only tasks created for whom that run acts for: a
  run for a trigger, an end user or a key never sees a person's tasks. A task's own run completes only that task.
- `GET /v1/inbox` and `PATCH /v1/inbox/{item_id}` are a person's own questions and notices (a notice, `kind: "notice"`, is only dismissed; see [webhooks](../calls/webhooks.md)), from every workspace of the company they work in. Reading your inbox is enough to answer or dismiss your own items: a company member with `inbox:read` only can do it. Another person's items are "not found", and
  an API key or a call for an end user has none.
- One run hands on at most `inbox.max_delegations_per_run` tasks (5).

- The task shows `picked_up` and its `run_id`. Its run acts for whoever created the task, in the task's workspace.
- When the run ends, the task shows `completed` with the agent's answer as `result`, or `failed` with `error`. A run
  that pauses for an approval leaves the task `picked_up` until it goes on; if the approval expires, the task shows
  `failed`.
- It survives restarts and deploys like any background run, and is cancelled with `POST /v1/runs/{run_id}/cancel`.
- Each task is a run and costs what a run costs.
- The run's conversation is titled with the task. In the Studio it appears in the agent's Sessions list under the
  task's title, and opens with "Working on inbox task: <title>", which links to the task. Through the API, the
  session's `title` and `task` (`id`, `title`) say the same. Conversations of tasks that ran before this change keep
  no title.

Without the setting, the inbox is a queue for your own processes and for people in the Studio, as before.

### Agents that delegate and ask

Turn on `config.settings.inbox_tools` for an agent to give it four tools:

| Tool | What it does |
|---|---|
| `delegate_task` | Hands a task to another agent **of the same workspace** (an agent of another workspace or organization is "not found"; never itself). It runs at once if that agent works on its tasks. A task can be handed on at most `inbox.max_delegation_depth` times (3), whoever started the run. A run started with an API key (also for an end user) hands tasks on only while its key exists, has not expired, is not limited to a project, and is the organization's key or a key of this workspace; a trigger's run only in its trigger's workspace. A run a schedule, trigger or subscription makes as itself hands tasks on until the key it was started with is revoked or its project is deleted, also when the automation was edited since; if whoever set a schedule or trigger up is limited to a project, its runs (also their creator's own) hand tasks only to agents of that project; a pause or switch-off by a person does not affect a run already going. The agent is told whether the task started: an agent that does not work on its tasks gets it in its inbox, where it does not start by itself. |
| `my_tasks` | Lists the agent's own tasks in this workspace (at most `inbox.my_tasks_limit`). |
| `complete_task` | Completes one of its own tasks with a result. |
| `ask_human` | Puts a question in the Inbox of the person the run works for. Runs started with an API key, for an end user or by a trigger have no person to ask. |

A delegated task never runs with more rights than the run that delegated it: it acts for the same person or key.
Voice calls never get these tools.

### Questions for you

```bash
curl "$AURATEAM_BASE_URL/v1/inbox" -H "Authorization: Bearer $TOKEN"            # questions agents asked you
curl -X PATCH "$AURATEAM_BASE_URL/v1/inbox/$ITEM_ID" -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" -d '{"status": "completed", "result": "Yes, refund it"}'
```

Only the person a question is for sees and answers it (anyone else gets `404`). `status` may be `completed` (with your
answer in `result`) or `dismissed`.
