import pytest

from menu_controller import SessionState, apply_action, run_menu


class FakeGenerator:
    def __init__(self) -> None:
        self.grid = [[13, 7]]
        self.exit_cell = (2, 0)
        self.regeneration_count = 0
        self.warnings: list[str] = []
        self.on_step: object = None
        self.entry = (0, 0)
        self.pattern: set[tuple[int, int]] = set()

    def regenerate(self, on_step: object = None) -> None:
        self.on_step = on_step
        self.regeneration_count += 1


def test_apply_action_moves_only_through_open_walls() -> None:
    generator = FakeGenerator()
    state = SessionState(generator, entry=(0, 0), player=(0, 0))

    assert apply_action(state, "d")
    assert state.player == (1, 0)

    generator.grid = [[15, 15]]
    assert apply_action(state, "a")
    assert state.player == (1, 0)


def test_regenerate_resets_player_to_entry() -> None:
    generator = FakeGenerator()
    state = SessionState(generator, entry=(0, 0), player=(1, 0))

    assert apply_action(state, "r")

    assert generator.regeneration_count == 1
    assert state.player == state.entry


def test_run_menu_exits_on_end_of_input_and_renders_player() -> None:
    generator = FakeGenerator()
    state = SessionState(generator, entry=(0, 0), player=(1, 0))
    render_kwargs: dict[str, object] = {}

    def render(_maze: object, **kwargs: object) -> str:
        render_kwargs.update(kwargs)
        return "frame"

    run_menu(state, lambda: "", render)

    assert render_kwargs["player"] == (1, 0)


def test_run_menu_stays_open_after_victory(
    capsys: pytest.CaptureFixture[str],
) -> None:
    generator = FakeGenerator()
    generator.exit_cell = (1, 0)
    state = SessionState(generator, entry=(0, 0), player=(1, 0))
    keys = iter(["r", "q"])

    run_menu(state, lambda: next(keys), lambda *_args, **_kwargs: "frame")

    assert "You win!" in capsys.readouterr().out
    assert generator.regeneration_count == 1


def test_run_menu_shows_generator_warnings(
    capsys: pytest.CaptureFixture[str],
) -> None:
    generator = FakeGenerator()
    generator.warnings = ["Maze too small: 42 pattern omitted"]
    state = SessionState(generator, entry=(0, 0), player=(0, 0))

    run_menu(state, lambda: "q", lambda *_args, **_kwargs: "frame")

    assert "42 pattern omitted" in capsys.readouterr().out


@pytest.mark.parametrize("animate", [True, False])
def test_regenerate_animates_only_when_enabled(animate: bool) -> None:
    generator = FakeGenerator()
    state = SessionState(
        generator, entry=(0, 0), player=(0, 0), animate=animate
    )

    apply_action(state, "r")

    assert (generator.on_step is not None) is animate


def test_apply_action_changes_only_the_42_color() -> None:
    state = SessionState(FakeGenerator(), entry=(0, 0), player=(0, 0))
    wall, pattern = state.ansi_wall_color, state.ansi_pattern_color

    assert apply_action(state, "f")

    assert state.ansi_pattern_color != pattern
    assert state.ansi_wall_color == wall
