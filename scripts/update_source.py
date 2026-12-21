#!/usr/bin/env python3
"""mrdrvt99/YouProEXTRA の最新リリースをSideStoreソースJSONへ反映する。"""
import json
import re
import urllib.request
from pathlib import Path

API = "https://api.github.com/repos/mrdrvt99/YouProEXTRA/releases/latest"
ROOT = Path(__file__).resolve().parent.parent
FILES = ["youproextra-v2.json", "youproextra.json"]

def main():
    req = urllib.request.Request(API, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "sidestore-source-updater",
    })
    with urllib.request.urlopen(req, timeout=30) as res:
        release = json.load(res)

    asset = None
    match = None
    for a in release.get("assets", []):
        m = re.match(r"YouTubePlus_([0-9][0-9A-Za-z.\-]*)_([0-9][0-9A-Za-z.\-]*)\.ipa$",
                     a.get("name", ""))
        if m:
            asset, match = a, m
            break
    if not asset:
        raise SystemExit("YouTubePlus IPA asset not found in latest release")

    yt_version, tweak_version = match.group(1), match.group(2)
    for name in FILES:
        path = ROOT / name
        data = json.loads(path.read_text(encoding="utf-8"))
        app = data["apps"][0]
        app["subtitle"] = f"YouTube {yt_version} / YouTubePlus {tweak_version}"
        app["versions"] = [{
            "version": yt_version,
            "buildVersion": yt_version,
            "date": release["published_at"],
            "localizedDescription": asset["name"].removesuffix(".ipa"),
            "downloadURL": asset["browser_download_url"],
            "size": asset["size"],
        }]
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8")
        print(f"updated {name}: {yt_version} / {tweak_version}")

if __name__ == "__main__":
    main()
