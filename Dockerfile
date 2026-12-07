# Stage 1: build the docs (MkDocs Material, EN + AR) and the AI-agent outputs (raw .md, llms.txt, llms-full.txt).
FROM python:3.12-slim AS docs
ENV NO_MKDOCS_2_WARNING=true
WORKDIR /src
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY mkdocs.yml ./
COPY scripts scripts
COPY exported exported
COPY pages pages
RUN python scripts/site_build.py assemble --out build/docs \
 && mkdocs build --quiet --site-dir /out/docs \
 && python scripts/site_build.py ai-outputs --docs build/docs --site /out \
 && python scripts/site_build.py verify --site /out

# Stage 2: nginx serves the landing page, install.sh and the docs.
FROM nginx:1.27-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY index.html install.sh /usr/share/nginx/html/
COPY --from=docs /out/ /usr/share/nginx/html/
