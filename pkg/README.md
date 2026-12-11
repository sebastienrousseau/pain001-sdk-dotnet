<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# Distribution Packaging (`pkg/`)

`pain001-sdk-dotnet` is a zero-dependency .NET 10 library published to
NuGet as `Pain001.Sdk`. Because it ships no command-line binary or
daemon, standalone OS binary formats (`deb`, `rpm`, Homebrew formulae,
Nix CLI derivations, `musl` static executables and container images) do
not apply; see [`docs/packaging.md`](../docs/packaging.md).

System packagers who bundle local NuGet feeds can stage a deterministic
filesystem tree from a signed tag using [`GNUmakefile`](../GNUmakefile):

```sh
make DESTDIR=/tmp/stage PREFIX=/usr install
```

Staged paths under `$(DESTDIR)$(PREFIX)`:

- `share/nuget/pain001-sdk-dotnet/Pain001.Sdk.<version>.nupkg`
- `share/nuget/pain001-sdk-dotnet/Pain001.Sdk.<version>.snupkg`
- `share/doc/pain001-sdk-dotnet/{README.md,CHANGELOG.md,packaging.md}`
- `share/licenses/pain001-sdk-dotnet/{LICENSE,LICENSE-APACHE,LICENSE-MIT}`

Reproducibility is verified on every CI run with `make reproducible`
(`scripts/reproducible.sh`).
