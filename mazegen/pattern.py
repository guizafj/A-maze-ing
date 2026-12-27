# 42 pattern
PATTERN_42: list[str] = [
    "X...XXX",
    "X.....X",
    "XXX.XXX",
    "..X.X..",
    "..X.XXX",
]


def pattern_cells(start_x: int, start_y: int) -> set[tuple[int, int]]:
    """Return the maze cells covered by the 42 pattern."""
    cells: set[tuple[int, int]] = set()
    for row, line in enumerate(PATTERN_42):
        for col, char in enumerate(line):
            if char == "X":
                cells.add((start_x + col, start_y + row))
    return cells


def place_pattern(width: int, height: int) -> set[tuple[int, int]]:
    """Return the centred pattern, or an empty set if it does not fit."""
    if width < 9 or height < 7:
        return set()
    start_x = (width - 7) // 2
    start_y = (height - 5) // 2
    return pattern_cells(start_x, start_y)
