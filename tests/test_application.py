import io
import sys
from types import SimpleNamespace

import a_maze_ing


def test_main_prints_warnings_after_menu(monkeypatch) -> None:
    stderr = io.StringIO()
    maze = SimpleNamespace(
        entry=(0, 0),
        exit_cell=(1, 0),
        warnings=["Maze too small: 42 pattern omitted"],
        generate=lambda: None,
    )
    monkeypatch.setattr(
        a_maze_ing,
        "validate_input",
        lambda _path: {"OUTPUT_FILE": "maze.txt"},
    )
    monkeypatch.setattr(a_maze_ing, "build_generator", lambda _config: maze)
    monkeypatch.setattr(a_maze_ing, "write_maze", lambda *_args: None)
    monkeypatch.setattr(a_maze_ing.sys, "argv", ["a_maze_ing.py", "config.txt"])
    monkeypatch.setattr(a_maze_ing.sys, "stderr", stderr)

    def stop_menu(*_args: object) -> None:
        assert stderr.getvalue() == ""

    monkeypatch.setattr(a_maze_ing, "run_menu", stop_menu)

    a_maze_ing.main()

    assert "Maze too small: 42 pattern omitted" in stderr.getvalue()
