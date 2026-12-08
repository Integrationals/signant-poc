# Runbook: the site's production address (task 2368, Site production address)

The production site, signant-poc.integrationals.com, is served from Integrationals/signant-poc-prod through GitHub
Pages, the way dev's and QA's are. `setup/site_address.py` makes the three pieces: the repository with its CNAME,
.nojekyll and a placeholder page; the Route 53 CNAME entry to integrationals.github.io; and Pages with the custom
domain. A second run changes nothing. It runs on Serraneo, in PowerShell, from a clean checkout of this branch.

Each run below is its own step, done only on Ray's numbered answer for it.

## 1. The test, on a throwaway address (before the merge)

    python setup/site_address.py --repo signant-poc-scratch --domain scratch.signant-poc.integrationals.com --dry-run
    python setup/site_address.py --repo signant-poc-scratch --domain scratch.signant-poc.integrationals.com

The run makes the repository and its files, then stops and prints the repository's Pages settings address. Ray
switches Pages on there: branch main, folder /, the custom domain. Then:

    python setup/site_address.py --repo signant-poc-scratch --domain scratch.signant-poc.integrationals.com
    python setup/site_address.py --repo signant-poc-scratch --domain scratch.signant-poc.integrationals.com

The first adds the DNS entry; the second must print every piece as existing. Then check: the DNS entry resolves to integrationals.github.io,
and GitHub reports Pages on at the address. Then take it down:

    python setup/site_address.py --repo signant-poc-scratch --domain scratch.signant-poc.integrationals.com --remove

Pages goes off first, then the DNS entry, then the repository, so no DNS entry is ever left pointing at GitHub
with nothing behind it. Deleting the repository is permanent; it holds only the placeholder.

## 2. Production (after the merge)

    python setup/site_address.py --repo signant-poc-prod --domain signant-poc.integrationals.com --dry-run
    python setup/site_address.py --repo signant-poc-prod --domain signant-poc.integrationals.com

Ray switches Pages on at the address it prints, then:

    python setup/site_address.py --repo signant-poc-prod --domain signant-poc.integrationals.com

Once GitHub has issued the certificate (minutes to an hour after the DNS entry resolves):

    python setup/site_address.py --repo signant-poc-prod --domain signant-poc.integrationals.com --https

The address then shows the placeholder page until the site's production build is published there, at the switch.

## Never

The script refuses to take down dev's or QA's address, and refuses any repository not named signant-poc-NAME or any
address outside integrationals.com.
