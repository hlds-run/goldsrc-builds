#!/usr/bin/env python3
"""Build and verify server-root component packs for App 90."""
import argparse
import hashlib
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import subprocess
import tarfile
import tempfile

PLATFORMS = {"linux": (4, 1006, "hlds_linux", "gamedll_linux", "so"),
             "windows": (5, 1004, "hlds.exe", "gamedll", "dll")}
BRANCHES = ("public", "steam_legacy")
GAME_DEPOTS = {"cstrike": 11, "dod": 31, "tfc": 21, "dmc": 41,
               "ricochet": 61, "gearbox": 51, "czero": 81}
CORE = ["runtime", "engine", "base"]
GAMES = {"valve": CORE, **{game: CORE + (["cstrike", game] if game == "czero" else [game])
                          for game in GAME_DEPOTS}}
ALL = CORE + list(GAME_DEPOTS)
INDEX = "goldsrc-components-v1.json"


def requires(layer):
    if layer == "runtime":
        return []
    if layer == "czero":
        return ["cstrike"]
    return [dict(engine="runtime", base="engine").get(layer, "base")]


def sha(file):
    with file.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def filename(layer, platform, branch):
    suffix = "-steam_legacy" if branch == "steam_legacy" else ""
    return f"goldsrc-component-{layer}-{platform}-x86{suffix}.tar.xz"


def validate_name(name):
    parts = PurePosixPath(name).parts
    if not parts or PurePosixPath(name).as_posix() != name or any(
        p in ("..", "/") or re.search(r'[\\:\x00-\x1f]', p) for p in parts
    ):
        raise ValueError(f"unsafe archive path: {name!r}")
    if name in ("hl.exe", "hl_linux") or "addons" in parts:
        raise ValueError(f"unexpected client or addon file: {name}")


def scan(root):
    result = {}
    for path in sorted(root.rglob("*")):
        name = path.relative_to(root).as_posix()
        if name.split("/")[0] in (".DepotDownloader", "steamapps"):
            continue
        if path.is_symlink() or not (path.is_dir() or path.is_file()):
            raise ValueError(f"unsupported depot file: {name}")
        validate_name(name)
        if path.is_file():
            result[name] = path
    if not result:
        raise ValueError(f"empty depot layer: {root.name}")
    return result


def download(depots, layer, platform, branch, root):
    root.mkdir()
    cmd = [
        os.environ.get("DEPOTDOWNLOADER", "DepotDownloader"), "-app", "90", "-depot",
        *map(str, depots), "-branch", branch, "-os", platform, "-osarch", "32",
        "-dir", str(root), "-validate",
    ]
    completed = subprocess.run(cmd, check=False, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if completed.returncode:
        raise ValueError(f"DepotDownloader failed for {layer} on {platform}/{branch} (exit {completed.returncode})")
    for depot in depots:
        fallback = f"Warning: Depot {depot} does not have branch named" in completed.stdout
        if fallback and layer == "engine":
            raise ValueError("the requested engine branch is unavailable; refusing a mislabeled engine")
        match = re.search(rf"(?m)^Manifest ([1-9]\d*) \(", completed.stdout)
        if not match:
            raise ValueError(f"no confirmed manifest for depot {depot} ({layer} on {platform}/{branch})")
        print(f"{layer}: depot {depot} manifest {match[1]}{' (public fallback)' if fallback else ''}", flush=True)
    return scan(root)


def overlay_ids(game):
    extras = GAMES[game][len(CORE):]
    return ["base", "engine", "runtime", *extras]


def effective(layers, order, game):
    result = {}
    for layer in order:
        result.update(layers[layer])
    # The original Half-Life aggregate archive explicitly omits this tree.
    if game == "valve":
        result = {name: path for name, path in result.items() if not name.startswith("cstrike/")}
    return result


def normalize(layers):
    # The published install order is bottom-up; make its three shared packs
    # disjoint, giving shared paths to the winning depot in Steam's order.
    result = {layer: dict(files) for layer, files in layers.items()}
    for name in layers["runtime"]:
        result["engine"].pop(name, None)
        result["base"].pop(name, None)
    for name in layers["engine"]:
        result["base"].pop(name, None)
    # A cstrike tree originating in any shared depot cannot be selectively
    # suppressed by callers. Refuse publishing rather than ship a wrong recipe.
    for layer in CORE:
        for name in list(result[layer]):
            if name.startswith("cstrike/"):
                raise ValueError(f"unexpected cstrike content in shared layer {layer}")
    return result


def attrs(path):
    file = path.stat()
    return file.st_size, stat.S_IMODE(file.st_mode), sha(path)


def pack(output, files, level):
    expected = {}
    with lzma.open(output, "wb", preset=level) as compressed:
        with tarfile.open(fileobj=compressed, mode="w|", format=tarfile.GNU_FORMAT) as archive:
            for name, path in sorted(files.items()):
                size, mode, digest = attrs(path)
                entry = tarfile.TarInfo(name)
                entry.size, entry.mode = size, mode
                with path.open("rb") as stream:
                    archive.addfile(entry, stream)
                expected[name] = (size, mode, digest)
    actual = inventory(output)
    if actual != expected:
        raise ValueError(f"archive readback differs: {output.name}")
    return actual


def inventory(path, *, stock=False):
    actual = {}
    with lzma.open(path, "rb") as compressed:
        with tarfile.open(fileobj=compressed, mode="r|") as archive:
            for entry in archive:
                if entry.isdir():
                    continue
                name = entry.name.removeprefix("./") if stock else entry.name
                if not entry.isfile() or name in actual:
                    raise ValueError(f"invalid or duplicate member: {entry.name}")
                validate_name(name)
                with archive.extractfile(entry) as stream:
                    digest = hashlib.file_digest(stream, "sha256").hexdigest()
                actual[name] = (entry.size, entry.mode, digest)
        # Read through the XZ footer so structural corruption is detected.
        while compressed.read(1024 * 1024):
            pass
    return actual


def validate_install(game, platform, files, attrs_by_name):
    launcher, key, extension = PLATFORMS[platform][2:]
    if platform == "windows":
        # Reject genuinely different names which would overwrite each other
        # on Windows, including aliases in directory components.
        aliases = {}
        for name in files:
            parts = name.split("/")
            for count in range(1, len(parts) + 1):
                prefix = "/".join(parts[:count])
                previous = aliases.setdefault(prefix.casefold(), prefix)
                if previous != prefix:
                    raise ValueError(f"case collision for {game}: {previous}, {prefix}")
    liblist = f"{game}/liblist.gam"
    if not attrs_by_name.get(liblist, (0,))[0]:
        raise ValueError(f"missing {liblist}")
    content = files[liblist].read_text(encoding="latin-1")
    match = re.search(rf'(?im)^\s*{key}\s+"?([^"\s]+)', content)
    dll = match[1].replace("\\", "/") if match else ""
    if not re.fullmatch(rf"dlls/[A-Za-z0-9_.-]+\.{extension}", dll):
        raise ValueError(f"invalid GameDLL in {liblist}: {dll!r}")
    for path in (launcher, f"{game}/{dll}"):
        if not attrs_by_name.get(path, (0,))[0]:
            raise ValueError(f"missing {path} for {game}/{platform}")
    if not any(name.lower().endswith(".bsp") and PurePosixPath(name).parent.as_posix() == f"{game}/maps"
               and data[0] for name, data in attrs_by_name.items()):
        raise ValueError(f"no maps for {game}/{platform}")


def build(platform, branch, output, level):
    engine, redist = PLATFORMS[platform][:2]
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="goldsrc-components-", dir=output) as temporary:
        root = Path(temporary)
        depot_groups = {"base-common": (1,), "base-platform": (71,), "engine": (engine,), "runtime": (redist,),
                        **{game: (depot,) for game, depot in GAME_DEPOTS.items()}}
        raw = {layer: download(group, layer, platform, branch, root / layer)
               for layer, group in depot_groups.items()}
        raw["base"] = raw.pop("base-common") | raw.pop("base-platform")
        layers = normalize(raw)
        rows, packed, cache = [], {}, {}
        for layer in ALL:
            archive = root / filename(layer, platform, branch)
            packed[layer] = pack(archive, layers[layer], level)
            cache.update({path: packed[layer][name] for name, path in layers[layer].items()})
            rows.append(dict(id=layer, os=platform, arch="x86", asset=archive.name,
                             size=archive.stat().st_size, sha256=sha(archive), requires=requires(layer)))
        for game, order in GAMES.items():
            reference = effective(raw, overlay_ids(game), game)
            actual = {}
            for layer in order:
                actual.update(packed[layer])
            expected = {name: cache[path] if path in cache else attrs(path) for name, path in reference.items()}
            if actual != expected:
                raise ValueError(f"composition differs from stock overlay: {game}/{platform}/{branch}")
            validate_install(game, platform, reference, expected)
        for row in rows:
            shutil.move(root / row["asset"], output / row["asset"])
        write_index(output / f"components-{platform}.json", branch, rows)


def write_index(path, branch, rows):
    data = dict(schema_version=1, branch=branch, packages=rows,
                games=[dict(id=game, components=order) for game, order in GAMES.items()])
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def combine(branch, source, output):
    rows = []
    output.mkdir(parents=True, exist_ok=True)
    for platform in PLATFORMS:
        manifest = source / platform / f"components-{platform}.json"
        data = json.loads(manifest.read_text())
        if data.get("schema_version") != 1 or data.get("branch") != branch:
            raise ValueError(f"invalid platform manifest: {manifest}")
        packages = data["packages"]
        if [row["id"] for row in packages] != ALL:
            raise ValueError(f"unexpected package list: {manifest}")
        for row in packages:
            expected_name = filename(row["id"], platform, branch)
            path = manifest.parent / expected_name
            if row["asset"] != expected_name or row["os"] != platform or row["arch"] != "x86":
                raise ValueError(f"unexpected asset name/platform: {row}")
            if row["requires"] != requires(row["id"]) or path.stat().st_size != row["size"] or sha(path) != row["sha256"]:
                raise ValueError(f"invalid package metadata: {expected_name}")
        rows.extend(packages)
    for row in rows:
        shutil.copyfile(source / row["os"] / row["asset"], output / row["asset"])
    write_index(output / INDEX, branch, rows)


def compare(platform, branch, game, source, aggregate):
    rows = json.loads((source / f"components-{platform}.json").read_text())["packages"]
    by_id = {row["id"]: row for row in rows}
    merged = {}
    for layer in GAMES[game]:
        item = by_id[layer]
        name = filename(layer, platform, branch)
        path = source / name
        if item["asset"] != name or sha(path) != item["sha256"]:
            raise ValueError(f"unexpected asset bytes: {name}")
        merged.update(inventory(path))
    reference = inventory(aggregate, stock=True)
    if merged != reference:
        missing = sorted(reference.keys() - merged.keys())
        extra = sorted(merged.keys() - reference.keys())
        changed = sorted(name for name in merged.keys() & reference.keys()
                         if merged[name] != reference[name])
        raise ValueError(f"stock parity differs: missing={len(missing)} {missing[:5]}, "
                         f"extra={len(extra)} {extra[:5]}, changed={len(changed)} {changed[:5]}")
    print(f"Stock parity verified: {branch}/{platform}/{game}, {len(reference)} exact files")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    pack_parser = commands.add_parser("build")
    pack_parser.add_argument("platform", choices=PLATFORMS)
    pack_parser.add_argument("branch", choices=BRANCHES)
    pack_parser.add_argument("output", type=Path)
    pack_parser.add_argument("--compression", choices=("balanced", "maximum"), default="balanced")
    combine_parser = commands.add_parser("combine")
    combine_parser.add_argument("branch", choices=BRANCHES)
    combine_parser.add_argument("source", type=Path)
    combine_parser.add_argument("output", type=Path)
    compare_parser = commands.add_parser("compare")
    compare_parser.add_argument("platform", choices=PLATFORMS)
    compare_parser.add_argument("branch", choices=BRANCHES)
    compare_parser.add_argument("game", choices=GAMES)
    compare_parser.add_argument("source", type=Path)
    compare_parser.add_argument("aggregate", type=Path)
    args = parser.parse_args()
    if args.command == "build":
        level = 6 if args.compression == "balanced" else (9 | lzma.PRESET_EXTREME)
        build(args.platform, args.branch, args.output, level)
    elif args.command == "combine":
        combine(args.branch, args.source, args.output)
    else:
        compare(args.platform, args.branch, args.game, args.source, args.aggregate)


if __name__ == "__main__":
    main()
