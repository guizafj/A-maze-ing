# ########################################################################### #
#   shebang: 0                                                                #
#                                                          :::      ::::::::  #
#   tests_input.py                                       :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: fradiaz <fradiaz@student.42malaga.com>       +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/12/03 20:49:20 by fradiaz             #+#    #+#            #
#   Updated: 2026/12/03 21:03:00 by fradiaz            ###   ########.fr      #
#                                                                             #
# ########################################################################### #

import pytest

from parser_argument.aux_entry_point import (
    parser_line,
    cast_to_int,
    convert_coords,
    cast_to_boolean,
    cast_values_to_dict,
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
def test_parser_line_ignores_empty_and_comments(line):
    assert parser_line(line) is None


def test_parser_line_valid():
    assert parser_line("WIDTH=10") == ("WIDTH", "10")


def test_parser_line_with_spaces():
    assert parser_line(" WIDTH = 10 ") == ("WIDTH", "10")


def test_parser_line_multiple_equal_signs():
    assert parser_line("OUTPUT=file=name") == ("OUTPUT", "file=name")


def test_parser_line_without_equal():
    with pytest.raises(ValueError):
        parser_line("WIDTH 10")


def test_parser_line_empty_value():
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
def test_cast_to_int_valid(value, expected):
    assert cast_to_int(value) == expected


@pytest.mark.parametrize("value", [
    "abc",
    "10.5",
    "",
    "12a",
])
def test_cast_to_int_invalid(value):
    with pytest.raises(ValueError):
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
def test_convert_coords_valid(value, expected):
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
def test_convert_coords_invalid(value):
    with pytest.raises(ValueError):
        convert_coords(value)


# =========================
# cast_to_boolean()
# =========================

@pytest.mark.parametrize("value, expected", [
    ("TRUE", True),
    ("FALSE", False),
    ("True", True),
    ("False", False),
    ("true", True),
    ("false", False),
])
def test_cast_to_boolean_valid(value, expected):
    assert cast_to_boolean(value) is expected


@pytest.mark.parametrize("value", [
    "yes",
    "no",
    "",
    "1",
])
def test_cast_to_boolean_invalid(value):
    with pytest.raises(ValueError):
        cast_to_boolean(value)


# =========================
# cast_values_to_dict()
# =========================

def test_cast_values_to_dict_valid():
    config = {
        "WIDTH": "10",
        "HEIGHT": "8",
        "ENTRY": "0,0",
        "EXIT": "9,7",
        "PERFECT": "TRUE",
        "SEED": "42",
    }

    result = cast_values_to_dict(config)

    assert result == {
        "WIDTH": 10,
        "HEIGHT": 8,
        "ENTRY": (0, 0),
        "EXIT": (9, 7),
        "PERFECT": True,
        "SEED": 42,
    }


def test_cast_values_to_dict_lowercase_boolean():
    config = {"PERFECT": "true"}

    result = cast_values_to_dict(config)

    assert result["PERFECT"] is True


def test_cast_values_to_dict_false_boolean():
    config = {"PERFECT": "false"}

    result = cast_values_to_dict(config)

    assert result["PERFECT"] is False


def test_cast_values_to_dict_unknown_key():
    config = {"UNKNOWN": "something"}

    result = cast_values_to_dict(config)

    assert result == {"UNKNOWN": "something"}


def test_cast_values_to_dict_empty():
    config = {}

    assert cast_values_to_dict(config) == {}


def test_cast_values_to_dict_invalid_width():
    config = {"WIDTH": "abc"}

    with pytest.raises(ValueError):
        cast_values_to_dict(config)


def test_cast_values_to_dict_invalid_coords():
    config = {"ENTRY": "1,2,3"}

    with pytest.raises(ValueError):
        cast_values_to_dict(config)


def test_cast_values_to_dict_invalid_boolean():
    config = {"PERFECT": "maybe"}

    with pytest.raises(ValueError):
        cast_values_to_dict(config)


def test_cast_values_to_dict_invalid_seed():
    config = {"SEED": "abc"}

    with pytest.raises(ValueError):
        cast_values_to_dict(config)
