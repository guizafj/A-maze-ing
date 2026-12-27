#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   entry_point.py                                       :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: fradiaz <fradiaz@student.42malaga.com>       +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/12/27 00:29:38 by fradiaz             #+#    #+#            #
#   Updated: 2026/12/27 01:45:45 by fradiaz            ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""Configuration file reader and validator for A-Maze-ing."""

from typing import Any

from .aux_entry_point import cast_values_to_dict, parser_line

REQUIRED_KEYS: tuple[str, ...] = (
    "WIDTH",
    "HEIGHT",
    "ENTRY",
    "EXIT",
    "OUTPUT_FILE",
    "PERFECT",
)

OPTIONAL_KEYS: tuple[str, ...] = (
    "SEED",
    "ALGORITHM",
    "DISPLAY_MODE",
    "ANIMATE",
    "MAX_DEAD_ENDS",
)


def check_keys_inside(config: dict[str, Any]) -> None:
    """Verify that all mandatory configuration keys are present.

    Args:
        config: Dictionary of parsed configuration entries.

    Raises:
        ValueError: If any mandatory key is missing.
    """
    for key in REQUIRED_KEYS:
        if key not in config:
            raise ValueError(
                f"Missing mandatory configuration key: {key}"
            )


def check_unknown_keys(config: dict[str, Any]) -> None:
    """Reject unknown configuration keys to catch typos early.

    Args:
        config: Dictionary of parsed configuration entries.

    Raises:
        ValueError: If an unrecognized key is present.
    """
    allowed = set(REQUIRED_KEYS) | set(OPTIONAL_KEYS)
    for key in config:
        if key not in allowed:
            raise ValueError(f"Unknown configuration key: {key}")


def check_values_validity(config: dict[str, Any]) -> None:
    """Validate ranges, types, and non-empty requirements for config values.

    Args:
        config: Dictionary of typed configuration entries.

    Raises:
        ValueError: If any value violates domain constraints.
    """
    if config["WIDTH"] <= 0:
        raise ValueError(
            "WIDTH must be greater than 0, "
            f"got {config['WIDTH']}"
        )
    if config["HEIGHT"] <= 0:
        raise ValueError(
            f"HEIGHT must be greater than 0, got {config['HEIGHT']}"
        )

    entry_x, entry_y = config["ENTRY"]
    exit_x, exit_y = config["EXIT"]
    if entry_x < 0 or entry_y < 0:
        raise ValueError(
            f"ENTRY coordinates cannot be negative, got {config['ENTRY']}"
        )
    if exit_x < 0 or exit_y < 0:
        raise ValueError(
            f"EXIT coordinates cannot be negative, got {config['EXIT']}"
        )

    output_file = config["OUTPUT_FILE"]
    if not isinstance(output_file, str) or not output_file.strip():
        raise ValueError("OUTPUT_FILE cannot be empty")

    if not isinstance(config["PERFECT"], bool):
        raise ValueError("PERFECT must be a boolean (True or False)")

    if "SEED" in config and config["SEED"] is not None:
        if config["SEED"] < 0:
            raise ValueError(
                f"SEED cannot be negative, got {config['SEED']}"
            )

    if "MAX_DEAD_ENDS" in config and config["MAX_DEAD_ENDS"] is not None:
        if config["MAX_DEAD_ENDS"] < 0:
            raise ValueError(
                "MAX_DEAD_ENDS cannot be negative, "
                f"got {config['MAX_DEAD_ENDS']}"
            )


def validate_entry_exit(config: dict[str, Any]) -> None:
    """Ensure ENTRY and EXIT are distinct and within maze boundaries.

    Args:
        config: Dictionary of typed configuration entries.

    Raises:
        ValueError: If ENTRY equals EXIT or either is out of bounds.
    """
    entry = config["ENTRY"]
    exit_pos = config["EXIT"]
    width = config["WIDTH"]
    height = config["HEIGHT"]

    if entry == exit_pos:
        raise ValueError(
            f"ENTRY {entry} and EXIT {exit_pos} cannot be the same cell"
        )
    if entry[0] >= width or exit_pos[0] >= width:
        raise ValueError(
            f"X coordinate out of bounds (must be < {width}): "
            f"ENTRY={entry}, EXIT={exit_pos}"
        )
    if entry[1] >= height or exit_pos[1] >= height:
        raise ValueError(
            f"Y coordinate out of bounds (must be < {height}): "
            f"ENTRY={entry}, EXIT={exit_pos}"
        )


def values_to_default(config: dict[str, Any]) -> dict[str, Any]:
    """Populate default values for optional configuration keys.

    Args:
        config: Dictionary of validated configuration entries.

    Returns:
        The configuration dictionary with optional defaults set.
    """
    defaults: dict[str, Any] = {
        "SEED": None,
        "ALGORITHM": None,
        "DISPLAY_MODE": None,
        "ANIMATE": False,
        "MAX_DEAD_ENDS": None,
    }
    for key, default_value in defaults.items():
        config.setdefault(key, default_value)
    return config


def validate_input(path: str) -> dict[str, Any]:
    """Read, parse, cast, and validate a configuration file.

    Args:
        path: Path to the configuration file.

    Returns:
        Validated dictionary containing all mandatory and optional keys.

    Raises:
        OSError: If the configuration file cannot be opened or read.
        ValueError: If syntax, keys, types, or value constraints are invalid.
    """
    raw_config: dict[str, str] = {}
    with open(path, "r", encoding="utf-8") as file:
        for line in file:
            parsed_pair = parser_line(line)
            if parsed_pair is None:
                continue
            key, value = parsed_pair
            if key in raw_config:
                raise ValueError(
                    f"Duplicate key '{key}': only one entry per key is allowed"
                )
            raw_config[key] = value

    check_keys_inside(raw_config)
    check_unknown_keys(raw_config)
    config = cast_values_to_dict(raw_config)
    check_values_validity(config)
    validate_entry_exit(config)
    return values_to_default(config)
