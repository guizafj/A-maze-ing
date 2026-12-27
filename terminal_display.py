"""Render maze data as colored text for an ANSI-compatible terminal.

The renderer consumes a structural maze view, not a concrete generator class.
Cells are indexed as ``grid[y][x]`` and store four wall bits: North=1, East=2,
South=4, and West=8. A set bit means that wall is closed. ANSI styling is
applied only to the returned display text; it never changes the maze data.

The current view marks the entry, exit, optional shortest path, and 42 pattern.
"""

import sys
import time
from collections.abc import Callable
from types import SimpleNamespace
from typing import Protocol

from mazegen.grid import DIRECTIONS

RESET = "\033[0m"
WALL_COLORS = frozenset({
    30, 31, 32, 33, 34, 35, 36, 37,
    90, 91, 92, 93, 94, 95, 96, 97,
})
CLEAR = "\033[H\033[J"
MAX_FRAMES = 300


class MazeView(Protocol):
    """Minimum data contract required by the terminal renderer.

    Attributes:
        grid: Rectangular rows of four-bit wall masks, indexed by ``[y][x]``.
        entry: Entry cell as an ``(x, y)`` coordinate.
        exit_cell: Exit cell as an ``(x, y)`` coordinate.
        path: Valid sequence of ``N``, ``E``, ``S``, and ``W`` steps.
        pattern: Coordinates of the cells used to draw 42; empty if omitted.
    """

    grid: list[list[int]]
    entry: tuple[int, int]
    exit_cell: tuple[int, int]
    path: str
    pattern: set[tuple[int, int]]


def _paint(text: str, color: int) -> str:
    """Wrap text in an ANSI foreground color and reset styling afterward."""
    return f"\033[{color}m{text}{RESET}"


def _solution_cells(
    grid: list[list[int]],
    entry: tuple[int, int],
    exit_cell: tuple[int, int],
    path: str,
) -> set[tuple[int, int]]:
    """Expand a cardinal path to cells while checking wall consistency.

    Raises:
        ValueError: If a step is invalid, crosses a wall, leaves the grid,
            disagrees with the neighbour's wall bit, or misses the exit.
    """
    height = len(grid)
    width = len(grid[0])
    x, y = entry
    cells = {entry}

    for step in path:
        if step not in DIRECTIONS:
            raise ValueError(f"Invalid solution direction: {step}")
        dx, dy, wall_bit, opposite_bit = DIRECTIONS[step]
        if grid[y][x] & wall_bit:
            raise ValueError(f"Solution crosses a closed wall at {(x, y)}")
        next_x = x + dx
        next_y = y + dy
        if not (0 <= next_x < width and 0 <= next_y < height):
            raise ValueError("Solution leaves the maze boundaries")
        if grid[next_y][next_x] & opposite_bit:
            raise ValueError("Neighbouring cells disagree about a wall")
        x, y = next_x, next_y
        cells.add((x, y))

    if (x, y) != exit_cell:
        raise ValueError("Solution does not end at the exit")
    return cells


def render_maze(
    maze: MazeView,
    *,
    show_path: bool = True,
    wall_color: int = 36,
    player: tuple[int, int] | None = None,
    pattern_color: int = 37,
) -> str:
    """Build and return the complete maze drawing as ANSI-styled text.

    Args:
        maze: Object implementing the fields in :class:`MazeView`.
        show_path: Whether cells on the validated path are highlighted.
        wall_color: ANSI foreground color number for walls. Supported values
            are the standard and bright foreground colors in ``WALL_COLORS``.
        player: Optional ``(x, y)`` coordinate rendered as the player marker.
        pattern_color: ANSI foreground color number for the 42 pattern.

    Returns:
        The drawing, with newline separators and ANSI escape sequences.

    Raises:
        ValueError: If the grid is empty, non-rectangular, contains masks
            outside ``0..15``, has out-of-bounds markers, uses an unsupported
            wall color, or contains an invalid path.
    """
    grid = maze.grid
    if not grid or not grid[0]:
        raise ValueError("Maze grid cannot be empty")
    height = len(grid)
    width = len(grid[0])
    if any(len(row) != width for row in grid):
        raise ValueError("Maze grid must be rectangular")
    if any(
        not isinstance(cell, int) or not 0 <= cell <= 15
        for row in grid
        for cell in row
    ):
        raise ValueError("Maze cells must be 4-bit wall masks")
    if wall_color not in WALL_COLORS:
        raise ValueError(f"Unsupported ANSI wall color: {wall_color}")

    entry = maze.entry
    exit_cell = maze.exit_cell
    for name, (x, y) in (("entry", entry), ("exit", exit_cell)):
        if not (0 <= x < width and 0 <= y < height):
            raise ValueError(f"Maze {name} is outside the grid: {(x, y)}")

    path_cells = (
        _solution_cells(grid, entry, exit_cell, maze.path)
        if show_path else set()
    )
    pattern = maze.pattern
    if any(
        not (0 <= x < width and 0 <= y < height)
        for x, y in pattern
    ):
        raise ValueError("42 pattern contains cells outside the grid")

    lines: list[str] = []
    for y, row in enumerate(grid):
        top = [_paint("+", wall_color)]
        middle = [_paint("|" if row[0] & 8 else " ", wall_color)]
        for x, walls in enumerate(row):
            horizontal = "--" if walls & 1 else "  "
            top.extend((
                _paint(horizontal, wall_color),
                _paint("+", wall_color),
            ))

            cell = (x, y)
            if cell == player:
                mark = _paint("@@", 35)
            elif cell == entry:
                mark = _paint("EE", 32)
            elif cell == exit_cell:
                mark = _paint("XX", 31)
            elif show_path and cell in path_cells:
                mark = _paint("..", 33)
            elif cell in pattern:
                mark = _paint("##", pattern_color)
            else:
                mark = "  "
            middle.extend((
                mark,
                _paint("|" if walls & 2 else " ", wall_color),
            ))

        lines.extend(("".join(top), "".join(middle)))

    bottom = [_paint("+", wall_color)]
    for walls in grid[-1]:
        horizontal = "--" if walls & 4 else "  "
        bottom.extend((
            _paint(horizontal, wall_color),
            _paint("+", wall_color),
        ))
    lines.append("".join(bottom))
    return "\n".join(lines)


def make_animator(
    entry: tuple[int, int],
    exit_cell: tuple[int, int],
    pattern: set[tuple[int, int]],
    wall_color: int = 36,
    delay: float = 0.02,
    pattern_color: int = 37,
) -> Callable[[list[list[int]]], None]:
    """Build a generation-step callback that draws the unfinished maze.

    Args:
        entry: Entry cell as an ``(x, y)`` coordinate.
        exit_cell: Exit cell as an ``(x, y)`` coordinate.
        pattern: Coordinates of the cells used to draw 42; empty if omitted.
        wall_color: ANSI foreground color code for walls. Supported values
            are in ``WALL_COLORS``.
        delay: Sleep duration in seconds between rendered animation frames.
        pattern_color: ANSI foreground color number for the 42 pattern.

    Returns:
        A callable taking the current ``grid`` and rendering it to stdout.
    """
    steps = 0

    def draw(grid: list[list[int]]) -> None:
        """Draw one frame if this step is due."""
        nonlocal steps
        steps += 1
        cells = len(grid) * len(grid[0])
        if steps % -(-cells // MAX_FRAMES):
            return
        view = SimpleNamespace(
            grid=grid, entry=entry, exit_cell=exit_cell,
            path="", pattern=pattern,
        )
        frame = render_maze(
            view, show_path=False, wall_color=wall_color,
            pattern_color=pattern_color,
        )
        print(CLEAR + frame, flush=True)
        time.sleep(delay)

    return draw


def show(
    maze: MazeView,
    *,
    show_path: bool = True,
    wall_color: int = 36,
) -> None:
    """Print a rendered maze and report when its pattern is omitted.

    Args:
        maze: Object implementing the fields in :class:`MazeView`.
        show_path: Whether to highlight the shortest path.
        wall_color: ANSI foreground color number used for the walls.

    The function reports an empty pattern on stderr; it does not calculate
    whether the pattern fits. That size decision belongs to the generator's
    pattern-placement logic.
    """
    if not maze.pattern:
        print(
            "Warning: maze is too small for the 42 pattern.",
            file=sys.stderr,
        )
    print(render_maze(maze, show_path=show_path, wall_color=wall_color))
