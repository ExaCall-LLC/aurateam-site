# TypeScript guide

The named TypeScript client: `new AuraTeam({...})` from `@aurateam.ai/sdk`. It covers every public operation, with
errors, retries and pages handled for you. Method names follow the same naming scheme in camelCase:
`aurateam.agents.knowledgeBases.attach(...)`. The user docs explain what each call does. A generated per-method
reference comes later; until then, each method's doc comment names its route, its auth and its scope.

> **Check your version.** npm has 0.6.0, which does not have everything on this page. Sections marked **needs a release
> after 0.6.0** do not compile with it, and `aurateam.raw` does not know their routes or fields either. Until that
> release, call the route with plain `fetch`: the `aura` helper [below the quickstart](#until-the-release-plain-fetch).

## Install

Install it from npm (Node 20.3 or newer):

```bash
npm install @aurateam.ai/sdk
```

The package was called `@qapps/aurateam-sdk` up to 0.4.11 (the raw client); the named client starts at
`@aurateam.ai/sdk` 0.5.0.

## Quickstart

This is the SDK's quickstart example. It is run against a real API on every change to `main`, every night and on
demand.

**Use a workspace key or a company key** with role `builder` and the scopes `workspaces:read`, `agents:read`,
`agents:write` and `agents:run`. A `member` key cannot do the last step (archiving the agent), and a tenant-wide key
answers `403 TENANT_GOVERNS_ONLY`.

```typescript
// AuraTeam TypeScript SDK quickstart: create an agent, talk to it, list agents, handle an error, archive the agent.
// Run it with AURATEAM_API_KEY (a workspace or company key: role builder; scopes
// workspaces:read, agents:read, agents:write, agents:run) and, for a local API, AURATEAM_BASE_URL. AURATEAM_MODEL_ID picks
// the agent's model (optional).
import { AuraTeam, NotFoundError } from "@aurateam.ai/sdk";

async function main(): Promise<void> {
  const aurateam = new AuraTeam(); // reads AURATEAM_API_KEY and AURATEAM_BASE_URL

  // Agents live in a workspace: use the org's first one.
  const workspaces = await aurateam.workspaces.list({ limit: 1 });
  const workspace = workspaces.data[0]!;

  const agent = await aurateam.agents.create({
    name: "Quickstart assistant",
    workspace_id: workspace.id,
    config: {
      instructions: "You are a friendly assistant. Answer in one sentence.",
      model_id: process.env.AURATEAM_MODEL_ID ?? null,
    },
  });
  console.log("created agent", agent.id);

  const reply = await aurateam.agents.messages.send(agent.id, { message: "Hello! What can you do?" });
  console.log("agent says:", reply.content);

  // Lists come back a page at a time; `for await` walks every page.
  const names: string[] = [];
  for await (const a of await aurateam.agents.list({ limit: 20 })) names.push(a.name);
  console.log("agents in the org:", names.length);

  // Errors are exceptions with the API's status, code and request id.
  try {
    await aurateam.agents.get("agt_does_not_exist");
  } catch (err) {
    if (!(err instanceof NotFoundError)) throw err;
    console.log("not found:", err.status, err.code);
  }

  await aurateam.agents.delete(agent.id); // archives the agent
  console.log("archived agent", agent.id);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
```

You see something like:

```text
created agent 3f6c...
agent says: Hello! I can answer questions about ...
agents in the org: 4
not found: 404 RESOURCE_NOT_FOUND
archived agent 3f6c...
```

## Until the release: plain `fetch`

`aura` calls any route and returns the envelope's `data`; the notes on this page use it.

```ts
async function aura(method: string, path: string, body?: unknown) {
  const res = await fetch(`${process.env.AURATEAM_BASE_URL}${path}`, {
    method,
    headers: { Authorization: `Bearer ${process.env.AURATEAM_API_KEY}`, "Content-Type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  const envelope = await res.json();
  if (!envelope.success) throw new Error(`${res.status} ${envelope.error?.code}: ${envelope.error?.message}`);
  return envelope.data;
}
```

## The client

```typescript
import { AuraTeam } from "@aurateam.ai/sdk";

const aurateam = new AuraTeam({
  apiKey: "at_...", // default: AURATEAM_API_KEY (Node)
  baseUrl: "https://...", // default: AURATEAM_BASE_URL (Node), else https://api.aurateam.ai
  endUser: "customer-123", // optional: your id for the person using your app
  timeout: 60_000, // milliseconds, per request
  maxRetries: 2,
});
```

- **Arguments.** Path parameters come first, in path order. Body and query fields go in one `params` object, spelled
  as the API spells them (`workspace_id`), and typed from the API's schema. Fields that have a server default are
  optional. Per-call options come last.
- **Leaving fields out.** A field you leave out (or set to `undefined`) is not sent. A body field set to `null` is
  sent as `null`; a query parameter set to `null` is left out.
- **Results** are the envelope's `data` as plain JSON (`agent.id`). Typed result models come later.
- **Copies.** `aurateam.withOptions({ endUser: "customer-456", maxRetries: 0 })` returns a copy that shares the fetch
  and middleware. Passing `apiKey` to a copy also replaces the parent's auth hook; `auth: null` drops the hook (the
  key is used); `auth: () => ...` sets another one.

Per-call options (the last argument of every method):

| Option | What it does |
|---|---|
| `auth: "..."` | Use this credential for this call: another key, a user token, or a ticket |
| `headers: {...}` | Add headers (for example your own `X-Request-ID`) |
| `timeout: 10_000` | Override the timeout (ms) |
| `maxRetries: 0` | Override the retries |
| `signal` | An `AbortSignal` to cancel the call |

### Auth hook, custom fetch and middleware

```typescript
import { AuraTeam, type Middleware } from "@aurateam.ai/sdk";

const logRequests: Middleware = {
  onRequest({ request }) {
    console.log(request.method, request.url);
    return request;
  },
};

const aurateam = new AuraTeam({
  baseUrl: process.env.AURATEAM_BASE_URL,
  auth: async () => getSessionToken(), // runs on every request; wins over apiKey
  fetch: (request) => fetch(request), // your own fetch (agents, proxies, test doubles)
  middleware: [logRequests], // openapi-fetch middleware
});

declare function getSessionToken(): Promise<string>;
```

The auth hook, the custom fetch and the middleware apply to every named call and to `aurateam.raw`.

### The raw client

`aurateam.raw` is the typed openapi-fetch client (openapi-fetch 0.17.0, pinned) for any route. It returns
`{ data, error, response }` with the whole envelope:

```typescript
const { data, error } = await aurateam.raw.GET("/v1/agents", { params: { query: { limit: 20 } } });
```

- **Same setup as the named calls.** Raw calls send the client's credential (the auth hook's token, else the API key)
  and end user, unless the call sets those headers itself. They run the same fetch and middleware.
- **Every route gets the credential.** Unlike the named methods, raw calls send the key or token to public routes
  too (`/health`, `/v1/auth/token`), as 0.4 did. Pass your own `Authorization` header to override it.
- **What they don't do.** Raw calls never follow redirects, and they don't retry or throw error classes.
- **Copies.** Each `withOptions` copy has its own `raw` with its own credential.
- **Types.** `PublicPaths` types the public routes; `paths` (all routes, admin included) is kept for 0.x code and is
  deprecated.

## Peer sessions and messages

Sessions of different agents in one project see each other and exchange messages (user guide:
[peer messaging](../more/peer-messaging.md)). A session is named by its token, sent as the `X-AuraTeam-Peer` header:

```typescript
const mine = await aurateam.projects.sessions.register("alpha", { label: "Codex laptop", app: "codex", role: "builder" });
const asMe = { headers: { "X-AuraTeam-Peer": mine.session } };

await aurateam.projects.messages.send("alpha", { to: "chief-sa", text: "Build is green", idempotency_key: "b-42" }, asMe);
const inbox = await aurateam.projects.inbox.get("alpha", { wait: 30 }, asMe); // long-poll; peek: true marks nothing, newer_than: id waits for newer mail
for (const m of inbox.messages) console.log(m.block); // the server-built, escaped block
await aurateam.projects.inbox.ack("alpha", { ids: inbox.messages.map((m) => m.id), outcome: "done" }, asMe);
```

Name your app's conversation to get one session per conversation, and end it when it closes:

```typescript
const same = await aurateam.projects.sessions.register("alpha", { label: "Codex laptop", app: "codex", app_session_id: "01a23c8e" });
await aurateam.projects.sessions.delete("alpha", {}, { headers: { "X-AuraTeam-Peer": same.session } });
await aurateam.projects.sessions.list("alpha", { include_ended: true }); // the default leaves out ended and long-silent ones
```

`projects.roles.save` / `list` / `delete` manage roles (owner/admin), `projects.sessions.list` shows who is online, and
`projects.messaging.save("alpha", { accept_from: [otherProjectId] })` lets another project of the same workspace write
here (owner/admin), its project key included. Cross-workspace mail is parked. **Changed:** a send that is not accepted
now answers 404 like an unknown address (it was 403 `MESSAGE_NOT_ACCEPTED`).

### A person's own inbox (signed in; no session token)

```typescript
// aurateam = new AuraTeam(...) with a person's sign-in token; API keys are refused (403)
await aurateam.me.messages.send({ project: "alpha", to: "builder", text: "Please rebase on main" });
const box = await aurateam.me.inbox.get(); // undone mail across your projects; { peek: true } marks nothing seen
await aurateam.me.messages.send({ project: "alpha", text: "thanks", reply_to: box.messages[0].id }); // no `to`: answers that agent
await aurateam.me.inbox.ack({ ids: box.messages.map((m) => m.id), outcome: "done" });
await aurateam.me.messages.list({ project: "alpha" }); // your conversations there, with text
```

`me.inbox.get` returns up to 200 messages and `next`; pass it back as `newer_than` for the next page. Agents address a person as `person:<user id>`, or `reply_to` a person's message with no `to`. `to` is now optional in
`projects.messages.send` (only for such a reply, otherwise `422`): not a breaking change.

## Errors

Every HTTP error throws a subclass of `APIStatusError`, carrying the AuraTeam error envelope:

```typescript
import { ConflictError, NotFoundError, PermissionDeniedError, UnprocessableEntityError } from "@aurateam.ai/sdk";

try {
  await aurateam.projects.memories.save("my-project", "deploy-rules", { body: "...", expected_version: 3 });
} catch (err) {
  if (err instanceof ConflictError) {
    // 409 VERSION_CONFLICT: the current version is in err.data
  } else if (err instanceof UnprocessableEntityError) {
    console.log(err.fields); // { body: ["is required"] }
  } else if (err instanceof PermissionDeniedError) {
    console.log(err.code, err.message); // INSUFFICIENT_SCOPE names the scope
  } else if (!(err instanceof NotFoundError)) {
    throw err;
  }
}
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

- **Fields.** Each error has `status`, `code` (the API's error code, a string), `message`, `fields`, `data`,
  `requestId`, `retryAfter` (seconds), `headers` and `body`.
- **No answer.** A request that never got an answer throws `APIConnectionError`; a timeout throws `APITimeoutError`.
- **Redirects.** The API never redirects. A 3xx (from a proxy or a wrong `baseUrl`) is not followed: it throws
  `APIStatusError`.

## Retries

The client retries at most `maxRetries` times (default 2). It waits with exponential backoff, or for exactly
`Retry-After` when the API sends that header. If `Retry-After` asks for more than 60 seconds, the client doesn't
wait: it throws, and `err.retryAfter` says how long to wait.

| Method | Retried on |
|---|---|
| GET, PUT, DELETE | Network failures and timeouts, and 408, 429, 502, 503 or 504 |
| POST, PATCH | Only when the request certainly had no effect: a failure to connect (refused, DNS), or `429 RATE_LIMIT_EXCEEDED` with `Retry-After` |
| Any, per route | The codes in the route's `retry_on`, for example `503 SANDBOX_STARTING` on `sandboxes.connection.get` |

A POST is never sent twice after a timeout or a dropped connection, because the first one may have worked.

## Pages

A list that pages resolves to a `Page`:

```typescript
const page = await aurateam.agents.list({ limit: 50, status: "active" });
page.data; // this page's items
page.meta; // the envelope's pagination block
page.hasNext;
for await (const agent of page) console.log(agent.name); // walks every page, same filters and limit
```

- **Page-numbered lists** (`page`/`limit`) have `page.hasTotal` set to true, and `page.total` counts the whole list.
- **Cursor lists** pass the previous page's `next_cursor` on for you. Audit and requests use the parameter `cursor`;
  events use `after`. Their `hasTotal` is false.
- **Cursor loops.** If the API hands back a cursor the walk has already used, iterating throws `PaginationError`
  rather than looping forever.
- **Moving by hand.** `await page.nextPage()` gets the next page; `for await (const p of page.iterPages())` yields
  each page.
- **Lists that don't page** resolve to a plain array.
- **Bounds.** Every list takes `page` from 1 to 1,000,000 and `limit` from 1 to 1,000; a value outside that
  answers `422 VALIDATION_ERROR` (field `query.page` or `query.limit`) instead of reaching the database. Many lists have
  a smaller page size of their own (a route's maximum or a setting) and still apply it.

## Auth per route

- Most routes take the client's key, the auth hook's token, or the call's `auth`.
- A few routes take no credential, for example `aurateam.health.get()` and `aurateam.auth.tokens.create(...)`. The
  client sends neither the key nor the hook's token there.
- **Ticket routes** take a short-lived ticket that another call minted, and never the key or the hook's token:

  ```typescript
  const session = await aurateam.agents.realtime.sessions.create(agentId, { provider: "openai_live" });
  if (!session.client_secret) throw new Error("no ticket for this session");
  const answer = await aurateam.agents.realtime.live.start(agentId, { sdp: offerSdp }, { auth: session.client_secret });
  ```

- Voice gateway routes (`aurateam.voice.sessions.*`) need a key that holds the `voice_gateway` scope by name.
  `all:all` is not enough.

- **Call actions** (needs a release after 0.6.0; `GET /v1/voice/call-actions/capabilities`). `aurateam.voice.callActions.capabilities.get()` returns what the platform allows an agent to do on a call (number and SIP transfer prefixes and hosts, extension and queue transfers on or off, keypad and sound limits); any company member may read it.
- **Agent list** (in 0.6.0 `list` takes `sort`, but not `tags` or `has_errors`; `activity`, `me.preferences`, and `workspace_id` and `expected_updated_at` on `update` need a later release). `aurateam.agents.list({ tags, has_errors, sort: "last_active_at" })` takes the server-side filters; `aurateam.agents.activity.list({ agent_ids })` returns last activity, runs, calls and errors over the activity window (7 days by default) for a page of agents; `aurateam.me.preferences.get/save/delete(key)` keeps a person's saved views (a key is not a person: `403`); `aurateam.agents.update(id, { workspace_id })` moves an agent inside its company. **No lost updates:** `aurateam.agents.update(id, { description, expected_updated_at: agent.updated_at })` saves only if the agent has not changed since you read it; otherwise it throws the `409 AGENT_CHANGED` error and the current agent is in the error's `data.agent` (reload, reapply, retry); the check covers the agent row only (not its attachments, sandbox or memory settings). Changing `status` needs the owner, admin or builder role (`403` for a member).
- **Voice catalog.** The voice catalog (`GET /v1/voice/catalog`) carries, for every engine under `providers`, `provider_types`, `languages`, `arabic_note`, `price_per_minute` (null when the engine is billed by tokens or by stages) and `billing`.

- **Arabic text from the API.** Every API error has a stable `error.code`; `error.params` (the values of the message, by name) and `error.i18n.ar` (the message in Arabic) and, for a 422, `error.field_errors` (each field error with its `type`, `params` and `i18n.ar`) come with it when the message has a template, and a setting's `ui.i18n.ar` carries its label, help and group in Arabic. Read them from the thrown `APIStatusError`'s `body`: `(err.body as any).error.params` and `.error.i18n?.ar`; `err.code` and the English `message` are unchanged. The codes are listed in [Error codes](../more/error-codes.md).

- **Realtime voice routing** (needs a release after 0.6.0; `POST /v1/voice/sessions`). `aurateam.voice.sessions.create` takes optional `failed_source` and `failed_session_id`, and
  its answer has `routing` (`source`, `price_per_minute`, `budget_seconds`). If your gateway cannot open the engine with
  the credentials it got, ask again for the next source (the failed session is ended and its slot released):

  ```ts
  // NEEDS AN SDK RELEASE AFTER 0.6.0: this does not work with @aurateam.ai/sdk 0.6.0, the version on npm.
  const first = await aurateam.voice.sessions.create({ agent_id: agentId, engine: "openai_realtime" });
  // ... the gateway could not connect with first.credentials ...
  const second = await aurateam.voice.sessions.create({
    agent_id: agentId, engine: "openai_realtime",
    failed_source: first.routing?.source, failed_session_id: first.session_id,
  }); // 503 VOICE_NO_SOURCE_LEFT when no source is left
  ```

## End users

`endUser` is your own id for the person using your app. The client sends it as `X-AuraTeam-End-User` and checks it
first: 1–255 printable ASCII characters after trimming. Encode non-ASCII ids, for example as a hash.

## Raw responses

`aurateam.withRawResponse` returns the same client, but every method resolves to a `RawResponse`, lists included (the
first page's). A `RawResponse` carries `status`, `headers`, `body` (the whole envelope), `data`, `meta`,
`pagination`, `requestId` and `response`. The methods' declared return types stay those of the normal client, so cast:

```typescript
import type { RawResponse } from "@aurateam.ai/sdk";

const raw = (await aurateam.withRawResponse.runs.approvals.answer(runId, {
  decisions: [{ tool_call_id: "c1", approved: true }],
})) as RawResponse;
if (raw.status === 202) console.log("queued on a worker:", raw.data.status);
```

## Voice addresses: phone numbers and SIP addresses

> **Needs a release after 0.6.0.** `agent.sip_uri`, `voice.addresses`, `voice.trunks`, `voice.transferTargets`, `voice.outboundCalls`,
> `voice.doNotCall` and `companies.callerIds` (this section and its subsections) are not in 0.6.0. The routes are under
> `/v1/voice/addresses`, `/v1/voice/trunks`, `/v1/voice/transfer-targets`, `/v1/voice/outbound-calls`,
> `/v1/voice/do-not-call` and `/v1/companies/{company_id}/caller-ids`. For example:
> `aura("POST", "/v1/voice/outbound-calls", { agent_id: agentId, to: "+966 50 123 4567", idempotency_key: "order-7781" })`.

Every agent has a SIP address (`agent.sip_uri`, for example `sip:support@sip.aurateam.ai`, once the platform's <!-- leak-scan: ok -->
`voice.sip_domain` is set). `aurateam.voice.addresses` manages them and the phone numbers routed to agents. The call
webhook of your phone gateway is `voice.telephony.calls.answer` (normally the gateway calls it, not your code).

```ts
// NEEDS AN SDK RELEASE AFTER 0.6.0: this does not work with @aurateam.ai/sdk 0.6.0, the version on npm.
const agent = await aurateam.agents.get(agentId);
console.log(agent.sip_uri); // sip:support-desk@sip.aurateam.ai, or null while no SIP domain is set  // leak-scan: ok

// Change the agent's address
for await (const address of await aurateam.voice.addresses.list({ agent_id: agentId, kind: "sip" })) {
  await aurateam.voice.addresses.update(address.id, { value: "support", enabled: true }); // calls are off until enabled
}

// Route a phone number to the agent (409 VOICE_ADDRESS_TAKEN when the address isn't available)
await aurateam.voice.addresses.create({ kind: "number", value: "+966 11 510 2635", agent_id: agentId, label: "Riyadh support", enabled: true });
```

### SIP trunks: the port to enter

A trunk's `connection` has the SIP domain, `transport` and `port` for the phone system. The port depends on the
transport (the router listens on a separate port for each, for example TLS on 5061, TCP and UDP on 5060): use
`connection.port`, never a fixed 5060. `connection.encrypted` is `true` only for `tls`.

```ts
// NEEDS AN SDK RELEASE AFTER 0.6.0: this does not work with @aurateam.ai/sdk 0.6.0, the version on npm.
const trunk = await aurateam.voice.trunks.get(trunkId);
console.log(trunk.connection.transport, trunk.connection.port, trunk.connection.encrypted); // tls 5061 true
```

### Transfer targets

A company's named transfer targets are data; agents use them by name (`config.voice.transfer.use_company_targets`).

```ts
// NEEDS AN SDK RELEASE AFTER 0.6.0: this does not work with @aurateam.ai/sdk 0.6.0, the version on npm.
await aurateam.voice.transferTargets.create({ name: "Billing", kind: "queue", destination: "billing", when: "invoice questions" });
for await (const target of await aurateam.voice.transferTargets.list()) console.log(target.name, target.kind, target.enabled);
```

### Outbound calls

```ts
// NEEDS AN SDK RELEASE AFTER 0.6.0: this does not work with @aurateam.ai/sdk 0.6.0, the version on npm.
const call = await aurateam.voice.outboundCalls.create({
  agent_id: agentId, to: "+966 50 123 4567", caller_id: "+966 11 555 0000",
  variables: { customer_name: "Sara" }, idempotency_key: "order-7781",
});
console.log(call.status); // dialling; then answered / completed, or not_answered / busy / failed
await aurateam.voice.outboundCalls.cancel(call.id);
await aurateam.voice.doNotCall.add({ numbers: ["+966 50 111 2222"], reason: "asked us to stop" });
```

A longest length for one call, in seconds from the answer (at least 30): the agent says goodbye and hangs up inside it.
`call.max_call_seconds` is what applies.

```ts
// NEEDS AN SDK RELEASE AFTER 0.6.0: this does not work with @aurateam.ai/sdk 0.6.0, the version on npm.
await aurateam.voice.outboundCalls.create({
  agent_id: agentId, to: "+966 50 123 4567", max_call_seconds: 180, idempotency_key: "order-7783",
});
```

The called person's own [Organizer](../agents/organizer.md) on this one call (needs `inbox:read` and `inbox:write`):

```ts
// NEEDS AN SDK RELEASE AFTER 0.6.0: this does not work with @aurateam.ai/sdk 0.6.0, the version on npm.
await aurateam.voice.outboundCalls.create({
  agent_id: agentId, to: "+966 50 123 4567", called_person_organizer: true, idempotency_key: "brief-42",
});
```

Ask first, without dialling (the same body, plus `at` for a later time):

```ts
// NEEDS AN SDK RELEASE AFTER 0.6.0: this does not work with @aurateam.ai/sdk 0.6.0, the version on npm.
const answer = await aurateam.voice.outboundCalls.check({
  agent_id: agentId, to: "+966 50 123 4567", at: "2027-06-24T23:30:00+03:00",
});
if (!answer.allowed_now) {
  for (const problem of answer.problems) console.log(problem.code, problem.severity, problem.message);
}
```

The caller ID must be one the organization registered for the company (`aurateam.companies.callerIds.create(companyId, { number })`,
organization admin). Refusals carry a stable `code` (`OUTBOUND_CALLER_ID_NOT_ALLOWED`, `OUTBOUND_DESTINATION_REFUSED`,
`OUTBOUND_OUTSIDE_HOURS`, `OUTBOUND_DO_NOT_CALL`, `OUTBOUND_CONCURRENCY_LIMIT`, ...).

**Starting limits for all your companies.** An organization owner or administrator, signed in (not an API key), sets
them once. With `merge: true` only what you name changes and `null` removes a starting value; without it `value`
replaces them all (`merge` also needs a release after 0.6.0: `PATCH /v1/settings/voice/outbound_starting_limits`).
The check answers `limits`, each with the `value` that applies and its `source`; for these `source`
is `default` and `organization_default` is true:

```ts
// NEEDS AN SDK RELEASE AFTER 0.6.0: this does not work with @aurateam.ai/sdk 0.6.0, the version on npm.
await aurateam.settings.update("voice", "outbound_starting_limits", { value: { max_per_minute: 4, max_concurrent: 2 }, merge: true });
const { limits } = await aurateam.voice.outboundCalls.check({ agent_id: agentId, to: "+966 50 123 4567" });
```

## Not in the client yet

These come in later releases:
- **Streaming:** `agents.messages.stream` and the other stream twins, and `agents.voice.turns.create`. Until then,
  use `aurateam.raw` (`parseAs: "stream"`) for server-sent events.
- **Helpers:** the voice WebSocket (`agents.voice.connect`), the voice tool relays, file downloads, and the second
  step of `files.createUploadUrl` (needs a release after 0.6.0) and `projects.files.createUploadUrl` (a plain `PUT` to
  the returned `url`).
- **Typed results** for the routes that still return plain JSON.

## The 0.x client

- `createAuraTeamClient({...})` and its raw calls (`client.GET("/v1/…")`) keep compiling and working; a test keeps a
  file of 0.4 calls compiling.
- `createAuraTeamClient` is deprecated: `new AuraTeam({...})` does the same, and `aurateam.raw` is the same kind of
  client.
- The operation ids are the method names since 0.5.0 (`operations["agents_messages_send"]`). The 0.x ids
  (`operations["send_message_v1_agents__agent_id__messages_post"]`) and the 3 renamed multipart body schemas
  (`components["schemas"]["Body_upload_file_v1_files_post"]`) stay as deprecated aliases of the same types.
  - They are in `api.d.ts` itself, so 0.x code still compiles whether it imports the package root or
    `@aurateam.ai/sdk/dist/api`.
  - `paths` is unchanged.
- The raw calls stay permanently. The deprecated names stay for all of 1.x: at least 180 days after 1.0.

## A browser call on a chosen version or the draft

> **Needs a release after 0.6.0.** 0.6.0 has no `version` here. Send it to `POST /v1/agents/{agent_id}/voice/stream-ticket` or
> `POST /v1/agents/{agent_id}/tests/runs` yourself.

```ts
// NEEDS AN SDK RELEASE AFTER 0.6.0: this does not work with @aurateam.ai/sdk 0.6.0, the version on npm.
const ticket = await aurateam.agents.voice.tickets.create(agentId, { version: "draft" }); // or a version number
if (ticket.version !== "draft") throw new Error("the choice was not taken: do not open the call");
```

An agent test run takes the same choice; without `agent_version` in the answer the run is on `live`:

```ts
// NEEDS AN SDK RELEASE AFTER 0.6.0: this does not work with @aurateam.ai/sdk 0.6.0, the version on npm.
const run = await aurateam.agents.tests.runs.create(agentId, { tags: ["smoke"], version: "draft" });
if (run.agent_version !== "draft") throw new Error("the run is on live, not on the draft");
```

The call is a real call (tools act, webhooks fire, it is billed). It needs `agents:test`. See the user guide on agent
versions.

## An agent's Organizer

> **Needs a release after 0.6.0.** `agents.organizer` is not in 0.6.0. The routes are under `/v1/agents/{agent_id}/organizer/`
> (`topics`, `tasks`, `tasks/{task_id}/history`, `tasks/{task_id}/actions`, `notes`).

With the agent setting `organizer` on, `aurateam.agents.organizer` reads and changes your own topics, tasks, actions and
notes with that agent ([guide](../agents/organizer.md)).

```ts
// NEEDS AN SDK RELEASE AFTER 0.6.0: this does not work with @aurateam.ai/sdk 0.6.0, the version on npm.
const topic = await aurateam.agents.organizer.topics.create(agentId, { title: "Launch", workspace_id: ws });
const task = await aurateam.agents.organizer.tasks.create(agentId, { title: "Publish the page", topic_id: topic.id, workspace_id: ws });
await aurateam.agents.organizer.tasks.history.create(agentId, task.id, { note: "Draft is ready", workspace_id: ws });
await aurateam.agents.organizer.tasks.actions.create(agentId, task.id, { kind: "wake", note: "Check the page", in_minutes: 60, workspace_id: ws });
const full = await aurateam.agents.organizer.tasks.get(agentId, task.id, { workspace_id: ws }); // with history and actions
await aurateam.agents.organizer.tasks.update(agentId, task.id, { status: "done", workspace_id: ws });
```
