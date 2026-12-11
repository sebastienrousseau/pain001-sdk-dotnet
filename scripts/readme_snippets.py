#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Verify README NuGet install snippets and compile the C# Quick Start block."""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BLOCK_RE = re.compile(r"^```(\w+)\n(.*?)^```$", re.MULTILINE | re.DOTALL)


def sdk_version() -> str:
    proj = ET.parse(ROOT / "src" / "Pain001.Sdk" / "Pain001.Sdk.csproj").getroot()
    ver = proj.findtext(".//Version", default="").strip()
    if not ver:
        raise RuntimeError("No <Version> found in Pain001.Sdk.csproj")
    return ver


def main() -> int:
    ver = sdk_version()
    readme = (ROOT / "README.md").read_text(encoding="utf-8")

    want_pkg_ref = f'<PackageReference Include="Pain001.Sdk" Version="{ver}" />'
    want_cli = f"dotnet add package Pain001.Sdk --version {ver}"
    if want_pkg_ref not in readme:
        print(f"readme_snippets: missing {want_pkg_ref!r} in README.md", file=sys.stderr)
        return 1
    if want_cli not in readme:
        print(f"readme_snippets: missing {want_cli!r} in README.md", file=sys.stderr)
        return 1

    csharp_blocks = [code for lang, code in BLOCK_RE.findall(readme) if lang == "csharp"]
    if not csharp_blocks:
        print("readme_snippets: no ```csharp block found in README.md", file=sys.stderr)
        return 1

    if "--manifest-only" in sys.argv:
        print(f"readme_snippets: verified NuGet install snippets for {ver}")
        return 0

    dotnet = shutil.which("dotnet")
    if not dotnet:
        fallback = Path.home() / ".local/share/mise/installs/dotnet/latest/dotnet"
        if fallback.is_file():
            dotnet = str(fallback)
        else:
            print("readme_snippets: dotnet CLI not found", file=sys.stderr)
            return 1

    sdk_csproj = (ROOT / "src" / "Pain001.Sdk" / "Pain001.Sdk.csproj").resolve()
    with tempfile.TemporaryDirectory(prefix="pain001-dotnet-readme-") as tmp:
        proj_dir = Path(tmp)
        (proj_dir / "QuickStartCheck.csproj").write_text(
            f"""<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <OutputType>Exe</OutputType>
    <TargetFramework>net10.0</TargetFramework>
    <Nullable>enable</Nullable>
    <ImplicitUsings>enable</ImplicitUsings>
    <TreatWarningsAsErrors>true</TreatWarningsAsErrors>
  </PropertyGroup>
  <ItemGroup>
    <ProjectReference Include="{sdk_csproj}" />
  </ItemGroup>
</Project>
""",
            encoding="utf-8",
        )
        # First csharp block in README.md is the complete Quick Start program.
        (proj_dir / "Program.cs").write_text(csharp_blocks[0], encoding="utf-8")
        subprocess.run(
            [dotnet, "build", str(proj_dir / "QuickStartCheck.csproj"), "-c", "Release", "--nologo", "-v", "quiet"],
            check=True,
        )

    print(f"readme_snippets: verified NuGet install snippets ({ver}) and compiled Quick Start C# block")
    return 0


if __name__ == "__main__":
    sys.exit(main())
