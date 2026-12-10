from __future__ import annotations

import json
import os
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

VALID_STATUSES = ("pending", "done")
VALID_PRIORITIES = ("low", "medium", "high")


def get_default_db_path() -> Path:
    """Return the default JSON storage path, overridable via TASKCLI_DB."""
    env_path = os.environ.get("TASKCLI_DB")
    if env_path:
        return Path(env_path).expanduser()
    return Path.home() / ".taskcli_tasks.json"


def validate_date(date_str: str) -> str:
    """Validate and normalize a YYYY-MM-DD date string."""
    try:
        parsed = date.fromisoformat(date_str)
    except ValueError as exc:
        raise ValueError(
            f"Invalid date '{date_str}'. Use YYYY-MM-DD format (e.g., 2026-12-11)."
        ) from exc
    return parsed.isoformat()


def load_tasks(db_path: Path) -> list[dict[str, Any]]:
    """Load tasks from JSON storage, returning an empty list if file does not exist."""
    if not db_path.exists():
        return []
    try:
        raw = db_path.read_text(encoding="utf-8").strip()
        if not raw:
            return []
        data = json.loads(raw)
        if not isinstance(data, list):
            raise ValueError("Task storage file is corrupted (expected a JSON list).")
        return data
    except json.JSONDecodeError as exc:
        raise ValueError(f"Failed to parse task file '{db_path}': {exc}") from exc


def save_tasks(db_path: Path, tasks: list[dict[str, Any]]) -> None:
    """Save tasks list to JSON storage."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    db_path.write_text(json.dumps(tasks, indent=2) + "\n", encoding="utf-8")


def add_task(
    db_path: Path,
    title: str,
    due: str | None = None,
    priority: str = "medium",
) -> dict[str, Any]:
    """Create and persist a new task."""
    clean_title = title.strip()
    if not clean_title:
        raise ValueError("Task title cannot be empty.")

    if priority not in VALID_PRIORITIES:
        raise ValueError(f"Priority must be one of: {', '.join(VALID_PRIORITIES)}.")

    normalized_due = validate_date(due) if due else None

    tasks = load_tasks(db_path)
    next_id = max((t["id"] for t in tasks), default=0) + 1
    task: dict[str, Any] = {
        "id": next_id,
        "title": clean_title,
        "status": "pending",
        "priority": priority,
        "due": normalized_due,
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    tasks.append(task)
    save_tasks(db_path, tasks)
    return task


def list_tasks(
    db_path: Path,
    status: str | None = None,
    due: str | None = None,
    due_before: str | None = None,
    overdue: bool = False,
) -> list[dict[str, Any]]:
    """Return tasks filtered by status and/or due date."""
    tasks = load_tasks(db_path)

    if status is not None:
        if status not in VALID_STATUSES:
            raise ValueError(f"Status must be one of: {', '.join(VALID_STATUSES)}.")
        tasks = [t for t in tasks if t["status"] == status]

    if due is not None:
        normalized_due = validate_date(due)
        tasks = [t for t in tasks if t.get("due") == normalized_due]

    if due_before is not None:
        cutoff = validate_date(due_before)
        tasks = [t for t in tasks if t.get("due") is not None and t["due"] < cutoff]

    if overdue:
        today_iso = date.today().isoformat()
        tasks = [
            t
            for t in tasks
            if t["status"] == "pending"
            and t.get("due") is not None
            and t["due"] < today_iso
        ]

    # Sort: pending first, earliest due date first, then by ID
    tasks.sort(key=lambda t: (t["status"] == "done", t.get("due") or "9999-12-31", t["id"]))
    return tasks


def complete_task(db_path: Path, task_id: int) -> dict[str, Any]:
    """Mark a task as done by its ID."""
    tasks = load_tasks(db_path)
    for task in tasks:
        if task["id"] == task_id:
            task["status"] = "done"
            save_tasks(db_path, tasks)
            return task
    raise KeyError(f"Task #{task_id} not found.")


def delete_task(db_path: Path, task_id: int) -> dict[str, Any]:
    """Delete a task by its ID."""
    tasks = load_tasks(db_path)
    for index, task in enumerate(tasks):
        if task["id"] == task_id:
            removed = tasks.pop(index)
            save_tasks(db_path, tasks)
            return removed
    raise KeyError(f"Task #{task_id} not found.")