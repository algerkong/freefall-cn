import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_audit():
    spec = importlib.util.spec_from_file_location("i18n_audit", ROOT / "scripts/i18n_audit.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules["i18n_audit"] = module
    spec.loader.exec_module(module)
    return module


AUDIT = load_audit()


def test_unescape_rust_handles_common_escapes():
    assert AUDIT.unescape_rust(r"error: {error}") == "error: {error}"
    assert AUDIT.unescape_rust(r'"quoted"') == '"quoted"'
    assert AUDIT.unescape_rust(r"line\nnext") == "line\nnext"
    assert AUDIT.unescape_rust(r'He said \"hi\"') == 'He said "hi"'


def test_parse_strings_keeps_urls_inside_values(tmp_path):
    path = tmp_path / "Localizable.strings"
    path.write_text(
        '/* header */\n'
        '"Open https://example.com now" = "立即打开 https://example.com";\n'
        '"Say \\"hi\\"" = "说 \\"嗨\\"";\n',
        encoding="utf-8",
    )
    table = AUDIT.parse_strings(path)
    assert table["Open https://example.com now"] == "立即打开 https://example.com"
    assert table['Say "hi"'] == '说 "嗨"'


def test_python_and_rust_extraction():
    py = AUDIT.python_keys(sorted((ROOT / "src/freefall").rglob("*.py")))
    assert "error: {error}" in py
    rust = AUDIT.rust_table(ROOT / "clients/core/src/i18n.rs")
    assert "error: {error}" in rust


def test_repo_translation_audit_passes():
    assert AUDIT.main(["--root", str(ROOT)]) == 0
