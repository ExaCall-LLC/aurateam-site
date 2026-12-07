# Knowledge bases and files

A knowledge base holds your documents so an agent can search them while it answers (retrieval-augmented generation). Upload a file, add it to a knowledge base, and attach the knowledge base to an agent.

## 1. Upload a file

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/files?workspace_id=$WORKSPACE_ID" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -F "file=@./pricing.pdf"
```

- Maximum size: 100 MB by default (`413 FILE_TOO_LARGE` beyond that).
- Files are de-duplicated: uploading identical bytes returns the stored file with `deduplicated: true`.
- `GET /v1/files/check-duplicate?checksum=<sha256>` checks before uploading. `GET /v1/files/stats` shows totals.
- `GET /v1/files/{file_id}/download` returns a temporary download link (15 minutes by default; set `expires_in` between 60 and 86400 seconds).
- A file used by a knowledge base cannot be deleted (`409 FILE_IN_USE`).

## 2. Create a knowledge base

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/knowledge-bases" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"name": "Product docs", "workspace_id": "'"$WORKSPACE_ID"'"}'
```

| Field | Default | Notes |
|---|---|---|
| `workspace_id` | — | Leave out (org-wide caller) for a knowledge base every workspace can use. |
| `chunk_strategy` | `fixed` | Or `recursive`. |
| `chunk_size` | `512` | 64–4096. |
| `chunk_overlap` | `50` | Must be smaller than `chunk_size`. |
| `embedding_model` | platform default | |

Chunking and embedding settings cannot change once the knowledge base has documents (`409 KB_HAS_DOCUMENTS`).

## 3. Add documents

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/knowledge-bases/$KB_ID/documents" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"file_id": "<file id>"}'
```

Documents are indexed in the background, by a worker. Their `status` moves from `pending` to `processing` to `indexed` (or `failed`). A restart or a deploy does not lose a document: if the server indexing it stops, another one indexes it again from the start (its chunks are written once, never twice). A reindex while a document is being indexed takes over: the earlier
indexing writes nothing. Common formats such as PDF, DOCX, XLSX, CSV, JSON, Markdown and plain text are supported. To process a document again, call `POST /v1/knowledge-bases/{kb_id}/documents/{doc_id}/reindex`.

A website can be a source too: its pages become documents with their URL. See [websites as knowledge](websites.md).

## 4. Test a search

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/knowledge-bases/$KB_ID/search" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"query": "What does the Pro plan cost?", "limit": 5}'
```

Search combines meaning (vector) and keyword matching. `limit` defaults to 10 (max 50).

## 5. Attach to an agent

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID/knowledge-bases" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"kb_id": "'"$KB_ID"'"}'
```

With `config.settings.search_knowledge` on (the default), the agent gets a `search_knowledge` tool. On calls, the same search is available to the voice model. Each search result given to the agent is capped to keep the context small.
