# direccion: (dx, dy, bit propio, bit de la vecina)
# Los bits son: Norte 1, Este 2, Sur 4, Oeste 8
DIRECTIONS: dict[str, tuple[int, int, int, int]] = {
    "N": (0, -1, 1, 4),
    "E": (1, 0, 2, 8),
    "S": (0, 1, 4, 1),
    "W": (-1, 0, 8, 2)
}


def new_grid(width: int, height: int) -> list[list[int]]:
    """Return a grid with every wall closed."""
    grid: list[list[int]] = []
    for _ in range(height):
        row = [15] * width
        grid.append(row)
    return grid


def open_wall(
    grid: list[list[int]], x: int, y: int, direction: str
) -> None:
    """Open a wall in a cell and in its neighbour."""
    dx, dy, bit, opposite = DIRECTIONS[direction]
    nx = x + dx
    ny = y + dy
    if (nx < 0 or nx >= len(grid[0]) or ny < 0 or ny >= len(grid)):
        raise ValueError(f"Wall {direction} of ({x}, {y}) is a border")
    grid[y][x] &= ~bit
    grid[ny][nx] &= ~opposite


def close_wall(
    grid: list[list[int]], x: int, y: int, direction: str
) -> None:
    """Close a wall in a cell and in its neighbour."""
    dx, dy, bit, opposite = DIRECTIONS[direction]
    nx = x + dx
    ny = y + dy
    if (nx < 0 or nx >= len(grid[0]) or ny < 0 or ny >= len(grid)):
        raise ValueError(f"Wall {direction} of ({x}, {y}) is a border")
    grid[y][x] |= bit
    grid[ny][nx] |= opposite
