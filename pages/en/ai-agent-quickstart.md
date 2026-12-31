# AI agent quickstart

Everything an AI agent or a developer needs to install the AuraTeam SDK and make a first call. Each step is a
command or a few lines you can run as they are. Read the other pages only when a step points to them.

- **TypeScript SDK:** `@aurateam.ai/sdk` on npm (Node 20.3 or newer). Use this one.
- **Python SDK:** cannot be installed yet (`aurateam-sdk` is not published), so do not add it as a dependency. From
  Python, call the REST API over HTTP.
- **REST API:** `https://api.aurateam.ai`, every route under `/v1`. The machine-readable spec is
  [https://platform.aurateam.ai/openapi.json](https://platform.aurateam.ai/openapi.json) (public routes only).

## 1. Install

```bash
npm install @aurateam.ai/sdk
```

## 2. Get an API key

A person creates the key once; an agent then reads it from the environment.

1. Sign in to the AuraTeam Studio and pick the company you work in. A **company admin** creates the key (or your
   platform operator gives you one).
2. Open **Settings → API keys** and create a key:
   - **Who can use this key:** **One workspace**. This is the key for building and running agents.
   - **Role:** **Member**. It is enough for every step on this page.
3. Under scopes, switch **Full access** off (a company admin cannot grant it) and pick `workspaces:read`,
   `agents:read`, `agents:write` and `agents:run`. A call that needs a scope the key lacks answers
   `403 INSUFFICIENT_SCOPE` and the message names the scope.

   An **organization** key is for managing the organization only: every call on this page answers
   `403 TENANT_GOVERNS_ONLY`. A **company** key works only where your platform operator has switched company keys on.
   Studio offers the roles Member and Admin. A key that must also archive agents needs the role `builder`, and such a
   key is made through the API (`POST /v1/api-keys` with `"role": "builder"`).
4. Copy the key (it starts with `at_`). **It is shown once.** Store it in a secret manager and export it:

```bash
export AURATEAM_API_KEY="at_..."
# Optional: the API address. The default is https://api.aurateam.ai
# export AURATEAM_BASE_URL="https://api.aurateam.ai"
```

Never put a key in client-side code, a repository or a prompt.

## 3. First call: list agents

```typescript
import { AuraTeam } from "@aurateam.ai/sdk";

const aurateam = new AuraTeam(); // reads AURATEAM_API_KEY (and AURATEAM_BASE_URL)

const agents = await aurateam.agents.list({ limit: 20 }); // needs the agents:read scope
for (const agent of agents.data) console.log(agent.id, agent.name);
```

Save it as `first-call.mjs` and run `node first-call.mjs`. A `401` means the key is missing or wrong. A `403` with
`INSUFFICIENT_SCOPE` means the key lacks a scope; `TENANT_GOVERNS_ONLY` means you used an organization key.

## 4. Send a message to an agent

Add this to the same file. It uses your first active agent, and creates one when you have none (the case in a new
account).

```typescript
let agent = agents.data.find((a) => a.status === "active");
if (!agent) {
  const workspaces = await aurateam.workspaces.list(); // needs the workspaces:read scope
  agent = await aurateam.agents.create({
    name: "Support agent",
    workspace_id: workspaces.data[0].id,
    config: { instructions: "Answer briefly." },
  }); // needs the agents:write scope
}

const reply = await aurateam.agents.messages.send(agent.id, {
  message: "Hello! What can you do?",
}); // needs the agents:run scope
console.log(reply.content);
```

The [TypeScript guide's quickstart](sdk/typescript.md#quickstart) shows the full create, talk, list and archive flow.

## Errors

Every HTTP error throws a subclass of `APIStatusError` with `status`, `code` (a string such as `RESOURCE_NOT_FOUND`),
`message`, `fields`, `requestId` and `retryAfter`.

```typescript
import { NotFoundError, PermissionDeniedError, RateLimitError } from "@aurateam.ai/sdk";

try {
  await aurateam.agents.get("agt_does_not_exist");
} catch (err) {
  if (err instanceof NotFoundError) console.log("not found", err.code);
  else if (err instanceof PermissionDeniedError) console.log("missing scope:", err.message);
  else if (err instanceof RateLimitError) console.log("retry in", err.retryAfter, "seconds");
  else throw err;
}
```

| Class | Status |
|---|---|
| `BadRequestError` | 400 |
| `AuthenticationError` | 401 |
| `PermissionDeniedError` | 403 |
| `NotFoundError` | 404 (another organization's resource is also a 404) |
| `ConflictError` | 409 |
| `GoneError` | 410 |
| `PayloadTooLargeError` | 413 |
| `UnprocessableEntityError` | 422 (`err.fields` lists the invalid fields) |
| `FailedDependencyError` | 424 |
| `RateLimitError` | 429 |
| `InternalServerError` | 5xx |

A request that never got an answer throws `APIConnectionError`; a timeout throws `APITimeoutError`.

## Retries

The client retries by itself, at most `maxRetries` times (default 2), with exponential backoff, or exactly the
`Retry-After` the API sends. If `Retry-After` is longer than 60 seconds it throws instead, and `err.retryAfter` says
how long to wait.

- GET, PUT and DELETE are retried on network failures, timeouts and 408, 429, 502, 503, 504.
- POST and PATCH are retried only when the request certainly had no effect (a failure to connect, or a `429` with
  `Retry-After`). A POST is never sent twice after a timeout.
- A POST route that is marked idempotent (accepts an `Idempotency-Key`) is retried like a GET. None is marked that way
  yet, so treat every POST as sent at most once and add your own idempotency where it matters.

```typescript
const patient = new AuraTeam({ maxRetries: 4, timeout: 120_000 });
const once = aurateam.withOptions({ maxRetries: 0 }); // a copy with other settings
```

## Pagination

List calls return a `Page`. `page.data` is this page; `for await` walks every page with the same filters.

```typescript
const page = await aurateam.agents.list({ limit: 50 });
for await (const agent of page) console.log(agent.name); // every agent, page after page
```

`limit` is 1 to 1,000 and `page` starts at 1; a value outside that is a `422`. Cursor lists pass the cursor on for you.

## Where to go next

- [SDK guide](sdk/index.md) and the [TypeScript guide](sdk/typescript.md): client options, auth per route, end
  users, raw responses.
- [Authentication and access](getting-started/authentication.md): user tokens, API keys, scopes, roles.
- [API conventions](getting-started/api-conventions.md): the response envelope, error codes, paging.
- [OpenAPI spec](https://platform.aurateam.ai/openapi.json): every public route, request and response schema.
- [llms.txt](https://platform.aurateam.ai/llms.txt) lists every page as raw Markdown;
  [llms-full.txt](https://platform.aurateam.ai/llms-full.txt) is all English docs in one file.
