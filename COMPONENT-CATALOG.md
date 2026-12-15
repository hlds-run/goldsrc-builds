# GoldSrc component catalog v1

This contract is for installers and maintainers. To download a finished server, use the [server catalog](README.md#server-catalog) instead.

## Release discovery

| Steam branch | Full archives | Split components | Component manifest |
| --- | --- | --- | --- |
| public | [public](https://github.com/hlds-run/goldsrc-builds/releases/tag/public) | [components-public](https://github.com/hlds-run/goldsrc-builds/releases/tag/components-public) | [goldsrc-components-v1.json](https://github.com/hlds-run/goldsrc-builds/releases/download/components-public/goldsrc-components-v1.json) |
| steam_legacy | [steam_legacy](https://github.com/hlds-run/goldsrc-builds/releases/tag/steam_legacy) | [components-steam_legacy](https://github.com/hlds-run/goldsrc-builds/releases/tag/components-steam_legacy) | [goldsrc-components-v1.json](https://github.com/hlds-run/goldsrc-builds/releases/download/components-steam_legacy/goldsrc-components-v1.json) |

GitHub Releases' latest endpoint points to the stable **full** public archives. It is not a component discovery API. Request the exact component tag and resolve its **uploaded assets** by name through the [GitHub Releases API](https://docs.github.com/en/rest/releases/releases#get-a-release-by-tag-name); the automatically generated source archives are not component payloads. Treat release metadata and the manifest as one snapshot; do not combine cached metadata from different snapshots.

## Format and integrity

The top-level object contains schema_version (integer 1), branch (public or steam_legacy), packages (array), and games (array). Each package is identified by the tuple (id, os, arch). The os value is linux or windows and arch is x86: the target server architecture, not the architecture of the installer itself.

| Package field | Meaning |
| --- | --- |
| id | Layer identifier, e.g. runtime, engine, base, or a game ID such as cstrike |
| asset | Exact .tar.xz asset basename; no directory or download URL |
| size | Compressed asset length in bytes, as a positive integer |
| sha256 | Lowercase, 64-character hexadecimal SHA-256 of the entire compressed archive |
| requires | Array of layer IDs required on the same branch, OS and architecture |

Each games row consists of id and components, an **ordered** list of layer IDs. The packages array order is not the installation order. Reject unknown schema versions, unexpected branches, missing or duplicate assets or package tuples, and recipes with missing dependencies or dependencies not installed earlier in the recipe.

For this repository, GitHub's uploaded asset metadata includes a digest prefixed by sha256:. Verify the manifest download against its release asset digest; for every archive, match its name, size and digest to the manifest and verify the actual downloaded bytes before extracting. A digest is an integrity check against the trusted release metadata, not an independent authenticity guarantee. Do not fetch arbitrary URLs from a catalog; use the corresponding release asset's GitHub download URL. Never take a checksum failure, an invalid catalog, or a rate limit as permission to silently use another branch.

## Installation order and branch semantics

The catalog recipes are complete stock installations:

- Half-Life Deathmatch (valve): runtime → engine → base.
- CS 1.6 (cstrike), Day of Defeat (dod), Team Fortress Classic (tfc), Deathmatch Classic (dmc), Ricochet (ricochet), and Opposing Force (gearbox): runtime → engine → base → selected game.
- Condition Zero (czero): runtime → engine → base → cstrike → czero.

The runtime pack contains Steam runtime files, the engine pack the selected HLDS version, and base the shared Half-Life files. Game packs are not complete servers. The contents of each tarball are relative to the server root. Use an empty target directory, reject archive paths escaping that directory, and apply layers in order; an approved later layer can replace paths from an earlier layer. Do not mix OSes or branches, apply CZ before CS, or read an asset's own OS label as a promise of interoperability with third-party mods or replacement engines.

In steam_legacy, the engine **must** come from the legacy Steam depot; the producer refuses a fallback. The releases currently use build 8684 on both legacy platforms, and public builds 10211 (Linux) and 10210 (Windows). Half-Life, CS 1.6, TFC and CZ have distinct legacy game content in this snapshot. DoD, Deathmatch Classic, Ricochet and Opposing Force are built with their public game depots where Steam does not provide a separate legacy manifest; they still run on the legacy engine in that recipe. The Steam runtimes may also be shared. Equality of some asset hashes does not change the recipe or justify branch mixing.

## Read-only compatibility check

From this repository, run:

```sh
python3 scripts/check-published-catalog.py
```

This checks the two live component manifests and their release asset metadata, validates the matrix and recipe order, and confirms that GitHub's latest release still points to public. It does not download the large archives, alter anything remotely, or test HLDS at runtime.
