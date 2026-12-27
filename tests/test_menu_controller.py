import pytest

from menu_controller import SessionState, apply_action, run_menu


class FakeGenerator:
    def __init__(self) -> None:
        self.grid = [[13, 7]]
        self.exit_cell = (2, 0)
        self.regeneration_count = 0

    def regenerate(self) -> None:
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


def test_run_menu_announces_victory_before_reading_next_key(capsys) -> None:
    generator = FakeGenerator()
    generator.exit_cell = (1, 0)
    state = SessionState(generator, entry=(0, 0), player=(1, 0))

    def read_key() -> str:
        pytest.fail("the menu should exit as soon as the player reaches the exit")

    run_menu(state, read_key, lambda *_args, **_kwargs: "frame")

    assert "You win!" in capsys.readouterr().out
