"""Maze-carving algorithms that operate on wall-bit grids."""

import random
from collections.abc import Callable
from mazegen.grid import DIRECTIONS, new_grid, open_wall

StepCallback = Callable[[list[list[int]]], None]
Carver = Callable[
    [int, int, set[tuple[int, int]], random.Random, StepCallback | None],
    list[list[int]],
]


def unvisited_neighbours(
    x: int, y: int, width: int, height: int,
    visited: set[tuple[int, int]]
) -> list[tuple[str, int, int]]:
    """Find in-bounds, unvisited neighbours of a cell.

    Args:
        x: Source column.
        y: Source row.
        width: Grid width in cells.
        height: Grid height in cells.
        visited: Coordinates that must not be entered, including the 42.

    Returns:
        ``(direction, neighbour_x, neighbour_y)`` candidates in the
        direction-map iteration order.
    """
    result: list[tuple[str, int, int]] = []
    for direction, (dx, dy, _, _) in DIRECTIONS.items():
        nx = x + dx
        ny = y + dy
        inside = 0 <= nx < width and 0 <= ny < height
        if inside and (nx, ny) not in visited:
            result.append((direction, nx, ny))
    return result


def generate_dfs(
    width: int, height: int,
    blocked: set[tuple[int, int]], rng: random.Random,
    on_step: StepCallback | None = None
) -> list[list[int]]:
    """Carve a perfect maze with randomized depth-first search.

    The walk starts at ``(0, 0)`` and uses ``rng`` for reproducible choices.
    Cells in ``blocked`` are treated as already visited and remain closed.
    Each opened edge is mirrored in the neighbouring cell.

    Returns:
        A ``height`` by ``width`` grid of four-bit wall masks.
    """
    grid = new_grid(width, height)
    visited = set(blocked)
    visited.add((0, 0))
    stack = [(0, 0)]
    while stack:
        x, y = stack[-1]
        options = unvisited_neighbours(x, y, width, height, visited)
        if not options:
            stack.pop()
            continue
        direction, nx, ny = rng.choice(options)
        open_wall(grid, x, y, direction)
        visited.add((nx, ny))
        stack.append((nx, ny))
        if on_step is not None:
            on_step(grid)
    return grid


ALGORITHMS: dict[str, Carver] = {"dfs": generate_dfs}
