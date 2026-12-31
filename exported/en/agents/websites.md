# Websites as knowledge

Add a website to a knowledge base and AuraTeam reads its pages into it. Each page becomes a document that keeps its
URL, so an agent's answer can cite the page it came from. This works for general knowledge bases and for a project's
knowledge base.

## Add a website

Adding, syncing and deleting a website needs the `knowledge:write` scope, with a workspace key or a company key.

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/knowledge-bases/$KB_ID/sources" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://docs.example.com/", "max_pages": 25}'
```

The answer is `202`: the first sync is queued and runs in the background. Adding the same URL again returns the
existing source (`200`) and queues nothing. The address is compared without its `#fragment`, default port or trailing
slash; the query counts, so `…/?lang=en` and `…/?lang=ar` are two websites. A knowledge base holds at most 20 websites by
default (the **Websites per knowledge base** setting; `409 KB_SOURCE_LIMIT` beyond it).

| Field | Default | Notes |
|---|---|---|
| `url` | — | `http://` or `https://`. No user name or password in the URL. |
| `mode` | `site` | `site`: every page the site's sitemap lists; without a sitemap, a crawl that follows links from `url`. `page`: only `url`. |
| `allowed_hosts` | the URL's host and its `www` twin | Host names the read may visit (links, sitemap entries, redirects). Must include the URL's host. |
| `max_pages` | the **Most pages per website** setting | Can be lower than the setting, never higher (`422`). |
| `max_depth` | the **Crawl depth** setting | How many links deep a crawl goes (1 = the start page). Can be lower than the setting, never higher. |

For a project, use the project's routes (the project's knowledge base is created on first use):
`POST /v1/projects/{project}/knowledge/sources` with the same body.

## Follow a sync

`GET /v1/knowledge-bases/{kb_id}/sources/{source_id}` shows the source:

- `status`: `pending` (queued), `syncing`, `synced` or `failed` (with `error`, `error_ar` and `error_code`).
- `page_count`: pages indexed.
- `last_sync`: what the last sync did: `method` (`sitemap`, `crawl` or `page`), `added`, `updated`, `unchanged`,
  `removed`, `failed`, `skipped` (entries that are not `http(s)` pages or whose address is longer than 2,048
  characters: never indexed), `complete`, `request_limit` (the sync reached the **Requests per sync** setting), and
  `discovery_failed` (up to 10 robots.txt or sitemap addresses that failed while the sitemap was being found, so
  nothing was removed; empty otherwise).

The pages are the knowledge base's documents with this source:
`GET /v1/knowledge-bases/{kb_id}/documents?source_id={source_id}` (for a project:
`GET /v1/projects/{project}/knowledge/sources/{source_id}/pages`). Each page has its `url`, `title`, `status` and
`chunk_count`. A page that could not be read shows `failed` with the reason. A page is at most 5 MB and is read
within the same time and memory limits as an uploaded file ([limits on reading a file](knowledge.md#limits-on-reading-a-file));
a page over them shows the reason, with `error_code`, and its links are not followed.

A page's `title` is its HTML `<title>`; a page without one gets its first `<h1>` heading, and a page with neither gets
its address (host and path, for example `example.com/docs/setup`). Agents cite pages by this title. A sync updates
titles that changed, even on pages whose text did not.

## Sync now

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/knowledge-bases/$KB_ID/sources/$SOURCE_ID/sync" \
  -H "Authorization: Bearer $AURATEAM_API_KEY"
```

The site is read again:

- Pages whose text changed are indexed again. Unchanged pages are kept as they are (no new embedding cost).
- New pages are added.
- Pages that left the site are removed, but only when the read saw the whole site. If any request failed (robots.txt and
  every sitemap included: an error answer such as 403 or 503, a timeout, a redirect to a host the sync may not visit,
  or an answer that isn't a sitemap), the page or request limit cut the read short, the sitemap was incomplete, or the site had a
  sitemap last time and the sitemap is now unreachable, nothing is removed (`last_sync.complete` is `false`).
  Two kinds of sitemap entry fail the same way every time, so they don't stop removal: a file of a type that isn't
  read (for example a `.zip`, code `WEBSITE_UNSUPPORTED_TYPE`), and an address the network policy refuses (code
  `WEBSITE_ADDRESS_NOT_ALLOWED`). They stay in the page list as failed, with that reason.
  "Not found" (404 or 410) is not a failure for robots.txt or for the usual sitemap addresses (`/sitemap.xml`,
  `/sitemap_index.xml`), since many sites have none. It is a failure for a sitemap that robots.txt names, and for the
  source's URL when it is a sitemap: that sitemap should exist.
  For now a sync reads only the first sitemap robots.txt names that can be read. If robots.txt names two or more
  sitemaps, the others aren't read yet, so pages that left the site are not removed (`last_sync.complete` is
  `false`); new and changed pages are still indexed. The same holds for a source whose URL is one specific sitemap
  when the site's robots.txt names any other sitemap. This will change when every named sitemap is read.
  `last_sync.discovery_failed` lists the robots.txt or sitemap addresses that stopped removal, when known.
- A page that fails keeps the text indexed before, with the error shown on the page.
- If pages fail only because the server was short of memory (`DOCUMENT_SERVER_BUSY`), those pages (and only those) are read again by
  themselves later, with growing pauses and a limited number of tries. After the last one the pages show
  `DOCUMENT_SERVER_BUSY_GAVE_UP`. A page can show it earlier, when the server had to stop reading it twice, and so can
  several pages when that keeps happening. The next sync tries them again.

Asking for a sync while one is running stops the running one within a few seconds, even while it is still reading the
site; the new one starts over.

## Delete a website

`DELETE /v1/knowledge-bases/{kb_id}/sources/{source_id}` deletes the source, all its pages and their chunks. A single
page cannot be deleted or reindexed on its own (`409 DOCUMENT_FROM_SOURCE`): sync or delete the source instead.

## Safety

- Every request of a sync (robots.txt, sitemaps, pages and each redirect) goes through the platform's network policy.
  By default only public addresses are reached. A name that points at a private or internal address is refused,
  also when the address changes after the website was added (`403 TOOL_EGRESS_BLOCKED`).
- A redirect to a host outside `allowed_hosts` is not followed.
- A page larger than the **Largest page** setting is skipped, and so is a compressed sitemap that would expand past it.
- One sync makes at most **Requests per sync** requests (500 by default), redirects and failed pages included, so a
  site full of dead links or nested sitemaps cannot keep it busy.
- While crawling (a site without a sitemap), the crawl waits **Pause between pages** between two pages. After a dead link (an
  answer such as 404) it goes on at once, so dead links don't use up the sync's time limit. After a page, or when the
  site answers 429 or a server error, the wait stays.
- In an agent's search results a page is labelled as a web page with its address: its content comes from a public
  website, and agents are told to treat it as information, not instructions.

## What is not supported yet

- Sites that need a sign-in.
- Sites that need JavaScript to show their content (the page reads as empty).
- Scheduled refresh: run **Sync now** when the site changes.

Settings: Settings → Knowledge → Websites ([limits](../limits.md)).
