#!/usr/bin/env python3
"""Set up, or take down, one served address of the Signant POC site (task 2368, Site production address).

An address is three pieces, made the way dev's and QA's were by hand on 2026-12-06:
  1. a public served-pages repository under Integrationals, holding CNAME, an empty .nojekyll and a placeholder page;
  2. GitHub Pages switched on for the repository's main branch, with the address as its custom domain, by Ray at the
     address the script prints, since the admin token may not (answer 1b, 2026-12-07 18:47 ET);
  3. a CNAME entry in Route 53's integrationals.com zone, the address to integrationals.github.io, TTL 300, made last,
     so a run that fails earlier never leaves an entry pointing at GitHub with nothing behind it.
HTTPS is enforced in a later run (--https), once GitHub has issued the address's certificate.

Each step checks first and changes only what is missing, so a second run changes nothing. --remove takes the
address down in the reverse order (Pages, then the DNS entry, then the repository), so no DNS entry is ever left
pointing at GitHub with no Pages behind it.

Secrets come from the vault at run time and are never printed: the GitHub token "github integrationals admin"
and the claude-ws AWS key. Run on Ray's computer, Serraneo, whose GitHub access is not limited to the repositories a
session has attached (Ray, 2026-12-07 18:40 ET, answer 3a); it needs op, python 3 and boto3, all there:
    python3 setup/site_address.py --repo signant-poc-prod --domain signant-poc.integrationals.com [--dry-run]
    python3 setup/site_address.py --repo signant-poc-prod --domain signant-poc.integrationals.com --https
    python3 setup/site_address.py --repo NAME --domain NAME --remove
"""
import argparse, base64, json, os, subprocess, sys, urllib.error, urllib.request

ORG = "Integrationals"
ZONE = "integrationals.com"
PAGES_HOST = "integrationals.github.io"
GITHUB_TOKEN = "op://Agentic Workstation/github integrationals admin/credential"
AWS_KEY = "op://Agentic Workstation/claude-ws AWS Key/claude-ws-aws-key.json"
SITE_ADDRESSES = {"signant-poc-dev": "dev.signant-poc.integrationals.com",
                  "signant-poc-qa": "qa.signant-poc.integrationals.com"}   # Ed's and QA's: never taken down here


def op_read(reference):
    return subprocess.run(["op", "read", reference], capture_output=True, text=True, check=True).stdout.strip()


class GitHub:
    def __init__(self, token):
        self.token = token

    def call(self, method, path, body=None, ok=(200, 201, 204)):
        request = urllib.request.Request(
            "https://api.github.com" + path, method=method, data=json.dumps(body).encode() if body is not None else None,
            headers={"Authorization": "Bearer " + self.token, "Accept": "application/vnd.github+json",
                     "Content-Type": "application/json", "X-GitHub-Api-Version": "2022-11-28"})
        try:
            with urllib.request.urlopen(request) as response:
                text = response.read().decode()
                return response.status, json.loads(text) if text else {}
        except urllib.error.HTTPError as error:
            text = error.read().decode()
            if error.code in ok:
                return error.code, {}
            return error.code, {"message": text[:300]}


def route53():
    import boto3
    key = json.loads(op_read(AWS_KEY))
    session = boto3.Session(aws_access_key_id=key["access_key_id"], aws_secret_access_key=key["credential"],
                            region_name=key.get("region", "us-east-1"))
    client = session.client("route53")
    zone = client.list_hosted_zones_by_name(DNSName=ZONE)["HostedZones"][0]
    if zone["Name"] != ZONE + ".":
        sys.exit(f"site_address.py: zone {ZONE} not found")
    return client, zone["Id"]


def dns_entry(client, zone_id, domain):
    sets = client.list_resource_record_sets(HostedZoneId=zone_id, StartRecordName=domain, StartRecordType="CNAME",
                                            MaxItems="1")["ResourceRecordSets"]
    return next((s for s in sets if s["Name"] == domain + "." and s["Type"] == "CNAME"), None)


def dns_change(client, zone_id, action, entry):
    client.change_resource_record_sets(HostedZoneId=zone_id, ChangeBatch={"Changes": [{"Action": action,
                                       "ResourceRecordSet": entry}]})


def set_up(gh, repo, domain, dry):
    status, found = gh.call("GET", f"/repos/{ORG}/{repo}")
    if status not in (200, 404):
        sys.exit(f"site_address.py: GitHub answered {status} for {repo}: {found.get('message', '')[:200]}")
    planned = dry and status == 404   # a dry run against a repository that does not exist yet reads nothing from it
    if status == 404:
        print(f"repository {ORG}/{repo}: create, public")
        if not dry:
            status, made = gh.call("POST", f"/orgs/{ORG}/repos", {"name": repo, "visibility": "public", "auto_init": False,
                                   "description": f"The Signant POC site's served pages at {domain}"})
            if status != 201:
                sys.exit(f"site_address.py: could not create {repo}: {status} {made.get('message', '')}")
    else:
        print(f"repository {ORG}/{repo}: exists")
    files = {"CNAME": domain + "\n", ".nojekyll": "",
             "index.html": f"<!DOCTYPE html><html lang=\"en\"><head><meta charset=\"utf-8\"><title>Signant POC</title></head>"
                           f"<body><p>{domain}: this address is held for the Signant POC site.</p></body></html>\n"}
    for path, text in files.items():
        status, _ = (404, {}) if planned else gh.call("GET", f"/repos/{ORG}/{repo}/contents/{path}")
        if status == 200:
            print(f"file {path}: exists")
            continue
        print(f"file {path}: add")
        if not dry:
            status, made = gh.call("PUT", f"/repos/{ORG}/{repo}/contents/{path}",
                                   {"message": f"{path}: holds {domain} (task 2368)", "branch": "main",
                                    "content": base64.b64encode(text.encode()).decode()})
            if status not in (200, 201):
                sys.exit(f"site_address.py: could not add {path}: {status} {made.get('message', '')}")
    status, pages = (404, {}) if planned else gh.call("GET", f"/repos/{ORG}/{repo}/pages")
    settings = f"https://github.com/{ORG}/{repo}/settings/pages"
    if status == 200 and pages.get("cname") == domain:
        print(f"Pages: on, at {domain}")
    elif dry:
        print(f"Pages: to be switched on by Ray at {settings}: branch main, folder /, custom domain {domain}")
    else:
        # Ray switches Pages on by hand, as for dev and QA (Ray, 2026-12-07 18:47 ET, answer 1b): the admin token
        # may not (first test, 23:45 UTC). The run stops here, before DNS; run again once Pages is on.
        sys.exit(f"site_address.py: Pages is not on at {domain}. Switch it on at {settings}: branch main, folder /, "
                 f"custom domain {domain}; then run this again to add the DNS entry.")
    # DNS last: an entry is made only once Pages is on behind it, so a failed run never leaves one dangling
    client, zone_id = route53()
    entry = dns_entry(client, zone_id, domain)
    if entry and entry["ResourceRecords"][0]["Value"].rstrip(".") == PAGES_HOST:
        print(f"DNS {domain}: CNAME to {PAGES_HOST} exists")
    elif entry:
        sys.exit(f"site_address.py: {domain} already points elsewhere; left as it is")
    else:
        print(f"DNS {domain}: add CNAME to {PAGES_HOST}, TTL 300")
        if not dry:
            dns_change(client, zone_id, "CREATE", {"Name": domain, "Type": "CNAME", "TTL": 300,
                                                   "ResourceRecords": [{"Value": PAGES_HOST}]})


def enforce_https(gh, repo, domain, dry):
    status, pages = gh.call("GET", f"/repos/{ORG}/{repo}/pages")
    if status != 200 or pages.get("cname") != domain:
        sys.exit(f"site_address.py: Pages is not on at {domain}; run without --https first")
    if pages.get("https_enforced"):
        print("HTTPS: enforced")
        return
    print("HTTPS: enforce")
    if not dry:
        status, made = gh.call("PUT", f"/repos/{ORG}/{repo}/pages", {"cname": domain, "https_enforced": True})
        if status not in (200, 204):
            sys.exit(f"site_address.py: HTTPS not enforced yet ({status}): GitHub issues the certificate after the DNS "
                     f"entry resolves; run --https again later. {made.get('message', '')}")


def take_down(gh, repo, domain, dry):
    if repo in SITE_ADDRESSES or domain in SITE_ADDRESSES.values():
        sys.exit("site_address.py: dev's and QA's addresses are never taken down by this script")
    status, _ = gh.call("GET", f"/repos/{ORG}/{repo}/pages")
    if status == 200:
        print("Pages: switch off")
        if not dry:
            gh.call("DELETE", f"/repos/{ORG}/{repo}/pages")
    client, zone_id = route53()
    entry = dns_entry(client, zone_id, domain)
    if entry:
        print(f"DNS {domain}: delete")
        if not dry:
            dns_change(client, zone_id, "DELETE", entry)
    status, _ = gh.call("GET", f"/repos/{ORG}/{repo}")
    if status == 200:
        print(f"repository {ORG}/{repo}: delete")
        if not dry:
            status, made = gh.call("DELETE", f"/repos/{ORG}/{repo}")
            if status != 204:
                print(f"site_address.py: the repository was not deleted ({status}); delete it by hand. "
                      f"Its address is already off Pages and out of DNS.")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Set up or take down one served address of the Signant POC site.")
    parser.add_argument("--repo", required=True)
    parser.add_argument("--domain", required=True)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--https", action="store_true")
    mode.add_argument("--remove", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    if not args.repo.startswith("signant-poc-") or not args.domain.endswith("." + ZONE):
        sys.exit("site_address.py: the repository must be signant-poc-NAME and the address under integrationals.com")
    gh = GitHub(op_read(GITHUB_TOKEN))
    if args.remove:
        take_down(gh, args.repo, args.domain, args.dry_run)
    elif args.https:
        enforce_https(gh, args.repo, args.domain, args.dry_run)
    else:
        set_up(gh, args.repo, args.domain, args.dry_run)
    print("dry run: nothing changed" if args.dry_run else "done")


if __name__ == "__main__":
    main()
