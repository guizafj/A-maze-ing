# ########################################################################### #
#   shebang: 0                                                                #
#                                                          :::      ::::::::  #
#   entry_point.py                                       :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: fradiaz <fradiaz@student.42malaga.com>       +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/11/30 19:22:46 by fradiaz             #+#    #+#            #
#   Updated: 2026/12/03 21:28:15 by fradiaz            ###   ########.fr      #
#                                                                             #
# ########################################################################### #

from typing import Any
from .aux_entry_point import parser_line, cast_values_to_dict


def check_keys_inside(config: dict[str, Any]) -> dict[str, Any] | None:
    to_validate = (
        "WIDTH", "HEIGHT", "ENTRY",
        "EXIT", "OUTPUT_FILE", "PERFECT"
        )
    for word in to_validate:
        if word not in config.keys():
            raise ValueError(
                f"Incomplete basic keys. "
                f"it is necessary to include: {word}")
    return config


def check_values_positives(config: dict[str, Any]) -> bool | None:
    for key, value in config.items():
        if key == "WIDTH" and value >= 0:
            if value == 0:
                raise ValueError(f"0 not allowed: {key}: {value}")
            continue
        elif key == "HEIGHT" and value >= 0:
            if value == 0:
                raise ValueError(f"0 not allowed: {key}: {value}")
            continue
        elif key == "ENTRY" and value[0] >= 0 and value[1] >= 0:
            continue
        elif key == "EXIT" and value[0] >= 0 and value[1] >= 0:
            continue
        elif key == "OUTPUT_FILE":
            continue
        elif key == "PERFECT":
            continue
        elif key == "SEED" and value >= 0:
            continue
        elif key == "ALGORITHM":
            continue
        elif key == "DISPLAY MODE":
            continue
        else:
            raise ValueError(f"Negative values not allowed: {key}: {value}")
    return True


def validate_entry_exit(config: dict[str, Any]) -> bool | None:
    count = 0
    if config["ENTRY"] != config["EXIT"]:
        if config["ENTRY"][0] < config["WIDTH"] \
                and config["EXIT"][0] < config["WIDTH"]:
            count += 1
            if config["ENTRY"][1] < config["HEIGHT"] \
                    and config["EXIT"][1] < config["HEIGHT"]:
                count += 1
            else:
                raise ValueError(
                    f"The y entry: {config['ENTRY'][1]} and y exit"
                    f"{config['EXIT'][1]}cannot be May or "
                    f"equal to {config['HEIGHT']}"
                )
        else:
            raise ValueError(
                f"The x entry {config['ENTRY'][0]} and x exit  "
                f"{config['EXIT'][0]} cannot be May or "
                f"equal to {config['WIDTH']}"
            )
        if count == 2:
            return True
    else:
        raise ValueError(
            f"The entry: {config['ENTRY']} and  the exit: "
            f"{config['EXIT']} cannot be the same"
        )


def values_to_default(config: dict[str, Any]) -> dict[str, Any]:
    if "SEED" not in config.keys():
        config["SEED"] = None
    if "ALGORITHM" not in config.keys():
        config["ALGORITHM"] = None
    if "DISPLAY MODE" not in config.keys():
        config["DISPLAY MODE"] = None
    return config


def validate_input(path: str) -> dict[str, Any] | None:
    raw_config = {}
    try:
        with open(path, "r") as file:
            for line in file:
                temp_tuple = parser_line(line.strip())
                if temp_tuple is None:
                    continue
                if not temp_tuple[0].upper() in raw_config:
                    raw_config[temp_tuple[0].strip().upper()] = \
                        temp_tuple[1].strip()
                else:
                    raise ValueError(
                        f"Duplicate key: {temp_tuple} "
                        f"only one key of each type is allowed."
                    )
    except OSError as error:
        raise (error)
    else:
        cast_values_to_dict(raw_config)
        check_keys_inside(raw_config)
        if not check_values_positives(raw_config):
            raise ValueError()
        if not validate_entry_exit(raw_config):
            raise ValueError()
        raw_config = values_to_default(raw_config)
    return raw_config
