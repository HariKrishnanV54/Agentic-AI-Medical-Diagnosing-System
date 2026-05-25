"""File-based storage for conversations, lab/scan reports, and medication."""

from __future__ import annotations

import json
from pathlib import Path
from typing import List, Optional, Union

from config import DATA_DIR


def _path(name: str) -> Path:
    return DATA_DIR / name


def _load_json(path: Path) -> Optional[Union[dict, list]]:
    if not path.exists():
        return None
    with open(path, "r") as f:
        return json.load(f)


def read_json(path: Path) -> Optional[Union[dict, list]]:
    """Load JSON from a path (for use by other modules)."""
    return _load_json(path)


def _save_json(path: Path, data: dict | list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f, indent=2)


def load_conversation(user_id: str) -> list:
    """Load conversation history for a user."""
    data = _load_json(_path(f"conversation_{user_id}.json"))
    return data if isinstance(data, list) else []


def save_conversation(user_id: str, messages: list) -> None:
    """Save conversation history for a user."""
    _save_json(_path(f"conversation_{user_id}.json"), messages)


def load_lab_report(user_id: str) -> Optional[dict]:
    """Load lab report for a user."""
    return _load_json(_path(f"lab_report_{user_id}.json"))  # type: ignore


def save_lab_report(user_id: str, data: dict) -> None:
    """Save lab report for a user."""
    _save_json(_path(f"lab_report_{user_id}.json"), data)


def load_scan_report(user_id: str) -> Optional[dict]:
    """Load scan report for a user."""
    return _load_json(_path(f"scan_report_{user_id}.json"))  # type: ignore


def save_scan_report(user_id: str, data: dict) -> None:
    """Save scan report for a user."""
    _save_json(_path(f"scan_report_{user_id}.json"), data)


def load_medication(user_id: str) -> Optional[dict]:
    """Load medication record for a user."""
    return _load_json(_path(f"medication_{user_id}.json"))  # type: ignore


def save_medication(user_id: str, data: dict) -> None:
    """Save medication record for a user."""
    _save_json(_path(f"medication_{user_id}.json"), data)


def load_users() -> dict:
    """Load all users from storage."""
    data = _load_json(_path("users.json"))
    return data if isinstance(data, dict) else {"patients": {}, "doctors": {}}


def save_user(username: str, password: str, role: str) -> bool:
    """Save a new user. Returns False if user already exists."""
    users = load_users()
    category = "patients" if role == "user" else "doctors"
    
    if username in users[category]:
        return False
        
    users[category][username] = {
        "password": password,
        "user_id": f"{role}_{username}"
    }
    _save_json(_path("users.json"), users)
    return True


def list_report_files() -> List[Path]:
    """List lab_report_*.json and scan_report_*.json in DATA_DIR."""
    if not DATA_DIR.exists():
        return []
    files = []
    for p in DATA_DIR.iterdir():
        if p.is_file() and p.suffix == ".json":
            name = p.name
            if name.startswith("lab_report_") or name.startswith("scan_report_"):
                files.append(p)
    return files


def update_medication_file(filename: str, status: str, doctor_comment: str = "") -> Optional[dict]:
    """Update medication file with status and comment; returns updated data."""
    path = _path(filename)
    if not path.exists():
        return None
    data = _load_json(path)
    if not isinstance(data, dict):
        return None
    data["status"] = status
    data["doctor_comment"] = doctor_comment
    _save_json(path, data)
    return data


def update_report_status(user_id: str, status: str) -> None:
    """Update lab and scan report status for a user."""
    for loader, saver, name in [
        (load_lab_report, save_lab_report, "lab_report"),
        (load_scan_report, save_scan_report, "scan_report"),
    ]:
        data = loader(user_id)
        if data is not None and isinstance(data, dict):
            data["status"] = status
            saver(user_id, data)


def clear_user_data(user_id: str) -> None:
    """Remove stored data for a user so the app shows a fresh state on restart."""
    for name in (
        f"medication_{user_id}.json",
        f"lab_report_{user_id}.json",
        f"scan_report_{user_id}.json",
        f"conversation_{user_id}.json",
    ):
        path = _path(name)
        if path.exists():
            path.unlink()


def clear_all_data() -> None:
    """Remove all stored user data (conversations, reports, medications)."""
    if not DATA_DIR.exists():
        return
    for p in DATA_DIR.iterdir():
        if p.is_file() and p.suffix == ".json":
            name = p.name
            if (
                name.startswith("conversation_")
                or name.startswith("medication_")
                or name.startswith("lab_report_")
                or name.startswith("scan_report_")
            ):
                p.unlink()
