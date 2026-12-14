# GoldSrc Builds

Manually assemble stock Half-Life Dedicated Server (Steam App **90**)
packages for **Half-Life (valve)** and **Counter-Strike 1.6 (cstrike)**, both
on **Windows x86** and **Linux x86**. No ReHLDS, Metamod, or AMX Mod X.

This repository contains the assembly recipe, not Valve files. The
[Steam Subscriber Agreement](https://store.steampowered.com/agreement/)
allows use of Valve dedicated-server software to host games. We have
not established permission to redistribute full Steam depots, so CI does
not upload the server archives or publish them in Releases.

## Manual GitHub Actions run

Open **Actions → Build clean HLDS packages → Run workflow**. The workflow
runs only on manual dispatch, builds four archives in ephemeral runners,
checks their contents and displays sizes and SHA-256 sums in the summary.
It doesn't run an actual multiplayer server.

## Get archives for your own server

Install [DepotDownloader 3.4.0](https://github.com/SteamRE/DepotDownloader/releases/tag/DepotDownloader_3.4.0)
and GNU tar, xz, and coreutils on Linux or WSL. Run from this repository:

```sh
DEPOTDOWNLOADER=/path/to/DepotDownloader bash scripts/build.sh linux
DEPOTDOWNLOADER=/path/to/DepotDownloader bash scripts/build.sh windows
(cd dist && sha256sum -c sha256-linux.txt && sha256sum -c sha256-windows.txt)
```

Files are downloaded directly from Steam's public branch. Live upstream
updates may change the output. The script uses `tar.xz` with `xz -9e` and
excludes downloader bookkeeping. Each archive is standalone; the cstrike
package also contains the stock valve base it needs. Extract with
`tar -xJf <archive>` on Linux or use an xz-compatible unpacker on Windows.

### Adding game targets

Check [Valve's supported server games](https://help.steampowered.com/en/faqs/view/081A-106F-B906-1A7A)
and document the shared and mod-specific depots, launcher, GameDLL, and one
stock map. Add a target only after a manual Steam-backed run validates
both platforms. Branches or depots not accessible as an anonymous
dedicated server are out of scope until their supported access is verified.
