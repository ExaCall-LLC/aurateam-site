# platform.aurateam.ai

The site at https://platform.aurateam.ai (the AuraTeam platform and SDK, for developers and AI companies), served by nginx.
The ready-made omnichannel agents are a different site, https://aurateam.ai.

- `/` and `/ar/` the landing pages, English and Arabic (RTL), light and dark. `scripts/landing_build.py` builds them
  from its content data; `landing/` holds their CSS and JS, `static/` the design system v1.0 files (tokens, fonts, brand,
  from the Aurateam design system) served under `/static/`. And `/install.sh`, the plugin installer starter.
  `install.sh` fetches the pinned installer of github.com/ExaCall-LLC/aurateam-plugin and checks its SHA-256 before running it.
  Updating the plugin version: change `VERSION` and `INSTALLER_SHA256` in `install.sh`.
- `/docs/` the documentation (MkDocs Material, English + Arabic with RTL), built in the Dockerfile and styled with
  the design system (`docs-theme/extra.css`; `assemble` copies it and the tokens into `assets/aurateam/`).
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
curl localhost:8080/llms.txt   # also open http://localhost:8080/ and /ar/
python3 -m unittest discover -s tests
```
