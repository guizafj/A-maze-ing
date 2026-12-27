import random
from mazegen.grid import DIRECTIONS, close_wall, open_wall


def dead_ends(
    grid: list[list[int]], blocked: set[tuple[int, int]]
) -> list[tuple[int, int]]:
    """Return the cells with exactly three closed walls."""
    result: list[tuple[int, int]] = []
    for y, row in enumerate(grid):
        for x, walls in enumerate(row):
            if (x, y) not in blocked and walls.bit_count() == 3:
                result.append((x, y))
    return result


def is_open_3x3(grid: list[list[int]], left: int, top: int) -> bool:
    """Tell if the 3x3 area starting at (left, top) has no inner walls."""
    for y in range(top, top + 3):
        for x in range(left, left + 3):
            if x < left + 2 and grid[y][x] & 2:
                return False
            if y < top + 2 and grid[y][x] & 4:
                return False
    return True


def in_open_area(grid: list[list[int]], x: int, y: int) -> bool:
    """Tell if the cell belongs to any open 3x3 area."""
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
    """Open one more wall of the cell, if any can be opened safely."""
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
    rng: random.Random
) -> None:
    """Remove dead ends and make sure there are at least two loops."""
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
    if loops < 2:
        raise ValueError("Maze too small for PERFECT=False: needs two loops")
