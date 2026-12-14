#!/usr/bin/env bash
set -euo pipefail

platform=${1:-}
out=${2:-dist}
case "$platform" in
  linux) engine=4; redist=1006; launcher=hlds_linux; extension=so ;;
  windows) engine=5; redist=1004; launcher=hlds.exe; extension=dll ;;
  *) echo "Usage: $0 linux|windows [output-directory]" >&2; exit 64 ;;
esac
export LC_ALL=C
unset XZ_OPT XZ_DEFAULTS TAR_OPTIONS
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
base=$work/steam
mkdir -p -- "$base" "$out"

# App 90 grants the shared and game depots to the dedicated-server installation.
"${DEPOTDOWNLOADER:-DepotDownloader}" -app 90 -depot 1 71 11 "$engine" "$redist" \
  -os "$platform" -osarch 32 -dir "$base" -validate

test -s "$base/$launcher"
for game in valve cstrike; do
  test -s "$base/$game/liblist.gam"
  find "$base/$game/dlls" -maxdepth 1 -type f -name "*.$extension" -size +0c -print -quit | grep -q .
  find "$base/$game/maps" -maxdepth 1 -type f -name '*.bsp' -size +0c -print -quit | grep -q .
done

for path in hl.exe hl_linux valve/addons cstrike/addons; do
  if [[ -e "$base/$path" ]]; then
    printf 'Unexpected file in dedicated-server tree: %s\n' "$path" >&2
    exit 1
  fi
done

for game in valve cstrike; do
  cdargs=(--exclude='./.DepotDownloader' --exclude='./steamapps')
  if [[ "$game" == valve ]]; then cdargs+=(--exclude='./cstrike'); fi
  name=goldsrc-hlds-$game-$platform-x86.tar.xz
  tar --sort=name --format=gnu --owner=0 --group=0 --numeric-owner --mtime=@0 \
    "${cdargs[@]}" -cf - -C "$base" . | xz -T1 -9e --check=crc64 > "$work/$name"
  xz --test "$work/$name"
  tar -tJf "$work/$name" > "$work/entries"
  grep -Fxq "./$launcher" "$work/entries"
  grep -Fxq "./$game/liblist.gam" "$work/entries"
  if [[ "$game" == valve ]] && grep -q '^./cstrike/' "$work/entries"; then
    echo "Unexpected Counter-Strike files in Half-Life archive" >&2
    exit 1
  fi
done

for game in valve cstrike; do
  name=goldsrc-hlds-$game-$platform-x86.tar.xz
  mv -- "$work/$name" "$out/$name"
done
(cd -- "$out"; sha256sum goldsrc-hlds-{valve,cstrike}-"$platform"-x86.tar.xz > "sha256-$platform.txt")
