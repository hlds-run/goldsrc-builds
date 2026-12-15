#!/usr/bin/env python3
"""Stage and independently verify an exact component catalog CI artifact."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import stat
import tempfile
import tarfile
import zipfile

IDS = ("runtime", "engine", "base", "cstrike", "dod", "tfc", "dmc", "ricochet", "gearbox", "czero")
MANIFEST = "goldsrc-components-v1.json"
SHA = re.compile(r"[a-f0-9]{64}")


def need(condition, description):
    if not condition:
        raise ValueError(description)


def archive_files(path):
    with tarfile.open(path, "r|xz") as archive:
        return {member.name: member.size for member in archive if member.isfile()}


def verify_standalone(root, branch, packages):
    for platform, launcher in (("linux", "hlds_linux"), ("windows", "hlds.exe")):
        files = {row["id"]: root / row["asset"] for row in packages if row["os"] == platform}
        engine, runtime = archive_files(files["engine"]), archive_files(files["runtime"])
        need(engine.get(launcher, 0), f"missing launcher in {branch}/{platform} standalone engine")
        binaries = {name.casefold() for name in engine.keys() | runtime.keys()
                    if "/" not in name and (name.casefold().endswith((".exe", ".dll", ".so", ".dylib"))
                                            or name.casefold().startswith("hlds"))}
        for game in ("cstrike", "czero"):
            contents = archive_files(files[game])
            duplicates = sorted({name.casefold() for name in contents} & binaries)
            need(not duplicates, f"{branch}/{platform}/{game} bundles engine or runtime binaries: {duplicates}")
            need(contents.get(f"{game}/liblist.gam", 0), f"{branch}/{platform}/{game} has no game liblist")
            need(any(name.startswith(f"{game}/maps/") and name.lower().endswith(".bsp") and size
                     for name, size in contents.items()), f"{branch}/{platform}/{game} has no maps")
            print(f"{branch}/{platform}/{game}: {len(contents)} game files; no shared engine/runtime binaries", flush=True)


def stage(artifact, branch, output, zip_sha256=None):
    if zip_sha256 is not None:
        need(SHA.fullmatch(zip_sha256), "invalid CI ZIP SHA-256")
        with artifact.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        need(digest == zip_sha256, "artifact ZIP hash does not match GitHub metadata")
    suffix = "-steam_legacy" if branch == "steam_legacy" else ""
    basename = lambda part, system: f"goldsrc-component-{part}-{system}-x86{suffix}.tar.xz"
    need(not output.exists(), f"refusing to overwrite {output}")
    expected = {(part, os): basename(part, os) for part in IDS for os in ("linux", "windows")}
    permitted = {MANIFEST, *expected.values()}
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(artifact) as package, tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        members = package.infolist()
        need({entry.filename for entry in members} == permitted and len(members) == len(permitted), "unexpected ZIP asset set")
        need(not any(stat.S_ISLNK(entry.external_attr >> 16) for entry in members), "symlink in artifact ZIP")
        manifest = package.getinfo(MANIFEST)
        need(0 < manifest.file_size <= 64 * 1024, "invalid manifest size")
        manifest_bytes = package.read(manifest)
        data = json.loads(manifest_bytes)
        need(data.get("schema_version") == 1 and data.get("branch") == branch, "invalid manifest branch/schema")
        plans = data["games"]
        game_ids = {"valve", *IDS[3:]}
        need(len(plans) == len(game_ids) and {plan["id"] for plan in plans} == game_ids, "invalid game plan set")
        for plan in plans:
            game = plan["id"]
            expected_layers = ["runtime", "engine", "base"]
            if game == "czero":
                expected_layers += ["cstrike"]
            if game != "valve":
                expected_layers += [game]
            need(plan["components"] == expected_layers, f"invalid layer order for {game}")
        packages = data["packages"]
        need(len(packages) == len(expected), "wrong number of packs")
        need({(row["id"], row["os"]) for row in packages} == expected.keys(), "wrong package ids/platforms")
        root = Path(tmp) / "assets"
        root.mkdir()
        (root / MANIFEST).write_bytes(manifest_bytes)
        print(f"{hashlib.sha256(manifest_bytes).hexdigest()}  {MANIFEST}", flush=True)
        for row in packages:
            name = expected[row["id"], row["os"]]
            requirements = {"runtime": [], "engine": ["runtime"], "base": ["engine"], "czero": ["cstrike"]}
            need(row["asset"] == name and row["arch"] == "x86", f"wrong filename/arch: {name}")
            need(row["requires"] == requirements.get(row["id"], ["base"]), f"wrong dependency: {name}")
            entry = package.getinfo(name)
            need(0 < entry.file_size == row["size"] < 2 * 1024**3, f"invalid size: {name}")
            need(isinstance(row["sha256"], str) and SHA.fullmatch(row["sha256"]), f"invalid checksum field: {name}")
            digest = hashlib.sha256()
            with package.open(entry) as source, (root / name).open("wb") as target:
                while data := source.read(1024 * 1024):
                    digest.update(data)
                    target.write(data)
            need(digest.hexdigest() == row["sha256"], f"checksum mismatch: {name}")
            print(f"{digest.hexdigest()}  {name}", flush=True)
        verify_standalone(root, branch, packages)
        shutil.move(root, output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifact", type=Path)
    parser.add_argument("branch", choices=("public", "steam_legacy"))
    parser.add_argument("output", type=Path)
    parser.add_argument("--zip-sha256", help="expected digest from the exact successful Actions artifact")
    args = parser.parse_args()
    stage(args.artifact, args.branch, args.output, args.zip_sha256)
