#!/usr/bin/env python3
"""Read-only regression check for the published component catalog."""
import hashlib
import json
import re
from urllib.request import Request, urlopen

REPO = "hlds-run/goldsrc-builds"
API = f"https://api.github.com/repos/{REPO}/releases"
INDEX = "goldsrc-components-v1.json"
CORE = ("runtime", "engine", "base")
GAME_IDS = ("valve", "cstrike", "dod", "tfc", "dmc", "ricochet", "gearbox", "czero")
SHA256 = re.compile(r"[a-f0-9]{64}")


def need(condition, message):
    if not condition:
        raise ValueError(message)


def fetch(url, limit):
    headers = {"User-Agent": "goldsrc-component-catalog-check"}
    if url.startswith(f"{API}/"):
        headers["Accept"] = "application/vnd.github+json"
        headers["X-GitHub-Api-Version"] = "2022-11-28"
    with urlopen(Request(url, headers=headers), timeout=30) as response:
        data = response.read(limit + 1)
    need(len(data) <= limit, f"oversized response: {url}")
    return data


def check(branch):
    tag = f"components-{branch}"
    prefix = f"https://github.com/{REPO}/releases/download/{tag}/"
    release = json.loads(fetch(f"{API}/tags/{tag}", 256 * 1024))
    need(release["tag_name"] == tag and not release["draft"], f"wrong release: {tag}")
    assets = {asset["name"]: asset for asset in release["assets"]}
    need(len(assets) == len(release["assets"]) == 21, f"wrong release asset count: {tag}")
    manifest = assets[INDEX]
    need(manifest["browser_download_url"] == prefix + INDEX, f"unexpected manifest URL: {tag}")
    raw = fetch(prefix + INDEX, 64 * 1024)
    need(manifest["size"] == len(raw) and manifest["digest"] == "sha256:" + hashlib.sha256(raw).hexdigest(),
         f"manifest digest or size mismatch: {tag}")
    data = json.loads(raw)
    need(type(data["schema_version"]) is int and data["schema_version"] == 1 and data["branch"] == branch,
         f"wrong catalog version or branch: {tag}")
    suffix = "-steam_legacy" if branch == "steam_legacy" else ""
    common_requires = {"runtime": [], "engine": ["runtime"], "base": ["engine"], "czero": ["cstrike"]}
    matrix = {(layer, os) for layer in (*CORE, *GAME_IDS[1:]) for os in ("linux", "windows")}
    seen, names = set(), {INDEX}
    for row in data["packages"]:
        key = (row["id"], row["os"])
        need(key in matrix and key not in seen and row["arch"] == "x86", f"invalid tuple: {tag}/{key}")
        seen.add(key)
        name = f"goldsrc-component-{key[0]}-{key[1]}-x86{suffix}.tar.xz"
        need(row["asset"] == name and row["requires"] == common_requires.get(key[0], ["base"]),
             f"wrong basename or dependency: {tag}/{key}")
        names.add(name)
        asset = assets[name]
        need(type(row["size"]) is int and row["size"] > 0 and asset["size"] == row["size"]
             and SHA256.fullmatch(row["sha256"]) and asset["digest"] == "sha256:" + row["sha256"]
             and asset["browser_download_url"] == prefix + name and asset["state"] == "uploaded",
             f"asset metadata mismatch: {tag}/{name}")
    need(seen == matrix and names == assets.keys(), f"incomplete catalog: {tag}")
    recipes = {row["id"]: row["components"] for row in data["games"]}
    need(len(recipes) == len(data["games"]) == len(GAME_IDS) and recipes.keys() == set(GAME_IDS),
         f"invalid recipe set: {tag}")
    for game in GAME_IDS:
        recipe = list(CORE)
        if game == "czero":
            recipe.append("cstrike")
        if game != "valve":
            recipe.append(game)
        need(recipes[game] == recipe, f"wrong installation order: {tag}/{game}")
    print(f"{tag}: verified manifest, 20 asset records, 8 ordered recipes")


def main():
    for branch in ("public", "steam_legacy"):
        check(branch)
    latest = json.loads(fetch(API + "/latest", 256 * 1024))
    need(latest["tag_name"] == "public", "latest does not point to the public full release")
    print("latest: public (full server archives)")


if __name__ == "__main__":
    main()
