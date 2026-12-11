<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# Roadmap

The SDK follows the pain001 suite: what the server learns, the SDK
carries in the same release. This page lists what is planned for the
client itself. It is a plan, not a promise; the
[CHANGELOG](https://github.com/sebastienrousseau/pain001-sdk-dotnet/blob/main/CHANGELOG.md)
records what shipped.

## 0.0.98 (released 2026-12-11)

- In lockstep with pain001 0.0.98; CI validates against the published pain001 0.0.97 server, test and devcontainer pins update to `Microsoft.NET.Test.Sdk` 18.13.0 and `devcontainers/dotnet:10.0-noble`, and the README upgrades to full portfolio template parity.

## 0.0.97 (released 2026-12-11)

- In lockstep with pain001 0.0.97; L3 compliance gates (reproducible builds, OSV-Scanner SBOM audit, fuzz harness and corpus replay, complexity and dependency baselines, README and snippet CI, migration guide).

## 0.0.96 (released 2026-12-08)

- In lockstep with pain001 0.0.96; CI tests against that server. The
  API compatibility check compares with the published 0.0.95 package,
  the newest on NuGet.
- Suite Consistency runs the core's ecosystem check daily.

## 0.0.95 (released 2026-12-06)

- In lockstep with pain001 0.0.95; CI tests against that server. The
  API compatibility check compares with the published 0.0.94 package,
  the newest on NuGet.

## 0.0.94 (released 2026-12-05)

- In lockstep with pain001 0.0.94; CI tests against that server. The
  API compatibility check compares with the published 0.0.93 package,
  the newest on NuGet.

## 0.0.93 (released 2026-12-04)

- In lockstep with pain001 0.0.93; CI tests against that server. The
  API compatibility check compares with the published 0.0.91 package,
  the newest on NuGet, since 0.0.92 has no NuGet package.
- `KEYS.asc` trusts the key that signed the v0.0.92 tag.

## 0.0.92 (released 2026-12-03)

- In lockstep with pain001 0.0.92; CI tests against that server. The
  API compatibility check compares with the published 0.0.91 package.
- CodeQL runs with `github/codeql-action` 4.39.5.

## 0.0.91 (released 2026-11-25)

- In lockstep with pain001 0.0.91; CI tests against that server. The
  API compatibility check compares with the published 0.0.90 package.
- The manual builds with mkdocs-material 9.8.2 (GHSA-wxw8-4jgj-q85j).

## 0.0.90 (released 2026-11-16)

- The API compatibility check (ApiCompat package validation) runs
  against the published 0.0.88 package on every pull request.
- CI tests against pain001 0.0.90 and the kit vendored from it.

## 0.0.88 (released 2026-11-14)

- First NuGet release of `Pain001.Sdk`, by trusted publishing, once the
  `Pain001.` package prefix reservation is granted.
- Conformance kit 2: generate refusals as
  `Pain001GenerationRefusedException`, answers without XML as
  `Pain001NoDocumentException`.
- Opt-in `RetryPolicy` for `GET` calls.
- The user manual, examples for every method, benchmarks, 100 % line
  and branch coverage, and the release workflow.

## Next

- Typed methods for endpoints the server adds, in the release that adds
  them; until then `RequestAsync` reaches any endpoint.
- Keep the kit current: each suite release vendors core's kit and runs
  it against that release's server.

## Not planned

- Generating, validating or parsing XML in .NET: the server does it
  ([ADR 0001](adr/0001-thin-client-over-the-server.md)).
- Retrying `POST` calls ([ADR 0004](adr/0004-opt-in-retries-for-get-only.md)).
- Targeting frameworks out of Microsoft support
  ([ADR 0005](adr/0005-target-net10-only.md)).
