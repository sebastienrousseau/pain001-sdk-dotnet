<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->
* **In lockstep with pain001 0.0.96**: `Pain001.Sdk` 0.0.96 passes the conformance kit against `pain001 serve` 0.0.96 in CI. The kit is unchanged since 0.0.90, so no client code had to move.
* **Suite Consistency**: a daily workflow runs the core's ecosystem check and fails when any family publication is missing or disagrees with the suite version.
* **API checked against 0.0.95**: package validation compares the public API with 0.0.95, the newest package on NuGet, and the public API is unchanged.
