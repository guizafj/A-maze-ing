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
    """Return the new position, or the same one if a wall blocks it."""
    x, y = player
    dx, dy, bit, _ = DIRECTIONS[direction]
    if grid[y][x] & bit != 0:
        return player
    return (x + dx, y + dy)


def read_key() -> str:
    """Read one key without waiting for Enter."""
    fd = 0
    settings = termios.tcgetattr(fd)
    try:
        tty.setcbreak(fd)
        return sys.stdin.read(1).lower()
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, settings)


def play(maze: MazeView) -> None:
    """Let the user walk from the entry to the exit."""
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
