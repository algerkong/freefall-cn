"""What Freefall.app itself is missing, for `freefall doctor`.

`freefall doctor` runs in a terminal, and macOS gives that terminal its own
permissions. After an install done by an AI agent, the grants often end up
on the terminal while Freefall.app has none, and the app "does not take
input". The app records its own grants in
~/Library/Application Support/Freefall/readiness.json (written by
FreefallCore/InputReadiness.swift at launch and on each request: no keys, no
request text). This module reads that file and words the fixes for the app,
not for the terminal.
"""

from __future__ import annotations

import json
import time
from datetime import datetime
from pathlib import Path

from .console import pad
from .i18n import t

STATUS_FILE = Path("Library/Application Support/Freefall/readiness.json")
APP_PLACES = (Path("/Applications/Freefall.app"), Path("Applications/Freefall.app"))
SETTINGS = "System Settings > Privacy & Security"


def status_path(home: Path | None = None) -> Path:
    return (home or Path.home()) / STATUS_FILE


def installed_app(home: Path | None = None) -> Path | None:
    """Freefall.app in /Applications or ~/Applications, else None."""
    home = home or Path.home()
    for place in APP_PLACES:
        path = place if place.is_absolute() else home / place
        if path.is_dir():
            return path
    return None


def read_status(path: Path) -> dict | None:
    """The app's last check, or None when missing or not readable as one."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(data, dict) or data.get("version") != 1:
        return None
    needed = {"checked_at": str, "screen_recording": bool, "accessibility": bool, "microphone": str}
    if any(not isinstance(data.get(k), t) for k, t in needed.items()):
        return None
    return data


def _age(checked_at: str, now: float) -> str:
    try:
        then = datetime.fromisoformat(checked_at.replace("Z", "+00:00")).timestamp()
    except ValueError:
        return t("at an unknown time")
    s = max(0, int(now - then))
    if s < 90:
        return t("just now")
    if s < 90 * 60:
        return t("{minutes} min ago", minutes=round(s / 60))
    if s < 36 * 3600:
        return t("{hours} h ago", hours=round(s / 3600))
    return t("{days} days ago", days=round(s / 86400))


MIC_WORDS = {
    "allowed": "ok",
    "not-asked": "not asked yet (asked when you first hold the talk key)",
    "denied": "DENIED",
    "restricted": "restricted",
}


def report(status: dict | None, app: Path | None, now: float | None = None) -> tuple[list[str], list[str]]:
    """(lines to print, fixes) for Freefall.app's own permissions."""
    now = time.time() if now is None else now
    if status is None:
        if app is None:
            return [t("Freefall.app: not found in /Applications or ~/Applications (CLI only).")], []
        return [t("Freefall.app at {app}: no check recorded yet.", app=app)], [
            t(
                "Open Freefall.app once (open -a Freefall) so it records its own permissions, then run freefall doctor again. "
                "The permissions listed at the top belong to this terminal, not to Freefall.app."
            )
        ]
    where = status.get("app_path") or (str(app) if app else "Freefall.app")
    lines = [
        t(
            "Freefall.app's own permissions (recorded by the app {age}, {where}):",
            age=_age(status["checked_at"], now),
            where=where,
        )
    ]
    lines.append(f"  {pad(t('Screen Recording'), 17)} {t('ok' if status['screen_recording'] else 'MISSING')}")
    lines.append(f"  {pad(t('Accessibility'), 17)} {t('ok' if status['accessibility'] else 'MISSING')}")
    lines.append(
        f"  {pad(t('Microphone'), 17)} {t(MIC_WORDS.get(status['microphone'], str(status['microphone'])))}"
    )
    talk = status.get("talk_shortcut_problem")
    talk_text = t("ok") if not talk else t("NOT WORKING: {problem}", problem=talk)
    lines.append(f"  {pad(t('Talk shortcut'), 17)} {talk_text}")

    fixes = []
    tail = t("turn on Freefall (not this terminal), then quit and reopen Freefall.")
    if not status["screen_recording"]:
        fixes.append(
            t(
                "Freefall.app cannot see the screen: Screen Recording is off for Freefall. Open {settings} > Screen & System Audio Recording, {tail}",
                settings=SETTINGS,
                tail=tail,
            )
        )
    if not status["accessibility"]:
        fixes.append(
            t(
                "Freefall.app cannot read or use other apps, so no screen is sent and nothing is clicked or typed: "
                "Accessibility is off for Freefall. Open {settings} > Accessibility (on macOS 27.3 and later: System & "
                "App Protection Override), {tail} Already on? Remove Freefall with - and add this copy with +.",
                settings=SETTINGS,
                tail=tail,
            )
        )
    if status["microphone"] == "denied":
        fixes.append(
            t(
                "Freefall.app cannot hear you: the microphone is off for Freefall. Open {settings} > Microphone and "
                "turn on Freefall, or type your request instead.",
                settings=SETTINGS,
            )
        )
    if talk:
        fixes.append(
            t(
                "Freefall.app's talk shortcut does not work: {problem} Pick another in Freefall > Settings > Shortcuts.",
                problem=talk,
            )
        )
    return lines, fixes


def check(home: Path | None = None, now: float | None = None) -> tuple[list[str], list[str], bool]:
    """(lines, fixes, the app is installed or has recorded a check)."""
    app = installed_app(home)
    status = read_status(status_path(home))
    lines, fixes = report(status, app, now)
    return lines, fixes, app is not None or status is not None
