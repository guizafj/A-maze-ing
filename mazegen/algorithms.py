import random
from mazegen.grid import DIRECTIONS, new_grid, open_wall


def unvisited_neighbours(
    x: int, y: int, width: int, height: int,
    visited: set[tuple[int, int]]
) -> list[tuple[str, int, int]]:
    """Return the direction and position of each unvisited neighbour."""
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
    blocked: set[tuple[int, int]], rng: random.Random
) -> list[list[int]]:
    """Return a perfect maze that avoids the blocked cells."""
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
    return grid
