"""Structural invariants of MazeGenerator over several sizes and seeds."""

from pathlib import Path

import pytest

from a_maze_ing import write_maze
from mazegen import MazeGenerator
from mazegen.algorithms import ALGORITHMS
from mazegen.braid import is_open_3x3
from mazegen.grid import DIRECTIONS
from tests import maze_analyzer

SIZES = [(3, 3), (8, 7), (9, 7), (10, 8), (21, 15), (30, 25)]


def build(
    width: int, height: int, perfect: bool, seed: int,
    algorithm: str = "dfs",
) -> MazeGenerator:
    maze = MazeGenerator(
        width, height, (0, 0), (width - 1, height - 1),
        perfect=perfect, seed=seed, algorithm=algorithm,
    )
    maze.generate()
    return maze


@pytest.mark.parametrize("seed", range(5))
@pytest.mark.parametrize("perfect", [True, False])
@pytest.mark.parametrize("width,height", SIZES)
@pytest.mark.parametrize("algorithm", sorted(ALGORITHMS))
def test_invariants(
    algorithm: str, width: int, height: int, perfect: bool, seed: int,
    tmp_path: Path
) -> None:
    maze = build(width, height, perfect, seed, algorithm)

    # Shared walls match and the outer border is closed.
    for y, row in enumerate(maze.grid):
        for x, walls in enumerate(row):
            for dx, dy, bit, opposite in DIRECTIONS.values():
                nx, ny = x + dx, y + dy
                if 0 <= nx < width and 0 <= ny < height:
                    other = maze.grid[ny][nx]
                    assert bool(walls & bit) == bool(other & opposite)
                else:
                    assert walls & bit

    assert all(maze.grid[y][x] == 15 for x, y in maze.pattern)
    assert not any(
        is_open_3x3(maze.grid, x, y)
        for y in range(height - 2) for x in range(width - 2)
    )

    # The path only crosses open walls and ends at the exit.
    x, y = maze.entry
    for step in maze.path:
        dx, dy, bit, _ = DIRECTIONS[step]
        assert not maze.grid[y][x] & bit
        x, y = x + dx, y + dy
    assert (x, y) == maze.exit_cell

    # Integration: write the file and let the subject's analyzer read it.
    output = tmp_path / "maze.txt"
    write_maze(maze, str(output))
    report = maze_analyzer.analyze(maze_analyzer.Maze.from_file(str(output)))
    assert not report.incoherent
    assert report.disconnected_corridors == 0
    if perfect:
        assert report.loops == 0
    else:
        assert report.loops >= 2
        assert report.dead_ends[0] == 0
        assert not report.unreachable_key_cells


def test_output_file_format(tmp_path: Path) -> None:
    maze = build(9, 7, False, 1)
    output = tmp_path / "maze.txt"
    write_maze(maze, str(output))

    data = output.read_bytes()
    assert b"\r" not in data
    assert data.endswith(b"\n")
    lines = data.decode().split("\n")[:-1]
    assert len(lines) == 7 + 4
    assert all(
        len(row) == 9 and set(row) <= set("0123456789abcdef")
        for row in lines[:7]
    )
    assert lines[7:] == ["", "0,0", "8,6", maze.path]


@pytest.mark.parametrize("width,height,entry,exit_cell", [
    (0, 0, (0, 0), (1, 1)),
    (-3, 5, (0, 0), (1, 1)),
    (5, 5, (9, 9), (1, 1)),
    (5, 5, (-1, 0), (4, 4)),
    (5, 5, (0, 0), (5, 0)),
    (5, 5, (0, 0), (0, 0)),
])
def test_constructor_rejects_invalid_input(
    width: int, height: int,
    entry: tuple[int, int], exit_cell: tuple[int, int],
) -> None:
    with pytest.raises(ValueError):
        MazeGenerator(width, height, entry, exit_cell)


@pytest.mark.parametrize("perfect", [True, False])
def test_on_step_does_not_change_the_maze(perfect: bool) -> None:
    plain = build(21, 15, perfect, 3)
    watched = MazeGenerator(
        21, 15, (0, 0), (20, 14), perfect=perfect, seed=3
    )
    steps: list[int] = []

    watched.generate(on_step=lambda _grid: steps.append(1))

    assert steps
    assert watched.grid == plain.grid


@pytest.mark.parametrize("perfect", [True, False])
@pytest.mark.parametrize("algorithm", sorted(ALGORITHMS))
def test_same_seed_gives_same_maze(algorithm: str, perfect: bool) -> None:
    first = build(21, 15, perfect, 7, algorithm)
    second = build(21, 15, perfect, 7, algorithm)

    assert first.grid == second.grid
    assert first.path == second.path
