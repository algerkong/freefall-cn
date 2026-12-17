"""What Freefall keeps in its data folder, and whether it can still be used.

`freefall doctor` prints this: the folder, whether it is private and writable,
each store with its size, and a line for every store that cannot be read. The
alternative is what users do today, which is read a path out of an error
message and guess.

Read-only: nothing here creates, repairs or removes a file.
"""

from __future__ import annotations

import json
import os
import re
import sqlite3
import stat
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

from .app_notes import FILE_NAME as NOTES_FILE
from .i18n import t

TASKS_FILE = "tasks.sqlite"
CATALOG_DIR = "catalog"
RUNS_DIR = "runs"
# What telemetry names a session log: YYYYMMDD-HHMMSS-xxxxxx.jsonl.
LOG_NAME = re.compile(r"\d{8}-\d{6}-[0-9a-f]{6}\.jsonl")


@dataclass(frozen=True)
class Store:
    """One thing in the folder: what it is called, what it holds, its size."""

    name: str
    holds: str
    size: int
    problem: str = ""


def _human(size: int) -> str:
    if size < 1024:
        return f"{size} B"
    if size < 1024 * 1024:
        return f"{size / 1024:.0f} KB"
    return f"{size / (1024 * 1024):.1f} MB"


def _tree_size(path: Path) -> int:
    if path.is_file():
        try:
            return path.stat().st_size
        except OSError:
            return 0
    total = 0
    for entry in path.rglob("*"):
        try:
            if entry.is_file():
                total += entry.stat().st_size
        except OSError:
            continue
    return total


def _privacy(folder: Path) -> tuple[str, str]:
    """("private" | "shared" | "missing", one line of why)."""
    try:
        info = folder.stat()
    except OSError:
        return "missing", "not created yet"
    if sys.platform == "win32":
        return "private", "your user profile's access rules apply"
    if info.st_uid != os.getuid():
        return "shared", f"owned by user {info.st_uid}, not you"
    if info.st_mode & 0o077:
        return "shared", f"mode {stat.S_IMODE(info.st_mode):04o}: other users can read it"
    return "private", f"mode {stat.S_IMODE(info.st_mode):04o}"


def _writable(folder: Path) -> str:
    """Say whether a file can actually be created, not whether the mode bits
    look right: a read-only disk or a full one looks writable otherwise."""
    if not folder.is_dir():
        return "missing"
    try:
        fd, name = tempfile.mkstemp(dir=folder, prefix=".doctor-", suffix=".tmp")
    except OSError as exc:
        return f"not writable ({exc.strerror or type(exc).__name__})"
    os.close(fd)
    try:
        Path(name).unlink()
    except OSError:
        pass
    return "writable"


def _notes_problem(path: Path) -> str:
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return ""
    except OSError as exc:
        return f"cannot be read ({exc.strerror or type(exc).__name__})"
    if not text.strip():
        return ""
    try:
        data = json.loads(text)
    except ValueError:
        return "is not valid JSON (fix or delete it, or run: freefall notes clear)"
    if not isinstance(data, dict) or not isinstance(data.get("apps"), dict):
        return "has no apps table (fix or delete it, or run: freefall notes clear)"
    return ""


def _tasks_problem(path: Path) -> str:
    if not path.exists():
        return ""
    try:
        db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    except sqlite3.Error as exc:
        return f"cannot be opened ({exc})"
    try:
        db.execute("SELECT count(*) FROM tasks").fetchone()
    except sqlite3.Error as exc:
        return f"cannot be read ({exc})"
    finally:
        db.close()
    return ""


def _catalog_problem(folder: Path) -> str:
    if not folder.is_dir():
        return ""
    for path in sorted(folder.glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return f"{path.name} cannot be read (it is fetched again on the next lookup)"
        if not isinstance(data, dict) or not isinstance(data.get("models"), list):
            return f"{path.name} has no model list (it is fetched again on the next lookup)"
    return ""


def stores(data_dir: str | Path) -> list[Store]:
    """Every store in the folder, in the order the README lists them."""
    folder = Path(data_dir).expanduser()
    out: list[Store] = []

    notes = folder / NOTES_FILE
    if notes.exists():
        out.append(Store(NOTES_FILE, "per-app notes", _tree_size(notes), _notes_problem(notes)))
    tasks = folder / TASKS_FILE
    if tasks.exists():
        out.append(Store(TASKS_FILE, "tasks, notes and history", _tree_size(tasks), _tasks_problem(tasks)))
    catalog = folder / CATALOG_DIR
    if catalog.is_dir():
        lists = len(list(catalog.glob("*.json")))
        out.append(
            Store(CATALOG_DIR + "/", f"{lists} saved model list(s)", _tree_size(catalog), _catalog_problem(catalog))
        )
    runs = folder / RUNS_DIR
    if runs.is_dir():
        logs = [p for p in runs.iterdir() if p.is_file() and LOG_NAME.fullmatch(p.name)]
        out.append(Store(RUNS_DIR + "/", f"{len(logs)} timing log(s)", _tree_size(runs)))
    return out


def _privacy_text(value: str) -> str:
    return t({"private": "private", "shared": "shared", "missing": "missing"}.get(value, value))


def _why_text(why: str) -> str:
    if why == "not created yet":
        return t("not created yet")
    if why == "your user profile's access rules apply":
        return t("your user profile's access rules apply")
    if why.startswith("owned by user "):
        uid = why.removeprefix("owned by user ").removesuffix(", not you")
        return t("owned by user {uid}, not you", uid=uid)
    if why.startswith("mode "):
        rest = why.removeprefix("mode ")
        if rest.endswith(": other users can read it"):
            return t("mode {mode}: other users can read it", mode=rest.removesuffix(": other users can read it"))
        return t("mode {mode}", mode=rest)
    return why


def _writable_text(folder: Path) -> str:
    value = _writable(folder)
    if value.startswith("not writable ("):
        return t("not writable ({error})", error=value.removeprefix("not writable (").removesuffix(")"))
    return t(value)


def report(data_dir: str | Path) -> list[str]:
    """The lines `freefall doctor` prints for the data folder."""
    folder = Path(data_dir).expanduser()
    privacy, why = _privacy(folder)
    lines = [
        t(
            "\nData folder: {folder} ({privacy}, {writable}; {why})",
            folder=folder,
            privacy=_privacy_text(privacy),
            writable=_writable_text(folder),
            why=_why_text(why),
        )
    ]
    items = stores(folder)
    if not items:
        lines.append("  " + t("nothing stored yet"))
        return lines
    width = max(len(store.name) for store in items)
    for store in items:
        detail = store.holds if not store.problem else store.problem
        lines.append(f"  {store.name:<{width}}  {_human(store.size):>8}  {_store_detail(detail)}")
    return lines


def _store_detail(detail: str) -> str:
    if detail == "per-app notes":
        return t("per-app notes")
    if detail == "tasks, notes and history":
        return t("tasks, notes and history")
    if detail.startswith("saved model list") or " saved model list(s)" in detail:
        count = detail.split(" ", 1)[0]
        return t("{count} saved model list(s)", count=count)
    if detail.endswith(" timing log(s)"):
        count = detail.split(" ", 1)[0]
        return t("{count} timing log(s)", count=count)
    if detail.startswith("cannot be opened ("):
        return t("cannot be opened ({error})", error=detail.removeprefix("cannot be opened (").removesuffix(")"))
    if detail.startswith("cannot be read ("):
        return t("cannot be read ({error})", error=detail.removeprefix("cannot be read (").removesuffix(")"))
    if detail.startswith("cannot be read ("):
        return t("cannot be read ({error})", error=detail.removeprefix("cannot be read (").removesuffix(")"))
    if detail == "is not valid JSON (fix or delete it, or run: freefall notes clear)":
        return t("is not valid JSON (fix or delete it, or run: freefall notes clear)")
    if detail == "has no apps table (fix or delete it, or run: freefall notes clear)":
        return t("has no apps table (fix or delete it, or run: freefall notes clear)")
    if detail.endswith(" cannot be read (it is fetched again on the next lookup)"):
        name = detail.split(" ", 1)[0]
        return t("{name} cannot be read (it is fetched again on the next lookup)", name=name)
    if detail.endswith(" has no model list (it is fetched again on the next lookup)"):
        name = detail.split(" ", 1)[0]
        return t("{name} has no model list (it is fetched again on the next lookup)", name=name)
    return detail
