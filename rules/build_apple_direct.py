#!/usr/bin/env python3
"""Build a Loon DIRECT rule subscription from Apple-owned domains and Sukka's lists."""
# SPDX-License-Identifier: AGPL-3.0-only
from pathlib import Path
import sys
from urllib.request import urlopen

ROOT = "https://ruleset.skk.moe/List/"
SOURCES = ("non_ip/apple_services.conf", "non_ip/apple_cn.conf", "domainset/apple_cdn.conf")
OWNED = (
    "apple.com", "apple.com.cn", "apple.co", "icloud.com", "icloud.com.cn",
    "icloud-content.com", "itunes.com", "applemusic.com", "appstore.com",
    "appsto.re", "apple.news", "aaplimg.com", "apple-dns.net", "cdn-apple.com",
    "apple-mapkit.com", "apple-cloudkit.com", "me.com", "mzstatic.com",
)

def covered(name):
    return any(name == root or name.endswith("." + root) for root in OWNED)

def read(source):
    if len(sys.argv) == 2:
        return (Path(sys.argv[1]) / Path(source).name).read_text()
    with urlopen(ROOT + source, timeout=15) as response:
        return response.read().decode()

rules = list("DOMAIN-SUFFIX," + domain for domain in OWNED)
rules += ["PROCESS-NAME," + name for name in ("app store", "appstoreagent", "appstored", "storedownloadd", "softwareupdated")]
for source in SOURCES:
    for raw in read(source).splitlines():
        raw = raw.strip()
        if not raw or raw.startswith("#"):
            continue
        if source.startswith("domainset/"):
            raw = ("DOMAIN-SUFFIX," if raw.startswith(".") else "DOMAIN,") + raw.lstrip(".")
        typ, host, *_ = raw.split(",")
        if host == "7h15.rul353t.1s.m4d3.by.sukk4w.skk.moe":
            continue
        if typ not in ("DOMAIN", "DOMAIN-SUFFIX", "PROCESS-NAME", "IP-CIDR", "IP-CIDR6"):
            raise ValueError("Unknown rule type: " + typ)
        if typ.startswith("DOMAIN") and covered(host.lower()):
            continue
        if raw not in rules:
            rules.append(raw)

print("# Apple Direct for Loon. Assign DIRECT; keep Apple TV playback ahead of this subscription.")
print("# Apple service hosts: https://support.apple.com/en-us/101555")
print("# Adapted from Sukka's rulesets (https://github.com/SukkaW/Surge), AGPL-3.0-only.")
for source in SOURCES:
    print("# Source: " + ROOT + source)
print("# Build: build_apple_direct.py ; license: LICENSE-APPLE-DIRECT.txt")
print("\n".join(rules))

