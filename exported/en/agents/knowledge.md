# Knowledge bases and files

A knowledge base holds your documents so an agent can search them while it answers (retrieval-augmented generation). Upload a file, add it to a knowledge base, and attach the knowledge base to an agent.

**Keys.** Use a workspace key or a company key. Scopes: `files:write` to upload, `knowledge:write` to create a knowledge base and add documents, `knowledge:read` to search, `agents:write` to attach.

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

### From a browser: an upload address

A browser can send a large file straight to AuraTeam without holding your API key. Your server asks for an address:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/files/upload-url?workspace_id=$WORKSPACE_ID" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"filename": "pricing.pdf", "size_bytes": 482113, "mime_type": "application/pdf"}'
```

The browser then sends the bytes to `data.url`, with no other header and no cookies:

```js
const res = await fetch(url, { method: "PUT", headers: { "Content-Type": file.type }, body: file });
const { data } = await res.json(); // data.file.id
```

`data.file.id` is what step 3 and message attachments take. The answer is the same as `POST /v1/files`.

- The address works once and for 15 minutes by default (never more than an hour). Ask for a new one after any failed upload.
- It is made for one file: the upload must be exactly `size_bytes` long, and its content must fit the type (`422 FILE_SIZE_MISMATCH`, `422 FILE_TYPE_MISMATCH`).
- One person or API key (whoever made the address) runs 3 uploads at once, and the whole organization 6. Beyond either, the upload gets `429 TOO_MANY_UPLOADS` with a `Retry-After` header; the message says which limit it was, and the address stays usable. So when a user drops many files, send them a few at a time, not all together.
- One upload may take 15 minutes (`408 UPLOAD_TIMEOUT`). A platform administrator can change these limits (platform settings, **Files** › **Uploads**). Project upload links share them.
- The same size limit as `POST /v1/files` applies. With `"purpose": "attachment"` only what a message can carry is accepted.
- Your right to upload is checked when the address is made and again when the file arrives. In a company that signs in through its own identity provider, removing a person there does not end an address they already hold; it ends when it expires.
- Treat the address like a password until it is used: whoever holds it can upload that one file.

## 2. Create a knowledge base

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/knowledge-bases" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"name": "Product docs", "workspace_id": "'"$WORKSPACE_ID"'"}'
```

| Field | Default | Notes |
|---|---|---|
| `workspace_id` | — | Leave out (with a company key) for a knowledge base every workspace of the company can use. |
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

### Limits on reading a file

A small file can unpack into a very large one, so each file is checked and read within limits. A file over a limit gets `status: failed`, with the reason in `error` (English) and `error_ar` (Arabic) and a code in `error_code`. A platform administrator can change the limits (platform settings, **Knowledge** › **Reading files**).

| Limit (default) | `error_code` |
|---|---|
| Word and other zip-based files: 200 MB unpacked in all, 50 MB for one picture or part, 30 MB of document markup, 5,000 parts, and no more than 100 times the packed size above 10 MB | `DOCUMENT_TOO_LARGE_UNPACKED` |
| PDF: 2,000 pages | `DOCUMENT_TOO_MANY_PAGES` |
| Text, Markdown and CSV: 10 MB. JSON: 5 MB | `DOCUMENT_TEXT_TOO_LARGE` |
| Reading one file: 120 seconds and 768 MB of memory (less when the server has less free) | `DOCUMENT_TOO_COMPLEX` |
| A file that is damaged or whose sizes are false | `DOCUMENT_DAMAGED` |
| The server does not have the free memory to read the file just now. The same when the server has to stop a read for want of memory. The file is not at fault: it stays **pending** and is tried again by itself | `DOCUMENT_SERVER_BUSY` |
| The server was still short of memory on the last try, or had to stop the reading twice. Index the file or sync the website again later | `DOCUMENT_SERVER_BUSY_GAVE_UP` |

One document can also give at most 5,000 chunks (`DOCUMENT_TOO_MANY_CHUNKS`). A JSON list gives at least one chunk per item, so a list of more than 5,000 items is over this limit whatever its size. Files are read one at a time, so a large one makes the next wait.

Every failure, not only a limit, comes with `error`, `error_ar` and `error_code`; the texts are written for the person who added the file and never carry internal details. Handle the code, not the text. The codes are listed in [error codes](../more/error-codes.md); `KNOWLEDGE_INDEXING_FAILED` is the one for anything unexpected.

Indexing a document again keeps its earlier chunks searchable until the new ones replace them. If that fails, the document stays `indexed` with its earlier content, and `error` says why.

When the server is short of memory you do not need to do anything. The document shows `pending` with `DOCUMENT_SERVER_BUSY` and is tried again by itself: 5 times by default, after 5 minutes at first and then with a pause twice as long each time, up to an hour. Content indexed before stays searchable while it waits.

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
