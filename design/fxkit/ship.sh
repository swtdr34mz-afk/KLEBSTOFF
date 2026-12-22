#!/bin/bash
# a new plugin into its empty repo: the workflows on main, everything else as a PR on hold with a Windows test build
# ship.sh <slug> "<title>"     (CHANGES.md and HANDOFF.md must be there)
set -e; s=$1; F=$(sed -n 's/^set(FX_FILE *"\(.*\)")/\1/p' /home/claude/$s/CMakeLists.txt); R=swtdr34mz-afk/$F; cd /home/claude/$s
[ -d .git ] || { git init -q -b main; git remote add origin https://github.com/$R.git; }
[ -z "$(git ls-remote --heads origin)" ] || { echo "$F is not empty"; exit 1; }
cp CHANGES.md /tmp/ch.$s; printf '# Changes\n\n## Unreleased\n' > CHANGES.md
git add .github VERSION CHANGES.md README.md LICENSE CLAUDE.md .gitignore; git commit -qm "The build, the merge and the release"; git push -q origin main 2>&1 | grep -v remote || true
cp /tmp/ch.$s CHANGES.md; git checkout -q -b v1; git add -A; git commit -qm "$F: the first version"; git push -q origin v1 2>&1 | grep -v remote || true
for l in hold:d93f0b test:fbca04 mac:0e8a16; do gh api repos/$R/labels -f name=${l%%:*} -f color=${l##*:} --silent 2>/dev/null || true; done
n=$(gh api repos/$R/pulls -f title="$2" -f head=v1 -f base=main -f body="The first version, part of the D4WN COLLECTION. On hold: a Windows build to listen to first." --jq .number)
gh api repos/$R/issues/$n/labels -f "labels[]=hold" -f "labels[]=test" --jq '[.[].name]|join(" ")'
echo "$F PR #$n, $(git rev-parse --short HEAD) = $(git ls-remote origin v1 | cut -c1-7)"
