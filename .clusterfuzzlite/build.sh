#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
set -euo pipefail

dotnet publish fuzz/Pain001.Sdk.Fuzz/Pain001.Sdk.Fuzz.csproj \
  -c Release -o "${OUT}/app"
cp -R fuzz/corpus "${OUT}/corpus"

cat > "${OUT}/fuzz_responses" << 'EOF'
#!/usr/bin/env bash
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
exec dotnet "${DIR}/app/Pain001.Sdk.Fuzz.dll" --mutate "${DIR}/corpus" 30
EOF
chmod +x "${OUT}/fuzz_responses"
