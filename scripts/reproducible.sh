#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
#
# Reproducible build verification: builds and packs Pain001.Sdk (.nupkg,
# .snupkg) twice in separate directories with Deterministic=true,
# ContinuousIntegrationBuild=true and SOURCE_DATE_EPOCH normalisation,
# comparing SHA-256 checksums byte for byte.
set -euo pipefail

cd "$(dirname "$0")/.."
export SOURCE_DATE_EPOCH="${SOURCE_DATE_EPOCH:-$(git log -1 --format=%ct)}"
export CI=true DOTNET_NOLOGO=true DOTNET_CLI_TELEMETRY_OPTOUT=true

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

for slot in a b; do
  mkdir -p "$work/$slot"
  git ls-files -z --cached --others --exclude-standard | tar --null -T - -cf - | tar -xf - -C "$work/$slot"
done

build_one() {
  local dir=$1
  (
    cd "$dir"
    real_dir=$(pwd -P)
    dotnet build src/Pain001.Sdk/Pain001.Sdk.csproj -c Release -p:ContinuousIntegrationBuild=true -p:PathMap="${real_dir}=/_/" --nologo -v quiet > /dev/null
    dotnet pack src/Pain001.Sdk/Pain001.Sdk.csproj -c Release --no-build -p:EnablePackageValidation=false -o dist --nologo -v quiet > /dev/null
    python3 scripts/normalise_release.py dist "$SOURCE_DATE_EPOCH"
    cd dist
    (sha256sum Pain001.Sdk.*.nupkg Pain001.Sdk.*.snupkg 2>/dev/null || shasum -a 256 Pain001.Sdk.*.nupkg Pain001.Sdk.*.snupkg) | awk '{print $1 "  " $2}'
  )
}

echo "reproducible: build A (SOURCE_DATE_EPOCH=$SOURCE_DATE_EPOCH)"
sums_a=$(build_one "$work/a")
echo "reproducible: build B"
sums_b=$(build_one "$work/b")
echo "$sums_a"

if [ "$sums_a" != "$sums_b" ]; then
  echo "reproducible: mismatch between build A and build B" >&2
  printf -- '--- A ---\n%s\n--- B ---\n%s\n' "$sums_a" "$sums_b" >&2
  exit 1
fi
echo "reproducible: build A and build B match byte for byte"
