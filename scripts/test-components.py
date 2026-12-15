#!/usr/bin/env python3
"""Exercise the actual build + combine commands without external downloads."""
import hashlib
import json
import io
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest

SCRIPT = Path(__file__).with_name("build-components.py")
FAKE = r'''#!/usr/bin/env python3
import os
from pathlib import Path
import sys
args = sys.argv
depot = args[args.index("-depot")+1]
platform = args[args.index("-os")+1]
branch = args[args.index("-branch")+1]
root = Path(args[args.index("-dir")+1])
extension, key, launcher = ("so", "gamedll_linux", "hlds_linux") if platform == "linux" else ("dll", "gamedll", "hlds.exe")
def put(path, content):
    path = root / path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
if os.environ.get("TEST_NO_MANIFEST") != depot:
    print(f"Manifest {12300+int(depot)} (fixture)")
if branch == "steam_legacy" and depot in ("31", os.environ.get("TEST_ENGINE_FALLBACK")):
    print(f'Warning: Depot {depot} does not have branch named "steam_legacy". Trying public branch.')
if depot in ("4", "5"):
    put(launcher, f"{platform} {branch}")
    (root / launcher).chmod(0o755)
if depot in ("1", "4", "5", "1004", "1006", "11", "81"):
    put("overlay.txt", depot)
if depot in ("1004", "1006", "71"):
    put(f"dependency-{depot}.txt", depot)
mod = {"1":"valve","11":"cstrike","31":"dod","21":"tfc","41":"dmc","61":"ricochet","51":"gearbox","81":"czero"}.get(depot)
if mod:
    put(f"{mod}/liblist.gam", f'{key} "dlls\\fixture.{extension}"')
    put(f"{mod}/maps/fixture.bsp", mod)
    put(f"{mod}/dlls/fixture.{extension}", mod)
put(".DepotDownloader/private", "do not ship")
'''


class ComponentsTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        fake = self.root / "DepotDownloader"
        fake.write_text(FAKE)
        fake.chmod(0o755)
        self.environment = dict(os.environ, DEPOTDOWNLOADER=str(fake))

    def command(self, *args, **changes):
        return subprocess.run([sys.executable, SCRIPT, *args], env=dict(self.environment, **changes),
                              text=True, capture_output=True, check=False)

    def test_build_combine_and_install_every_game(self):
        for branch in ("public", "steam_legacy"):
            with self.subTest(branch=branch):
                for platform in ("linux", "windows"):
                    proc = self.command("build", platform, branch, self.root / branch / platform)
                    self.assertEqual(proc.returncode, 0, proc.stderr)
                output = self.root / (branch + "-assets")
                proc = self.command("combine", branch, self.root / branch, output)
                self.assertEqual(proc.returncode, 0, proc.stderr)
                index = json.loads((output / "goldsrc-components-v1.json").read_text())
                self.assertEqual(index["schema_version"], 1)
                self.assertEqual(index["branch"], branch)
                self.assertEqual(len(index["packages"]), 20)
                self.assertEqual(len(index["games"]), 8)
                for platform in ("linux", "windows"):
                    packages = {row["id"]: row for row in index["packages"] if row["os"] == platform}
                    launcher = "hlds_linux" if platform == "linux" else "hlds.exe"
                    runtime = b"1006" if platform == "linux" else b"1004"
                    for game in index["games"]:
                        assembled = {}
                        installed = set()
                        for component in game["components"]:
                            package = packages[component]
                            self.assertLessEqual(set(package["requires"]), installed)
                            installed.add(component)
                            path = output / package["asset"]
                            self.assertEqual(path.stat().st_size, package["size"])
                            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), package["sha256"])
                            with tarfile.open(path, "r:xz") as archive:
                                for entry in archive:
                                    assembled[entry.name] = archive.extractfile(entry).read()
                        self.assertEqual(assembled[launcher], f"{platform} {branch}".encode())
                        self.assertNotIn(".DepotDownloader/private", assembled)
                        expected = {"czero": b"81", "cstrike": b"11"}.get(game["id"], runtime)
                        self.assertEqual(assembled["overlay.txt"], expected)
                        self.assertEqual("cstrike/liblist.gam" in assembled, game["id"] in ("cstrike", "czero"))
                # GNU tar's stock producer archives every name beneath './'.
                ref = self.root / "aggregate.tar.xz"
                rows = {row["id"]: row for row in index["packages"] if row["os"] == "linux"}
                files = {}
                for layer in ("runtime", "engine", "base"):
                    with tarfile.open(output / rows[layer]["asset"], "r:xz") as pack:
                        for member in pack:
                            files[member.name] = member.mode, pack.extractfile(member).read()
                with tarfile.open(ref, "w:xz", format=tarfile.GNU_FORMAT) as stock:
                    for name, (mode, content) in files.items():
                        member = tarfile.TarInfo("./" + name)
                        member.size, member.mode = len(content), mode
                        stock.addfile(member, io.BytesIO(content))
                result = self.command("compare", "linux", branch, "valve", self.root / branch / "linux", ref)
                self.assertEqual(result.returncode, 0, result.stderr)
                source_pack = next((self.root / branch / "linux").glob("*.tar.xz"))
                source_pack.write_bytes(b"corrupted")
                proc = self.command("combine", branch, self.root / branch, self.root / "corrupt")
                self.assertNotEqual(proc.returncode, 0)
                self.assertEqual(list((self.root / "corrupt").iterdir()), [])

    def test_fails_closed_on_missing_depot_or_engine_fallback(self):
        for change in ({"TEST_ENGINE_FALLBACK": "4"}, {"TEST_NO_MANIFEST": "81"}):
            result = self.command("build", "linux", "steam_legacy", self.root / "out", **change)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(list((self.root / "out").iterdir()), [])


if __name__ == "__main__":
    unittest.main()
