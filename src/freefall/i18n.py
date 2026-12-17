"""Translation layer for the CLI and other user-facing Python text.

English text is the lookup key, so a translation can never drift from the
message it belongs to: when upstream rewrites an English string, the old
translation stops matching and the new English text is shown instead. This is
what keeps the Chinese fork mergeable with upstream.

Language choice: ``FREEFALL_LANG`` (set by the macOS app for the brain it
starts, or by hand), then the usual POSIX locale variables, then English.
"""

from __future__ import annotations

import os
from collections.abc import Mapping

ZH_HANS = "zh-Hans"
ENGLISH = "en"

_override: str | None = None
_table: dict[str, str] | None = None


def normalize_language(raw: str | None) -> str:
    """Return ``zh-Hans`` for Chinese locales, otherwise ``en``."""
    value = (raw or "").strip().lower().replace("_", "-")
    if not value:
        return ENGLISH
    language = value.split(".", 1)[0]
    if language == "zh" or language.startswith("zh-"):
        return ZH_HANS
    return ENGLISH


def detect_language(env: Mapping[str, str] | None = None) -> str:
    """Resolve the language from the environment. The first non-empty variable wins."""
    source = os.environ if env is None else env
    for name in ("FREEFALL_LANG", "LC_ALL", "LC_MESSAGES", "LANG"):
        value = source.get(name)
        if value:
            return normalize_language(value)
    return ENGLISH


def get_language() -> str:
    """The language in use: an explicit override, else the environment."""
    if _override is not None:
        return _override
    return detect_language()


def set_language(language: str | None) -> None:
    """Pin the language (tests, or the app's chosen language); ``None`` resets it."""
    global _override
    _override = None if language is None else normalize_language(language)


def _translations() -> dict[str, str]:
    global _table
    if _table is None:
        from .locales.zh_cn import ZH_CN

        _table = ZH_CN
    return _table


def t(key: str, **kwargs: object) -> str:
    """Translate ``key`` and fill ``{name}`` placeholders from ``kwargs``.

    Missing translations and English both return the English key. Formatting
    only runs when keyword arguments are given, so literal braces in a message
    without placeholders are safe.
    """
    text = key
    if get_language() == ZH_HANS:
        text = _translations().get(key, key)
    if kwargs:
        return text.format(**kwargs)
    return text
