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
| 🪖 **Day of Defeat** | `dod` | 31 | — | — | 🧪 Validation queued |
| 🚩 **Team Fortress Classic** | `tfc` | 21 | — | — | 🧪 Validation queued |
| 🏆 **Deathmatch Classic** | `dmc` | 41 | — | — | 🧪 Validation queued |
| 💿 **Ricochet** | `ricochet` | 61 | — | — | 🧪 Validation queued |
| 🔬 **Half-Life: Opposing Force** | `gearbox` | 51 | — | — | 🧪 Validation queued |
| 🛡️ **Counter-Strike: Condition Zero** | `czero` | 81 | — | — | 🧪 Validation queued |

Sizes are for compressed archives and may change with upstream Steam updates. A dash means no verified size yet. Follow the [candidate build results](https://github.com/hlds-run/goldsrc-builds/actions/workflows/validate-games.yml) for the additional games. Condition Zero is tested with the Counter-Strike base as well.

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
