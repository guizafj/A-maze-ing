"""Read single-key input and provide the current WASD maze-walking mode."""

import sys
import termios
import tty
from mazegen.grid import DIRECTIONS
from terminal_display import MazeView, render_maze


KEYS = {"w": "N", "a": "W", "s": "S", "d": "E"}
CLEAR = "\033[H\033[J"


def move(
    grid: list[list[int]], player: tuple[int, int], direction: str
) -> tuple[int, int]:
    """Move one cell through an open wall, otherwise remain in place.

    Args:
        grid: Wall-bit grid indexed as ``grid[y][x]``.
        player: Current cell as ``(x, y)``.
        direction: Cardinal step ``N``, ``E``, ``S``, or ``W``.

    Returns:
        The adjacent cell if the corresponding wall is open; otherwise the
        original player coordinate.
    """
    x, y = player
    dx, dy, bit, _ = DIRECTIONS[direction]
    if grid[y][x] & bit != 0:
        return player
    return (x + dx, y + dy)


def read_key() -> str:
    """Read one lowercase key while temporarily using cbreak terminal mode.

    The original terminal attributes are restored in ``finally``, including
    when reading raises ``KeyboardInterrupt`` or another exception.
    """
    fd = 0
    settings = termios.tcgetattr(fd)
    try:
        tty.setcbreak(fd)
        return sys.stdin.read(1).lower()
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, settings)


def play(maze: MazeView) -> None:
    """Run the basic WASD walking loop for a generated maze.

    The solution is hidden while playing. ``Q`` or end-of-input returns to the
    caller; reaching the exit prints a win message. The extended regenerate,
    path-toggle, and color controls live in ``menu_controller.py`` instead.
    """
    player = maze.entry
    while player != maze.exit_cell:
        print(CLEAR + render_maze(maze, show_path=False, player=player))
        print("W:up, A:left, S:down D:right    Q:exit")
        key = read_key()
        if key in ("q", ""):
            return
        if key in KEYS:
            player = move(maze.grid, player, KEYS[key])
    print(CLEAR + render_maze(maze, player=player))
    print("You win!")
