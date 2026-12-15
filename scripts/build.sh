#!/usr/bin/env bash
set -euo pipefail

platform=${1:-}
out=${2:-dist}
branch=${3:-public}
game=${4:-standard}
suffix=
case "$branch" in
  public) ;;
  steam_legacy) suffix=-steam_legacy ;;
  *) echo "Unsupported Steam branch: $branch" >&2; exit 64 ;;
esac
case "$platform" in
  linux) engine=4; redist=1006; launcher=hlds_linux; extension=so ;;
  windows) engine=5; redist=1004; launcher=hlds.exe; extension=dll ;;
  *) echo "Usage: $0 linux|windows [output-directory] [public|steam_legacy] [standard|valve|cstrike|dod|tfc|dmc|ricochet|gearbox|czero]" >&2; exit 64 ;;
esac
case "$game" in
  standard) games=(valve cstrike); depots=(11) ;;
  valve) games=(valve); depots=() ;;
  cstrike) games=(cstrike); depots=(11) ;;
  dod) games=(dod); depots=(31) ;;
  tfc) games=(tfc); depots=(21) ;;
  dmc) games=(dmc); depots=(41) ;;
  ricochet) games=(ricochet); depots=(61) ;;
  gearbox) games=(gearbox); depots=(51) ;;
  czero) games=(czero); depots=(11 81) ;;
  *) echo "Unsupported game: $game" >&2; exit 64 ;;
esac
case "${GOLDSRC_COMPRESSION:-balanced}" in
  balanced) preset=-6 ;;
  maximum) preset=-9e ;;
  *) echo 'Unsupported GOLDSRC_COMPRESSION (use balanced or maximum)' >&2; exit 64 ;;
esac
export LC_ALL=C
unset XZ_OPT XZ_DEFAULTS TAR_OPTIONS
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
base=$work/steam
mkdir -p -- "$base" "$out"

# App 90 grants the shared and game depots to the dedicated-server installation.
"${DEPOTDOWNLOADER:-DepotDownloader}" -app 90 -depot 1 71 "$engine" "$redist" "${depots[@]}" \
  -branch "$branch" -os "$platform" -osarch 32 -dir "$base" -validate 2>&1 | tee "$work/download.log"

if [[ "$branch" == steam_legacy ]] && grep -Fq "Warning: Depot $engine does not have branch named" "$work/download.log"; then
  echo 'The requested steam_legacy engine depot is unavailable; refusing to label a public engine as legacy.' >&2
  exit 1
fi

test -s "$base/$launcher"
for game in "${games[@]}"; do
  test -s "$base/$game/liblist.gam"
  libkey=gamedll
  [[ "$platform" != linux ]] || libkey=gamedll_linux
  dll=$(awk -v key="$libkey" 'tolower($1)==key {gsub(/["\r]/, "", $2); print $2; exit}' "$base/$game/liblist.gam" | tr '\\' '/')
  [[ "$dll" =~ ^dlls/[A-Za-z0-9_.-]+[.]$extension$ ]]
  test -s "$base/$game/$dll"
  find "$base/$game/maps" -maxdepth 1 -type f -iname '*.bsp' -size +0c -print -quit | grep -q .
  test ! -e "$base/$game/addons"
done

for path in hl.exe hl_linux valve/addons cstrike/addons; do
  if [[ -e "$base/$path" ]]; then
    printf 'Unexpected file in dedicated-server tree: %s\n' "$path" >&2
    exit 1
  fi
done

for game in "${games[@]}"; do
  SECONDS=0
  cdargs=(--exclude='./.DepotDownloader' --exclude='./steamapps')
  if [[ "$game" == valve ]]; then cdargs+=(--exclude='./cstrike'); fi
  name=goldsrc-hlds-$game-$platform-x86$suffix.tar.xz
  tar --sort=name --format=gnu --owner=0 --group=0 --numeric-owner --mtime=@0 \
    "${cdargs[@]}" -cf - -C "$base" . | xz -T1 "$preset" --check=crc64 > "$work/$name"
  xz --test "$work/$name"
  tar -tJf "$work/$name" > "$work/entries"
  grep -Fxq "./$launcher" "$work/entries"
  grep -Fxq "./$game/liblist.gam" "$work/entries"
  if [[ "$game" == valve ]] && grep -q '^./cstrike/' "$work/entries"; then
    echo "Unexpected Counter-Strike files in Half-Life archive" >&2
    exit 1
  fi
  printf '%s: %s bytes, %ss to pack and verify (%s)\n' "$name" "$(stat -c %s "$work/$name")" "$SECONDS" "${GOLDSRC_COMPRESSION:-balanced}"
done

archives=()
for game in "${games[@]}"; do
  name=goldsrc-hlds-$game-$platform-x86$suffix.tar.xz
  mv -- "$work/$name" "$out/$name"
  archives+=("$name")
done
(cd -- "$out"; sha256sum "${archives[@]}" > "sha256-$platform.txt")
