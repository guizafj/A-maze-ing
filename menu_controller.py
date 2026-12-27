"""State and key-action loop for the interactive terminal menu.

It provides regeneration, path visibility, wall-color cycling, 42-pattern color
cycling, and player movement; the application calls ``run_menu`` to use these
controls.
"""

import sys
import termios
import tty
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any
from terminal_display import CLEAR, make_animator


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


@dataclass
class SessionState:
    """Mutable view state shared by the menu and its rendering callback.

    Attributes:
        generator: Generated maze object, including ``grid`` and
            ``regenerate()``.
        entry: Cell where the player starts and returns after regeneration.
        player: Current player coordinate.
        show_path: Whether the renderer should highlight the shortest route.
        color_idx: Index of the currently selected wall color.
        colors: Ordered palette cycled by the color action.
        animate: Whether to animate the maze generation steps.
        pattern_color_idx: Index of the currently selected 42-pattern color.
    """

    generator: Any
    entry: tuple[int, int]
    player: tuple[int, int]
    show_path: bool = False
    color_idx: int = 0
    colors: tuple[str, ...] = field(default_factory=lambda: WALL_COLORS)
    animate: bool = False
    pattern_color_idx: int = WALL_COLORS.index("white")

    @property
    def wall_color(self) -> str:
        """Return the selected palette name."""
        return self.colors[self.color_idx]

    @property
    def ansi_wall_color(self) -> int:
        """Return the ANSI foreground code for the selected wall color."""
        return ANSI_COLORS[self.wall_color]

    @property
    def ansi_pattern_color(self) -> int:
        """Return the ANSI foreground code for the 42 color."""
        return ANSI_COLORS[self.colors[self.pattern_color_idx]]


def apply_action(state: SessionState, key: str) -> bool:
    """Apply one menu key and report whether the menu should continue.

    ``WASD`` moves only through open walls, ``R`` regenerates and resets the
    player, ``P`` toggles the path, ``C`` advances the wall-color palette, and
    ``F`` advances the 42-pattern color palette. ``Q`` and empty input request
    exit. Unknown keys leave the state unchanged.

    Returns:
        False for quit; True for all other inputs.
    """
    action = key.upper()
    if action in ("Q", ""):
        return False
    if action == "P":
        state.show_path = not state.show_path
    elif action == "C":
        state.color_idx = (state.color_idx + 1) % len(state.colors)
    elif action == "F":
        state.pattern_color_idx = (
            (state.pattern_color_idx + 1) % len(state.colors)
        )
    elif action == "R":
        on_step = None
        if state.animate:
            on_step = make_animator(
                state.generator.entry,
                state.generator.exit_cell,
                state.generator.pattern,
                state.ansi_wall_color,
                pattern_color=state.ansi_pattern_color,
            )
        state.generator.regenerate(on_step)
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
    """Render frames and dispatch keys until the user quits.

    Args:
        state: Session state containing the generator and visual selections.
        read_key: Callback returning one key, without requiring Enter.
        render_maze: Callback that accepts the maze and current visual state,
            returning one rendered frame.

    The function does not read terminal settings itself; the supplied
    ``read_key`` callback owns terminal mode changes and cleanup.
    """
    while True:
        frame = render_maze(
            state.generator,
            show_path=state.show_path,
            wall_color=state.ansi_wall_color,
            player=state.player,
            pattern_color=state.ansi_pattern_color,
        )
        print(CLEAR + frame)
        for warning in state.generator.warnings:
            print(f"Warning: {warning}")
        if state.player == state.generator.exit_cell:
            print("You win!")
        print(
            "[WASD] Move  [R] Regenerate  [P] Route  "
            "[C] Color  [F] Color 42  [Q] Leave"
        )
        key = read_key()
        if not apply_action(state, key):
            break
