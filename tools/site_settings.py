#!/usr/bin/env python3
"""The site's settings, one environment at a time, kept outside the code in AWS Parameter Store (task 2363).

An environment's change never needs a promotion (Ray, 2026-12-07 20:39 ET): the settings are parameters, changed by
setup/site_settings.py, an admin script, never by a commit. Each environment's settings sit under one path:
    /signant/site/<environment>/sisu          the address Ask Sisu calls
    /signant/site/<environment>/repo          the repository its pages are published to
    /signant/site/<environment>/data          the copy of the data its Sisu and dashboard read, as the pages name it
    /signant/site/<environment>/hex/<name>    the URL of each Hex app a page embeds by name
The code names no environment: whoever runs it names the environment, as dbt's --target. A cloud-agnostic store
replaces Parameter Store later (task 2369, Cloud agnostic settings store).

SITE_SETTINGS_FILE names a JSON file to read instead, for the tests only.
    python3 tools/site_settings.py ENVIRONMENT SETTING    print one setting
"""
import json, os, subprocess, sys

PREFIX = "/signant/site"
REQUIRED = ("sisu", "repo", "data")
AWS_KEY = "op://Agentic Workstation/claude-ws AWS Key/claude-ws-aws-key.json"


def nest(env, params):
    """Parameter Store's names under the environment's path, as settings: hex/<name> becomes hex[name]."""
    base = f"{PREFIX}/{env}/"
    settings = {}
    for p in params:
        key = p["Name"][len(base):]
        if "/" in key:
            group, name = key.split("/", 1)
            settings.setdefault(group, {})[name] = p["Value"]
        else:
            settings[key] = p["Value"]
    return settings


def check(env, settings):
    missing = [k for k in REQUIRED if not settings.get(k)]
    if missing:
        sys.exit(f"site settings: environment {env} is missing {', '.join(missing)} under {PREFIX}/{env}/")
    return settings


def from_parameter_store(env):
    import boto3
    if os.environ.get("AWS_ACCESS_KEY_ID"):
        session = boto3.Session(region_name=os.environ.get("AWS_DEFAULT_REGION", "us-east-1"))
    else:
        key = json.loads(subprocess.run(["op", "read", AWS_KEY], capture_output=True, text=True, check=True).stdout)
        session = boto3.Session(aws_access_key_id=key["access_key_id"], aws_secret_access_key=key["credential"],
                                region_name=key.get("region", "us-east-1"))
    params = []
    for page in session.client("ssm").get_paginator("get_parameters_by_path").paginate(Path=f"{PREFIX}/{env}/", Recursive=True):
        params += page["Parameters"]
    return nest(env, params)


def load(env):
    source = os.environ.get("SITE_SETTINGS_FILE")
    settings = json.loads(open(source).read()).get(env) if source else from_parameter_store(env)
    if not settings:
        sys.exit(f"site settings: no settings for environment {env} under {PREFIX}/{env}/")
    return check(env, settings)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("site_settings.py: name the environment and the setting")
    value = load(sys.argv[1]).get(sys.argv[2])
    if value is None or isinstance(value, dict):
        sys.exit(f"site settings: environment {sys.argv[1]} has no setting {sys.argv[2]}")
    print(value)
