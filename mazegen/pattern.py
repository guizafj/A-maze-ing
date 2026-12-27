"""Coordinates and placement rules for the maze's closed-cell 42 pattern."""

PATTERN_42: list[str] = [
    "X...XXX",
    "X.....X",
    "XXX.XXX",
    "..X.X..",
    "..X.XXX",
]


def pattern_cells(start_x: int, start_y: int) -> set[tuple[int, int]]:
    """Translate the pattern template to maze coordinates.

    Args:
        start_x: Column of the template's upper-left corner.
        start_y: Row of the template's upper-left corner.

    Returns:
        Coordinates for template positions marked ``X``. Dots do not become
        blocked cells.
    """
    cells: set[tuple[int, int]] = set()
    for row, line in enumerate(PATTERN_42):
        for col, char in enumerate(line):
            if char == "X":
                cells.add((start_x + col, start_y + row))
    return cells


def place_pattern(width: int, height: int) -> set[tuple[int, int]]:
    """Place the centered 7x5 pattern when the maze is at least 9x7.

    The extra one-cell margin on each axis keeps the pattern away from the
    outer border. Returning an empty set is the single signal that the pattern
    was omitted; callers may then report a warning without repeating this
    size calculation.
    """
    if width < 9 or height < 7:
        return set()
    start_x = (width - 7) // 2
    start_y = (height - 5) // 2
    return pattern_cells(start_x, start_y)
