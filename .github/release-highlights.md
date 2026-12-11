<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->
* **In lockstep with pain001 0.0.97**: `Pain001.Sdk` 0.0.97 aligns all package version carriers to 0.0.97 while validating against the latest published `pain001` 0.0.96 server in CI.
* **L3 verification and supply-chain gates**: adds reproducible NuGet and SBOM builds (`make reproducible`), OSV-Scanner advisory audits over the solution CycloneDX SBOM, response-decoding fuzz harness and seed corpus replay, README and install-snippet verification, and committed complexity and dependency baselines.
* **API checked against 0.0.96**: ApiCompat package validation compares the public API with the previous published NuGet release, and the public API is unchanged.
