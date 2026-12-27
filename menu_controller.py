import sys
import termios
import tty
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any


WALL_COLORS: tuple[str, ...] = ("cyan", "yellow", "green", "magenta", "white")
ANSI_COLORS: dict[str, int] = {
    "cyan": 36,
    "yellow": 33,
    "green": 32,
    "magenta": 35,
    "white": 37,
}
WALL_BITS: dict[str, int] = {"W": 1, "A": 8, "S": 4, "D": 2}
DELTAS: dict[str, tuple[int, int]] = {
    "W": (0, -1),
    "A": (-1, 0),
    "S": (0, 1),
    "D": (1, 0),
}
CLEAR = "\033[H\033[J"


@dataclass
class SessionState:
    generator: Any
    entry: tuple[int, int]
    player: tuple[int, int]
    show_path: bool = False
    color_idx: int = 0
    colors: tuple[str, ...] = field(default_factory=lambda: WALL_COLORS)

    @property
    def wall_color(self) -> str:
        return self.colors[self.color_idx]

    @property
    def ansi_wall_color(self) -> int:
        return ANSI_COLORS[self.wall_color]


def apply_action(state: SessionState, key: str) -> bool:
    """Apply a single key press. Returns False to quit."""
    action = key.upper()
    if action in ("Q", ""):
        return False
    if action == "P":
        state.show_path = not state.show_path
    elif action == "C":
        state.color_idx = (state.color_idx + 1) % len(state.colors)
    elif action == "R":
        state.generator.regenerate()
        state.player = state.entry
    elif action in DELTAS:
        dx, dy = DELTAS[action]
        px, py = state.player
        grid = state.generator.grid
        nx, ny = px + dx, py + dy
        if 0 <= ny < len(grid) and 0 <= nx < len(grid[0]):
            if (grid[py][px] & WALL_BITS[action]) == 0:
                state.player = (nx, ny)
    return True


def read_key() -> str:
    """Read one key without waiting for Enter."""
    fd = 0
    settings = termios.tcgetattr(fd)
    try:
        tty.setcbreak(fd)
        return sys.stdin.read(1).lower()
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, settings)


def run_menu(
    state: SessionState,
    read_key: Callable[[], str],
    render_maze: Callable[..., str],
) -> None:
    """Run the interactive terminal loop until Q or KeyboardInterrupt."""
    while True:
        frame = render_maze(
            state.generator,
            show_path=state.show_path,
            wall_color=state.ansi_wall_color,
            player=state.player,
        )
        print(CLEAR + frame)
        if state.player == state.generator.exit_cell:
            print("You win!")
        print("[WASD] Mover  [R] Regenerar  [P] Ruta  [C] Color  [Q] Salir")
        key = read_key()
        if not apply_action(state, key):
            break
