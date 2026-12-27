"""Tests for ANSI rendering and the single 42-pattern size rule."""

from types import SimpleNamespace

import pytest

from mazegen.pattern import place_pattern
from mazegen import MazeGenerator
from mazegen.algorithms import ALGORITHMS
from terminal_display import make_animator, render_maze


def make_small_maze() -> SimpleNamespace:
    return SimpleNamespace(
        grid=[[13, 5, 7]],
        entry=(0, 0),
        exit_cell=(2, 0),
        path="EE",
        pattern=set(),
    )


def test_render_maze_draws_colored_endpoints_and_path() -> None:
    rendered = render_maze(make_small_maze())

    assert "\033[36m" in rendered
    assert "\033[32mEE\033[0m" in rendered
    assert "\033[33m..\033[0m" in rendered
    assert "\033[31mXX\033[0m" in rendered


def test_render_maze_can_hide_path_and_change_wall_color() -> None:
    rendered = render_maze(make_small_maze(), show_path=False, wall_color=34)

    assert "\033[34m" in rendered
    assert "\033[33m..\033[0m" not in rendered


def test_render_maze_rejects_path_crossing_closed_wall() -> None:
    maze = SimpleNamespace(
        grid=[[15, 15]],
        entry=(0, 0),
        exit_cell=(1, 0),
        path="E",
        pattern=set(),
    )

    with pytest.raises(ValueError, match="closed wall"):
        render_maze(maze)


def test_pattern_is_omitted_when_grid_is_too_small() -> None:
    assert place_pattern(8, 7) == set()


def test_pattern_cells_fit_inside_minimum_grid() -> None:
    pattern = place_pattern(9, 7)

    assert pattern
    assert all(0 <= x < 9 and 0 <= y < 7 for x, y in pattern)


def test_render_maze_draws_unfinished_maze_without_path() -> None:
    maze = SimpleNamespace(
        grid=[[15, 15]],
        entry=(0, 0),
        exit_cell=(1, 0),
        path="",
        pattern=set(),
    )

    assert "EE" in render_maze(maze, show_path=False)

@pytest.mark.parametrize("perfect", [True, False])
@pytest.mark.parametrize("algorithm", sorted(ALGORITHMS))
def test_animator_draws_frames_for_every_algorithm(
    algorithm: str, perfect: bool, capsys: pytest.CaptureFixture[str]
) -> None:
    maze = MazeGenerator(
        9, 7, (0, 0), (8, 6),
        perfect=perfect, seed=1, algorithm=algorithm,
    )

    maze.generate(make_animator(
        maze.entry, maze.exit_cell, maze.pattern, delay=0
    ))

    assert capsys.readouterr().out.count("EE") > 1


def test_render_maze_paints_42_with_its_own_color() -> None:
    maze = SimpleNamespace(
        grid=[[15, 15, 15]],
        entry=(0, 0),
        exit_cell=(2, 0),
        path="",
        pattern={(1, 0)},
    )

    rendered = render_maze(maze, show_path=False, pattern_color=35)

    assert "\033[35m##" in rendered
