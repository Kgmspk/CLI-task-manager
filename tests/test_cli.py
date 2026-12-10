from pathlib import Path

from taskcli.cli import main


def test_add_and_list_tasks(tmp_path: Path, capsys) -> None:
    db = tmp_path / "tasks.json"

    assert main(["--db", str(db), "add", "Submit CLI capstone", "--due", "2026-12-11", "-p", "high"]) == 0
    assert main(["--db", str(db), "add", "Review pytest docs"]) == 0
    capsys.readouterr()

    exit_code = main(["--db", str(db), "list"])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert "Submit CLI capstone" in captured.out
    assert "2026-12-11" in captured.out
    assert "Review pytest docs" in captured.out


def test_mark_done_and_filter_by_status(tmp_path: Path, capsys) -> None:
    db = tmp_path / "tasks.json"

    main(["--db", str(db), "add", "Task one"])
    main(["--db", str(db), "add", "Task two"])
    assert main(["--db", str(db), "done", "1"]) == 0
    capsys.readouterr()

    assert main(["--db", str(db), "list", "--status", "done"]) == 0
    done_out = capsys.readouterr().out
    assert "Task one" in done_out
    assert "Task two" not in done_out

    assert main(["--db", str(db), "list", "--status", "pending"]) == 0
    pending_out = capsys.readouterr().out
    assert "Task two" in pending_out
    assert "Task one" not in pending_out


def test_filter_by_due_date_and_due_before(tmp_path: Path, capsys) -> None:
    db = tmp_path / "tasks.json"

    main(["--db", str(db), "add", "Early task", "--due", "2026-12-10"])
    main(["--db", str(db), "add", "Later task", "--due", "2026-12-20"])
    main(["--db", str(db), "add", "No date task"])
    capsys.readouterr()

    assert main(["--db", str(db), "list", "--due", "2026-12-10"]) == 0
    exact_out = capsys.readouterr().out
    assert "Early task" in exact_out
    assert "Later task" not in exact_out
    assert "No date task" not in exact_out

    assert main(["--db", str(db), "list", "--due-before", "2026-12-15"]) == 0
    before_out = capsys.readouterr().out
    assert "Early task" in before_out
    assert "Later task" not in before_out


def test_delete_task_and_missing_id(tmp_path: Path, capsys) -> None:
    db = tmp_path / "tasks.json"

    main(["--db", str(db), "add", "Temporary task"])
    capsys.readouterr()

    assert main(["--db", str(db), "delete", "1"]) == 0
    assert "Deleted task #1" in capsys.readouterr().out

    assert main(["--db", str(db), "delete", "99"]) == 1
    assert "Task #99 not found" in capsys.readouterr().err


def test_invalid_due_date_returns_error(tmp_path: Path, capsys) -> None:
    db = tmp_path / "tasks.json"

    exit_code = main(["--db", str(db), "add", "Bad date task", "--due", "11-12-2026"])
    captured = capsys.readouterr()

    assert exit_code == 1
    assert "Invalid date" in captured.err
