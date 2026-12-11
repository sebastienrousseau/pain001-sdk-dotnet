#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Enforce AGENTS.md section 0.4 complexity ceilings on C# sources.

Ceilings per method / accessor / top-level program:
  - Cyclomatic complexity (McCabe): <= 10
  - Cognitive complexity (SonarSource): <= 15
  - Halstead difficulty: <= 30
  - Lines of code per method: <= 60
Ceiling per file:
  - Lines of code per file: <= 500

Offenders recorded in complexity-baseline.json may not worsen, and no new
offender may appear; once an offender drops within every ceiling it must be
removed from the baseline.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE_PATH = ROOT / "complexity-baseline.json"
CEILINGS = {
    "cyclomatic": 10,
    "cognitive": 15,
    "halstead": 30.0,
    "method_lines": 60,
    "file_lines": 500,
}

RAW_STRING_RE = re.compile(r'\$*("{3,})[\s\S]*?\1')
VERBATIM_STRING_RE = re.compile(r'\$?@"(?:""|[^"])*"')
TOKEN_RE = re.compile(
    r"""
    //[^\n]*                                  | # line comment
    /\*[\s\S]*?\*/                            | # block comment
    \$?"(?:\\.|[^"\\])*"                      | # regular / interpolated string
    '(?:\\.|[^'\\])*'                         | # char literal
    \d+(?:\.\d+)?(?:[eE][+-]?\d+)?[fFdDmMuUlL]* | # number
    [A-Za-z_@][A-Za-z0-9_]*                   | # identifier / keyword
    \?\?=?|\?\.|&&|\|\||==|!=|<=|>=|=>|\+\+|-- | # multi-char operators
    [+\-*/%&|^!~<>?:=;,.\[\](){}]               # single-char punctuation/op
    """,
    re.VERBOSE,
)

CS_KEYWORDS = {
    "abstract", "as", "async", "await", "base", "bool", "break", "byte",
    "case", "catch", "char", "checked", "class", "const", "continue",
    "decimal", "default", "delegate", "do", "double", "else", "enum",
    "event", "explicit", "extern", "false", "finally", "fixed", "float",
    "for", "foreach", "goto", "if", "implicit", "in", "init", "int",
    "interface", "internal", "is", "lock", "long", "namespace", "new",
    "not", "null", "object", "operator", "or", "out", "override", "params",
    "private", "protected", "public", "readonly", "record", "ref", "return",
    "sbyte", "sealed", "short", "sizeof", "stackalloc", "static", "string",
    "struct", "switch", "this", "throw", "true", "try", "typeof", "uint",
    "ulong", "unchecked", "unsafe", "ushort", "using", "var", "virtual",
    "void", "volatile", "when", "where", "while", "with", "yield", "and",
}
LITERAL_WORDS = {"true", "false", "null", "this", "base"}
TYPE_WORDS = {"class", "record", "struct", "interface", "enum", "namespace"}
CONTROL_PARENS = {"if", "for", "foreach", "while", "switch", "catch", "using", "lock", "fixed", "when"}


@dataclass
class Token:
    kind: str  # "kw", "id", "lit", "op", "punc"
    text: str
    line: int


def preprocess(source: str) -> str:
    source = RAW_STRING_RE.sub(lambda m: '"raw"' + "\n" * m.group(0).count("\n"), source)
    return VERBATIM_STRING_RE.sub(lambda m: '"str"' + "\n" * m.group(0).count("\n"), source)


def tokenize(source: str) -> list[Token]:
    clean = preprocess(source)
    tokens: list[Token] = []
    for match in TOKEN_RE.finditer(clean):
        raw = match.group(0)
        if raw.startswith("//") or raw.startswith("/*"):
            continue
        line = clean.count("\n", 0, match.start()) + 1
        if raw[0] in ('"', "'", "$") or raw[0].isdigit() or raw in LITERAL_WORDS:
            kind = "lit"
        elif raw in CS_KEYWORDS:
            kind = "kw"
        elif raw[0].isalpha() or raw[0] in ("_", "@"):
            kind = "id"
        elif raw in "{}()[];,.":
            kind = "punc"
        else:
            kind = "op"
        tokens.append(Token(kind, raw, line))
    return tokens


def halstead_difficulty(body: list[Token]) -> float:
    operators: list[str] = []
    operands: list[str] = []
    for tok in body:
        if tok.kind in ("id", "lit"):
            operands.append(tok.text)
        elif tok.text not in (")", "]", "}"):
            operators.append(tok.text)
    distinct_operands = len(set(operands))
    if not distinct_operands:
        return 0.0
    return round((len(set(operators)) / 2.0) * (len(operands) / distinct_operands), 2)


def cyclomatic_and_cognitive(body: list[Token]) -> tuple[int, int]:
    cyc = 1
    cog = 0
    nesting = 0
    brace_stack: list[bool] = []
    pending_nesting = False
    prev_text = ""
    for tok in body:
        txt = tok.text
        if txt in ("if", "for", "foreach", "while", "catch"):
            cyc += 1
            if txt == "if" and prev_text == "else":
                cog += 1
            else:
                cog += 1 + nesting
            pending_nesting = True
        elif txt == "case":
            cyc += 1
        elif txt == "switch":
            cog += 1 + nesting
            pending_nesting = True
        elif txt in ("&&", "||", "?", "??", "??=", "and", "or"):
            cyc += 1
            cog += 1
        elif txt == "{":
            brace_stack.append(pending_nesting)
            if pending_nesting:
                nesting += 1
                pending_nesting = False
        elif txt == "}":
            if brace_stack and brace_stack.pop():
                nesting = max(0, nesting - 1)
            pending_nesting = False
        elif txt == ";":
            pending_nesting = False
        prev_text = txt
    return cyc, cog


def extract_methods(tokens: list[Token]) -> list[tuple[str, int, int, list[Token]]]:
    methods: list[tuple[str, int, int, list[Token]]] = []
    i = 0
    n = len(tokens)
    while i < n:
        if tokens[i].text == "(" and i > 0 and tokens[i - 1].kind == "id":
            name = tokens[i - 1].text
            before = tokens[i - 2].text if i >= 2 else ";"
            if name not in CONTROL_PARENS and before not in ("new", ".", "=>", "=", "return", "(", ",", "?", "[") and before not in TYPE_WORDS:
                depth = 1
                j = i + 1
                while j < n and depth > 0:
                    if tokens[j].text == "(":
                        depth += 1
                    elif tokens[j].text == ")":
                        depth -= 1
                    j += 1
                k = j
                while k < n and tokens[k].text not in ("{", "=>", ";"):
                    k += 1
                if k < n and tokens[k].text == "{":
                    between = {t.text for t in tokens[j:k]}
                    if not (between & (TYPE_WORDS | {"="})):
                        bdepth = 1
                        m = k + 1
                        while m < n and bdepth > 0:
                            if tokens[m].text == "{":
                                bdepth += 1
                            elif tokens[m].text == "}":
                                bdepth -= 1
                            m += 1
                        methods.append((name, tokens[i - 1].line, tokens[m - 1].line, tokens[k + 1 : m - 1]))
                        i = m
                        continue
                elif k < n and tokens[k].text == "=>":
                    bdepth = 0
                    m = k + 1
                    while m < n and not (tokens[m].text == ";" and bdepth == 0):
                        if tokens[m].text in ("{", "("):
                            bdepth += 1
                        elif tokens[m].text in ("}", ")"):
                            bdepth = max(0, bdepth - 1)
                        m += 1
                    end_idx = min(m, n - 1)
                    methods.append((name, tokens[i - 1].line, tokens[end_idx].line, tokens[k + 1 : end_idx]))
                    i = m + 1
                    continue
        i += 1
    return methods


def cs_files() -> list[Path]:
    found: list[Path] = []
    for folder in ("src", "tests", "examples", "benchmarks", "fuzz"):
        base = ROOT / folder
        if base.is_dir():
            for path in sorted(base.rglob("*.cs")):
                if not {"bin", "obj"}.intersection(path.parts):
                    found.append(path)
    return found


def collect_offenders() -> dict[str, dict[str, float | int]]:
    offenders: dict[str, dict[str, float | int]] = {}
    for path in cs_files():
        rel = path.relative_to(ROOT).as_posix()
        source = path.read_text(encoding="utf-8")
        file_lines = len(source.splitlines())
        if file_lines > CEILINGS["file_lines"]:
            offenders[f"{rel}:<file>"] = {"file_lines": file_lines}
        tokens = tokenize(source)
        for name, start, end, body in extract_methods(tokens):
            cyc, cog = cyclomatic_and_cognitive(body)
            hal = halstead_difficulty(body)
            mlines = end - start + 1
            over: dict[str, float | int] = {}
            if cyc > CEILINGS["cyclomatic"]:
                over["cyclomatic"] = cyc
            if cog > CEILINGS["cognitive"]:
                over["cognitive"] = cog
            if hal > CEILINGS["halstead"]:
                over["halstead"] = hal
            if mlines > CEILINGS["method_lines"]:
                over["method_lines"] = mlines
            if over:
                offenders[f"{rel}:{name}@{start}"] = over
    return offenders


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--write-baseline", action="store_true")
    args = parser.parse_args()

    offenders = collect_offenders()
    if args.write_baseline:
        BASELINE_PATH.write_text(json.dumps(offenders, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(f"complexity: wrote {len(offenders)} baseline entries to {BASELINE_PATH.name}")
        return 0

    baseline: dict[str, dict[str, float | int]] = {}
    if BASELINE_PATH.is_file():
        baseline = json.loads(BASELINE_PATH.read_text(encoding="utf-8"))

    errors: list[str] = []
    for key, metrics in sorted(offenders.items()):
        if key not in baseline:
            errors.append(f"new complexity offender: {key} -> {metrics}")
            continue
        for metric, val in metrics.items():
            allowed = baseline[key].get(metric)
            if allowed is None or val > allowed:
                errors.append(f"worsened complexity offender: {key} {metric}={val} (baseline {allowed})")

    for key in sorted(baseline):
        if key not in offenders:
            errors.append(f"stale baseline entry {key} is now within ceilings; shrink complexity-baseline.json")

    for err in errors:
        print(f"complexity: {err}", file=sys.stderr)
    if errors:
        return 1
    print(f"complexity: all C# sources within 10/15/30/60/500 ceilings (baseline entries: {len(baseline)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
