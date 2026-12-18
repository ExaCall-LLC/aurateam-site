# Python guide

The named Python client: `AuraTeam` (sync) and `AsyncAuraTeam` (async), in the package `aurateam_sdk`. Start with
the [quickstart](quickstart.md). Every method name follows one naming scheme (`area.resource.verb`); the user docs explain what each
call does. A generated per-method reference comes later; until then, each method's docstring names its route, its
auth and its scope.

## The client

```python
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
  `docs/openapi.json` shows which: a typed route names its `data` schema.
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
  session = aurateam.agents.realtime.sessions.create(agent_id, provider="openai_live")
  answer = aurateam.agents.realtime.live.start(agent_id, sdp=offer_sdp, auth=session.client_secret)
  ```

- Voice gateway routes (`aurateam.voice.sessions.*`) need a key that holds the `voice_gateway` scope by name.
  `all:all` is not enough.

- **Realtime voice routing.** `aurateam.voice.sessions.create` takes optional `failed_source` and `failed_session_id`, and
  its answer has `routing` (`source`, `price_per_minute`, `budget_seconds`). If your gateway cannot open the engine with
  the credentials it got, ask again for the next source (the failed session is ended and its slot released):

  ```python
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
raw = aurateam.with_raw_response.runs.approvals.answer(run_id, decisions=[{"tool_call_id": "c1", "approved": True}])
if raw.status == 202:
    print("queued on a worker:", raw.data["status"])
```

## Async

`AsyncAuraTeam` takes the same options. Its methods are coroutines, and its pages iterate with `async for`:

```python
import asyncio

from aurateam_sdk import AsyncAuraTeam


async def main() -> None:
    async with AsyncAuraTeam() as aurateam:
        agents = await aurateam.agents.list(limit=20)
        async for agent in agents:
            print(agent.name)


asyncio.run(main())
```

## Voice addresses: phone numbers and SIP addresses

Every agent has a SIP address (`agent.sip_uri`, for example `sip:support@sip.aurateam.ai`, once the platform's <!-- leak-scan: ok -->
`voice.sip_domain` is set). `aurateam.voice.addresses` manages them and the phone numbers routed to agents. The
call webhook of your phone gateway is `voice.telephony.calls.answer` (normally the gateway calls it, not your code).

```python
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
trunk = aurateam.voice.trunks.get(trunk_id)
print(trunk.connection.transport, trunk.connection.port, trunk.connection.encrypted)  # tls 5061 True
```

## Not in the client yet

These are coming in later releases:
- **Streaming:** `agents.messages.stream` and the other stream twins, and `agents.voice.turns.create`. Until then,
  use the 0.x modules or plain HTTP for server-sent events.
- **Helpers:** the voice WebSocket (`agents.voice.connect`), the voice tool relays, `files.download` (fetching the
  bytes behind `get_download_url`) and the second step of `projects.files.create_upload_url`.
- **Typed results:** result models instead of dicts.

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
