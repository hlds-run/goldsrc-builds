# GoldSrc Builds

[![Build clean HLDS packages](https://github.com/hlds-run/goldsrc-builds/actions/workflows/build.yml/badge.svg)](https://github.com/hlds-run/goldsrc-builds/actions/workflows/build.yml)
[![Releases](https://img.shields.io/badge/downloads-GitHub%20Releases-blue)](https://github.com/hlds-run/goldsrc-builds/releases)
[![Platforms: Linux x86 and Windows x86](https://img.shields.io/badge/platforms-Linux%20x86%20%7C%20Windows%20x86-informational)](#server-catalog)
[![Archive format: tar.xz](https://img.shields.io/badge/archive-tar.xz-555)](#downloads)

Stock dedicated servers for classic GoldSrc games, assembled from Steam depots of Half-Life Dedicated Server (App **90**). No ReHLDS, Metamod, AMX Mod X, or client launchers.

## Server catalog

| Game | Directory | Depot | `public` Linux x86 | `public` Windows x86 | `steam_legacy` Linux x86 | `steam_legacy` Windows x86 |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| **Half-Life Deathmatch** | `valve` | 71 | [~231 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49401211617#summary-152051242273) | [~219 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49401211617#summary-152051242761) | [~211 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49409779349#summary-152147730579) | [~202 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49409779349#summary-152147729897) |
| **Counter-Strike 1.6** | `cstrike` | 11 | [~335 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49401211617#summary-152051242273) | [~323 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49401211617#summary-152051242761) | [~315 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49409779349#summary-152147730579) | [~305 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49409779349#summary-152147729897) |
| **Day of Defeat** | `dod` | 31 | [397.1 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49408893602#summary-152081177444) | [384.9 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49408893602#summary-152081178113) | Not tested | Not tested |
| **Team Fortress Classic** | `tfc` | 21 | [275.8 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49408893602#summary-152081177444) | [263.8 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49408893602#summary-152081178113) | Not tested | Not tested |
| **Deathmatch Classic** | `dmc` | 41 | [247.4 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49408893602#summary-152081177444) | [235.2 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49408893602#summary-152081178113) | Not tested | Not tested |
| **Ricochet** | `ricochet` | 61 | [234.9 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49408893602#summary-152081177444) | [222.7 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49408893602#summary-152081178113) | Not tested | Not tested |
| **Half-Life: Opposing Force** | `gearbox` | 51 | [340.5 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49408893602#summary-152081177444) | [328.3 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49408893602#summary-152081178113) | Not tested | Not tested |
| **Counter-Strike: Condition Zero** | `czero` | 81 | [490.8 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49408893602#summary-152081177444) | [478.7 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49408893602#summary-152081178113) | Not tested | Not tested |

Sizes are for compressed archives and may change with upstream Steam updates. Size links labeled here are **CI results, not downloads**. Published binary assets, when available, are listed under [GitHub Releases](https://github.com/hlds-run/goldsrc-builds/releases). See the [validation run](https://github.com/hlds-run/goldsrc-builds/actions/runs/49408893602) for exact byte sizes and SHA-256 checksums of the six additional games. CI verification does not imply a release download is available. Condition Zero is tested with the Counter-Strike base as well.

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
