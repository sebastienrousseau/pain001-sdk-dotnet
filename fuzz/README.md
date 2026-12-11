<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# Fuzzing (`fuzz/`)

`pain001-sdk-dotnet` treats every HTTP response from a server or proxy
as untrusted bytes:

1. **Zero-dependency response and problem-details fuzz harness**
   (`fuzz/Pain001.Sdk.Fuzz`): feeds arbitrary status codes and raw bytes
   (valid JSON, malformed JSON, RFC 9457 / FastAPI `detail` objects and
   arrays, HTTP 422 generation refusals, non-JSON HTML error pages and
   invalid UTF-8 sequences) through every typed method on
   `Pain001Client` via an in-memory `HttpMessageHandler`. Verifies that
   only documented SDK exceptions escape and that exception messages
   never echo response bodies.
2. **Seed corpus replay** (`fuzz/corpus/`): committed seeds replay on
   every `make check` (`make fuzz-replay`) and in CI.
3. **ClusterFuzzLite pull-request fuzzing** (`.clusterfuzzlite/`,
   `.github/workflows/cflite-pr.yml`): runs mutation fuzzing over the
   seed corpus in `code-change` mode on pull requests.
