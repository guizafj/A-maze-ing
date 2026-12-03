# ########################################################################### #
#   shebang: 0                                                                #
#                                                          :::      ::::::::  #
#   test_entry_point.py                                  :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: fradiaz <fradiaz@student.42malaga.com>       +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/12/03 21:04:16 by fradiaz             #+#    #+#            #
#   Updated: 2026/12/03 21:24:22 by fradiaz            ###   ########.fr      #
#                                                                             #
# ########################################################################### #

import pytest

from parser_argument.entry_point import (
    check_keys_inside,
    check_values_positives,
    validate_entry_exit,
    values_to_default,
    validate_input,
)


# =========================
# Fixtures
# =========================

@pytest.fixture
def valid_config():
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

def test_check_keys_inside_valid(valid_config):
    assert check_keys_inside(valid_config) == valid_config


@pytest.mark.parametrize("missing_key", [
    "WIDTH",
    "HEIGHT",
    "ENTRY",
    "EXIT",
    "OUTPUT_FILE",
    "PERFECT",
])
def test_check_keys_inside_missing_key(valid_config, missing_key):
    del valid_config[missing_key]

    with pytest.raises(ValueError):
        check_keys_inside(valid_config)


# =========================
# check_values_positives()
# =========================

def test_check_values_positives_valid(valid_config):
    assert check_values_positives(valid_config) is True


@pytest.mark.parametrize("key, value", [
    ("WIDTH", -1),
    ("HEIGHT", -1),
    ("SEED", -1),
    ("ENTRY", (-1, 0)),
    ("ENTRY", (0, -1)),
    ("EXIT", (-1, 0)),
    ("EXIT", (0, -1)),
])
def test_check_values_positives_negative(valid_config, key, value):
    valid_config[key] = value

    with pytest.raises(ValueError):
        check_values_positives(valid_config)


@pytest.mark.parametrize("key", [
    "WIDTH",
    "HEIGHT",
])
def test_check_values_positives_zero_dimensions(valid_config, key):
    valid_config[key] = 0

    with pytest.raises(ValueError):
        check_values_positives(valid_config)


def test_check_values_positives_zero_coordinates(valid_config):
    valid_config["ENTRY"] = (0, 0)

    assert check_values_positives(valid_config) is True


def test_check_values_positives_unknown_key(valid_config):
    valid_config["UNKNOWN"] = "value"

    with pytest.raises(ValueError):
        check_values_positives(valid_config)


# =========================
# validate_entry_exit()
# =========================

def test_validate_entry_exit_valid(valid_config):
    assert validate_entry_exit(valid_config) is True


def test_validate_entry_exit_same_coordinates(valid_config):
    valid_config["EXIT"] = valid_config["ENTRY"]

    with pytest.raises(ValueError):
        validate_entry_exit(valid_config)


def test_validate_entry_exit_x_out_of_bounds(valid_config):
    valid_config["ENTRY"] = (10, 0)

    with pytest.raises(ValueError):
        validate_entry_exit(valid_config)


def test_validate_entry_exit_y_out_of_bounds(valid_config):
    valid_config["EXIT"] = (9, 8)

    with pytest.raises(ValueError):
        validate_entry_exit(valid_config)


def test_validate_entry_exit_x_equal_width(valid_config):
    valid_config["EXIT"] = (10, 7)

    with pytest.raises(ValueError):
        validate_entry_exit(valid_config)


def test_validate_entry_exit_y_equal_height(valid_config):
    valid_config["EXIT"] = (9, 8)

    with pytest.raises(ValueError):
        validate_entry_exit(valid_config)


# =========================
# values_to_default()
# =========================

def test_values_to_default_adds_missing_values(valid_config):
    result = values_to_default(valid_config)

    assert result["SEED"] is None
    assert result["ALGORITHM"] is None
    assert result["DISPLAY MODE"] is None


def test_values_to_default_preserves_existing_values(valid_config):
    valid_config["SEED"] = 42
    valid_config["ALGORITHM"] = "DFS"
    valid_config["DISPLAY MODE"] = "ASCII"

    result = values_to_default(valid_config)

    assert result["SEED"] == 42
    assert result["ALGORITHM"] == "DFS"
    assert result["DISPLAY MODE"] == "ASCII"


# =========================
# validate_input()
# =========================

def test_validate_input_valid_file(tmp_path):
    config_file = tmp_path / "config.txt"

    config_file.write_text(
        "WIDTH=10\n"
        "HEIGHT=8\n"
        "ENTRY=0,0\n"
        "EXIT=9,7\n"
        "OUTPUT_FILE=maze.txt\n"
        "PERFECT=true\n"
    )

    result = validate_input(str(config_file))

    assert result["WIDTH"] == 10
    assert result["HEIGHT"] == 8
    assert result["ENTRY"] == (0, 0)
    assert result["EXIT"] == (9, 7)
    assert result["OUTPUT_FILE"] == "maze.txt"
    assert result["PERFECT"] is True
    assert result["SEED"] is None
    assert result["ALGORITHM"] is None
    assert result["DISPLAY MODE"] is None


def test_validate_input_with_comments(tmp_path):
    config_file = tmp_path / "config.txt"

    config_file.write_text(
        "# Maze configuration\n"
        "\n"
        "WIDTH=10\n"
        "HEIGHT=8\n"
        "ENTRY=0,0\n"
        "EXIT=9,7\n"
        "OUTPUT_FILE=maze.txt\n"
        "PERFECT=true\n"
    )

    result = validate_input(str(config_file))

    assert result["WIDTH"] == 10


def test_validate_input_lowercase_keys(tmp_path):
    config_file = tmp_path / "config.txt"

    config_file.write_text(
        "width=10\n"
        "height=8\n"
        "entry=0,0\n"
        "exit=9,7\n"
        "output_file=maze.txt\n"
        "perfect=true\n"
    )

    result = validate_input(str(config_file))

    assert result["WIDTH"] == 10
    assert result["PERFECT"] is True


def test_validate_input_duplicate_keys(tmp_path):
    config_file = tmp_path / "config.txt"

    config_file.write_text(
        "WIDTH=10\n"
        "width=20\n"
    )

    with pytest.raises(ValueError, match="Duplicate key"):
        validate_input(str(config_file))


def test_validate_input_missing_keys(tmp_path):
    config_file = tmp_path / "config.txt"

    config_file.write_text(
        "WIDTH=10\n"
        "HEIGHT=8\n"
    )

    with pytest.raises(ValueError, match="Incomplete basic keys"):
        validate_input(str(config_file))


def test_validate_input_invalid_width(tmp_path):
    config_file = tmp_path / "config.txt"

    config_file.write_text(
        "WIDTH=abc\n"
        "HEIGHT=8\n"
        "ENTRY=0,0\n"
        "EXIT=9,7\n"
        "OUTPUT_FILE=maze.txt\n"
        "PERFECT=true\n"
    )

    with pytest.raises(ValueError):
        validate_input(str(config_file))


def test_validate_input_invalid_coordinates(tmp_path):
    config_file = tmp_path / "config.txt"

    config_file.write_text(
        "WIDTH=10\n"
        "HEIGHT=8\n"
        "ENTRY=0,0,1\n"
        "EXIT=9,7\n"
        "OUTPUT_FILE=maze.txt\n"
        "PERFECT=true\n"
    )

    with pytest.raises(ValueError):
        validate_input(str(config_file))


def test_validate_input_same_entry_exit(tmp_path):
    config_file = tmp_path / "config.txt"

    config_file.write_text(
        "WIDTH=10\n"
        "HEIGHT=8\n"
        "ENTRY=1,1\n"
        "EXIT=1,1\n"
        "OUTPUT_FILE=maze.txt\n"
        "PERFECT=true\n"
    )

    with pytest.raises(ValueError):
        validate_input(str(config_file))


def test_validate_input_coordinates_out_of_bounds(tmp_path):
    config_file = tmp_path / "config.txt"

    config_file.write_text(
        "WIDTH=10\n"
        "HEIGHT=8\n"
        "ENTRY=0,0\n"
        "EXIT=10,7\n"
        "OUTPUT_FILE=maze.txt\n"
        "PERFECT=true\n"
    )

    with pytest.raises(ValueError):
        validate_input(str(config_file))


def test_validate_input_nonexistent_file(tmp_path):
    config_file = tmp_path / "nonexistent.txt"

    with pytest.raises(FileNotFoundError):
        validate_input(str(config_file))
