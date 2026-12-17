#!/usr/bin/env python3
"""Check translation coverage across the Python, Rust and Swift layers.

English source text is the lookup key in every layer. This audit scans each
source tree for keys passed to the translation functions (plus SwiftUI's
localized string literals) and compares them with the Chinese tables. After
merging upstream, run it to find new or changed messages that still need a
translation. Missing translations never break anything (English is shown),
so this is a maintenance tool, not a runtime dependency.

Exit code: 1 when a layer has untranslated keys, 0 when all are covered (or
with --warn-only).
"""

from __future__ import annotations

import argparse
import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ZH_HANS_STRINGS = ROOT / "app/Resources/zh-Hans.lproj/Localizable.strings"


# ------------------------------------------------------------------ helpers
def unescape_rust(text: str) -> str:
    """Unescape a Rust string literal's common escapes for key comparison."""
    out: list[str] = []
    i = 0
    while i < len(text):
        ch = text[i]
        if ch == "\\" and i + 1 < len(text):
            nxt = text[i + 1]
            mapping = {"n": "\n", "t": "\t", "r": "\r", '"': '"', "\\": "\\", "'": "'", "0": "\0"}
            if nxt in mapping:
                out.append(mapping[nxt])
                i += 2
                continue
            if nxt == "x" and i + 3 < len(text):
                try:
                    out.append(chr(int(text[i + 2 : i + 4], 16)))
                    i += 4
                    continue
                except ValueError:
                    pass
        out.append(ch)
        i += 1
    return "".join(out)


def python_keys(paths: list[Path]) -> set[str]:
    keys: set[str] = set()
    for path in paths:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            func = node.func
            if isinstance(func, ast.Name) and func.id == "t" and node.args:
                arg = node.args[0]
                if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                    keys.add(arg.value)
    return keys


def rust_table(path: Path) -> set[str]:
    src = path.read_text(encoding="utf-8")
    body = src[src.index("fn zh_hans") :]
    body = body[: body.index("\n#[cfg(test)]")] if "\n#[cfg(test)]" in body else body
    keys: set[str] = set()
    for m in re.finditer(r'"((?:[^"\\]|\\.)*)"\s*=>', body):
        keys.add(unescape_rust(m.group(1)))
    return keys


def rust_keys(paths: list[Path]) -> set[str]:
    keys: set[str] = set()
    # t("..."), tf("...", ...), i18n::t("..."), i18n::tf("...", ...)
    pattern = re.compile(r'(?<![\w.])(?:i18n::)?(?:t|tf)\(\s*"((?:[^"\\]|\\.)*)"')
    for path in paths:
        src = path.read_text(encoding="utf-8")
        # Ignore test modules: tests reference English sources on purpose.
        cut = src.find("\n#[cfg(test)]")
        if cut != -1:
            src = src[:cut]
        for m in pattern.finditer(src):
            keys.add(unescape_rust(m.group(1)))
    return keys


SWIFT_L10N_RE = re.compile(r'L10n\.t\(\s*"((?:[^"\\]|\\.)*)"')
SWIFTUI_LITERAL_RES = [
    re.compile(r'\bText\(\s*"((?:[^"\\]|\\.)*)"'),
    re.compile(r'\bButton\(\s*"((?:[^"\\]|\\.)*)"'),
    re.compile(r'\bToggle\(\s*"((?:[^"\\]|\\.)*)"'),
    re.compile(r'\bLabel\(\s*"((?:[^"\\]|\\.)*)"'),
    re.compile(r'\bPicker\(\s*"((?:[^"\\]|\\.)*)"'),
    re.compile(r'\bFormHeader\(\s*"((?:[^"\\]|\\.)*)"'),
    re.compile(r'\bLabeledContent\(\s*"((?:[^"\\]|\\.)*)"'),
    re.compile(r'\.accessibilityLabel\(\s*"((?:[^"\\]|\\.)*)"'),
    re.compile(r'\.accessibilityHint\(\s*"((?:[^"\\]|\\.)*)"'),
    re.compile(r'\bSection\(\s*"((?:[^"\\]|\\.)*)"'),
    re.compile(r'prompt:\s*"((?:[^"\\]|\\.)*)"'),
]


def unescape_swift(text: str) -> str:
    value = text.replace('\\"', '"').replace("\\\\", "\\").replace("\\n", "\n").replace("\\t", "\t")
    value = re.sub(r"\\u\{([0-9a-fA-F]+)\}", lambda m: chr(int(m.group(1), 16)), value)
    return value


def _in_comment(src: str, start: int) -> bool:
    line_start = src.rfind("\n", 0, start) + 1
    return "//" in src[line_start:start]


def swift_keys(paths: list[Path]) -> tuple[set[str], set[str]]:
    """(L10n.t keys, SwiftUI literal keys) from Swift sources, excluding tests/fixtures."""
    l10n: set[str] = set()
    ui: set[str] = set()
    for path in paths:
        if "FixtureApp" in path.parts:
            continue
        src = path.read_text(encoding="utf-8")
        for m in SWIFT_L10N_RE.finditer(src):
            if _in_comment(src, m.start()):
                continue
            raw = m.group(1)
            if "\\(" in raw:
                continue
            l10n.add(unescape_swift(raw))
        for pattern in SWIFTUI_LITERAL_RES:
            for m in pattern.finditer(src):
                if _in_comment(src, m.start()):
                    continue
                raw = m.group(1)
                if "\\(" in raw:
                    continue
                key = unescape_swift(raw)
                if re.search(r"[A-Za-z]", key):
                    ui.add(key)
    return l10n, ui


def parse_strings(path: Path) -> dict[str, str]:
    """Parse an Apple .strings file: \"key\" = \"value\"; (with comments)."""
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    text = re.sub(r"(?m)^\s*//[^\n]*$", "", text)
    entries: dict[str, str] = {}
    pattern = re.compile(r'"((?:[^"\\]|\\.)*)"\s*=\s*"((?:[^"\\]|\\.)*)"\s*;')
    for m in pattern.finditer(text):
        entries[unescape_swift(m.group(1))] = unescape_swift(m.group(2))
    return entries


def report(name: str, keys: set[str], table: dict | set, verbose: bool, limit: int) -> list[str]:
    translated = table.keys() if isinstance(table, dict) else table
    missing = sorted(k for k in keys if k not in translated)
    extra = sorted(k for k in translated if k not in keys)
    print(f"{name}: {len(keys) - len(missing)}/{len(keys)} translated, {len(missing)} missing, {len(extra)} extra table entries")
    if missing:
        shown = missing if verbose else missing[:limit]
        for key in shown:
            print(f"  missing: {key!r}")
        if len(missing) > len(shown):
            print(f"  ... and {len(missing) - len(shown)} more (use --verbose)")
    return missing


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--warn-only", action="store_true", help="exit 0 even when translations are missing")
    parser.add_argument("--verbose", action="store_true", help="print every missing key")
    parser.add_argument("--limit", type=int, default=12, help="missing keys to print per layer without --verbose")
    parser.add_argument("--root", type=Path, default=ROOT, help="repository root (default: this script's repo)")
    args = parser.parse_args(argv)
    root: Path = args.root

    sys.path.insert(0, str(root / "src"))
    from freefall.locales.zh_cn import ZH_CN  # noqa: PLC0415

    py_sources = sorted((root / "src/freefall").rglob("*.py"))
    py_keys = python_keys(py_sources)
    missing_py = report("python", py_keys, ZH_CN, args.verbose, args.limit)

    rust_sources = [
        p
        for p in sorted((root / "clients").rglob("*.rs"))
        if "/target/" not in p.as_posix() and "i18n.rs" not in p.name
    ]
    rust_table_keys = rust_table(root / "clients/core/src/i18n.rs")
    rust_source_keys = rust_keys(rust_sources)
    missing_rust = report("rust", rust_source_keys, rust_table_keys, args.verbose, args.limit)

    swift_sources = sorted((root / "app/Sources").rglob("*.swift"))
    swift_l10n, swift_ui = swift_keys(swift_sources)
    strings_table = parse_strings(root / "app/Resources/zh-Hans.lproj/Localizable.strings")
    # Localizable.strings serves both L10n.t and SwiftUI Text literals.
    swift_keys_all = swift_l10n | swift_ui
    missing_swift = report("swift", swift_keys_all, strings_table, args.verbose, args.limit)

    missing = missing_py + missing_rust + missing_swift
    if missing and not args.warn_only:
        print("\nTranslation check FAILED: add the missing keys to the Chinese tables.")
        return 1
    print("\nTranslation check OK.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
