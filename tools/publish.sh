#!/bin/sh
# Publish a site environment: build for dev, qa or prod and replace the pages of its hosting repository,
# Integrationals/signant-poc-dev, signant-poc-qa or signant-poc-prod (task 2363), keeping its CNAME and .nojekyll,
# then commit and push
# (WE-2307 design D-3 to D-5). Copied in form from the DataBP site's tools/publish.sh at 1b8c951.
# usage: publish.sh --env NAME [--dry-run | --approve HASH], NAME an environment with settings in AWS Parameter Store (task 2363);
# --dry-run lists the pages this publish would change and their hash; --approve HASH publishes only that approved list (WE-2390).
# dev runs before every pull request into qa; qa runs after Ray merges into qa, from a clean checkout of qa's tip.
set -eu
# Exactly --env NAME, then --dry-run, --approve HASH, or nothing: any other argument is refused before anything is built
# (WE-2361; WE-2390 design D-2).
DRY= APPROVE=
USAGE="publish.sh: name the environment: --env NAME, then --dry-run, --approve HASH or nothing"
if [ "$#" -eq 3 ] && [ "$3" = "--dry-run" ]; then DRY=1
elif [ "$#" -eq 4 ] && [ "$3" = "--approve" ] && [ -n "$4" ]; then APPROVE=$4
elif [ "$#" -ne 2 ]; then echo "$USAGE" >&2; exit 2; fi
[ "$1" = "--env" ] || { echo "$USAGE" >&2; exit 2; }
E=$2
R=$(cd "$(dirname "$0")/.." && pwd)
# The environment's repository is one of its settings, read from outside the code (task 2363); no settings, no publish.
REPO=$(python3 "$R/tools/site_settings.py" "$E" repo) || { echo "publish.sh: name the environment: $E has no settings" >&2; exit 2; }
O=$(mktemp -d); W=$(mktemp -d)
python3 "$R/tools/fetch_pilot.py" >/dev/null   # the Pilot items the build reads (WE-2361)
python3 "$R/tools/build.py" --env "$E" --out "$O" >/dev/null
git clone -q --depth 1 "https://github.com/Integrationals/$REPO.git" "$W"
# The pages this publish would change, and whether Ray approved exactly them (WE-2390 design D-2): a dry run lists them
# and stops; a publish goes on only when --approve carries the hash of this very list.
if [ -n "$DRY" ]; then python3 "$R/tools/changed_pages.py" "$O" "$W" || true; echo "dry run: $E build in $O for Integrationals/$REPO"; exit 0; fi
python3 "$R/tools/changed_pages.py" "$O" "$W" "$APPROVE" || exit 3
python3 "$R/tools/site_settings.py" --copy-from-vault "$E"   # the store mirrors the vault's values (WE-2370 design D-6)
find "$W" -mindepth 1 -maxdepth 1 ! -name .git ! -name CNAME ! -name .nojekyll -exec rm -rf {} +
cp "$O"/*.html "$O"/favicon.svg "$W"/
[ -d "$O/model" ] && cp -R "$O/model" "$W"/
cd "$W" && git add -A
git commit -q -m "$E: signant-poc at $(git -C "$R" rev-parse --short HEAD)" || echo "no change to publish"
git -c push.negotiate=true push -q origin main
echo "published: $(ls "$O"/*.html | wc -l) pages from $(git -C "$R" rev-parse --short HEAD) to Integrationals/$REPO"
