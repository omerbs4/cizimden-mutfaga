#!/bin/sh
# Siteyi derleyip GitHub Pages'e (gh-pages dalı) yollar: sh yayinla.sh
set -e; cd "$(dirname "$0")"; npx vite build; touch dist/.nojekyll
T="$(mktemp -d)"; cp -r dist/. "$T"; R="$(git remote get-url origin)"; N="$(git config user.name)"; E="$(git config user.email)"
cd "$T"; git init -q -b gh-pages; git config core.autocrlf false; git add -A; git -c user.name="$N" -c user.email="$E" commit -qm "Yayın"; git push -qf "$R" gh-pages
