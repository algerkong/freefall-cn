from freefall.i18n import detect_language, get_language, normalize_language, set_language, t
from freefall.locales.zh_cn import ZH_CN


def test_normalize_language():
    for raw in ("zh", "zh-CN", "zh_CN.UTF-8", "zh-Hans", "zh-Hans-CN", "zh-TW"):
        assert normalize_language(raw) == "zh-Hans"
    for raw in ("en", "en_US.UTF-8", "fr", "C", "POSIX", "", None):
        assert normalize_language(raw) == "en"


def test_detect_language_priority():
    assert detect_language({}) == "en"
    assert detect_language({"LANG": "zh_CN.UTF-8"}) == "zh-Hans"
    assert detect_language({"LANG": "zh_CN.UTF-8", "LC_ALL": "en_US.UTF-8"}) == "en"
    assert detect_language({"LC_ALL": "zh_CN.UTF-8", "FREEFALL_LANG": "en"}) == "en"
    assert detect_language({"FREEFALL_LANG": "zh-CN", "LANG": "en_US.UTF-8"}) == "zh-Hans"
    # The first non-empty variable wins even when it names an unsupported language.
    assert detect_language({"FREEFALL_LANG": "fr", "LANG": "zh_CN.UTF-8"}) == "en"


def test_missing_translation_falls_back_to_english(monkeypatch):
    monkeypatch.setenv("FREEFALL_LANG", "zh-CN")
    set_language(None)
    try:
        assert t("a message upstream added later") == "a message upstream added later"
    finally:
        set_language(None)


def test_translation_and_formatting(monkeypatch):
    monkeypatch.setattr("freefall.i18n._table", {"Hello {name}": "你好 {name}", "Braces keep {}": "保留 {}"})
    try:
        set_language("zh-CN")
        assert t("Hello {name}", name="小明") == "你好 小明"
        assert t("Braces keep {}") == "保留 {}"
        set_language("en")
        assert t("Hello {name}", name="小明") == "Hello 小明"
    finally:
        set_language(None)


def test_set_language_overrides_environment(monkeypatch):
    monkeypatch.setenv("LANG", "zh_CN.UTF-8")
    try:
        set_language("en")
        assert get_language() == "en"
        set_language("zh-Hans")
        assert get_language() == "zh-Hans"
        set_language(None)
        assert get_language() == "zh-Hans"
    finally:
        set_language(None)


def test_translation_table_keys_are_english_sources():
    for key, value in ZH_CN.items():
        assert isinstance(key, str) and key and value


def test_cli_help_is_translated(monkeypatch, capsys):
    import pytest

    from freefall import cli

    set_language("zh-Hans")
    try:
        with pytest.raises(SystemExit):
            cli.build_parser().parse_args(["--help"])
    finally:
        set_language(None)
    out = capsys.readouterr().out
    assert "运行代理循环" in out
    assert "check permissions, keys and providers" not in out


def test_cli_help_stays_english_by_default(capsys):
    import pytest

    from freefall import cli

    with pytest.raises(SystemExit):
        cli.build_parser().parse_args(["--help"])
    out = capsys.readouterr().out
    assert "run the agent loop" in out
