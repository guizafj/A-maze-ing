"""Add safe extra passages to a carved maze.

Braiding opens closed walls to remove dead ends and create independent routes.
Every candidate opening is checked against the no-open-3x3 constraint and is
closed again if it would violate that rule.
"""

import random
from mazegen.algorithms import StepCallback
from mazegen.grid import DIRECTIONS, close_wall, open_wall


def dead_ends(
    grid: list[list[int]], blocked: set[tuple[int, int]]
) -> list[tuple[int, int]]:
    """Find unblocked cells with exactly one open side.

    Args:
        grid: Maze grid indexed as ``grid[y][x]``.
        blocked: Cells excluded from maze connectivity, such as the 42.

    Returns:
        Dead-end coordinates as ``(x, y)`` pairs.
    """
    result: list[tuple[int, int]] = []
    for y, row in enumerate(grid):
        for x, walls in enumerate(row):
            if (x, y) not in blocked and walls.bit_count() == 3:
                result.append((x, y))
    return result


def is_open_3x3(grid: list[list[int]], left: int, top: int) -> bool:
    """Check whether a 3x3 window has every internal wall open.

    ``left`` and ``top`` identify the window's upper-left cell. Outer walls
    are not considered; only edges between cells inside the window matter.
    """
    for y in range(top, top + 3):
        for x in range(left, left + 3):
            if x < left + 2 and grid[y][x] & 2:
                return False
            if y < top + 2 and grid[y][x] & 4:
                return False
    return True


def in_open_area(grid: list[list[int]], x: int, y: int) -> bool:
    """Check whether a cell belongs to any fully open 3x3 window."""
    height, width = len(grid), len(grid[0])
    for top in range(max(0, y - 2), min(y, height - 3) + 1):
        for left in range(max(0, x - 2), min(x, width - 3) + 1):
            if is_open_3x3(grid, left, top):
                return True
    return False


def open_extra_wall(
    grid: list[list[int]], x: int, y: int,
    blocked: set[tuple[int, int]], rng: random.Random
) -> bool:
    """Try a randomized extra passage without creating an open 3x3 area.

    Candidate neighbours must be inside the grid and not blocked. A rejected
    opening is rolled back in both cells.

    Returns:
        True if a wall was safely opened; otherwise False.
    """
    height, width = len(grid), len(grid[0])
    directions = list(DIRECTIONS)
    rng.shuffle(directions)
    for direction in directions:
        dx, dy, bit, _ = DIRECTIONS[direction]
        nx, ny = x + dx, y + dy
        inside = 0 <= nx < width and 0 <= ny < height
        is_closed = grid[y][x] & bit != 0
        if inside and is_closed and (nx, ny) not in blocked:
            open_wall(grid, x, y, direction)
            if not in_open_area(grid, x, y):
                return True
            close_wall(grid, x, y, direction)
    return False


def braid(
    grid: list[list[int]], blocked: set[tuple[int, int]],
    rng: random.Random, on_step: StepCallback | None = None
) -> None:
    """Braid the maze, reducing dead ends and opening at least two loops.

    Dead ends are attempted first; other cells are considered when needed to
    meet the two-loop minimum. Blocked cells are never entered. If the grid
    cannot provide two safe openings, generation fails with ``ValueError``.

    Args:
        grid: Already carved maze grid, modified in place.
        blocked: Cells excluded from braiding.
        rng: Instance RNG used to shuffle candidate order.

    Raises:
        ValueError: If fewer than two safe extra passages can be opened.
    """
    ends = dead_ends(grid, blocked)
    rng.shuffle(ends)
    others = [
        (x, y) for y in range(len(grid)) for x in range(len(grid[0]))
        if (x, y) not in blocked
    ]
    rng.shuffle(others)
    loops = 0
    for x, y in ends + others:
        is_dead_end = grid[y][x].bit_count() == 3
        if is_dead_end or loops < 2:
            if open_extra_wall(grid, x, y, blocked, rng):
                loops += 1
                if on_step is not None:
                    on_step(grid)
    if loops < 2:
        raise ValueError("Maze too small for PERFECT=False: needs two loops")
