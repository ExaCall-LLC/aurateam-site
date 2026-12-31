# Troubleshooting

Always note the `meta.request_id` (or the `X-Request-ID` header) of a failing request. It lets support find the exact request.

## Authentication and access

| Symptom | Likely cause | Fix |
|---|---|---|
| `401 INVALID_CREDENTIALS` "Missing Authorization header" | No `Authorization: Bearer …` header. | Add the header. There is no `X-API-Key` header. |
| `401` "API key expired" | The key's `expires_at` has passed. | Create a new key. |
| `401` after about an hour with a user token | User tokens expire (one hour by default). | Request a new token. |
| `403 FORBIDDEN` "A workspace API key can only act in its own workspace" | A workspace key named another workspace. | Use that workspace's key. |
| `403` `TENANT_GOVERNS_ONLY` | A tenant-wide key, or a signed-in person with no company named, called a work route. | Use a workspace key, or name a company in `X-AuraTeam-Context`. See [Which credential to use](getting-started/authentication.md#which-credential-to-use). |
| `403` `INSUFFICIENT_SCOPE` when creating a key, naming `all:all` | A signed-in company admin, or a tenant-wide key, cannot grant `all:all` (also the default). | List the scopes in `scopes`. |
| `422` `INVALID_SCOPES` when creating a key | The key would be tenant-wide, which holds governance scopes only. | Add `workspace_id`. |
| `404` for something you know exists | It is in another workspace than your key's. | Check `workspace_id`; another workspace's items look like they do not exist. |
| `403` `INSUFFICIENT_SCOPE` with an API key | The key lacks the scope the route needs; the message names it. | Create a key that names that scope. See [Scopes](getting-started/authentication.md#scopes). |
| `403` on voice with an API key | The key lacks `voice:write`. | Use a key with `voice:write` or `voice:*`. |
| `403` on `/v1/voice/sessions` | Mode 2 needs the `voice_gateway` scope; `all:all` is refused. | The key needs `scopes: ["voice_gateway"]`. A signed-in company admin cannot grant it: use a key that holds `all:all`, or ask your platform operator. |
| `403` `ORGANIZATION_CLOSED` | Your platform operator closed the organization. | Ask the operator. After a reopening, revoked API keys and devices stay revoked: create new keys and enrol the devices again. |

## Agents and messages

| Symptom | Likely cause | Fix |
|---|---|---|
| Instructions, memory spaces or other settings vanished after an update | `PATCH` replaces the whole `config`. | Read the agent, edit, and send the full `config`. See [Configure an agent](agents/configure-an-agent.md#updating-an-agent). |
| `400 AGENT_PAUSED` | The agent's `status` is `paused`. | Set `status` to `active`. |
| `409 TOOL_LOAD_FAILED` | An attached tool could not load (missing credential, provider down). | Probe the tool instance (`POST /v1/tool-instances/{instance_id}/probe`); fix or detach it. |
| `402 CREDIT_EXHAUSTED` | Your organization's AuraTeam credit is used up. | Top it up, or use your own provider key. See [Credit](more/credit.md). |
| `424 AGENT_RUN_FAILED` | The model failed. | Add [backup models](agents/backup-models.md); check the model id. |
| `400 MODEL_NOT_FOUND` | The model id is wrong or not available to your org. | Pick an id from `GET /v1/models`. |
| `422 MODEL_NOT_ALLOWED` | The agent's model is outside your org's model lists (the platform's list for your org, or your own `providers.model_lists`), or typed ids are off. | Pick a model from `GET /v1/models`; see [Models and providers](agents/models-and-providers.md#which-models-you-may-use-and-show). |
| A backup model never seems to answer | Its id is misspelled; unknown backups are skipped silently. | Compare each id with `GET /v1/models`. |
| `content` is a string although you set `output_schema` | The model did not return valid JSON for that run. | Check `content_type`; simplify the schema; describe the fields in the instructions. |
| Stream returned `200` but no answer | The run failed after the stream started, or could not start (the stream is empty). | Read the `error` event. If there is none, send the message with `"stream": false` to see the error code. |
| `429 RATE_LIMIT_EXCEEDED` | Over the org's message limit (60 per minute by default; your operator can change it per org). | Wait `Retry-After` seconds; spread the load. |
| `409 SESSION_PAUSED` | The conversation has a tool call waiting for approval. | Answer it (`POST /v1/runs/{run_id}/approvals`), or start a new conversation. See [Tool approvals](agents/tool-approvals.md#expiry-and-new-messages). |
| `409 SESSION_BUSY` | A message sent with `"background": true` is still queued or running in this conversation, or (for a background message) a message of it is being answered right now. | Wait for it (`GET /v1/runs/{run_id}`), or send the new message with `background: true` so it waits its turn. See [Run in the background](getting-started/send-a-message.md#run-in-the-background). |
| `409 APPROVAL_EXPIRED` / `RUN_NOT_PAUSED` | The approval expired, was superseded by a newer message, or was already answered. | Read `GET /v1/runs/{run_id}/approvals` (`expired_reason`). |
| A background run stays `paused` with `pause_reason: uncertain_effect` | Its server was lost during a tool call that changes something. | An owner or admin decides with `POST /v1/runs/{run_id}/uncertain-effect`. See [Uncertain effects](agents/tool-approvals.md#uncertain-effects). |

## Projects and workflows

| Symptom | Fix |
|---|---|
| `409 VERSION_CONFLICT` | Someone changed it after you read it. Reload, apply your change again, and resend with `data.current_version`. |
| `409 WORKFLOW_HAS_START_POINTS` when deleting a workflow | Switch off, delete or repoint what starts it (`data.start_points`). |
| `409 WORKFLOW_HAS_ACTIVE_RUNS` when deleting a workflow | Cancel or finish its running or paused runs first. |
| `409 WORKSPACE_NOT_EMPTY` when deleting a workspace | The message and `data.blockers` name what still belongs to it; remove that first. Some of it, such as run history, can't be removed through the API today, so that workspace stays. Nothing was deleted. |
| `503 RUN_STORAGE_UNAVAILABLE` when running a workflow | Run storage was unavailable, so the workflow was not started. Try again; if it persists, contact your platform operator. |
| A project memory search result has no `body` | Search returns a `snippet`; read the full text with `GET …/memories/{name}`. |

## Knowledge and files

| Symptom | Fix |
|---|---|
| A document stays `pending` or ends `failed` | Check the file format; re-index with `POST /v1/knowledge-bases/{kb_id}/documents/{doc_id}/reindex`. |
| `409 KB_HAS_DOCUMENTS` when changing chunking | Create a new knowledge base with the new settings and add the documents there. |
| `409 FILE_IN_USE` when deleting a file | Remove the document from its knowledge base first. |
| A website source ends `failed` with `TOOL_EGRESS_BLOCKED` | The site's name points at a private or internal address; only public sites can be read. |
| A website page is empty or `failed` | The page may need JavaScript or a sign-in (not supported), or be larger than the **Largest page** setting. |
| `409 DOCUMENT_FROM_SOURCE` | The document is a website page: sync or delete its source. |
| `409 KB_SOURCE_LIMIT` when adding a website | The knowledge base holds the most websites allowed (**Websites per knowledge base**); delete one first. |
| A website sync fails with "needed more than … requests" | The site's sitemaps or dead links used up **Requests per sync** before any page was read; pages indexed before are kept. Lower the source's `max_pages`, or ask your platform operator to raise the limit. |

## Sandboxes

| Symptom | Fix |
|---|---|
| `403 SANDBOX_DISABLED` | Ask your platform operator to enable sandboxes for your org. |
| `429 SANDBOX_LIMIT_REACHED` | See them with `GET /v1/sandboxes`, delete those you no longer need (`DELETE /v1/sandboxes/{sandbox_id}`) or wait for idle ones to expire; lower `timeout_minutes`. A run is not retried at once: start it again after that. |
| Run fails with `SANDBOX_START_FAILED` | Check `setup_commands`; try again. |

## Voice

| Symptom | Likely cause | Fix |
|---|---|---|
| Socket closes with `4401` | Ticket missing, used twice or older than 60 s. | Mint a new ticket right before connecting. |
| Socket closes with `4429` / `429 VOICE_CALL_LIMIT` | Too many calls at once for your org. | Wait for calls to end; in mode 2, always call `/complete`. Refused calls are in the audit log (`voice.call_refused`). For more calls at once, ask your platform operator ([Calls at once](limits.md#calls-at-once)). |
| Socket closes with `1013` `VOICE_BUSY`, `503 VOICE_BUSY` / `OUTBOUND_BUSY`, or callers hear busy | The service is full for the moment; it is not one of your limits. | Retry shortly ([When the service is busy](limits.md#when-the-service-is-busy)). |
| Socket closes with `4422` | Required variables are missing and the agent refuses such calls. | Send the variables, or change `variables_unknown`. |
| Garbled or noisy audio | Wrong audio format. | Send 16-bit linear PCM and declare `format` and `sampleRate`. G.711 must be converted first. |
| The agent talks over the caller, or stops too easily | Interruption level. | Set `conversation.interruption` to `low` or `high`. |
| The call ends by itself after silence | Dead-line hang-up. | Raise `dead_line_seconds` or set `end_on_dead_line` to `false`. |
| The agent never hangs up | `end_call` is off by default. | Enable `config.voice.end_call`. |
| `VOICE_REALISATION_MISSING` | The custom voice has no version for this engine's provider. | Create a version for that provider. |
| `VOICE_ENGINE_INCOMPATIBLE` | The engine cannot use custom voices. | Use GPT-Live, Eleven Realtime or the Pipeline with ElevenLabs. |
| A call has no recording (`404 RECORDING_NOT_FOUND`) | Recording is off, the upload is pending or failed, or the call was a direct browser session or turn-based (those are not recorded). | See [Recordings](voice/recordings-and-analysis.md). |
| `410 RECORDING_EXPIRED` | The retention period ended. | Raise `retention_days` for future calls. |
| Analysis `status: skipped` | The call had no transcript. | — |

## Webhooks

| Symptom | Fix |
|---|---|
| Signature never matches | Verify against the raw body bytes, with the full `whsec_…` secret, and the `t` from the header. |
| Duplicate events | Retries are normal; de-duplicate on `event_id`. |
| Endpoint stopped receiving | It was switched off after 15 failed events in a row. Fix the receiver and `PATCH` it with `{"enabled": true}`. |
| `422` on `url` | The address is private or internal. Use a public address. |
| `422 EVENT_RESERVED` | That event is reserved for a future feature. Remove it, or check `GET /v1/webhooks/events` for active events. |
| The body shape changed | The endpoint was upgraded to a dated `api_version`. Check the `X-AuraTeam-Api-Version` header. |

## Schedules, triggers and the event log

| Symptom | Fix |
|---|---|
| A schedule shows `last_status: "skipped"` | Read `last_error`: the target is gone, or the API key it acts for was revoked. Fix that, or save the schedule again. |
| A schedule shows `missed` | The due time was found too late (after an outage) and was not run late. It fires at the next time. |
| `401 TRIGGER_SIGNATURE_INVALID` | Sign the exact bytes you send, with the full `trsec_…` secret and a current `t`; check that the trigger exists and is enabled. |
| `409 TRIGGER_REPLAYED` | That signed request was already received. Sign again with a new `t` to retry. |
| `422 TRIGGER_TARGET_UNAVAILABLE` / `SCHEDULE_TARGET_UNAVAILABLE` | The agent is gone, or the person or key behind the trigger lost access. |
| `429 QUEUE_FULL` | Too many runs are waiting in your org. Try again later. |
| An event is missing from `GET /v1/events` | Events appear about 10 seconds after they happen; `call.*` events need `voice:read`; events older than the retention are gone. |

## Service status

| Symptom | Fix |
|---|---|
| `GET /health` answers `503 SERVICE_UNHEALTHY` | A dependency (database or Redis) is down; `data.dependencies` says which. |
| `GET /ready` answers `503 DB_ROLES_STRIPPED` or `MIGRATIONS_PENDING` | The platform is not set up for this version yet, or lost database rights. Tell your platform operator. |
| A response has `Deprecation` and `Sunset` headers | The route will be removed on the `Sunset` date. Follow the `Link` header. |

## Agent tests

See [Reading errors](testing/agent-tests.md#reading-errors).
