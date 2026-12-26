from collections import deque
from mazegen.grid import DIRECTIONS


def shortest_path(grid: list[list[int]], entry: tuple[int, int],
                  exit_cell: tuple[int, int]) -> str:
    """Return the shortest path as a string of N, E, S and W steps."""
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
