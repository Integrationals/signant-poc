# Runbook: the site's settings in AWS Parameter Store (task 2363)

The site's settings live outside the code, so an environment's change needs no commit and no promotion (Ray,
2026-12-07 20:39 to 20:52 ET). Each environment has one path, `/signant/site/<environment>/`, read by
`tools/site_settings.py` when the site builds or publishes. A store that runs on every cloud replaces this later
(task 2369). Each run below is its own step, on Ray's numbered answer; the parameters are new, so the first run on
them is its own test.

## 1. The first values, as the settings file held them at qa 5e30ff4

    python3 setup/site_settings.py --env dev  --set sisu=https://opl5r7jxcqlae7pdaectyq5tvy0nfeyx.lambda-url.us-east-1.on.aws/ --set repo=signant-poc-dev  --set data=QA --set hex/dashboard=HEX_URL
    python3 setup/site_settings.py --env qa   --set sisu=https://b45biqx4cmitgeojx62sldsalq0jgtgo.lambda-url.us-east-1.on.aws/ --set repo=signant-poc-qa   --set data=QA --set hex/dashboard=HEX_URL
    python3 setup/site_settings.py --env prod --set sisu=https://a7qex6q56ko3mitthiooiroq5u0inaib.lambda-url.us-east-1.on.aws/ --set repo=signant-poc-prod --set data=QA --set hex/dashboard=HEX_URL

HEX_URL is the published dashboard's address, the same for all three today:
https://app.hex.tech/01a24dac-5ea1-702e-ac15-6ee502f7c30b/app/01a24dcd-8940-72a9-99b5-c236d1dea083/latest?embedded=true

## 2. The proof

    python3 setup/site_settings.py --env prod --show
    sh tools/publish.sh --env prod --dry-run

The first lists the four settings; the second builds production's pages from them without publishing. A build for
each environment then matches the same environment built from the settings file at qa 5e30ff4, page for page.

## 3. A later change, such as the switch

    python3 setup/site_settings.py --env prod --set data=production

then publish that environment. Nothing is committed.
