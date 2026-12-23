# Project files and project knowledge

Every project has its own **files** (a folder tree: `docs/spec.md`, `data/export.csv`, …) and its own **knowledge
base**, fed from those files. People use them from AuraTeam Studio or the API; outside agents (Claude Code, Codex)
use them over MCP with the project's key; AuraTeam agents hired into the project use them as tools.

## Upload, list, move, delete

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/projects/crf/files" -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -F file=@spec.md -F path=docs/spec.md
curl "$AURATEAM_BASE_URL/v1/projects/crf/files?folder=docs/" -H "Authorization: Bearer $AURATEAM_API_KEY"
curl -X POST "$AURATEAM_BASE_URL/v1/projects/crf/files/move" -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" -d '{"from_path": "docs/", "to_path": "archive/docs/"}'
curl -X DELETE "$AURATEAM_BASE_URL/v1/projects/crf/files?path=archive/docs/spec.md" \
  -H "Authorization: Bearer $AURATEAM_API_KEY"
```

- A folder exists while it holds a file; uploading to `a/b/c.md` creates `a/` and `a/b/`.
- An existing path is refused unless you pass `overwrite=true`. The replaced file is kept: see
  `GET …/files/versions?path=`. A deleted file is kept the same way.
- Large files: ask for an upload link (`POST …/files/upload-url {"path": "data/big.zip"}`) and `PUT` the bytes to it.
  The link works once and expires. A browser of any site may `PUT` to it (no key, no cookies), so your page can send the file itself. Downloads use `GET …/files/download?path=` (a link that expires).

## Knowledge

Files of the types in the **Add project files to knowledge** setting (Markdown, text, PDF, Word, CSV, JSON by
default) are added to the project's knowledge base when uploaded; you can limit this to folders such as `kb/`. Add
or remove any single file with `POST …/files/index {"path": "…", "index": true}`. See the status with
`GET …/knowledge` and search with `POST …/knowledge/search {"query": "…"}` (MCP: `project_search_knowledge`).
Add a website with `POST …/knowledge/sources {"url": "https://…"}`: see [websites as knowledge](../agents/websites.md).

## Who may do what

- Anyone who can open the project reads its files. Changing them needs a role in the projects **write roles**.
- A project key reaches only its own project.
- A hired AuraTeam agent reads the files of projects it is hired into; it writes only when its hire allows writing,
  never while serving an end user, and it changes only files it wrote itself. With a sandbox it can copy a file into
  the sandbox and save results back; the sandbox never gets storage keys.

Limits and settings: [limits](../limits.md), Settings → Files → Project files.
