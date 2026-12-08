#!/bin/sh
# Publish a site environment: build for dev, qa or prod and replace the pages of its hosting repository,
# Integrationals/signant-poc-dev, signant-poc-qa or signant-poc-prod (task 2363), keeping its CNAME and .nojekyll,
# then commit and push
# (WE-2307 design D-3 to D-5). Copied in form from the DataBP site's tools/publish.sh at 1b8c951.
# usage: publish.sh --env dev|qa|prod [--dry-run]
# dev runs before every pull request into qa; qa runs after Ray merges into qa, from a clean checkout of qa's tip.
set -eu
# Exactly --env NAME, then --dry-run or nothing: any other argument is refused before anything is built (WE-2361).
DRY=
if [ "$#" -eq 3 ] && [ "$3" = "--dry-run" ]; then DRY=1
elif [ "$#" -ne 2 ]; then echo "publish.sh: name the environment: --env dev, qa or prod, then --dry-run or nothing" >&2; exit 2; fi
case "${1:-} ${2:-}" in
  "--env dev") E=dev; REPO=signant-poc-dev ;;
  "--env qa") E=qa; REPO=signant-poc-qa ;;
  "--env prod") E=prod; REPO=signant-poc-prod ;;
  *) echo "publish.sh: name the environment: --env dev, qa or prod" >&2; exit 2 ;;
esac
R=$(cd "$(dirname "$0")/.." && pwd); O=$(mktemp -d); W=$(mktemp -d)
python3 "$R/tools/fetch_pilot.py" >/dev/null   # the Pilot items the build reads (WE-2361)
python3 "$R/tools/build.py" --env "$E" --out "$O" >/dev/null
if [ -n "$DRY" ]; then echo "dry run: $E build in $O for Integrationals/$REPO"; exit 0; fi
git clone -q --depth 1 "https://github.com/Integrationals/$REPO.git" "$W"
find "$W" -mindepth 1 -maxdepth 1 ! -name .git ! -name CNAME ! -name .nojekyll -exec rm -rf {} +
cp "$O"/*.html "$W"/
[ -d "$O/model" ] && cp -R "$O/model" "$W"/
cd "$W" && git add -A
git commit -q -m "$E: signant-poc at $(git -C "$R" rev-parse --short HEAD)" || echo "no change to publish"
git -c push.negotiate=true push -q origin main
echo "published: $(ls "$O"/*.html | wc -l) pages from $(git -C "$R" rev-parse --short HEAD) to Integrationals/$REPO"
