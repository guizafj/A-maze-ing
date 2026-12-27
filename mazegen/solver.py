"""Shortest-path search over a maze represented by wall-bit cells."""

from collections import deque
from mazegen.grid import DIRECTIONS


def shortest_path(grid: list[list[int]], entry: tuple[int, int],
                  exit_cell: tuple[int, int]) -> str:
    """Find a shortest open route with breadth-first search.

    Args:
        grid: Rectangular wall-mask grid indexed as ``grid[y][x]``.
        entry: Starting cell as ``(x, y)``.
        exit_cell: Destination cell as ``(x, y)``.

    Returns:
        A string of cardinal steps ``N``, ``E``, ``S``, and ``W``. The empty
        string is a valid path when entry and exit are the same cell.

    Raises:
        ValueError: If no path connects the two cells.
    """
    queue = deque([(entry, "")])
    visited = {entry}
    while queue:
        (x, y), path = queue.popleft()
        if (x, y) == exit_cell:
            return path
        for direction, (dx, dy, bit, _) in DIRECTIONS.items():
            cell = (x + dx, y + dy)
            is_open = grid[y][x] & bit == 0
            if is_open and cell not in visited:
                visited.add(cell)
                queue.append((cell, path + direction))
    raise ValueError(f"No path from {entry} to {exit_cell}")
