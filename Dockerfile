# Stage 1: build the docs (MkDocs Material, EN + AR) and the AI-agent outputs (raw .md, llms.txt, llms-full.txt).
FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 AS docs
ENV NO_MKDOCS_2_WARNING=true
WORKDIR /src
COPY requirements.txt .
RUN pip install --no-cache-dir --require-hashes -r requirements.txt
COPY mkdocs.yml ./
COPY scripts scripts
COPY exported exported
COPY pages pages
COPY static static
COPY landing landing
COPY docs-theme docs-theme
RUN python scripts/landing_build.py --out /out \
 && python scripts/site_build.py assemble --out build/docs \
 && mkdocs build --quiet --site-dir /out/docs \
 && python scripts/site_build.py ai-outputs --docs build/docs --site /out \
 && python scripts/site_build.py sitemap --site /out \
 && python scripts/site_build.py verify --site /out

# Stage 2: nginx serves the landing pages (EN at /, AR at /ar/, their assets under /static/), install.sh and the docs.
FROM nginx:1.27-alpine@sha256:65645c7bb6a0661892a8b03b89d0743208a18dd2f3f17a54ef4b76fb8e2f2a10
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=docs /out/ /usr/share/nginx/html/
COPY install.sh /usr/share/nginx/html/
