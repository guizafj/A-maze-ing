# ########################################################################### #
#   shebang: 0                                                                #
#                                                          :::      ::::::::  #
#   test_entry_point.py                                  :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: fradiaz <fradiaz@student.42malaga.com>       +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/12/27 00:44:19 by fradiaz             #+#    #+#            #
#   Updated: 2026/12/27 00:44:53 by fradiaz            ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""Unit tests for entry_point configuration validation."""

from pathlib import Path
from typing import Any

import pytest

from parser_argument.entry_point import (
    check_42_pattern_size,
    check_keys_inside,
    check_unknown_keys,
    check_values_validity,
    validate_entry_exit,
    validate_input,
    values_to_default,
)


# =========================
# Fixtures
# =========================

@pytest.fixture
def valid_config() -> dict[str, Any]:
    return {
        "WIDTH": 10,
        "HEIGHT": 8,
        "ENTRY": (0, 0),
        "EXIT": (9, 7),
        "OUTPUT_FILE": "maze.txt",
        "PERFECT": True,
    }


# =========================
# check_keys_inside()
# =========================

def test_check_keys_inside_valid(valid_config: dict[str, Any]) -> None:
    check_keys_inside(valid_config)


@pytest.mark.parametrize("missing_key", [
    "WIDTH",
    "HEIGHT",
    "ENTRY",
    "EXIT",
    "OUTPUT_FILE",
    "PERFECT",
])
def test_check_keys_inside_missing_key(
    valid_config: dict[str, Any],
    missing_key: str,
) -> None:
    del valid_config[missing_key]

    with pytest.raises(ValueError, match="Missing mandatory configuration key"):
        check_keys_inside(valid_config)


# =========================
# check_unknown_keys()
# =========================

def test_check_unknown_keys_allows_optional_bonus_keys(
    valid_config: dict[str, Any],
) -> None:
    valid_config.update({
        "SEED": 42,
        "ALGORITHM": "DFS",
        "DISPLAY_MODE": "MLX",
        "ANIMATE": True,
        "MAX_DEAD_ENDS": 0,
    })
    check_unknown_keys(valid_config)


def test_check_unknown_keys_rejects_unknown(
    valid_config: dict[str, Any],
) -> None:
    valid_config["UNKNOWN_KEY"] = "value"

    with pytest.raises(ValueError, match="Unknown configuration key"):
        check_unknown_keys(valid_config)


# =========================
# check_values_validity()
# =========================

def test_check_values_validity_valid(valid_config: dict[str, Any]) -> None:
    check_values_validity(valid_config)


@pytest.mark.parametrize("key, value", [
    ("WIDTH", -1),
    ("WIDTH", 0),
    ("HEIGHT", -1),
    ("HEIGHT", 0),
    ("SEED", -1),
    ("MAX_DEAD_ENDS", -1),
    ("ENTRY", (-1, 0)),
    ("ENTRY", (0, -1)),
    ("EXIT", (-1, 0)),
    ("EXIT", (0, -1)),
    ("OUTPUT_FILE", ""),
    ("OUTPUT_FILE", "   "),
])
def test_check_values_validity_invalid(
    valid_config: dict[str, Any],
    key: str,
    value: Any,
) -> None:
    valid_config[key] = value

    with pytest.raises(ValueError):
        check_values_validity(valid_config)


def test_check_values_validity_perfect_must_be_bool(
    valid_config: dict[str, Any],
) -> None:
    valid_config["PERFECT"] = 1

    with pytest.raises(ValueError, match="PERFECT must be a boolean"):
        check_values_validity(valid_config)


# =========================
# validate_entry_exit()
# =========================

def test_validate_entry_exit_valid(valid_config: dict[str, Any]) -> None:
    validate_entry_exit(valid_config)


def test_validate_entry_exit_same_coordinates(
    valid_config: dict[str, Any],
) -> None:
    valid_config["EXIT"] = valid_config["ENTRY"]

    with pytest.raises(ValueError, match="cannot be the same cell"):
        validate_entry_exit(valid_config)


@pytest.mark.parametrize("key, coords", [
    ("ENTRY", (10, 0)),
    ("EXIT", (10, 7)),
    ("ENTRY", (0, 8)),
    ("EXIT", (9, 8)),
])
def test_validate_entry_exit_out_of_bounds(
    valid_config: dict[str, Any],
    key: str,
    coords: tuple[int, int],
) -> None:
    valid_config[key] = coords

    with pytest.raises(ValueError, match="out of bounds"):
        validate_entry_exit(valid_config)


# =========================
# check_42_pattern_size()
# =========================

def test_check_42_pattern_size_warns_when_small(
    valid_config: dict[str, Any],
    capsys: pytest.CaptureFixture[str],
) -> None:
    valid_config["WIDTH"] = 6
    valid_config["HEIGHT"] = 6

    check_42_pattern_size(valid_config)
    captured = capsys.readouterr()

    assert "Warning:" in captured.err
    assert "42" in captured.err


def test_check_42_pattern_size_no_warning_when_large_enough(
    valid_config: dict[str, Any],
    capsys: pytest.CaptureFixture[str],
) -> None:
    check_42_pattern_size(valid_config)
    captured = capsys.readouterr()

    assert captured.err == ""


# =========================
# values_to_default()
# =========================

def test_values_to_default_adds_missing_values(
    valid_config: dict[str, Any],
) -> None:
    result = values_to_default(valid_config)

    assert result["SEED"] is None
    assert result["ALGORITHM"] is None
    assert result["DISPLAY_MODE"] is None
    assert result["ANIMATE"] is False
    assert result["MAX_DEAD_ENDS"] is None


def test_values_to_default_preserves_existing_values(
    valid_config: dict[str, Any],
) -> None:
    valid_config.update({
        "SEED": 42,
        "ALGORITHM": "DFS",
        "DISPLAY_MODE": "ASCII",
        "ANIMATE": True,
        "MAX_DEAD_ENDS": 0,
    })

    result = values_to_default(valid_config)

    assert result["SEED"] == 42
    assert result["ALGORITHM"] == "DFS"
    assert result["DISPLAY_MODE"] == "ASCII"
    assert result["ANIMATE"] is True
    assert result["MAX_DEAD_ENDS"] == 0


# =========================
# validate_input()
# =========================

def test_validate_input_valid_file(tmp_path: Path) -> None:
    config_file = tmp_path / "config.txt"
    config_file.write_text(
        "WIDTH=10\n"
        "HEIGHT=8\n"
        "ENTRY=0,0\n"
        "EXIT=9,7\n"
        "OUTPUT_FILE=maze.txt\n"
        "PERFECT=true\n"
        "SEED=123\n"
        "ALGORITHM=PRIM\n"
        "DISPLAY_MODE=MLX\n"
        "ANIMATE=true\n"
        "MAX_DEAD_ENDS=0\n",
        encoding="utf-8",
    )

    result = validate_input(str(config_file))

    assert result == {
        "WIDTH": 10,
        "HEIGHT": 8,
        "ENTRY": (0, 0),
        "EXIT": (9, 7),
        "OUTPUT_FILE": "maze.txt",
        "PERFECT": True,
        "SEED": 123,
        "ALGORITHM": "PRIM",
        "DISPLAY_MODE": "MLX",
        "ANIMATE": True,
        "MAX_DEAD_ENDS": 0,
    }


def test_validate_input_with_comments_and_blank_lines(tmp_path: Path) -> None:
    config_file = tmp_path / "config.txt"
    config_file.write_text(
        "# Maze configuration\n"
        "\n"
        "  # Indented comment\n"
        "WIDTH=10\n"
        "HEIGHT=8\n"
        "ENTRY=0,0\n"
        "EXIT=9,7\n"
        "OUTPUT_FILE=maze.txt\n"
        "PERFECT=false\n",
        encoding="utf-8",
    )

    result = validate_input(str(config_file))

    assert result["WIDTH"] == 10
    assert result["PERFECT"] is False
    assert result["ANIMATE"] is False


def test_validate_input_lowercase_and_duplicate_keys(tmp_path: Path) -> None:
    config_file = tmp_path / "config.txt"
    config_file.write_text("WIDTH=10\nwidth=20\n", encoding="utf-8")

    with pytest.raises(ValueError, match="Duplicate key"):
        validate_input(str(config_file))


def test_validate_input_missing_keys(tmp_path: Path) -> None:
    config_file = tmp_path / "config.txt"
    config_file.write_text("WIDTH=10\nHEIGHT=8\n", encoding="utf-8")

    with pytest.raises(ValueError, match="Missing mandatory configuration key"):
        validate_input(str(config_file))


def test_validate_input_unknown_key(tmp_path: Path) -> None:
    config_file = tmp_path / "config.txt"
    config_file.write_text(
        "WIDTH=10\n"
        "HEIGHT=8\n"
        "ENTRY=0,0\n"
        "EXIT=9,7\n"
        "OUTPUT_FILE=maze.txt\n"
        "PERFECT=true\n"
        "FOO=bar\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="Unknown configuration key"):
        validate_input(str(config_file))


def test_validate_input_empty_output_file(tmp_path: Path) -> None:
    config_file = tmp_path / "config.txt"
    config_file.write_text(
        "WIDTH=10\n"
        "HEIGHT=8\n"
        "ENTRY=0,0\n"
        "EXIT=9,7\n"
        "OUTPUT_FILE=   \n"
        "PERFECT=true\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="OUTPUT_FILE cannot be empty"):
        validate_input(str(config_file))


def test_validate_input_nonexistent_file(tmp_path: Path) -> None:
    config_file = tmp_path / "nonexistent.txt"

    with pytest.raises(FileNotFoundError):
        validate_input(str(config_file))
