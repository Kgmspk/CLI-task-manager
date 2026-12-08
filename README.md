# CLI-task-manager

A lightweight, installable command-line task manager built with Python's standard library (`argparse`, `json`, `pathlib`) and tested with `pytest`.

## Features

- **`argparse` subcommands**: `add`, `list`, `done`, and `delete` (no interactive menu loops)
- **Status filtering**: filter by `pending` or `done`
- **Due-date filtering**: filter by exact date (`--due`), cutoff date (`--due-before`), or overdue tasks (`--overdue`)
- **Persistent JSON storage**: stored automatically in `~/.taskcli_tasks.json` (customizable via `--db` or `TASKCLI_DB`)
- **Automated tests**: full `pytest` suite covering commands, filtering, and error handling

## Installation

Clone the repository and install it in editable mode along with `pytest`:

```bash
git clone [https://github.com/](https://github.com/)<your-username>/cli-task-manager.git
cd cli-task-manager
pip install -e ".[dev]"
```

Verify the installation:

```bash
taskcli --help
```

*(You can also run it via `python -m taskcli --help`.)*

## Usage Examples

### Add tasks
```bash
taskcli add "Finish CLI task manager" --due 2026-12-11 --priority high
taskcli add "Push project to GitHub" -d 2026-12-10
taskcli add "Refactor README" -p low
```

### List all tasks
```bash
taskcli list
```

### Filter by status or due date
```bash
# Filter by status
taskcli list --status pending
taskcli list --status done

# Filter by exact due date
taskcli list --due 2026-12-11

# Filter tasks due before a date
taskcli list --due-before 2026-12-12

# Show overdue pending tasks
taskcli list --overdue
```

### Complete or delete a task
```bash
taskcli done 1
taskcli delete 2
```

### Use a custom storage file
```bash
taskcli --db ./my_tasks.json add "Custom file task"
taskcli --db ./my_tasks.json list
```

## Running Tests

```bash
pytest -v
```

## Design Decisions

- **Zero runtime dependencies**: Uses only the Python standard library so installation is fast and portable.
- **JSON persistence with `--db` override**: Keeps user data in `~/.taskcli_tasks.json` by default while allowing isolated temporary files during `pytest` runs.
- **Non-reused IDs**: Task IDs increment monotonically so deleting a task never shifts or collides with existing IDs.
