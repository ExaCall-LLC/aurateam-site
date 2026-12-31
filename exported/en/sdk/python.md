# Python guide

The named Python client: `AuraTeam` (sync) and `AsyncAuraTeam` (async), in the package `aurateam_sdk`. Start with
the [quickstart](quickstart.md). Every method name follows one naming scheme (`area.resource.verb`); the user docs explain what each
call does. A generated per-method reference comes later; until then, each method's docstring names its route, its
auth and its scope.

> **Python: the SDK cannot be installed yet** (`aurateam_sdk` is not published), so do not add it as a dependency.
> Today, call the REST API over HTTP from Python, for example
> `httpx.get(f"{base_url}/v1/workspaces", headers={"Authorization": f"Bearer {api_key}"}).json()["data"]`
> (`base_url` is `https://api.aurateam.ai` unless you were given another). The Python SDK examples show what the
> client will look like once it is published. The npm package `@aurateam.ai/sdk` can be installed today.

## The client

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
from aurateam_sdk import AuraTeam

aurateam = AuraTeam(
    api_key="at_...",              # default: AURATEAM_API_KEY
    base_url="https://...",        # default: AURATEAM_BASE_URL, else https://api.aurateam.ai
    end_user="customer-123",       # optional: your id for the person using your app
    timeout=60,                    # seconds, per request
    max_retries=2,
)
```

- Methods mirror the names: `aurateam.agents.create(...)`, `aurateam.agents.messages.send(agent_id, ...)`,
  `aurateam.projects.memories.save(project, name, ...)`.
- Path parameters come first and may be passed by position or by name. Every other field is a keyword argument.
- A field you leave out is not sent. A body field you pass as `None` is sent as `null`; a query parameter set to
  `None` is left out.
- A route whose response is typed returns a model: use attributes, for example `agent.id`, `company.name`. A route
  not typed yet still returns the envelope's `data` as a plain dict or list, for example `reply["content"]`.
  The
  [OpenAPI spec](https://aurateam.ai/openapi.json) shows which: a typed route names its `data` schema.
- `aurateam.with_options(end_user="customer-456", max_retries=0)` returns a copy that shares the connection pool.
- `with AuraTeam() as aurateam:` closes the pool at the end. You can also call `aurateam.close()`.
- Pass `http_client=httpx.Client(...)` to use your own proxies or transport.

Every method also takes these per-call options:

| Option | What it does |
|---|---|
| `auth="..."` | Use this credential for this call: another key, a user token, or a ticket |
| `extra_headers={...}` | Add headers (for example your own `X-Request-ID`) |
| `timeout=10` | Override the timeout |
| `max_retries=0` | Override the retries |

## Peer sessions and messages

Sessions of different agents in one project see each other and exchange messages (user guide:
[peer messaging](../more/peer-messaging.md)). A session is named by its token, which you send as the `X-AuraTeam-Peer` header:

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
mine = aurateam.projects.sessions.register("alpha", label="Codex · laptop", app="codex", role="builder")
as_me = {"X-AuraTeam-Peer": mine.session}

aurateam.projects.messages.send("alpha", to="chief-sa", text="Build is green", idempotency_key="b-42", extra_headers=as_me)
inbox = aurateam.projects.inbox.get("alpha", wait=30, extra_headers=as_me)   # long-poll; peek=True marks nothing, newer_than=<id> waits for newer mail
for message in inbox.messages:
    print(message.block)                                                           # the server-built, escaped block
aurateam.projects.inbox.ack("alpha", ids=[m.id for m in inbox.messages], outcome="done", extra_headers=as_me)
```

Name your app's conversation to get one session per conversation, and end it when it closes:

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
same = aurateam.projects.sessions.register("alpha", label="Codex · laptop", app="codex", app_session_id="01a23c8e")
aurateam.projects.sessions.delete("alpha", extra_headers={"X-AuraTeam-Peer": same.session})
aurateam.projects.sessions.list("alpha", include_ended=True)   # the default leaves out ended and long-silent ones
```

`projects.roles.save` / `list` / `delete` manage roles (owner/admin), `projects.sessions.list` shows who is online, and
`projects.messaging.save("alpha", accept_from=[other_project_id])` lets another project of the same workspace write
here (owner/admin), its project key included. Cross-workspace mail is parked. **Changed:** a send that is not accepted
now answers 404 like an unknown address (it was 403 `MESSAGE_NOT_ACCEPTED`).

### A person's own inbox (signed in; no session token)

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
# aurateam = AuraTeam(...) with a person's sign-in token; API keys are refused (403)
aurateam.me.messages.send(project="alpha", to="builder", text="Please rebase on main")
box = aurateam.me.inbox.get()                      # undone mail across your projects; peek=True marks nothing seen
aurateam.me.messages.send(project="alpha", text="thanks", reply_to=box.messages[0].id)   # no `to`: answers that agent
aurateam.me.inbox.ack(ids=[m.id for m in box.messages], outcome="done")
aurateam.me.messages.list(project="alpha")         # your conversations there, with text
```

`me.inbox.get` returns up to 200 messages and `next`; pass it back as `newer_than` for the next page. Agents address a person as `person:<user id>` (`projects.messages.send(..., to=...)`), or `reply_to` a person's message with no `to`.
`to` is now optional in `projects.messages.send`: it may be left out only for such a reply (otherwise `422`). Not a breaking change.

## Errors

Every HTTP error raises a subclass of `APIStatusError`. Each one carries the AuraTeam error envelope:

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
from aurateam_sdk import ConflictError, NotFoundError, PermissionDeniedError, UnprocessableEntityError

try:
    aurateam.projects.memories.save("my-project", "deploy-rules", body="...", expected_version=3)
except ConflictError as err:          # 409 VERSION_CONFLICT
    current = err.data["current_version"]
except UnprocessableEntityError as err:
    print(err.fields)                 # {"body": ["is required"]}
except PermissionDeniedError as err:  # 403 INSUFFICIENT_SCOPE: the message names the scope
    print(err.code, err.message)
except NotFoundError:
    ...
```

| Class | Status |
|---|---|
| `BadRequestError` | 400 |
| `AuthenticationError` | 401 |
| `PermissionDeniedError` | 403 |
| `NotFoundError` | 404. Another workspace's or org's resource is also a 404. |
| `ConflictError` | 409 |
| `GoneError` | 410 |
| `PayloadTooLargeError` | 413 |
| `UnprocessableEntityError` | 422 |
| `FailedDependencyError` | 424 |
| `RateLimitError` | 429 |
| `InternalServerError` | 5xx |
| `APIStatusError` | any other status, 3xx included |

- Every error has `.status`, `.code` (the API's error code, a string), `.message`, `.fields`, `.data`,
  `.request_id`, `.retry_after` (seconds) and `.body`.
- Quote `.request_id` when you report a problem.
- A request that never got an answer raises `APIConnectionError`, or `APITimeoutError` for a timeout.
- The API never redirects. A 3xx (from a proxy or a wrong `base_url`) is not followed: it raises `APIStatusError`.

## Retries

The client retries at most `max_retries` times (default 2). It waits with exponential backoff, or for exactly
`Retry-After` when the API sends that header. If `Retry-After` asks for more than 60 seconds, the client doesn't
wait: it raises, and `err.retry_after` says how long to wait.

| Method | Retried on |
|---|---|
| GET, PUT, DELETE | Connection failures and timeouts, and 408, 429, 502, 503 or 504 |
| POST, PATCH | Only when the request certainly had no effect: a failure to connect, or `429 RATE_LIMIT_EXCEEDED` with `Retry-After` (the rate limiter answers before the route runs) |
| Any, per route | The codes in the route's `retry_on`, for example `503 SANDBOX_STARTING` on `sandboxes.connection.get` |

A POST is never sent twice after a timeout, because the first one may have worked.

## Pages

A list that pages returns a `Page`:

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
page = aurateam.agents.list(limit=50, status="active")
page.data          # this page's items
page.meta          # the envelope's pagination block
page.has_next
for agent in page:  # walks every page, with the same filters and limit
    print(agent.name)
```

- Page-numbered lists (`page`/`limit`) have `page.has_total` set to True, and `page.total` counts the whole list.
- Cursor lists pass the previous page's `next_cursor` on for you. If the API ever hands back a cursor the walk has
  already used, iterating raises `PaginationError` rather than looping forever. Audit (`aurateam.audit.list`) and requests
  (`aurateam.requests.list`) use the parameter `cursor`; events (`aurateam.events.list`) use `after`. Their `has_total` is False.
- `page.next_page()` gets the next page and `page.iter_pages()` yields each page.
- Lists that don't page return a plain Python list.
- **Bounds.** Every list takes `page` from 1 to 1,000,000 and `limit` from 1 to 1,000; a value outside that
  answers `422 VALIDATION_ERROR` (field `query.page` or `query.limit`) instead of reaching the database. Many lists have
  a smaller page size of their own (a route's maximum or a setting) and still apply it.

## Auth per route

- Most routes take the client's key, or the call's `auth=`.
- A few routes take no credential, for example `aurateam.health.get()` and `aurateam.auth.tokens.create(...)`.
- **Ticket routes** take a short-lived ticket that another call minted, and never the API key:

  ```python
  # THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
  session = aurateam.agents.realtime.sessions.create(agent_id, provider="openai_live")
  answer = aurateam.agents.realtime.live.start(agent_id, sdp=offer_sdp, auth=session.client_secret)
  ```

- Voice gateway routes (`aurateam.voice.sessions.*`) need a key that holds the `voice_gateway` scope by name.
  `all:all` is not enough.

- **Call actions.** `aurateam.voice.call_actions.capabilities.get()` returns what the platform allows an agent to do on a call (number and SIP transfer prefixes and hosts, extension and queue transfers on or off, keypad and sound limits); any company member may read it.
- **Agent list.** `aurateam.agents.list(tags=..., has_errors=..., sort="last_active_at")` takes the server-side filters; `aurateam.agents.activity.list(agent_ids=[...])` returns last activity, runs, calls and errors over the activity window (7 days by default) for a page of agents; `aurateam.me.preferences.get/save/delete(key)` keeps a person's saved views (a key is not a person: `403`); `aurateam.agents.update(id, workspace_id=...)` moves an agent inside its company. **No lost updates:** `aurateam.agents.update(id, description=..., expected_updated_at=agent.updated_at)` saves only if the agent has not changed since you read it; otherwise the call raises the `409 AGENT_CHANGED` error and `error.data["agent"]` is the current agent (reload, reapply, retry); `expected_updated_at` takes the `updated_at` string or a `datetime`, and the check covers the agent row only (not its attachments, sandbox or memory settings). Changing `status` needs the owner, admin or builder role (`403` for a member).
- **Voice catalog.** The voice catalog (`GET /v1/voice/catalog`) carries, for every engine under `providers`, `provider_types`, `languages`, `arabic_note`, `price_per_minute` (null when the engine is billed by tokens or by stages) and `billing`.

- **Arabic text from the API.** Every API error has a stable `error.code`; `error.params` (the values of the message, by name) and `error.i18n.ar` (the message in Arabic) and, for a 422, `error.field_errors` (each field error with its `type`, `params` and `i18n.ar`) come with it when the message has a template, and a setting's `ui.i18n.ar` carries its label, help and group in Arabic. Read them from the error's `body`: `err.body["error"]["params"]` and `err.body["error"]["i18n"]["ar"]` on an `APIStatusError`; `err.code` and the English `message` are unchanged. The codes are listed in [Error codes](../more/error-codes.md).

- **Realtime voice routing.** `aurateam.voice.sessions.create` takes optional `failed_source` and `failed_session_id`, and
  its answer has `routing` (`source`, `price_per_minute`, `budget_seconds`). If your gateway cannot open the engine with
  the credentials it got, ask again for the next source (the failed session is ended and its slot released):

  ```python
  # THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
  first = aurateam.voice.sessions.create(agent_id=agent_id, engine="openai_realtime")
  # ... the gateway could not connect with first.credentials ...
  second = aurateam.voice.sessions.create(
      agent_id=agent_id, engine="openai_realtime",
      failed_source=first.routing.source, failed_session_id=first.session_id,
  )  # 503 VOICE_NO_SOURCE_LEFT when no source is left
  ```

## End users

`end_user` is your own id for the person using your app. The API records it on sessions and runs, and never resolves
it.

- The client sends it as `X-AuraTeam-End-User` and checks it first: 1–255 printable characters after trimming.
- The client also requires ASCII, because a non-ASCII header would reach the API garbled. Encode such ids, for
  example as a hash.

## Raw responses

`aurateam.with_raw_response` returns the same client, but every method returns a `RawResponse`. It carries
`.status`, `.headers`, `.body` (the whole envelope), `.data`, `.meta`, `.pagination` and `.request_id` (lists too:
you get the first page's `RawResponse`, not a `Page`). The methods' type hints still show the normal result type. Use it when
the status matters. For example, `runs.approvals.answer` answers 200 when a chat run continued and 202 when a
background run went back to a worker:

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
raw = aurateam.with_raw_response.runs.approvals.answer(run_id, decisions=[{"tool_call_id": "c1", "approved": True}])
if raw.status == 202:
    print("queued on a worker:", raw.data["status"])
```

## Async

`AsyncAuraTeam` takes the same options. Its methods are coroutines, and its pages iterate with `async for`:

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
import asyncio

from aurateam_sdk import AsyncAuraTeam


async def main() -> None:
    async with AsyncAuraTeam() as aurateam:
        agents = await aurateam.agents.list(limit=20)
        async for agent in agents:
            print(agent.name)


asyncio.run(main())
```

## A browser call on a chosen version or the draft

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
ticket = aurateam.agents.voice.tickets.create(agent_id, version="draft")  # or a version number
assert ticket.version == "draft"  # without it the choice was not taken: do not open the call
```

An agent test run takes the same choice; without `agent_version` in the answer the run is on `live`:

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
run = aurateam.agents.tests.runs.create(agent_id, tags=["smoke"], version="draft")
assert run.agent_version == "draft"
```

The call is a real call (tools act, webhooks fire, it is billed). It needs `agents:test`. See the user guide on agent
versions.

## Voice addresses: phone numbers and SIP addresses

Every agent has a SIP address (`agent.sip_uri`, for example `sip:support@sip.aurateam.ai`, once the platform's <!-- leak-scan: ok -->
`voice.sip_domain` is set). `aurateam.voice.addresses` manages them and the phone numbers routed to agents. The
call webhook of your phone gateway is `voice.telephony.calls.answer` (normally the gateway calls it, not your code).

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
agent = aurateam.agents.get(agent_id)
print(agent.sip_uri)  # sip:support-desk@sip.aurateam.ai, or None while no SIP domain is set  # leak-scan: ok

# Change the agent's address
for address in aurateam.voice.addresses.list(agent_id=agent_id, kind="sip"):
    aurateam.voice.addresses.update(address.id, value="support", enabled=True)  # calls are off until enabled

# Route a phone number to the agent (409 VOICE_ADDRESS_TAKEN when the address isn't available)
aurateam.voice.addresses.create(kind="number", value="+966 11 510 2635", agent_id=agent_id, label="Riyadh support", enabled=True)
```

### SIP trunks: the port to enter

A trunk's `connection` block has the SIP domain, `transport` and `port` to enter in the phone system. The port depends
on the transport: the router listens on a different port for each one (for example TLS on 5061, TCP and UDP on 5060),
so read `connection.port` and never assume 5060. `connection.encrypted` is `True` only for `tls`.

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
trunk = aurateam.voice.trunks.get(trunk_id)
print(trunk.connection.transport, trunk.connection.port, trunk.connection.encrypted)  # tls 5061 True
```

### Transfer targets

A company's named transfer targets are data; agents use them by name (`config.voice.transfer.use_company_targets`).

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
aurateam.voice.transfer_targets.create(name="Billing", kind="queue", destination="billing", when="invoice questions")
for target in aurateam.voice.transfer_targets.list():
    print(target.name, target.kind, target.enabled)  # the destination is only ever dialled by the phone network
```

### Outbound calls

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
call = aurateam.voice.outbound_calls.create(agent_id=agent_id, to="+966 50 123 4567", caller_id="+966 11 555 0000",
                                            variables={"customer_name": "Sara"}, idempotency_key="order-7781")
print(call.status)  # dialling; then answered / completed, or not_answered / busy / failed
aurateam.voice.outbound_calls.cancel(call.id)
aurateam.voice.do_not_call.add(numbers=["+966 50 111 2222"], reason="asked us to stop")
```

A longest length for one call, in seconds from the answer (at least 30): the agent says goodbye and hangs up inside it.
`call.max_call_seconds` is what applies.

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
call = aurateam.voice.outbound_calls.create(agent_id=agent_id, to="+966 50 123 4567", max_call_seconds=180,
                                            idempotency_key="order-7783")
```

The called person's own Organizer on this one call (needs `inbox:read` and `inbox:write`):

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
aurateam.voice.outbound_calls.create(agent_id=agent_id, to="+966 50 123 4567", called_person_organizer=True,
                                     idempotency_key="brief-42")
```

Ask first, without dialling (the same body, plus `at` for a later time):

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
answer = aurateam.voice.outbound_calls.check(agent_id=agent_id, to="+966 50 123 4567", at="2027-06-24T23:30:00+03:00")
if not answer.allowed_now:
    for problem in answer.problems:
        print(problem.code, problem.severity, problem.message)  # severity: blocks, waits or warns
```

The caller ID must be one the organization registered for the company (`aurateam.companies.caller_ids.create(company_id, number=...)`,
organization admin). Refusals are `APIStatusError`s with a stable `code` (`OUTBOUND_CALLER_ID_NOT_ALLOWED`, `OUTBOUND_DESTINATION_REFUSED`,
`OUTBOUND_OUTSIDE_HOURS`, `OUTBOUND_DO_NOT_CALL`, `OUTBOUND_CONCURRENCY_LIMIT`, ...).

**Starting limits for all your companies.** An organization owner or administrator, signed in (not an API key), sets
them once. With `merge=True` only what you name changes and `None` removes a starting value; without it `value`
replaces them all. The check answers `limits`, each with the `value` that applies and its `source`; for these `source`
is `default` and `organization_default` is true:

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
aurateam.settings.update("voice", "outbound_starting_limits", value={"max_per_minute": 4, "max_concurrent": 2}, merge=True)
limit = aurateam.voice.outbound_calls.check(agent_id=agent_id, to="+966 50 123 4567").limits["max_per_minute"]
```

## An agent's Organizer

With the agent setting `organizer` on, `aurateam.agents.organizer` reads and changes your own topics, tasks, actions and
notes with that agent ([guide](../agents/organizer.md)).

```python
# THE PYTHON SDK CANNOT BE INSTALLED YET (aurateam_sdk is not published): from Python, call the REST API.
topic = aurateam.agents.organizer.topics.create(agent_id, title="Launch", workspace_id=ws)
task = aurateam.agents.organizer.tasks.create(agent_id, title="Publish the page", topic_id=topic.id, workspace_id=ws)
aurateam.agents.organizer.tasks.history.create(agent_id, task.id, note="Draft is ready", workspace_id=ws)
aurateam.agents.organizer.tasks.actions.create(agent_id, task.id, kind="wake", note="Check the page", in_minutes=60, workspace_id=ws)
full = aurateam.agents.organizer.tasks.get(agent_id, task.id, workspace_id=ws)   # with history and actions
aurateam.agents.organizer.tasks.update(agent_id, task.id, status="done", workspace_id=ws)
```

## Not in the client yet

These are coming in later releases:
- **Streaming:** `agents.messages.stream` and the other stream twins, and `agents.voice.turns.create`. Until then,
  use the 0.x modules or plain HTTP for server-sent events.
- **Helpers:** the voice WebSocket (`agents.voice.connect`), the voice tool relays, `files.download` (fetching the
  bytes behind `get_download_url`) and the second step of `files.create_upload_url` and
  `projects.files.create_upload_url` (a plain `PUT` to the returned `url`).
- **Typed results** for the routes that still return dicts.

## The 0.x modules

Since 0.5.0 the operation ids are the method names (`agents_messages_send`), so the generated per-route modules
have new names. The 0.x paths keep working:

- **Per-route modules.** Every 0.x `aurateam_sdk.api.<area>.<module>` (all 369, admin included) is a shim.
  - It re-exports `sync`, `sync_detailed`, `asyncio` and `asyncio_detailed`, the same functions as before.
  - Importing it raises a `DeprecationWarning` that names the method to use instead, for example
    `aurateam.agents.messages.send(...)`.
- **Models, client and types.** `Client`, `AuthenticatedClient`, `aurateam_sdk.types` and every 0.x model module and
  class (all 485, `aurateam_sdk.models` and `aurateam_sdk.models.<module>`) still import, without a warning.
  - 416 are the same classes under the same names.
  - **69 names followed the operation id and changed with it**: the enums of query and path parameters, and the 3
    multipart bodies. Their 0.x module and class names are aliases of the renamed classes. For example
    `ListAgentsV1AgentsGetOrder` (module `list_agents_v1_agents_get_order`) is now `AgentsListOrder`, and
    `BodyUploadFileV1FilesPost` is now `BodyFilesUpload`.
- **Static typing.** These are real modules, so type checkers (mypy, pyright) see the 0.x paths.
- **Removal.** The shims go in 2.0, at least 180 days after 1.0. The full list of shims ships in the package (`legacy-modules.json`).
