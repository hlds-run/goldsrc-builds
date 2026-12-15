#!/usr/bin/env bash
# Publish only independently staged component packs; do not overwrite or touch latest.
set -euo pipefail

root=${1:?Verified staging root is required}
source_sha=${2:?Verified producer commit is required}
repo=${GH_REPO:?Set GH_REPO to the current repository}
[[ $source_sha =~ ^[0-9a-f]{40}$ ]]
branches=(public steam_legacy)

require_original_latest() {
  test "$(gh api "repos/$repo/releases/latest" --jq .tag_name)" = public
}
require_original_latest
for branch in "${branches[@]}"; do
  tag="components-$branch"
  releases=$(gh api --paginate "repos/$repo/releases" --jq "[.[] | select(.tag_name == \"$tag\")] | length")
  ! grep -vxq 0 <<< "$releases" || { echo "::error::Release already exists: $tag"; exit 1; }
  refs=$(gh api "repos/$repo/git/matching-refs/tags/$tag" --jq "[.[] | select(.ref == \"refs/tags/$tag\")] | length")
  [[ "$refs" == 0 ]] || { echo "::error::Tag already exists: $tag"; exit 1; }
  manifest="$root/$branch/goldsrc-components-v1.json"
  jq -e --arg b "$branch" '.schema_version == 1 and .branch == $b and (.packages | length == 20)' "$manifest" >/dev/null
  (
    cd "$root/$branch"
    sha256sum --strict -c SHA256SUMS.txt
    [[ $(find . -maxdepth 1 -name '*.tar.xz' -type f | wc -l) == 20 ]]
    [[ $(wc -l < SHA256SUMS.txt) == 21 ]]
  )
done

for branch in "${branches[@]}"; do
  tag="components-$branch"
  suffix=
  [[ "$branch" != steam_legacy ]] || suffix=-steam_legacy
  base="https://github.com/$repo/releases/download/$tag"
  notes=$(mktemp)
  cat > "$notes" <<EOF
Standalone stock GoldSrc components for **$branch**, verified with the matching Half-Life and Condition Zero server archives on both platforms. This is separate from the ready-to-extract full server releases.

| Standalone archive | Linux x86 | Windows x86 |
| --- | --- | --- |
EOF
  for choice in 'engine|Engine' 'runtime|Steam runtime libraries' 'base|Shared Half-Life base' \
      'cstrike|Counter-Strike 1.6' 'czero|Counter-Strike: Condition Zero' 'dod|Day of Defeat' \
      'tfc|Team Fortress Classic' 'dmc|Deathmatch Classic' 'ricochet|Ricochet' 'gearbox|Opposing Force'; do
    key=${choice%%|*}
    title=${choice#*|}
    printf '| %s | [tar.xz](%s/goldsrc-component-%s-linux-x86%s.tar.xz) | [tar.xz](%s/goldsrc-component-%s-windows-x86%s.tar.xz) |\n' \
      "$title" "$base" "$key" "$suffix" "$base" "$key" "$suffix" >> "$notes"
  done
  cat >> "$notes" <<EOF

The Counter-Strike and Condition Zero downloads **do not contain the engine**. To assemble a server into an empty directory, extract the runtime, engine and shared Half-Life base for the same OS, then the game. For Condition Zero, extract the Counter-Strike archive before the Condition Zero archive. Half-Life needs no additional game archive.

[Machine-readable catalog and SHA-256 checksums]($base/goldsrc-components-v1.json)
EOF
  (
    cd "$root/$branch"
    gh release create "$tag" --draft --target "$source_sha" --latest=false \
      --title "GoldSrc components ($branch)" --notes-file "$notes" \
      -- goldsrc-component-*.tar.xz goldsrc-components-v1.json
    base_api="repos/$repo/releases"
    id=$(gh api --paginate "$base_api" --jq ".[] | select(.draft and .tag_name == \"$tag\") | .id")
    [[ "$id" =~ ^[0-9]+$ ]]
    gh api "$base_api/$id/assets?per_page=100" --jq '.[] | select(.state == "uploaded") | [.digest, .name] | @tsv' \
      | sed 's/^sha256://;s/\t/  /' | sort > "$notes.remote"
    sort SHA256SUMS.txt | diff -u - "$notes.remote"
    rm -- "$notes.remote"
  )
  rm -- "$notes"
done

# Neither release is public until all 42 uploaded assets match their verified hashes.
for branch in "${branches[@]}"; do
  tag="components-$branch"
  gh release edit "$tag" --draft=false --latest=false
  gh release view "$tag" --json isDraft,assets,url --jq \
    'select(.isDraft == false and (.assets | length == 21)) | .url' \
    | grep -E '^https://github.com/' | tee -a "$GITHUB_STEP_SUMMARY"
  require_original_latest
done
