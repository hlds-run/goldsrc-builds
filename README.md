# GoldSrc Builds

[![Build clean HLDS packages](https://github.com/hlds-run/goldsrc-builds/actions/workflows/build.yml/badge.svg)](https://github.com/hlds-run/goldsrc-builds/actions/workflows/build.yml)
[![Releases](https://img.shields.io/badge/downloads-GitHub%20Releases-blue)](https://github.com/hlds-run/goldsrc-builds/releases)
[![Platforms: Linux x86 and Windows x86](https://img.shields.io/badge/platforms-Linux%20x86%20%7C%20Windows%20x86-informational)](#server-catalog)
[![Archive format: tar.xz](https://img.shields.io/badge/archive-tar.xz-555)](#downloads)

Stock dedicated servers for classic GoldSrc games, assembled from Steam depots of Half-Life Dedicated Server (App **90**). No ReHLDS, Metamod, AMX Mod X, or client launchers.

## Server catalog

| Game | Directory | Depot | 🐧 Linux x86 | 🪟 Windows x86 | Status |
| :--- | :--- | ---: | ---: | ---: | :--- |
| ⚛️ **Half-Life Deathmatch** | `valve` | 71 | ~231 MiB | ~219 MiB | ✅ CI verified |
| 🎯 **Counter-Strike 1.6** | `cstrike` | 11 | ~335 MiB | ~323 MiB | ✅ CI verified |
| 🪖 **Day of Defeat** | `dod` | 31 | 397.1 MiB | 384.9 MiB | ✅ CI verified · not published |
| 🚩 **Team Fortress Classic** | `tfc` | 21 | 275.8 MiB | 263.8 MiB | ✅ CI verified · not published |
| 🏆 **Deathmatch Classic** | `dmc` | 41 | 247.4 MiB | 235.2 MiB | ✅ CI verified · not published |
| 💿 **Ricochet** | `ricochet` | 61 | 234.9 MiB | 222.7 MiB | ✅ CI verified · not published |
| 🔬 **Half-Life: Opposing Force** | `gearbox` | 51 | 340.5 MiB | 328.3 MiB | ✅ CI verified · not published |
| 🛡️ **Counter-Strike: Condition Zero** | `czero` | 81 | 490.8 MiB | 478.7 MiB | ✅ CI verified · not published |

Sizes are for compressed archives and may change with upstream Steam updates. See the [validation run](https://github.com/hlds-run/goldsrc-builds/actions/runs/49408893602) for exact byte sizes and SHA-256 checksums of the six additional games. CI verification does not imply a release download is available. Condition Zero is tested with the Counter-Strike base as well.

A depot in the Steam catalog does not guarantee a usable standalone archive. Additional games are checked on both platforms before being added to the release set. This list is for the original GoldSrc servers; it does not cover Source editions or third-party mods.

## Downloads

Open [GitHub Releases](https://github.com/hlds-run/goldsrc-builds/releases), pick the archive for your game and platform, and download `SHA256SUMS.txt` alongside it. On Linux, compare `sha256sum <archive>` against its entry and extract with `tar -xJf <archive>`. On Windows, use `Get-FileHash <archive> -Algorithm SHA256` and an xz-compatible unpacker. The Counter-Strike 1.6 package includes its required Half-Life base.

## Build or verify on demand

Open [Actions → Build clean HLDS packages](https://github.com/hlds-run/goldsrc-builds/actions/workflows/build.yml) → **Run workflow** on `main`. Select **Steam branch**: `public` (default) or `steam_legacy` (pre-25th Anniversary engine). The publish checkbox applies only to `public`; legacy runs verify the archives without uploading them. Steam shared depots may use their public manifests when no legacy manifest exists, but the workflow rejects a fallback of the engine itself. There are no scheduled or push-triggered builds. Archive validation checks files and checksums; it does not assert that a multiplayer server was started.

Locally, install [DepotDownloader 3.4.0](https://github.com/SteamRE/DepotDownloader/releases/tag/DepotDownloader_3.4.0), GNU tar, xz, and coreutils on Linux or WSL:

```sh
DEPOTDOWNLOADER=/path/to/DepotDownloader bash scripts/build.sh linux
DEPOTDOWNLOADER=/path/to/DepotDownloader bash scripts/build.sh windows
DEPOTDOWNLOADER=/path/to/DepotDownloader bash scripts/build.sh linux dist/steam_legacy steam_legacy
```

Output is written to `dist/`. Builds use `xz -9e`; upstream updates may change future archives. Git tracks only the build recipe. See [Valve’s dedicated server list](https://developer.valvesoftware.com/wiki/Dedicated_Servers_List) for install targets.
