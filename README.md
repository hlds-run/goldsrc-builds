# GoldSrc Builds

[![Build clean HLDS packages](https://github.com/hlds-run/goldsrc-builds/actions/workflows/build.yml/badge.svg)](https://github.com/hlds-run/goldsrc-builds/actions/workflows/build.yml)
[![Releases](https://img.shields.io/badge/downloads-GitHub%20Releases-blue)](https://github.com/hlds-run/goldsrc-builds/releases)
[![Platforms: Linux x86 and Windows x86](https://img.shields.io/badge/platforms-Linux%20x86%20%7C%20Windows%20x86-informational)](#server-catalog)
[![Archive format: tar.xz](https://img.shields.io/badge/archive-tar.xz-555)](#downloads)

Stock dedicated servers for classic GoldSrc games, assembled from the public Steam branch of Half-Life Dedicated Server (App **90**). No ReHLDS, Metamod, AMX Mod X, or client launchers.

## Server catalog

| Game | Server directory | Steam game depot | Linux x86 / Windows x86 |
| --- | --- | ---: | --- |
| Half-Life Deathmatch | `valve` | 71 | Initial release target |
| Counter-Strike 1.6 | `cstrike` | 11 | Initial release target |
| Day of Defeat | `dod` | 31 | Next validation target |
| Team Fortress Classic | `tfc` | 21 | Candidate |
| Deathmatch Classic | `dmc` | 41 | Candidate |
| Ricochet | `ricochet` | 61 | Candidate |
| Half-Life: Opposing Force | `gearbox` | 51 | Candidate |
| Counter-Strike: Condition Zero | `czero` | 81 | Candidate; also requires the Counter-Strike base |

A depot in the Steam catalog does not guarantee a usable standalone archive. Additional games are checked on both platforms before being added to the release set. This list is for the original GoldSrc servers; it does not cover Source editions or third-party mods.

## Downloads

Open [GitHub Releases](https://github.com/hlds-run/goldsrc-builds/releases), pick the archive for your game and platform, and download `SHA256SUMS.txt` alongside it. On Linux, compare `sha256sum <archive>` against its entry and extract with `tar -xJf <archive>`. On Windows, use `Get-FileHash <archive> -Algorithm SHA256` and an xz-compatible unpacker. The Counter-Strike 1.6 package includes its required Half-Life base.

## Build or verify on demand

Open [Actions → Build clean HLDS packages](https://github.com/hlds-run/goldsrc-builds/actions/workflows/build.yml) → **Run workflow** on `main`. Enable the publish checkbox to release the four initial archives; leave it off for a verification-only run. There are no scheduled or push-triggered builds. Archive validation checks files and checksums; it does not assert that a multiplayer server was started.

Locally, install [DepotDownloader 3.4.0](https://github.com/SteamRE/DepotDownloader/releases/tag/DepotDownloader_3.4.0), GNU tar, xz, and coreutils on Linux or WSL:

```sh
DEPOTDOWNLOADER=/path/to/DepotDownloader bash scripts/build.sh linux
DEPOTDOWNLOADER=/path/to/DepotDownloader bash scripts/build.sh windows
```

Output is written to `dist/`. Builds use `xz -9e`; upstream updates may change future archives. Git tracks only the build recipe. See [Valve’s dedicated server list](https://developer.valvesoftware.com/wiki/Dedicated_Servers_List) for install targets.
