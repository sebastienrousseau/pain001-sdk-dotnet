#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Enforce AGENTS.md section 11.4 dependency baseline, zero runtime deps and lockfile hashes."""

from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE_PATH = ROOT / "dependency-baseline.json"
USES_RE = re.compile(r"^\s*-?\s*uses:\s*([^\s#@]+)@([^\s#]+)", re.MULTILINE)
SHA40_RE = re.compile(r"^[0-9a-f]{40}$")
FROM_RE = re.compile(r"^\s*FROM\s+([^\s@]+)(?:@sha256:([0-9a-f]{64}))?", re.MULTILINE)
REQ_PKG_RE = re.compile(r"^([A-Za-z0-9_.-]+)==", re.MULTILINE)


def collect() -> tuple[dict[str, object], list[str]]:
    errors: list[str] = []

    sdk_proj = ET.parse(ROOT / "src" / "Pain001.Sdk" / "Pain001.Sdk.csproj").getroot()
    runtime_refs = sorted(
        ref.attrib.get("Include", "")
        for ref in sdk_proj.findall(".//PackageReference")
        if ref.attrib.get("Include")
    )
    if runtime_refs:
        errors.append(f"src/Pain001.Sdk/Pain001.Sdk.csproj must have zero PackageReference entries, found {runtime_refs}")

    central_proj = ET.parse(ROOT / "Directory.Packages.props").getroot()
    central_pkgs = sorted(
        pv.attrib.get("Include", "")
        for pv in central_proj.findall(".//PackageVersion")
        if pv.attrib.get("Include")
    )

    locked_packages: set[str] = set()
    for csproj in sorted(ROOT.rglob("*.csproj")):
        if {"bin", "obj", ".venv"}.intersection(csproj.parts):
            continue
        lock_path = csproj.with_name("packages.lock.json")
        if not lock_path.is_file():
            errors.append(f"missing NuGet lockfile for {csproj.relative_to(ROOT)}: {lock_path.relative_to(ROOT)}")
            continue
        lock_data = json.loads(lock_path.read_text(encoding="utf-8"))
        for tfm_deps in lock_data.get("dependencies", {}).values():
            for pkg_name, meta in tfm_deps.items():
                if meta.get("type") == "Project":
                    continue
                locked_packages.add(pkg_name)
                if not meta.get("contentHash"):
                    errors.append(f"{lock_path.relative_to(ROOT)}: {pkg_name} missing contentHash")

    tools_data = json.loads((ROOT / ".config" / "dotnet-tools.json").read_text(encoding="utf-8"))
    dotnet_tools = sorted(tools_data.get("tools", {}).keys())

    actions: set[str] = set()
    for wf in sorted((ROOT / ".github" / "workflows").glob("*.yml")):
        text = wf.read_text(encoding="utf-8")
        for action, ref in USES_RE.findall(text):
            if action.startswith("./"):
                continue
            actions.add(action)
            if not SHA40_RE.match(ref):
                errors.append(f"{wf.relative_to(ROOT)}: unpinned action {action}@{ref} (expected 40-char commit SHA)")

    images: set[str] = set()
    devc = json.loads(
        "\n".join(
            line for line in (ROOT / ".devcontainer" / "devcontainer.json").read_text(encoding="utf-8").splitlines()
            if not line.lstrip().startswith("//")
        )
    )
    img = devc.get("image", "")
    if "@sha256:" not in img:
        errors.append(f".devcontainer/devcontainer.json: image not digest-pinned: {img}")
    images.add(img.split("@", 1)[0].split(":", 1)[0])

    cflite_df = ROOT / ".clusterfuzzlite" / "Dockerfile"
    if cflite_df.is_file():
        for name, digest in FROM_RE.findall(cflite_df.read_text(encoding="utf-8")):
            if not digest:
                errors.append(f".clusterfuzzlite/Dockerfile: FROM {name} is not pinned by @sha256 digest")
            images.add(name.split(":", 1)[0])

    docs_pkgs = len(REQ_PKG_RE.findall((ROOT / "docs" / "requirements.txt").read_text(encoding="utf-8")))
    lint_pkgs = len(REQ_PKG_RE.findall((ROOT / "ci" / "lint-requirements.txt").read_text(encoding="utf-8")))
    srv_pkgs = len(REQ_PKG_RE.findall((ROOT / "ci" / "server-requirements.txt").read_text(encoding="utf-8")))

    current = {
        "actions": sorted(actions),
        "dotnet_tools": dotnet_tools,
        "images": sorted(images),
        "nuget_central": central_pkgs,
        "nuget_locked_max": len(locked_packages),
        "nuget_runtime": runtime_refs,
        "python_docs_max": docs_pkgs,
        "python_lint_max": lint_pkgs,
        "python_server_max": srv_pkgs,
    }
    return current, errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-baseline", action="store_true")
    args = parser.parse_args()

    current, errors = collect()
    if errors:
        for err in errors:
            print(f"dependencies: {err}", file=sys.stderr)
        return 1

    if args.write_baseline:
        BASELINE_PATH.write_text(json.dumps(current, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(f"dependencies: wrote {BASELINE_PATH.name}")
        return 0

    if not BASELINE_PATH.is_file():
        print("dependencies: missing dependency-baseline.json", file=sys.stderr)
        return 1

    baseline = json.loads(BASELINE_PATH.read_text(encoding="utf-8"))
    for list_key in ("nuget_runtime", "nuget_central", "dotnet_tools", "actions", "images"):
        added = sorted(set(current[list_key]) - set(baseline.get(list_key, [])))
        if added:
            errors.append(f"unapproved new {list_key} entries: {added}")

    for count_key in ("nuget_locked_max", "python_docs_max", "python_lint_max", "python_server_max"):
        cur_val = int(current[count_key])
        max_val = int(baseline.get(count_key, -1))
        if cur_val > max_val:
            errors.append(f"{count_key} grew from {max_val} to {cur_val}")

    for err in errors:
        print(f"dependencies: {err}", file=sys.stderr)
    if errors:
        return 1
    print("dependencies: all manifests, NuGet lockfiles, actions and images match or shrink baseline")
    return 0


if __name__ == "__main__":
    sys.exit(main())
