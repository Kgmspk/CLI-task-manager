from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

from taskcli import __version__
from taskcli.storage import (
    VALID_PRIORITIES,
    VALID_STATUSES,
    add_task,
    complete_task,
    delete_task,
    get_default_db_path,
    list_tasks,
)


def build_parser() -> argparse.ArgumentParser:
    """Build and configure the argparse CLI parser with subcommands."""
    parser = argparse.ArgumentParser(
        prog="taskcli",
        description="A fast command-line task manager with status and due-date filtering.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    parser.add_argument(
        "--db",
        type=Path,
        default=None,
        help="Path to the JSON task file (defaults to ~/.taskcli_tasks.json or TASKCLI_DB).",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    # add subcommand
    add_parser = subparsers.add_parser("add", help="Add a new task")
    add_parser.add_argument("title", help="Short description of the task")
    add_parser.add_argument(
        "-d",
        "--due",
        default=None,
        help="Optional due date in YYYY-MM-DD format",
    )
    add_parser.add_argument(
        "-p",
        "--priority",
        choices=VALID_PRIORITIES,
        default="medium",
        help="Task priority (default: medium)",
    )

    # list subcommand
    list_parser = subparsers.add_parser("list", help="List tasks with optional filters")
    list_parser.add_argument(
        "-s",
        "--status",
        choices=VALID_STATUSES,
        default=None,
        help="Filter by task status (pending or done)",
    )
    list_parser.add_argument(
        "-d",
        "--due",
        default=None,
        help="Filter tasks due on an exact date (YYYY-MM-DD)",
    )
    list_parser.add_argument(
        "--due-before",
        default=None,
        help="Filter tasks due strictly before a date (YYYY-MM-DD)",
    )
    list_parser.add_argument(
        "--overdue",
        action="store_true",
        help="Show only pending tasks past their due date",
    )

    # done subcommand
    done_parser = subparsers.add_parser("done", help="Mark a task as completed")
    done_parser.add_argument("id", type=int, help="Numeric ID of the task to complete")

    # delete subcommand
    delete_parser = subparsers.add_parser("delete", help="Delete a task")
    delete_parser.add_argument("id", type=int, help="Numeric ID of the task to delete")

    return parser


def format_task_table(tasks: list[dict[str, Any]]) -> str:
    """Format tasks into a readable aligned table."""
    if not tasks:
        return "No matching tasks found."

    headers = ("ID", "STATUS", "PRIORITY", "DUE", "TITLE")
    rows = [
        (
            str(t["id"]),
            t["status"],
            t["priority"],
            t["due"] or "-",
            t["title"],
        )
        for t in tasks
    ]

    widths = [
        max(len(headers[i]), *(len(row[i]) for row in rows))
        for i in range(len(headers))
    ]
    fmt = "  ".join(f"{{:<{w}}}" for w in widths)
    lines = [
        fmt.format(*headers),
        "  ".join("-" * w for w in widths),
        *(fmt.format(*row) for row in rows),
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    """Execute the CLI and return a process exit code."""
    parser = build_parser()
    args = parser.parse_args(argv)
    db_path = args.db.expanduser() if args.db else get_default_db_path()

    try:
        if args.command == "add":
            task = add_task(
                db_path=db_path,
                title=args.title,
                due=args.due,
                priority=args.priority,
            )
            due_text = f" (due {task['due']})" if task["due"] else ""
            print(f"Added task #{task['id']}: {task['title']}{due_text}")

        elif args.command == "list":
            tasks = list_tasks(
                db_path=db_path,
                status=args.status,
                due=args.due,
                due_before=args.due_before,
                overdue=args.overdue,
            )
            print(format_task_table(tasks))

        elif args.command == "done":
            task = complete_task(db_path=db_path, task_id=args.id)
            print(f"Completed task #{task['id']}: {task['title']}")

        elif args.command == "delete":
            task = delete_task(db_path=db_path, task_id=args.id)
            print(f"Deleted task #{task['id']}: {task['title']}")

    except (ValueError, KeyError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    return 0


def entry_point() -> None:
    """Console script entry point for setuptools."""
    raise SystemExit(main())