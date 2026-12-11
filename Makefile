# SPDX-License-Identifier: Apache-2.0 OR MIT
#
# `make check` runs every local gate CI runs that needs no server:
# format, build (warnings as errors, .NET analysers, CA1502 and
# SonarAnalyzer complexity ceilings), unit tests with the 100 % line and
# branch coverage gate, the vulnerable-package audit, the version check
# and the Halstead check. Tests that need a server skip unless
# PAIN001_BASE_URL is set; `make conformance` insists on it, and
# `make regression` starts one. DEVELOPMENT.md maps every target to CI.

SOLUTION := Pain001.Sdk.sln
CONFIG   := Release

# Shell completions and manpage generation do not apply: pain001-sdk-dotnet
# is a .NET library package (.nupkg) with no CLI executable (see GNUmakefile).
.PHONY: check format format-fix build test coverage audit sbom verify-versions conformance examples bench bench-smoke regression demo docs docs-lint linkcheck codespell reuse halstead complexity deps-check readme-check readme-snippets fuzz-replay reproducible

check: format build coverage audit verify-versions complexity deps-check readme-check readme-snippets fuzz-replay halstead

format:
	dotnet format $(SOLUTION) --verify-no-changes

format-fix:
	dotnet format $(SOLUTION)

build:
	dotnet build $(SOLUTION) -c $(CONFIG)

test: build
	dotnet test $(SOLUTION) -c $(CONFIG) --no-build

# The unit tests with coverlet: fails below 100 % line and branch
# coverage of the library. The report is artifacts/coverage/.
coverage: build
	dotnet test tests/Pain001.Sdk.Tests -c $(CONFIG) --no-build -p:CollectCoverage=true

# `dotnet list package --vulnerable` exits 0 even when it finds one, so
# the output is checked.
audit:
	@out="$$(dotnet list $(SOLUTION) package --vulnerable --include-transitive 2>&1)"; \
	echo "$$out"; \
	if echo "$$out" | grep -q "has the following vulnerable packages"; then exit 1; fi

# Every file that states the version agrees with the csproj.
verify-versions:
	scripts/verify-release-versions

complexity:
	python3 scripts/check_complexity.py

deps-check:
	python3 scripts/check_dependencies.py

readme-check:
	python3 scripts/check_docs.py

readme-snippets: build
	python3 scripts/readme_snippets.py

fuzz-replay: build
	dotnet run -c $(CONFIG) --project fuzz/Pain001.Sdk.Fuzz/Pain001.Sdk.Fuzz.csproj -- --replay fuzz/corpus

reproducible:
	scripts/reproducible.sh

sbom:
	dotnet tool restore
	mkdir -p artifacts/sbom
	dotnet CycloneDX $(SOLUTION) --output artifacts/sbom --filename bom.json --output-format Json

conformance: build
	@test -n "$$PAIN001_BASE_URL" || { echo "PAIN001_BASE_URL is unset: start pain001 serve first" >&2; exit 1; }
	dotnet test $(SOLUTION) -c $(CONFIG) --no-build

# Every example in examples/, against PAIN001_BASE_URL.
examples: build
	CONFIG=$(CONFIG) scripts/run-examples.sh

# BenchmarkDotNet: the client-side benchmarks, and the loopback ones
# when PAIN001_BASE_URL is set. Results land in artifacts/benchmarks/.
BENCH := dotnet run -c $(CONFIG) --no-build --project benchmarks/Pain001.Sdk.Benchmarks --

bench: build
	$(BENCH) --artifacts artifacts/benchmarks

# One iteration of each (BenchmarkDotNet's Dry job): kept running, not measured.
bench-smoke: build
	$(BENCH) --job Dry --artifacts artifacts/benchmarks-smoke

# The full gate against a real server it installs and starts:
# scripts/regression.sh.
regression:
	scripts/regression.sh

# Renders .github/demo.gif from .github/demo.tape against a real
# `pain001 serve` on 127.0.0.1. The server is $PAIN001_SERVER, else
# `pain001` on PATH; CONTRIBUTING.md shows how to install it.
demo: build
	@server="$${PAIN001_SERVER:-$$(command -v pain001 || true)}"; \
	if [ -z "$$server" ] || [ ! -x "$$server" ]; then \
	  echo "pain001 server not found: set PAIN001_SERVER or put pain001 on PATH (see CONTRIBUTING.md)" >&2; exit 1; \
	fi; \
	command -v vhs > /dev/null || { echo "vhs not found: https://github.com/charmbracelet/vhs" >&2; exit 1; }; \
	PAIN001_SERVER="$$server" vhs .github/demo.tape

# The manual: API reference from the XML docs, then MkDocs in strict
# mode, into site/. The tools come from docs/requirements.txt.
DOCS_VENV ?= .venv/docs

$(DOCS_VENV)/.installed: docs/requirements.txt
	python3 -m venv $(DOCS_VENV)
	$(DOCS_VENV)/bin/pip install --quiet --require-hashes --no-deps -r docs/requirements.txt
	touch $@

docs: build $(DOCS_VENV)/.installed
	CONFIG=$(CONFIG) scripts/api-docs.sh
	$(DOCS_VENV)/bin/mkdocs build --strict
	python3 scripts/check_docs.py --site site

# Python lint tools (codespell, reuse and pygments), hash-checked from
# ci/lint-requirements.txt, in a local virtual environment.
LINT_VENV ?= .venv

$(LINT_VENV)/.installed: ci/lint-requirements.txt
	python3 -m venv $(LINT_VENV)
	$(LINT_VENV)/bin/pip install --quiet --require-hashes --no-deps -r ci/lint-requirements.txt
	touch $@

# Halstead difficulty of every C# method, ceiling 30. The build enforces
# the other complexity ceilings (CA1502, SonarAnalyzer S3776/S138/S104).
halstead: $(LINT_VENV)/.installed
	$(LINT_VENV)/bin/python scripts/halstead.py

# markdownlint, codespell, REUSE and offline linkcheck, as docs-lint runs them.
docs-lint: codespell reuse linkcheck
	npx --yes markdownlint-cli2@0.23.3 "**/*.md"

linkcheck:
	python3 scripts/check_links.py

codespell: $(LINT_VENV)/.installed
	$(LINT_VENV)/bin/codespell

reuse: $(LINT_VENV)/.installed
	$(LINT_VENV)/bin/reuse lint
