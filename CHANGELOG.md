<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).
This package's version follows the [`pain001`](https://github.com/sebastienrousseau/pain001)
suite; the first release was `0.0.88`, in lockstep with it.

## [0.0.98] - 2026-12-11

Release 0.0.98 in lockstep with the pain001 suite. CI runs conformance
against the published `pain001[api]==0.0.97` server
(`ci/server-requirements.in`).

### Changed

- CI's conformance server moves to `pain001[api]==0.0.97` in
  `ci/server-requirements.in` and hash-pinned `ci/server-requirements.txt`.
- Test and container tooling: `Microsoft.NET.Test.Sdk` moves to `18.13.0`
  (Dependabot #35, with `tests/Pain001.Sdk.Tests/packages.lock.json`
  re-locked), and `.devcontainer/devcontainer.json` and
  `.clusterfuzzlite/Dockerfile` move to
  `mcr.microsoft.com/devcontainers/dotnet:10.0-noble@sha256:ee465314bed09435fa73562cb9339128ab026e655bddec82f1680b81672907ba`
  (Dependabot #36).
- `README.md` and `scripts/check_docs.py` move to project-scoped
  `cloudcdn.pro` logo and `demo-0.0.98.gif` assets (re-rendered in
  `.github/demo.gif`), list all 14 pain001 ecosystem repositories, link
  the live manual on `sebastienrousseau.com`, and close `## License`
  with copyright attribution.

## [0.0.97] - 2026-12-11

Release 0.0.97 in lockstep with the pain001 suite, raising repository
compliance and verification gates to L3 against `standards` v0.0.19.
CI runs conformance against the latest published `pain001` `0.0.96`
server (`ci/server-requirements.in`).

### Added

- `.compliance.yml` declaring Tier `L3` (`criticality: standard`),
  canonical `.github/pull_request_template.md`, `GNUmakefile` Unix
  `PREFIX`/`DESTDIR` staging contract, `pkg/README.md`, and
  `docs/MIGRATION.md`.
- Zero-dependency response-decoding fuzz harness
  (`fuzz/Pain001.Sdk.Fuzz`) and seed corpus (`fuzz/corpus/`) replayed in
  `make check` (`make fuzz-replay`), plus `.clusterfuzzlite/` pinned by
  SHA-256 digest and `.github/workflows/cflite-pr.yml` in `code-change`
  mode.
- `.github/workflows/audit.yml` running OSV-Scanner over the CycloneDX
  SBOM on every push, pull request and weekly schedule.
- `scripts/check_complexity.py` + `complexity-baseline.json`,
  `scripts/check_dependencies.py` + `dependency-baseline.json`,
  `scripts/check_docs.py`, `scripts/check_links.py` (`make linkcheck`),
  `scripts/readme_snippets.py`, `scripts/normalise_release.py`,
  `scripts/reproducible.sh` (`make reproducible`), and a
  `.devcontainer/` `docker build` smoke job in CI.

### Changed

- `README.md` serves the demo GIF from `cloudcdn.pro`, adds the minimum
  toolchain policy matrix, links the suite implementation plan and
  migration guide, and states native binary, container, Repology,
  completions and manpage non-applicability.
- `Makefile` moves local Python tooling virtual environments under
  `.venv` (`.venv` and `.venv/docs`) so repository scans skip them
  cleanly.

## [0.0.96] - 2026-12-08

Release 0.0.96 in lockstep with the pain001 suite. Nothing changed in
the SDK's code since 0.0.95 beyond the version. The vendored
conformance kit is unchanged: core's `conformance/` is identical between
0.0.95 and 0.0.96. CI runs against the pain001 0.0.96 server, pinned in
`ci/server-requirements.in`.

### Added

- Suite Consistency (`.github/workflows/suite-consistency.yml`), the
  workflow every other pain001 family repository already carries. It
  runs the core's ecosystem check, pinned at `54a865e` (the pain001
  0.0.96 release), daily and on dispatch, and fails when a family
  publication (signed release, checksums, registry package, image or
  website) is missing or disagrees with the suite version. Rendered by
  pain001's `scripts/render_ecosystem_workflows.py`, not edited here.

### Changed

- `KEYS.asc` trusts the maintainer's second Secretive key on
  rousseau-mbp-m1 (SHA256:E8VFg7zU...), as pain001.com's
  `.github/allowed_signers` does. Without it, a tag signed with that
  key fails the release workflow's tag check ("No principal
  matched"), as pain001-sdk-go's v0.0.96 release did.
- Build and test tooling: SonarAnalyzer.CSharp 10.38.0.16364
  (Dependabot #32) and xunit.runner.visualstudio 4.0.2 (Dependabot #33),
  with every `packages.lock.json` they touch. Neither ships in the
  package. The docs-lint workflow takes actions/setup-node 7.2.0
  (Dependabot #31).
- CI's conformance server moves to pain001[api]==0.0.96; its lock also
  moves uvicorn 0.54.0 to 0.56.0, since core 0.0.96's `api` extra
  requires `uvicorn >= 0.55.0`.

## [0.0.95] - 2026-12-06

Release 0.0.95 in lockstep with the pain001 suite. Nothing changed in
this repository since 0.0.94 beyond the version. The vendored
conformance kit is unchanged: core's `conformance/` is identical between
0.0.94 and 0.0.95. CI runs against the pain001 0.0.95 server, pinned in
`ci/server-requirements.in`.

## [0.0.94] - 2026-12-05

Release 0.0.94 in lockstep with the pain001 suite. Nothing changed in
this repository since 0.0.93 beyond the version. The vendored
conformance kit is unchanged: core's `conformance/` is identical between
0.0.93 and 0.0.94. CI runs against the pain001 0.0.94 server, pinned in
`ci/server-requirements.in`.

## [0.0.93] - 2026-12-04

Release 0.0.93 in lockstep with the pain001 suite. The vendored
conformance kit is unchanged: core's `conformance/` is identical between
0.0.92 and 0.0.93. CI runs against the pain001 0.0.93 server, pinned in
`ci/server-requirements.in`.

### Changed

- `KEYS.asc` trusts a third maintainer signing key,
  `SHA256:YW6A305mrqvkDIkp1SY4E3K3kUlgnQx3vm3pSoYfu/0`
  (ECDSA P-256, held in Secretive on rousseau-mb-neo). It signed the
  v0.0.92 tag but was not in the key list at that commit, so
  `git verify-tag v0.0.92` fails against the `KEYS.asc` the tag points
  at and succeeds against this one.
  The v0.0.92 Release run stopped at that check, so 0.0.92 has no
  GitHub release or NuGet package; this release is the next to publish.

## [0.0.92] - 2026-12-03

Release 0.0.92 in lockstep with the pain001 suite. The vendored
conformance kit is unchanged: core's `conformance/` is identical between
0.0.91 and 0.0.92. CI runs against the pain001 0.0.92 server, pinned in
`ci/server-requirements.in`.

### Changed

- CI actions: `github/codeql-action` 4.39.5, pinned by commit SHA.

## [0.0.91] - 2026-11-25

In lockstep with pain001 0.0.91.

### Security

- The manual builds with mkdocs-material 9.8.2 (was 9.8.0), which fixes
  GHSA-wxw8-4jgj-q85j, a path traversal in its privacy plugin that
  affects 9.5.12 to 9.8.1; pymdown-extensions moves to 13.1.2.
  Dependabot now watches `docs/`, which it did not, so this was never
  offered.

### Changed

- The build-time `SonarAnalyzer.CSharp` analyser moves to 10.37.0.15768
  (was 10.36.0.15337). It raises no new warnings under the enabled
  complexity rules.
- The `cyclonedx` SBOM tool moves to 6.3.2 (was 6.3.1).
- CI uses `ossf/scorecard-action` 2.6.0 (was 2.5.0) and
  `github/codeql-action` 4.39.4 (was 4.39.3), pinned by commit SHA.
- The manual's `mkdocs-include-markdown-plugin` moves to 7.3.2 (was
  7.3.0).
- CI's conformance server is pain001 0.0.91 (was 0.0.90), pinned in
  `ci/server-requirements.in`.

## [0.0.90] - 2026-11-16

In lockstep with pain001 0.0.90.

0.0.89 was not released for .NET: core 0.0.89's server failed the
conformance kit under parallel requests (HTTP 500 from a race in its
lazy module loading), which core 0.0.90 fixes. The SDK goes from
0.0.88 to 0.0.90, and this section holds everything prepared for
0.0.89.

### Changed

- CI tests against pain001 0.0.90, the release this SDK ships with
  (`ci/server-requirements.in`). The vendored conformance kit is
  unchanged: core 0.0.90 ships the same kit as 0.0.88.
- The API compatibility check now has a baseline: `scripts/api-compat.sh`
  compares the public API with the published `Pain001.Sdk` 0.0.88, so a
  breaking change fails the build.
- The test-only `coverlet.msbuild` package moves to 10.1.1 (was
  10.1.0).

### Fixed

- The release notes' Checksums block lists `SHA256SUMS` itself, as
  it is an attached asset; the 0.0.88 notes left it out, and the
  family's ecosystem audit requires every asset to be listed.
- The README, SECURITY.md, SUPPORT.md and the manual no longer say the
  package is unreleased: 0.0.88 is on nuget.org.

## [0.0.88] - 2026-11-14

### Changed

- CI tests against pain001 0.0.88, the release this SDK ships with
  (`ci/server-requirements.in`).
- The CI and CodeQL workflows run in concurrency groups: a
  new push to a pull request cancels the superseded run.

- `dotnet pack` also writes a symbols package (`.snupkg`) and runs .NET
  package validation, which uses ApiCompat. `scripts/api-compat.sh`
  (the CI Linux build job) adds the last published `Pain001.Sdk` as the
  baseline, so a breaking API change fails; until the first release is
  published it says there is no baseline and checks the package alone.

- The package version is 0.0.88, the suite version this first release
  ships with (`Pain001.Sdk.csproj`, `CITATION.cff`, the `SECURITY.md`
  table, the README install snippet and the bug report form).

- The vendored conformance kit is kit 2, byte-identical to core's
  (pinned by `conformance/SHA256SUMS`): new cases
  `generate-refused-rows`, `generate-refused-scheme`,
  `validate-bad-lei` and `validate-chaps-purpose-required`, and their
  fixtures. The CI conformance job runs it against the latest released
  core, `pain001 serve` 0.0.87, re-locked with hashes in
  `ci/server-requirements.txt`.

- The README shows a demo, `.github/demo.gif`, rendered by `make demo`
  from `.github/demo.tape`: the Basic example against a real
  `pain001 serve` on loopback. `examples/Basic` now also prints the
  server's health and the validation row counts before it generates.

- Tests run on xunit.runner.visualstudio 4.0.1 (was 3.1.5) and
  Microsoft.NET.Test.Sdk 18.12.0 (was 18.11.0); lock file updated.
- The CI vulnerable-package job restores with `--locked-mode`, as
  every other restore in CI already does through `RestoreLockedMode`.

### Added

- The user manual: MkDocs Material from `docs/`, built in strict mode
  by the docs workflow and deployed to GitHub Pages from `main`, with
  the API reference rendered from the XML documentation comments
  (`scripts/api-docs.sh`, `scripts/api_docs.py`). New pages: getting started,
  examples, architecture, five ADRs, the ecosystem comparison,
  benchmarks, packaging, policies and the roadmap; the root
  `DEVELOPMENT.md`, `CONTRIBUTING.md`, `GOVERNANCE.md`, `SECURITY.md`,
  `SUPPORT.md` and this changelog are included into it. `DEVELOPMENT.md`
  maps every CI gate to its local command and lists the settings a
  release needs. The README follows the portfolio template in full.

- `make regression` (`scripts/regression.sh`): installs the pinned
  server into a temporary virtual environment unless `PAIN001_SERVER` is
  set, starts it and a second one with an API key on free loopback
  ports, runs `make check`, the conformance kit, every example and the
  benchmark smoke run, and stops both servers on exit, failure included.

- `.devcontainer/` (the .NET 10 dev container image pinned by digest,
  with Python and Node) that restores and builds on creation, and a
  `.pre-commit-config.yaml` mirroring the cheap CI gates.

- A release workflow (`.github/workflows/release.yml`): on a signed tag
  `v<version>` it checks the tag against `KEYS.asc` and every version
  reference, builds and tests, packs, writes a CycloneDX SBOM and
  `SHA256SUMS`, attests build provenance, creates the GitHub release
  titled `pain001-sdk-dotnet <version>` with notes in the suite's shape
  (`scripts/release-notes.sh`, highlights from
  `.github/release-highlights.md`), checks it, and publishes to NuGet by
  trusted publishing. Run by hand it is a dry run that skips the last
  three steps; every step is safe to re-run.

- REUSE compliance: `LICENSES/` holds the Apache-2.0 and MIT texts (as
  in `LICENSE-APACHE` and `LICENSE-MIT`), and `REUSE.toml` covers the
  files that cannot carry a header. The docs-lint workflow (and `make
  docs-lint`) runs `reuse lint` and codespell beside markdownlint, from
  hash-pinned `ci/lint-requirements.txt`.

- BenchmarkDotNet benchmarks (`benchmarks/Pain001.Sdk.Benchmarks`,
  BenchmarkDotNet 0.15.8): the client-side cost of every typed method and
  `RequestAsync` with the kit's fixtures and recorded server answers, no
  network; and one loopback round trip per method to `pain001 serve`
  when `PAIN001_BASE_URL` is set. `make bench` runs them; `make
  bench-smoke` (one iteration each) runs in the CI conformance job.
  Lock file added.

- The complexity ceilings of the portfolio standard, enforced on every
  method by the build and CI: cyclomatic complexity 10 (CA1502, as
  before), cognitive complexity 15, 60 lines per method and 500 per file
  (SonarAnalyzer.CSharp 10.35.0.4138, a build-time analyser with only
  S3776, S138 and S104 switched on; thresholds in `SonarLint.xml`), and
  Halstead difficulty 30 (`scripts/halstead.py`, `make halstead`, the CI
  Complexity job). No method is over a ceiling. Lock files updated.

- One runnable example per public method in `examples/`: `Health`,
  `Validate`, `Generate`, `Check`, `Faces`, `ProjectFace`, `RawRequest`,
  `ErrorHandling` (refusal, API error and no-document, in catch order),
  `Timeouts` (timeout, cancellation and `RetryPolicy`) and `ApiKey`,
  beside `Basic`. Each checks its own result. `scripts/run-examples.sh`
  (`make examples`) runs them all; the CI conformance job runs it
  against `pain001 serve`, plus `ApiKey` against a second server
  started with `PAIN001_API_KEY`.

- A coverage gate: `make coverage` (part of `make check`) and the CI
  unit-test job run the tests under coverlet (`coverlet.msbuild`
  10.1.0, test-only) and fail below 100 % line and branch coverage of
  the library. Lock file updated.

- `RetryPolicy`, an opt-in retry policy set on
  `Pain001ClientOptions.Retry` (default none, so behaviour is
  unchanged). It resends `GET` calls only (`HealthAsync`, `FacesAsync`,
  `RequestAsync` with `GET`) on HTTP 429 or 503 and on connection
  errors, up to `MaxAttempts` (3), with exponential backoff and jitter
  from `InitialDelay` (200 ms) capped at `MaxDelay` (5 s). A
  `Retry-After` header replaces the backoff, and one asking for more
  than `MaxDelay` ends the retries. A `POST` is never retried.
  `Pain001ClientOptions.TimeProvider` sets the clock it waits on.

- `Pain001GenerationRefusedException`, a `Pain001ApiException`
  subclass that `GenerateAsync` raises when the server refuses the data
  (HTTP 422 with `success: false`, pain001 0.0.87 and later). Its
  `Response` holds the decoded body, with the blocking
  `ValidationErrors` and `SchemeViolations`; its message gives the
  status and the count of each, never the findings. A 422 for a
  malformed request stays a plain `Pain001ApiException`. This matches
  the Go SDK's `RefusalError` and the Java SDK's
  `GenerationRefusedException`. `Pain001ApiException` is no longer
  sealed, so a `catch (Pain001ApiException)` still catches a refusal.

- Target `net10.0` only. .NET 8 and .NET 9 reached end of support on
  10 November 2026; .NET 10 is the supported LTS release (to November
  2028).
- `Pain001Client`, a typed async client for the pain001 REST API:
  `HealthAsync`, `ValidateAsync`, `GenerateAsync`, `CheckAsync`,
  `FacesAsync`, `ProjectFaceAsync` and the low-level `RequestAsync`,
  with `CancellationToken` on every call, an optional bearer API key and
  a per-request timeout. No third-party runtime dependency.
- `Pain001ApiException`, carrying the HTTP status and the server's
  `detail`; its message never includes the detail, which can echo
  payment data.
- Response records with snake_case JSON mapping (row errors as
  pain001's `RowError` `{field, message, value}`; HTTP 422 items as
  FastAPI's `ValidationError`), and `MessageTypes`
  constants for the 13 message types the server lists.
- The conformance kit, vendored from core and pinned by
  `conformance/SHA256SUMS`, with a runner that ports core's reference
  runner, typed tests for every method, and unit tests against an
  in-memory handler.
- CI: format, build and unit tests on Linux, Windows and macOS, a
  vulnerable-package audit, and a conformance job against a
  hash-pinned `pain001 serve`.
- An example console project, `examples/Basic`, that generates a
  pain.001.001.09 file from the kit's credit-transfer fixture.
- Community baseline: README, SECURITY, CONTRIBUTING, CODE_OF_CONDUCT,
  AGENTS, CITATION, DCO, issue forms, a pull request template, and DCO
  and markdownlint workflows.
- FsCheck property tests over what the server sends back
  (`ResponsePropertyTests`): any status, bytes and media type through
  every typed method and `RequestAsync`, error details that must stay
  out of the exception message, and well-formed answers that must
  decode to what was sent. 500 cases per property, in the existing unit
  test job. Test-only packages FsCheck and FsCheck.Xunit 3.6.0; lock
  file updated.

### Fixed

- `GenerateAsync` no longer returns a result without a document. A 2xx
  answer whose `success` is not true, or whose `xml` is missing or
  empty, now raises `Pain001NoDocumentException` (with the status and
  the decoded `Response`), as Go returns `ErrNoDocument`, C++ throws
  `NoDocument` and Rust returns `Error::Decode`. A returned
  `UiGenerateResponse` therefore always carries the XML.

- A response body that is not valid UTF-8 is kept as text, each invalid
  byte replaced by U+FFFD, as the documentation already promised for a
  body that is not JSON. Before, `Pain001ApiException.Detail` and
  `Pain001RawResponse.Body` held an element that threw
  `InvalidOperationException` when read, so an error handler calling
  `Detail.GetString()` on a Latin-1 proxy page threw again.
