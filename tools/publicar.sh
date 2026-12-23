#!/bin/sh
# Monta dist/ só com o que é público. Página nova (pasta com index.html) entra sozinha; código, testes e banco ficam de fora.
set -e
cd "$(dirname "$0")/.."
rm -rf dist
mkdir dist
cp -R *.html favicon.* robots.txt sitemap.xml _headers _redirects assets painel dist/
for f in */index.html */*/index.html; do
  case "$f" in dist/*|node_modules/*|painel/*) continue;; esac
  [ -f "$f" ] || continue
  mkdir -p "dist/$(dirname "$f")"
  cp "$f" "dist/$f"
done
node_modules/.bin/esbuild @netlify/identity --bundle --minify --format=esm --platform=browser --log-level=warning --outfile=dist/painel/identity.js
