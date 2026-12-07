# aurateam.ai

The site at https://aurateam.ai, served by nginx:

- `/` the one-page landing site (`index.html`) and `/install.sh`, the plugin installer starter.
  `install.sh` fetches the pinned installer of github.com/ExaCall-LLC/aurateam-plugin and checks its SHA-256 before running it.
  Updating the plugin version: change `VERSION` and `INSTALLER_SHA256` in `install.sh`.
- `/docs/` the documentation (MkDocs Material, English + Arabic with RTL), built in the Dockerfile.
- For AI agents: `/llms.txt` (index, llmstxt.org format), `/llms-full.txt` (all English docs in one file), a raw `.md`
  next to every docs page (`/docs/sdk/typescript.md`), and `/openapi.json` (the public API spec).

## Where the docs come from

- `exported/` is written by `scripts/export_public_docs.py` in the private aurateam-platform repo (an allowlist of
  `docs/sdk`, `docs/user/en`, `docs/user/ar`, `docs/openapi.public.json`, with a leak scan). A workflow there opens
  a "Sync public docs" pull request here on every docs change. **Never edit `exported/` by hand**; fix the source.
- `pages/` holds the hand-written pages (`pages/en/ai-agent-quickstart.md` and its Arabic twin). Edit these here.
- `mkdocs.yml`, `requirements.txt` (pinned versions), `scripts/site_build.py` (assemble + AI outputs), `nginx.conf`.

## Build and check locally

```bash
docker build -t aurateam-site .
docker run --rm -p 8080:80 aurateam-site
curl localhost:8080/llms.txt
python3 -m unittest discover -s tests
```
