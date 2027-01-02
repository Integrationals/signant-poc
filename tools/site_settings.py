#!/usr/bin/env python3
"""The site's settings, one environment at a time, kept outside the code in AWS Parameter Store (task 2363).

An environment's change never needs a promotion (Ray, 2026-12-07 20:39 ET): the settings are parameters, changed by
setup/site_settings.py, an admin script, never by a commit. Each environment's settings sit under one path:
    /signant/site/<environment>/sisu          the address Ask Sisu calls
    /signant/site/<environment>/repo          the repository its pages are published to
    /signant/site/<environment>/data          the copy of the data its Sisu and dashboard read, as the pages name it
    /signant/site/<environment>/hex/<name>    the URL of each Hex app a page embeds by name
    /signant/site/<environment>/signed_in/<name>    for an Ask page with a sign-in at Okta, all three or no sign-in (WE-2460
                                              design D-9): sisu, the address of the Sisu it asks; issuer, Okta's
                                              address; client, the page's own id at Okta, which is no secret.
                                              A fourth, dashboard, is the address of the function that opens the app in Cube on the home
                                              page (WE-2500); a site without it has the Hex app there.
                                              "none" there means not set: the login that writes the settings may not
                                              delete one, so this is how the sign-in is taken away
The code names no environment: whoever runs it names the environment, as dbt's --target. A cloud-agnostic store
replaces Parameter Store later (task 2369, Cloud agnostic settings store).

Values held in the vault (WE-2370 design, k136ki986, D-6): a setting named in
VAULT_VALUES takes its value from a vault item whose text holds one line per environment, "<environment> <value>".
load() reads it from there, over Parameter Store's copy, and a publish writes the vault's value into Parameter Store
(copy_from_vault), so the store mirrors the vault. The code holds the setting's name and the item, never a value.

SITE_SETTINGS_FILE names a JSON file to read instead, for the tests only.
    python3 tools/site_settings.py ENVIRONMENT SETTING    print one setting
"""
import json, os, subprocess, sys

PREFIX = "/signant/site"
REQUIRED = ("sisu", "repo", "data")
SIGNED_IN = ("sisu", "issuer", "client")
DASHBOARD = "signed_in/dashboard"   # needs the three, and may be missing
NOT_SET = "none"   # the value of a signed_in setting that was taken away
AWS_KEY = "op://Agentic Workstation/claude-ws AWS Key/claude-ws-aws-key.json"
# The vault item "Hex Clinical Trial APP URLs", named by its vault id so a renamed title cannot break the build
VAULT_VALUES = {"hex/dashboard": "op://Agentic Workstation/niz5dtwi7nucy37dqckp2seije/notesPlain"}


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
    signed_in = {k: v for k, v in settings.get("signed_in", {}).items() if v != NOT_SET}
    settings = {k: v for k, v in settings.items() if k != "signed_in"} | ({"signed_in": signed_in} if signed_in else {})
    missing = [k for k in REQUIRED if not settings.get(k)]
    if settings.get("signed_in"):   # one or two of the three would make a page that fails for everybody (WE-2460 guide G-2)
        missing += [f"signed_in/{k}" for k in SIGNED_IN if not settings["signed_in"].get(k)]
    if missing:
        sys.exit(f"site settings: environment {env} is missing {', '.join(missing)} under {PREFIX}/{env}/")
    return settings


def from_parameter_store(env):
    import boto3
    # Always the claude-ws key from the vault: a shell's own AWS variables may belong to something else.
    key = json.loads(subprocess.run(["op", "read", AWS_KEY], capture_output=True, text=True, check=True).stdout)
    session = boto3.Session(aws_access_key_id=key["access_key_id"], aws_secret_access_key=key["credential"],
                            region_name=key.get("region", "us-east-1"))
    params = []
    for page in session.client("ssm").get_paginator("get_parameters_by_path").paginate(Path=f"{PREFIX}/{env}/", Recursive=True):
        params += page["Parameters"]
    return nest(env, params)


def line_for(env, text, setting):
    """The value of one environment's line in a vault note of lines "<environment> <value>"; a malformed note, a
    repeated environment or a missing line stops the build."""
    found = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        parts = line.split()
        if len(parts) != 2 or parts[0] in found:
            sys.exit(f"site settings: the vault's lines for {setting} must each read '<environment> <value>', once each")
        found[parts[0]] = parts[1]
    if env not in found:
        sys.exit(f"site settings: the vault holds no {setting} for environment {env}")
    if not found[env].startswith("https://"):
        sys.exit(f"site settings: the vault's {setting} for environment {env} is not an https address")
    return found[env]


def vault_values(env):
    values = {}
    for setting, reference in VAULT_VALUES.items():
        read = subprocess.run(["op", "read", reference], capture_output=True, text=True)
        if read.returncode != 0:
            sys.exit(f"site settings: cannot read the vault item for {setting}")
        values[setting] = line_for(env, read.stdout, setting)
    return values


def overlay(settings, values):
    for setting, value in values.items():
        if "/" in setting:
            group, name = setting.split("/", 1)
            settings.setdefault(group, {})[name] = value
        else:
            settings[setting] = value
    return settings


def copy_from_vault(env):
    """Write the vault's values into Parameter Store under the environment's path, at publish."""
    import boto3
    key = json.loads(subprocess.run(["op", "read", AWS_KEY], capture_output=True, text=True, check=True).stdout)
    ssm = boto3.Session(aws_access_key_id=key["access_key_id"], aws_secret_access_key=key["credential"],
                        region_name=key.get("region", "us-east-1")).client("ssm")
    values = vault_values(env)
    for setting, value in values.items():
        ssm.put_parameter(Name=f"{PREFIX}/{env}/{setting}", Value=value, Type="String", Tier="Standard", Overwrite=True)
    return values


def load(env):
    source = os.environ.get("SITE_SETTINGS_FILE")
    settings = json.loads(open(source).read()).get(env) if source else from_parameter_store(env)
    if not settings:
        sys.exit(f"site settings: no settings for environment {env} under {PREFIX}/{env}/")
    if not source:
        overlay(settings, vault_values(env))
    return check(env, settings)


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--copy-from-vault":
        for setting, value in copy_from_vault(sys.argv[2]).items():
            print(f"copied from the vault: {setting} for {sys.argv[2]}")
        sys.exit(0)
    if len(sys.argv) != 3:
        sys.exit("site_settings.py: name the environment and the setting")
    value = load(sys.argv[1]).get(sys.argv[2])
    if value is None or isinstance(value, dict):
        sys.exit(f"site settings: environment {sys.argv[1]} has no setting {sys.argv[2]}")
    print(value)
