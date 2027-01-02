#!/usr/bin/env python3
"""Set or show one environment's site settings in AWS Parameter Store (task 2363, admin).

The site reads them through tools/site_settings.py; a change here changes the next publish, with no commit and no
promotion (Ray, 2026-12-07 20:39 ET). Each setting is a Standard String parameter under /signant/site/<environment>/,
free of charge. No value is held in this script: they are given on the command line, as the runbook records.
    python3 setup/site_settings.py --env NAME --show
    python3 setup/site_settings.py --env NAME --set data=production [--set hex/dashboard=URL ...]
    python3 setup/site_settings.py --env NAME --set signed_in/sisu=URL --set signed_in/issuer=URL --set signed_in/client=ID
    python3 setup/site_settings.py --env NAME --unset signed_in    the way back to the Ask page with the access code (WE-2460)
    python3 setup/site_settings.py --env NAME --set signed_in/dashboard=URL    the app in Cube on the home page (WE-2500); =none brings Hex back
--unset writes "none" over the four settings of the sign-in, which the site reads as not set: this login may write and
read a setting, and never delete one. --show prints what is stored, so it shows them as none.
"""
import argparse, sys, pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
import site_settings  # noqa: E402

SIGNED_IN = [f"signed_in/{name}" for name in site_settings.SIGNED_IN] + [site_settings.DASHBOARD]
ALLOWED = {"sisu", "repo", "data", *SIGNED_IN}


def client():
    import boto3, json, subprocess
    # Always the claude-ws key from the vault: a shell's own AWS variables may belong to something else.
    key = json.loads(subprocess.run(["op", "read", site_settings.AWS_KEY], capture_output=True, text=True, check=True).stdout)
    return boto3.Session(aws_access_key_id=key["access_key_id"], aws_secret_access_key=key["credential"],
                         region_name=key.get("region", "us-east-1")).client("ssm")


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--env", required=True)
    parser.add_argument("--set", action="append", default=[], metavar="NAME=VALUE")
    parser.add_argument("--unset", choices=["signed_in"])
    parser.add_argument("--show", action="store_true")
    args = parser.parse_args(argv)
    if not args.env.isidentifier():
        sys.exit("site_settings.py: the environment is one word")
    pairs = []
    for item in args.set:
        name, _, value = item.partition("=")
        if not value or not (name in ALLOWED or (name.startswith("hex/") and name[4:].isidentifier())):
            sys.exit(f"site_settings.py: unknown setting or empty value: {item}; settings are sisu, repo, data, hex/<name>, {', '.join(SIGNED_IN)}")
        pairs.append((name, value))
    if args.unset and any(name in SIGNED_IN for name, _ in pairs):
        sys.exit("site_settings.py: set the sign-in or unset it, not both")
    ssm = client()
    if args.unset:
        pairs += [(name, site_settings.NOT_SET) for name in SIGNED_IN]
    for name, value in pairs:
        path = f"{site_settings.PREFIX}/{args.env}/{name}"
        ssm.put_parameter(Name=path, Value=value, Type="String", Tier="Standard", Overwrite=True)
        print(f"{'unset' if args.unset and name in SIGNED_IN else 'set'} {path}")
    if args.show or not pairs:
        params = []
        for page in ssm.get_paginator("get_parameters_by_path").paginate(Path=f"{site_settings.PREFIX}/{args.env}/", Recursive=True):
            params += page["Parameters"]
        for name, value in sorted(site_settings.nest(args.env, params).items()):
            print(f"{name}: {value}")


if __name__ == "__main__":
    main()
