"""Wall-bit grid primitives shared by generation, movement, and rendering.

Coordinates are ``(x, y)`` with ``x`` increasing east and ``y`` increasing
south. Grids are indexed as ``grid[y][x]``. Each cell mask uses North=1,
East=2, South=4, West=8; set bits mean closed walls.
"""

# Direction maps to (dx, dy, this cell's wall bit, neighbour's opposite bit).
DIRECTIONS: dict[str, tuple[int, int, int, int]] = {
    "N": (0, -1, 1, 4),
    "E": (1, 0, 2, 8),
    "S": (0, 1, 4, 1),
    "W": (-1, 0, 8, 2)
}


def new_grid(width: int, height: int) -> list[list[int]]:
    """Create a rectangular grid whose cells have all four walls closed.

    Args:
        width: Number of columns.
        height: Number of rows.

    Returns:
        A ``height`` by ``width`` matrix initialized with mask ``15``.
    """
    grid: list[list[int]] = []
    for _ in range(height):
        row = [15] * width
        grid.append(row)
    return grid


def open_wall(
    grid: list[list[int]], x: int, y: int, direction: str
) -> None:
    """Open a shared wall in both adjacent cells.

    Args:
        grid: Maze grid indexed as ``grid[y][x]``.
        x: Column of the source cell.
        y: Row of the source cell.
        direction: Cardinal key ``N``, ``E``, ``S``, or ``W``.

    Raises:
        ValueError: If the selected wall points outside the grid.
    """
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
    """Close a shared wall in both adjacent cells.

    Args:
        grid: Maze grid indexed as ``grid[y][x]``.
        x: Column of the source cell.
        y: Row of the source cell.
        direction: Cardinal key ``N``, ``E``, ``S``, or ``W``.

    Raises:
        ValueError: If the selected wall points outside the grid.
    """
    dx, dy, bit, opposite = DIRECTIONS[direction]
    nx = x + dx
    ny = y + dy
    if (nx < 0 or nx >= len(grid[0]) or ny < 0 or ny >= len(grid)):
        raise ValueError(f"Wall {direction} of ({x}, {y}) is a border")
    grid[y][x] |= bit
    grid[ny][nx] |= opposite
