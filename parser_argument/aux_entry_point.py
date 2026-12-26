#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   aux_entry_point.py                                   :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: fradiaz <fradiaz@student.42malaga.com>       +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/12/27 00:29:35 by fradiaz             #+#    #+#            #
#   Updated: 2026/12/27 00:29:36 by fradiaz            ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""Helper functions for parsing and casting configuration values."""

from typing import Any


def parser_line(line: str) -> tuple[str, str] | None:
    """Parse a single configuration line into a normalized (KEY, VALUE) tuple.

    Empty lines and comment lines starting with '#' are ignored.

    Args:
        line: Raw line read from the configuration file.

    Returns:
        A tuple containing (UPPERCASE_KEY, VALUE), or None if ignored.

    Raises:
        ValueError: If the line lacks '=' or has an empty key.
    """
    stripped = line.strip()
    if not stripped or stripped.startswith("#"):
        return None
    if "=" not in stripped:
        raise ValueError(f"Syntax error on line: {line!r}. Expected KEY=VALUE")
    key, value = stripped.split("=", 1)
    key = key.strip().upper()
    value = value.strip()
    if not key:
        raise ValueError(f"Empty key on line: {line!r}")
    return (key, value)


def cast_to_int(raw_value: str) -> int:
    """Convert a string to an integer.

    Args:
        raw_value: String representation of an integer.

    Returns:
        The parsed integer value.

    Raises:
        ValueError: If raw_value cannot be converted to an integer.
    """
    try:
        return int(raw_value)
    except ValueError as error:
        raise ValueError(
            f"Invalid integer value: {raw_value!r}"
        ) from error


def convert_coords(numbers: str) -> tuple[int, int]:
    """Convert a comma-separated coordinate pair 'x,y' into a tuple of ints.

    Args:
        numbers: String in the format 'x,y'.

    Returns:
        A tuple (x, y) of integer coordinates.

    Raises:
        ValueError: If the format is not two valid integers separated by ','.
    """
    parts = [part.strip() for part in numbers.split(",")]
    if len(parts) != 2 or not all(parts):
        raise ValueError(
            f"Invalid coordinates: {numbers!r}. Expected format: x,y"
        )
    return (cast_to_int(parts[0]), cast_to_int(parts[1]))


def cast_to_boolean(state: str) -> bool:
    """Convert a string ('True' or 'False', case-insensitive) to a boolean.

    Args:
        state: String representing a boolean flag.

    Returns:
        True or False.

    Raises:
        ValueError: If state is not 'TRUE' or 'FALSE' after normalization.
    """
    normalized = state.strip().upper()
    if normalized == "TRUE":
        return True
    if normalized == "FALSE":
        return False
    raise ValueError(
        f"Invalid boolean value: {state!r}. Expected True or False"
    )


def cast_values_to_dict(raw_config: dict[str, Any]) -> dict[str, Any]:
    """Cast raw string configuration values into their proper Python types.

    Args:
        raw_config: Dictionary mapping uppercase config keys to raw strings.

    Returns:
        A new dictionary with typed configuration values.

    Raises:
        ValueError: If any value cannot be cast to its expected type.
    """
    parsed: dict[str, Any] = dict(raw_config)
    for key, value in raw_config.items():
        if key in ("WIDTH", "HEIGHT"):
            parsed[key] = cast_to_int(value)
        elif key in ("ENTRY", "EXIT"):
            parsed[key] = convert_coords(value)
        elif key == "PERFECT":
            parsed[key] = cast_to_boolean(value)
        elif key == "SEED":
            parsed[key] = cast_to_int(value)
        elif key == "ANIMATE":
            parsed[key] = cast_to_boolean(value)
        elif key == "MAX_DEAD_ENDS":
            parsed[key] = cast_to_int(value)
    return parsed
