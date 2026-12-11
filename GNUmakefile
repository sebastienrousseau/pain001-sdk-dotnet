# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
#
# Unix staging contract for pain001-sdk-dotnet. GNU Make reads GNUmakefile
# first and includes Makefile for all developer tasks.
#
# This project is a .NET library package (.nupkg) published to NuGet;
# there is no CLI executable, so shell completions and manpage generation
# are documented no-ops. `install` and `uninstall` stage the built NuGet
# packages, documentation and licences under DESTDIR and PREFIX.

include Makefile

PREFIX    ?= /usr/local
NUGETDIR  ?= $(PREFIX)/share/nuget/pain001-sdk-dotnet
DOCDIR    ?= $(PREFIX)/share/doc/pain001-sdk-dotnet
LICDIR    ?= $(PREFIX)/share/licenses/pain001-sdk-dotnet
INSTALL   ?= install
SDK_VER   := $(shell sed -n 's:.*<Version>\(.*\)</Version>.*:\1:p' src/Pain001.Sdk/Pain001.Sdk.csproj)

.PHONY: all install uninstall completions manpage pack-pkg

all: pack-pkg

pack-pkg: build
	dotnet pack src/Pain001.Sdk/Pain001.Sdk.csproj -c $(CONFIG) --no-build -o artifacts/pkg

completions:
	@echo "completions: not applicable (pain001-sdk-dotnet is a .NET library with no CLI binary)"

manpage:
	@echo "manpage: not applicable (pain001-sdk-dotnet is a .NET library with no CLI binary)"

install: pack-pkg
	$(INSTALL) -d $(DESTDIR)$(NUGETDIR) $(DESTDIR)$(DOCDIR) $(DESTDIR)$(LICDIR)
	$(INSTALL) -m 644 artifacts/pkg/Pain001.Sdk.$(SDK_VER).nupkg $(DESTDIR)$(NUGETDIR)/
	$(INSTALL) -m 644 artifacts/pkg/Pain001.Sdk.$(SDK_VER).snupkg $(DESTDIR)$(NUGETDIR)/
	$(INSTALL) -m 644 README.md CHANGELOG.md docs/packaging.md $(DESTDIR)$(DOCDIR)/
	$(INSTALL) -m 644 LICENSE LICENSE-APACHE LICENSE-MIT $(DESTDIR)$(LICDIR)/

uninstall:
	rm -f $(DESTDIR)$(NUGETDIR)/Pain001.Sdk.$(SDK_VER).nupkg \
	  $(DESTDIR)$(NUGETDIR)/Pain001.Sdk.$(SDK_VER).snupkg \
	  $(DESTDIR)$(DOCDIR)/README.md \
	  $(DESTDIR)$(DOCDIR)/CHANGELOG.md \
	  $(DESTDIR)$(DOCDIR)/packaging.md \
	  $(DESTDIR)$(LICDIR)/LICENSE \
	  $(DESTDIR)$(LICDIR)/LICENSE-APACHE \
	  $(DESTDIR)$(LICDIR)/LICENSE-MIT
