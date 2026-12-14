# GoldSrc Builds

Stock Half-Life Dedicated Server (Steam App **90**) packages for **Half-Life (valve)** and **Counter-Strike 1.6 (cstrike)**, both on **Windows x86** and **Linux x86**. No ReHLDS, Metamod or AMX Mod X.

## Downloads

See [GitHub Releases](https://github.com/hlds-run/goldsrc-builds/releases). Choose the archive for the target server operating system and verify it against `SHA256SUMS.txt`. Extract with `tar -xJf <archive>` or an xz-compatible unpacker. The cstrike package includes its required valve base.

## Manual GitHub Actions run

Open **Actions → Build clean HLDS packages → Run workflow** on `main`. Enable **Publish the four verified stock HLDS archives as a release** to publish; leave it off for a verification-only run. No schedules or push triggers. CI verifies archives and checksums; it does not start a multiplayer server.

## Build locally

Install [DepotDownloader 3.4.0](https://github.com/SteamRE/DepotDownloader/releases/tag/DepotDownloader_3.4.0), GNU tar, xz and coreutils on Linux or WSL. Run `DEPOTDOWNLOADER=/path/to/DepotDownloader bash scripts/build.sh linux` or substitute `windows` for the target platform. Output is written to `dist/`. Files are downloaded directly from the public Steam branch, so upstream changes can change the next build. The archive uses xz `-9e`.

The repository tracks the build recipe only, not Valve files. Release builds are limited to the four stock dedicated-server packages above; do not extend distribution to other depots or variants without checking their terms.
