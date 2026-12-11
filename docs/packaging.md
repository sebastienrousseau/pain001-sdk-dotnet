<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# Packaging

## NuGet

| Item | Value |
| :--- | :--- |
| Package | [`Pain001.Sdk`](https://www.nuget.org/packages/Pain001.Sdk), first published with 0.0.88 |
| Target | `net10.0` |
| Licence | `Apache-2.0 OR MIT` (SPDX expression in the package) |
| Runtime dependencies | None |
| Symbols and docs | XML documentation in the package, symbols in a `.snupkg`; deterministic build |
| Publishing | `.github/workflows/release.yml`, on a signed `v<version>` tag, by NuGet trusted publishing (OIDC) from the `release` environment |
| Prefix | `Pain001.` reservation requested from nuget.org; pending |

Install it with:

```sh
dotnet add package Pain001.Sdk --version 0.0.97
```

Every release attaches, besides the `.nupkg` and `.snupkg`, a CycloneDX
SBOM, `SHA256SUMS` and a SLSA build provenance attestation. Verify a
downloaded package with:

```sh
sha256sum --check --ignore-missing SHA256SUMS
gh attestation verify Pain001.Sdk.0.0.97.nupkg --repo sebastienrousseau/pain001-sdk-dotnet
```

NuGet also signs every package it accepts with its repository
signature (`dotnet nuget verify Pain001.Sdk.0.0.97.nupkg`).

## Reproducible builds

`dotnet pack` runs with `<Deterministic>true</Deterministic>` and
`ContinuousIntegrationBuild=true`, and `scripts/normalise_release.py`
pins `.nupkg` / `.snupkg` zip entry timestamps and CycloneDX SBOM
metadata to `SOURCE_DATE_EPOCH`. `make reproducible`
(`scripts/reproducible.sh`) packs and generates the SBOM twice in
separate directories and compares every SHA-256 hash byte for byte; CI
enforces this on every push and pull request.

## Unix staging contract (`GNUmakefile` and `pkg/`)

For system packagers staging the `.nupkg`, `.snupkg`, documentation and
licences into a filesystem root, `GNUmakefile` provides `install` and
`uninstall` targets honouring `PREFIX` (default `/usr/local`) and
`DESTDIR`:

```sh
make DESTDIR=/tmp/stage PREFIX=/usr/local install
make DESTDIR=/tmp/stage PREFIX=/usr/local uninstall
```

See [`pkg/README.md`](../pkg/README.md) for the staged file layout.

## Version pinning

The repository pins every package exactly in `Directory.Packages.props`
and locks the graph with content hashes in `packages.lock.json`; CI
restores in locked mode and audits dependencies with both
`dotnet list package --vulnerable` and OSV-Scanner over the CycloneDX
SBOM. A consumer depends on nothing transitively.

## Distribution packages, containers and native binaries

Not applicable:

- **Native `musl` / static binaries**: this project produces a
  platform-independent .NET assembly package (`.nupkg`), not an
  ahead-of-time native CLI binary.
- **Container images**: `Pain001.Sdk` is an in-process client library,
  not a standalone server; run the `pain001` server container when you
  need a containerised service.
- **Repology and OS distribution packages**: .NET application libraries
  are consumed through NuGet rather than packaged per Linux distribution
  (deb, rpm, Homebrew, Nix), so Repology does not track
  `pain001-sdk-dotnet`.
- **Shell completions and manpage**: there is no command-line
  executable, so shell completions and manpage generation do not apply.

## Building from source offline

```sh
dotnet restore --locked-mode     # needs the packages in a local feed or cache
dotnet build -c Release
dotnet pack src/Pain001.Sdk/Pain001.Sdk.csproj -c Release -o artifacts
```

The library itself restores nothing from NuGet; only the test, coverage,
fuzz and benchmark projects use build-time or test-time packages.
