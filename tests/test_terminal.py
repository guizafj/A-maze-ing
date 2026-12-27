"""Terminal restoration and animation frame budget."""

import pytest

import menu_controller
from terminal_display import MAX_FRAMES, make_animator


def test_read_key_restores_terminal_on_ctrl_c(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    restored: list[object] = []

    def interrupt(_size: int) -> str:
        raise KeyboardInterrupt

    monkeypatch.setattr(
        menu_controller.termios, "tcgetattr", lambda _fd: "saved"
    )
    monkeypatch.setattr(
        menu_controller.termios, "tcsetattr",
        lambda _fd, _when, settings: restored.append(settings),
    )
    monkeypatch.setattr(menu_controller.tty, "setcbreak", lambda _fd: None)
    monkeypatch.setattr(menu_controller.sys.stdin, "read", interrupt,
                        raising=False)

    with pytest.raises(KeyboardInterrupt):
        menu_controller.read_key()

    assert restored == ["saved"]


@pytest.mark.parametrize("width,height", [(21, 15), (30, 19), (60, 40)])
def test_animator_stays_within_frame_budget(
    width: int, height: int, capsys: pytest.CaptureFixture[str]
) -> None:
    grid = [[15] * width for _ in range(height)]
    draw = make_animator((0, 0), (1, 0), set(), delay=0)

    for _ in range(width * height):
        draw(grid)

    assert 0 < capsys.readouterr().out.count("EE") <= MAX_FRAMES
