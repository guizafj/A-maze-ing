# ########################################################################### #
#   shebang: 0                                                                #
#                                                          :::      ::::::::  #
#   test_aux_entry_point.py                              :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: fradiaz <fradiaz@student.42malaga.com>       +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/12/27 00:44:26 by fradiaz             #+#    #+#            #
#   Updated: 2026/12/27 00:45:05 by fradiaz            ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""Unit tests for aux_entry_point parsing and casting helpers."""

from typing import Any

import pytest

from parser_argument.aux_entry_point import (
    cast_to_boolean,
    cast_to_int,
    cast_values_to_dict,
    convert_coords,
    parser_line,
)


# =========================
# parser_line()
# =========================

@pytest.mark.parametrize("line", [
    "",
    "   ",
    "\n",
    "# This is a comment",
    "   # Comment",
])
def test_parser_line_ignores_empty_and_comments(line: str) -> None:
    assert parser_line(line) is None


def test_parser_line_valid() -> None:
    assert parser_line("WIDTH=10") == ("WIDTH", "10")


def test_parser_line_with_spaces_and_lowercase() -> None:
    assert parser_line(" width = 10 ") == ("WIDTH", "10")


def test_parser_line_multiple_equal_signs() -> None:
    assert parser_line("output_file=file=name") == ("OUTPUT_FILE", "file=name")


def test_parser_line_without_equal() -> None:
    with pytest.raises(ValueError, match="Syntax error"):
        parser_line("WIDTH 10")


def test_parser_line_empty_key() -> None:
    with pytest.raises(ValueError, match="Empty key"):
        parser_line("=10")


def test_parser_line_empty_value() -> None:
    assert parser_line("WIDTH=") == ("WIDTH", "")


# =========================
# cast_to_int()
# =========================

@pytest.mark.parametrize("value, expected", [
    ("10", 10),
    ("0", 0),
    ("-5", -5),
    ("123456789", 123456789),
    (" 42 ", 42),
])
def test_cast_to_int_valid(value: str, expected: int) -> None:
    assert cast_to_int(value) == expected


@pytest.mark.parametrize("value", [
    "abc",
    "10.5",
    "",
    "12a",
])
def test_cast_to_int_invalid(value: str) -> None:
    with pytest.raises(ValueError, match="Invalid integer value"):
        cast_to_int(value)


# =========================
# convert_coords()
# =========================

@pytest.mark.parametrize("value, expected", [
    ("1,2", (1, 2)),
    ("0,0", (0, 0)),
    ("10,20", (10, 20)),
    ("-1,2", (-1, 2)),
    (" 3, 4 ", (3, 4)),
])
def test_convert_coords_valid(value: str, expected: tuple[int, int]) -> None:
    assert convert_coords(value) == expected


@pytest.mark.parametrize("value", [
    "1",
    "1,2,3",
    "1,2,3,4",
    "",
    "1,",
    ",2",
    "a,2",
    "1,b",
    "a,b",
    "1.5,2",
])
def test_convert_coords_invalid(value: str) -> None:
    with pytest.raises(ValueError):
        convert_coords(value)


# =========================
# cast_to_boolean()
# =========================

@pytest.mark.parametrize("value, expected", [
    ("TRUE", True),
    ("FALSE", False),
    ("true", True),
    ("false", False),
    ("True", True),
    ("False", False),
    ("  tRuE ", True),
])
def test_cast_to_boolean_valid(value: str, expected: bool) -> None:
    assert cast_to_boolean(value) is expected


@pytest.mark.parametrize("value", [
    "yes",
    "no",
    "",
    "1",
    "maybe",
])
def test_cast_to_boolean_invalid(value: str) -> None:
    with pytest.raises(ValueError, match="Invalid boolean value"):
        cast_to_boolean(value)


# =========================
# cast_values_to_dict()
# =========================

def test_cast_values_to_dict_valid() -> None:
    config: dict[str, Any] = {
        "WIDTH": "10",
        "HEIGHT": "8",
        "ENTRY": "0,0",
        "EXIT": "9,7",
        "PERFECT": "TRUE",
        "SEED": "42",
        "ANIMATE": "true",
        "MAX_DEAD_ENDS": "2",
    }

    result = cast_values_to_dict(config)

    assert result == {
        "WIDTH": 10,
        "HEIGHT": 8,
        "ENTRY": (0, 0),
        "EXIT": (9, 7),
        "PERFECT": True,
        "SEED": 42,
        "ANIMATE": True,
        "MAX_DEAD_ENDS": 2,
    }


def test_cast_values_to_dict_does_not_mutate_input() -> None:
    raw = {"WIDTH": "10", "PERFECT": "false"}
    snapshot = dict(raw)

    result = cast_values_to_dict(raw)

    assert raw == snapshot
    assert result == {"WIDTH": 10, "PERFECT": False}


def test_cast_values_to_dict_unknown_key() -> None:
    config: dict[str, Any] = {"UNKNOWN": "something"}

    result = cast_values_to_dict(config)

    assert result == {"UNKNOWN": "something"}


def test_cast_values_to_dict_empty() -> None:
    assert cast_values_to_dict({}) == {}


@pytest.mark.parametrize("config", [
    {"WIDTH": "abc"},
    {"ENTRY": "1,2,3"},
    {"PERFECT": "maybe"},
    {"SEED": "abc"},
    {"ANIMATE": "maybe"},
    {"MAX_DEAD_ENDS": "abc"},
])
def test_cast_values_to_dict_invalid_values(config: dict[str, Any]) -> None:
    with pytest.raises(ValueError):
        cast_values_to_dict(config)
