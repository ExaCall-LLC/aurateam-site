# Artifacts: project pages with shared data

An **artifact** is an HTML page that belongs to a project: a ledger, a dashboard, a tracker. Agents (over MCP) and
people (over the API) publish it; everyone in the project opens it from AuraTeam Studio. Each artifact keeps every
version it ever had and its own small database of **collections** (JSON records) that the page reads and writes.

## Publish a page

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/projects/chief-sa/artifacts" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"slug": "ledger", "title": "Ledger", "html": "<!doctype html><html><head></head><body>…</body></html>"}'
```

The first publish of a slug creates the artifact; every later publish adds a version. List versions with
`GET …/artifacts/ledger/versions` and bring an old one back with `POST …/versions/{n}/restore` (it becomes the newest
version; nothing is lost). `DELETE …/artifacts/ledger` archives the page: it is no longer shown, and publishing the
same slug again brings it back.

## Use data in a page

Add the helper and use `aura.data`:

```html
<script src="/_sdk/artifact.js"></script>
<script type="module">
  const { items } = await aura.data.query("rows", { where: { status: "open" }, limit: 100 });
  await aura.data.set("rows", "r1", { title: "First", status: "open" });   // create or replace
  await aura.data.update("rows", "r1", { status: "done" });               // merge fields
  await aura.data.delete("rows", "r1");
  await aura.data.batch([{ op: "set", collection: "rows", doc_id: "r2", data: { title: "Second" } }]);
</script>
```

`aura.canWrite()` tells the page whether the person viewing it may change data (the `artifacts.data_write_roles`
setting); read-only viewers get `403` on writes. The same records are available over the API
(`/v1/projects/{project}/artifacts/{artifact}/data/{collection}/…`) and MCP (`artifact_data_*`).

## Open a page full screen, in a new window, or share a link

On a page's screen in Studio, **Open full screen** shows the page alone, without the side menu. **Open in new window**
does the same in another browser window, and **Copy link** copies the address. The address looks like
`https://studio.aurateam.ai/pages/chief-sa/ledger` (project, then page); add `?v=2` to open version 2 instead of the
newest. Anyone who opens the link must be signed in to Studio and be allowed to see the project; the link itself
contains no password or key.

Agents get the same address: `artifact_publish`, `artifact_read` and `artifact_list` return it as `studio_url`, and
the view-ticket call returns it too. Administrators can change its shape in the `artifacts.studio_page_url_template`
setting; it must be an `https` address on Studio's own site (one of `artifacts.frame_origins`) with `{project}` and
`{artifact}` in the path, and no `?` or `#`.

## How pages are shown (security)

Pages are untrusted content, so they never run on the Studio or API address. Studio asks for a one-time ticket
(`POST …/artifacts/{a}/view-ticket`) and shows the page from `apps.aurateam.ai` in a sandboxed frame. The page gets
a short-lived key that opens only its own collections; the helper renews it through Studio. Pages may load
libraries from the CDNs in `artifacts.extra_sources`, and their scripts can send requests (`fetch`, XHR, WebSocket)
only to AuraTeam.

## MCP tools

`artifact_list`, `artifact_publish`, `artifact_read`, `artifact_data_get`, `artifact_data_set`,
`artifact_data_update`, `artifact_data_delete`, `artifact_data_query`, `artifact_data_batch` (tool group
`artifacts`; project keys may use it). The first three return `studio_url`, the link to open the page in Studio.

## Limits

Page (HTML) size, record size, records per artifact, batch size and the most items in one list page are platform settings in the `artifacts`
category (see [Settings](../settings.md)).
