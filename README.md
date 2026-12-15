# GoldSrc Builds

[![Build clean HLDS packages](https://github.com/hlds-run/goldsrc-builds/actions/workflows/build.yml/badge.svg)](https://github.com/hlds-run/goldsrc-builds/actions/workflows/build.yml)
[![Releases](https://img.shields.io/badge/downloads-GitHub%20Releases-blue)](https://github.com/hlds-run/goldsrc-builds/releases)
[![Platforms: Linux x86 and Windows x86](https://img.shields.io/badge/platforms-Linux%20x86%20%7C%20Windows%20x86-informational)](#server-catalog)
[![Archive format: tar.xz](https://img.shields.io/badge/archive-tar.xz-555)](#downloads)

Stock dedicated servers for classic GoldSrc games, assembled from Steam depots of Half-Life Dedicated Server (App **90**). No ReHLDS, Metamod, AMX Mod X, or client launchers.

## Server catalog

| Game | Directory | Depot | `public` Linux x86 | `public` Windows x86 | `steam_legacy` Linux x86 | `steam_legacy` Windows x86 |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| **Half-Life Deathmatch** | `valve` | 71 | [~231 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49401211617#summary-152051242273) · [Steam](#valve-public-linux) | [~219 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49401211617#summary-152051242761) · [Steam](#valve-public-windows) | [~211 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49409779349#summary-152147730579) · [Steam](#valve-steam-legacy-linux) | [~202 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49409779349#summary-152147729897) · [Steam](#valve-steam-legacy-windows) |
| **Counter-Strike 1.6** | `cstrike` | 11 | [~335 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49401211617#summary-152051242273) · [Steam](#cstrike-public-linux) | [~323 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49401211617#summary-152051242761) · [Steam](#cstrike-public-windows) | [~315 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49409779349#summary-152147730579) · [Steam](#cstrike-steam-legacy-linux) | [~305 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49409779349#summary-152147729897) · [Steam](#cstrike-steam-legacy-windows) |
| **Day of Defeat** | `dod` | 31 | [397.1 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49408893602#summary-152081177444) · [Steam](#dod-public-linux) | [384.9 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49408893602#summary-152081178113) · [Steam](#dod-public-windows) | Not tested · [Steam](#dod-steam-legacy-linux) | Not tested · [Steam](#dod-steam-legacy-windows) |
| **Team Fortress Classic** | `tfc` | 21 | [275.8 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49408893602#summary-152081177444) · [Steam](#tfc-public-linux) | [263.8 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49408893602#summary-152081178113) · [Steam](#tfc-public-windows) | Not tested · [Steam](#tfc-steam-legacy-linux) | Not tested · [Steam](#tfc-steam-legacy-windows) |
| **Deathmatch Classic** | `dmc` | 41 | [247.4 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49408893602#summary-152081177444) · [Steam](#dmc-public-linux) | [235.2 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49408893602#summary-152081178113) · [Steam](#dmc-public-windows) | Not tested · [Steam](#dmc-steam-legacy-linux) | Not tested · [Steam](#dmc-steam-legacy-windows) |
| **Ricochet** | `ricochet` | 61 | [234.9 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49408893602#summary-152081177444) · [Steam](#ricochet-public-linux) | [222.7 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49408893602#summary-152081178113) · [Steam](#ricochet-public-windows) | Not tested · [Steam](#ricochet-steam-legacy-linux) | Not tested · [Steam](#ricochet-steam-legacy-windows) |
| **Half-Life: Opposing Force** | `gearbox` | 51 | [340.5 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49408893602#summary-152081177444) · [Steam](#gearbox-public-linux) | [328.3 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49408893602#summary-152081178113) · [Steam](#gearbox-public-windows) | Not tested · [Steam](#gearbox-steam-legacy-linux) | Not tested · [Steam](#gearbox-steam-legacy-windows) |
| **Counter-Strike: Condition Zero** | `czero` | 81 | [490.8 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49408893602#summary-152081177444) · [Steam](#czero-public-linux) | [478.7 MiB](https://github.com/hlds-run/goldsrc-builds/actions/runs/49408893602#summary-152081178113) · [Steam](#czero-public-windows) | Not tested · [Steam](#czero-steam-legacy-linux) | Not tested · [Steam](#czero-steam-legacy-windows) |

Sizes are for compressed archives and may change with upstream Steam updates. Size links are **CI results**. Use **Steam** to get the matching build from Steam. Published binary assets, when available, are listed under [GitHub Releases](https://github.com/hlds-run/goldsrc-builds/releases). See the [validation run](https://github.com/hlds-run/goldsrc-builds/actions/runs/49408893602) for exact byte sizes and SHA-256 checksums of the six additional games. CI verification does not imply a release download is available. Condition Zero is tested with the Counter-Strike base as well.

A depot in the Steam catalog does not guarantee a usable standalone archive. Additional games are checked on both platforms before being added to the release set. This list is for the original GoldSrc servers; it does not cover Source editions or third-party mods.

## Downloads

Open [GitHub Releases](https://github.com/hlds-run/goldsrc-builds/releases), pick the archive for your game and platform, and download `SHA256SUMS.txt` alongside it. On Linux, compare `sha256sum <archive>` against its entry and extract with `tar -xJf <archive>`. On Windows, use `Get-FileHash <archive> -Algorithm SHA256` and an xz-compatible unpacker. The Counter-Strike 1.6 package includes its required Half-Life base.

## Download directly from Steam

A **Steam** link in the table jumps to the command for that exact game, branch and target platform. It downloads from Steam, then verifies and packs the files locally; it is not a GitHub Release asset.

Run on Linux or WSL with Git, GNU tar, xz and coreutils. Install [DepotDownloader 3.4.0](https://github.com/SteamRE/DepotDownloader/releases/tag/DepotDownloader_3.4.0), then clone this repository. Set `DEPOTDOWNLOADER` to the installed executable if it is not on `PATH`.

```sh
git clone https://github.com/hlds-run/goldsrc-builds.git
cd goldsrc-builds
export DEPOTDOWNLOADER=/path/to/DepotDownloader
```

For `steam_legacy`, shared depots may still use public content when Steam does not provide a separate manifest. The script refuses an engine fallback. The six other games have not been CI-verified on `steam_legacy`.

### `valve`

#### valve public linux

```sh
bash scripts/build.sh linux dist/valve/public/linux public valve
```

#### valve public windows

```sh
bash scripts/build.sh windows dist/valve/public/windows public valve
```

#### valve steam-legacy linux

```sh
bash scripts/build.sh linux dist/valve/steam_legacy/linux steam_legacy valve
```

#### valve steam-legacy windows

```sh
bash scripts/build.sh windows dist/valve/steam_legacy/windows steam_legacy valve
```

### `cstrike`

#### cstrike public linux

```sh
bash scripts/build.sh linux dist/cstrike/public/linux public cstrike
```

#### cstrike public windows

```sh
bash scripts/build.sh windows dist/cstrike/public/windows public cstrike
```

#### cstrike steam-legacy linux

```sh
bash scripts/build.sh linux dist/cstrike/steam_legacy/linux steam_legacy cstrike
```

#### cstrike steam-legacy windows

```sh
bash scripts/build.sh windows dist/cstrike/steam_legacy/windows steam_legacy cstrike
```

### `dod`

#### dod public linux

```sh
bash scripts/build.sh linux dist/dod/public/linux public dod
```

#### dod public windows

```sh
bash scripts/build.sh windows dist/dod/public/windows public dod
```

#### dod steam-legacy linux

```sh
bash scripts/build.sh linux dist/dod/steam_legacy/linux steam_legacy dod
```

#### dod steam-legacy windows

```sh
bash scripts/build.sh windows dist/dod/steam_legacy/windows steam_legacy dod
```

### `tfc`

#### tfc public linux

```sh
bash scripts/build.sh linux dist/tfc/public/linux public tfc
```

#### tfc public windows

```sh
bash scripts/build.sh windows dist/tfc/public/windows public tfc
```

#### tfc steam-legacy linux

```sh
bash scripts/build.sh linux dist/tfc/steam_legacy/linux steam_legacy tfc
```

#### tfc steam-legacy windows

```sh
bash scripts/build.sh windows dist/tfc/steam_legacy/windows steam_legacy tfc
```

### `dmc`

#### dmc public linux

```sh
bash scripts/build.sh linux dist/dmc/public/linux public dmc
```

#### dmc public windows

```sh
bash scripts/build.sh windows dist/dmc/public/windows public dmc
```

#### dmc steam-legacy linux

```sh
bash scripts/build.sh linux dist/dmc/steam_legacy/linux steam_legacy dmc
```

#### dmc steam-legacy windows

```sh
bash scripts/build.sh windows dist/dmc/steam_legacy/windows steam_legacy dmc
```

### `ricochet`

#### ricochet public linux

```sh
bash scripts/build.sh linux dist/ricochet/public/linux public ricochet
```

#### ricochet public windows

```sh
bash scripts/build.sh windows dist/ricochet/public/windows public ricochet
```

#### ricochet steam-legacy linux

```sh
bash scripts/build.sh linux dist/ricochet/steam_legacy/linux steam_legacy ricochet
```

#### ricochet steam-legacy windows

```sh
bash scripts/build.sh windows dist/ricochet/steam_legacy/windows steam_legacy ricochet
```

### `gearbox`

#### gearbox public linux

```sh
bash scripts/build.sh linux dist/gearbox/public/linux public gearbox
```

#### gearbox public windows

```sh
bash scripts/build.sh windows dist/gearbox/public/windows public gearbox
```

#### gearbox steam-legacy linux

```sh
bash scripts/build.sh linux dist/gearbox/steam_legacy/linux steam_legacy gearbox
```

#### gearbox steam-legacy windows

```sh
bash scripts/build.sh windows dist/gearbox/steam_legacy/windows steam_legacy gearbox
```

### `czero`

#### czero public linux

```sh
bash scripts/build.sh linux dist/czero/public/linux public czero
```

#### czero public windows

```sh
bash scripts/build.sh windows dist/czero/public/windows public czero
```

#### czero steam-legacy linux

```sh
bash scripts/build.sh linux dist/czero/steam_legacy/linux steam_legacy czero
```

#### czero steam-legacy windows

```sh
bash scripts/build.sh windows dist/czero/steam_legacy/windows steam_legacy czero
```

## Build or verify on demand

Open [Actions → Build clean HLDS packages](https://github.com/hlds-run/goldsrc-builds/actions/workflows/build.yml) → **Run workflow** on `main`. Select **Steam branch**: `public` (default) or `steam_legacy` (pre-25th Anniversary engine). The publish checkbox applies only to `public`; legacy runs verify the archives without uploading them. Steam shared depots may use their public manifests when no legacy manifest exists, but the workflow rejects a fallback of the engine itself. There are no scheduled or push-triggered builds. Archive validation checks files and checksums; it does not assert that a multiplayer server was started.

Locally, install [DepotDownloader 3.4.0](https://github.com/SteamRE/DepotDownloader/releases/tag/DepotDownloader_3.4.0), GNU tar, xz, and coreutils on Linux or WSL:

```sh
DEPOTDOWNLOADER=/path/to/DepotDownloader bash scripts/build.sh linux
DEPOTDOWNLOADER=/path/to/DepotDownloader bash scripts/build.sh windows
DEPOTDOWNLOADER=/path/to/DepotDownloader bash scripts/build.sh linux dist/steam_legacy steam_legacy
```

Output is written to `dist/`. Builds use `xz -9e`; upstream updates may change future archives. Git tracks only the build recipe. See [Valve’s dedicated server list](https://developer.valvesoftware.com/wiki/Dedicated_Servers_List) for install targets.
