#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
cat > "$tmp/depot" <<'STUB'
#!/usr/bin/env bash
set -euo pipefail
while (($#)); do
  case "$1" in
    -dir) root=$2; shift ;;
    -os) platform=$2; shift ;;
  esac
  shift
done
case "$platform" in
  linux) launcher=hlds_linux; ext=so ;;
  windows) launcher=hlds.exe; ext=dll ;;
  *) exit 1 ;;
esac
mkdir -p "$root/.DepotDownloader"
echo fixture > "$root/$launcher"
for game in valve cstrike; do
  mkdir -p "$root/$game/dlls" "$root/$game/maps"
  echo fixture > "$root/$game/liblist.gam"
  echo fixture > "$root/$game/dlls/game.$ext"
  echo fixture > "$root/$game/maps/map.bsp"
done
if [[ ${INVALID:-} == yes ]]; then rm "$root/cstrike/liblist.gam"; fi
STUB
chmod +x "$tmp/depot"
export DEPOTDOWNLOADER="$tmp/depot"
for platform in linux windows; do
  bash scripts/build.sh "$platform" "$tmp/out"
  (cd "$tmp/out"; sha256sum --strict -c "sha256-$platform.txt")
  for game in valve cstrike; do
    tar -tJf "$tmp/out/goldsrc-hlds-$game-$platform-x86.tar.xz" > "$tmp/files"
    ! grep -q '^./.DepotDownloader/' "$tmp/files"
    grep -Fxq "./$game/liblist.gam" "$tmp/files"
  done
done
if INVALID=yes bash scripts/build.sh linux "$tmp/bad"; then
  echo 'Incomplete download unexpectedly accepted' >&2
  exit 1
fi
test -z "$(find "$tmp/bad" -type f -print -quit)"
