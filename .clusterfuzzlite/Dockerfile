# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
#
# ClusterFuzzLite build image for pain001-sdk-dotnet response decoding
# fuzzing (AGENTS.md section 6.1). Reuses the repository's digest-pinned
# .NET 10 container image so no extra third-party base image is added.
FROM mcr.microsoft.com/devcontainers/dotnet:2-10.0-noble@sha256:86b40dd4bb6d4b58e9cee1f997203ca084e8447aa5a29df50c70c7bf9f1ffcc9

WORKDIR /src/pain001-sdk-dotnet
COPY . /src/pain001-sdk-dotnet
COPY .clusterfuzzlite/build.sh /src/build.sh
