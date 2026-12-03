# ########################################################################### #
#   shebang: 0                                                                #
#                                                          :::      ::::::::  #
#   aux_entry_point.py                                   :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: fradiaz <fradiaz@student.42malaga.com>       +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/12/02 08:42:34 by fradiaz             #+#    #+#            #
#   Updated: 2026/12/03 19:08:06 by fradiaz            ###   ########.fr      #
#                                                                             #
# ########################################################################### #

from typing import Any


def parser_line(line: str) -> tuple[str, str] | None:
    if line.strip() == "" or line.strip() == "\n":
        return None
    elif line.strip()[0] == "#":
        return None
    else:
        temp_tuple = tuple(line.split("=", 1))
        if len(temp_tuple) != 2:
            raise SyntaxError(
                f"Syntax error on line: {temp_tuple}"
            )
    return temp_tuple


def cast_to_int(nb: str) -> int | None:
    try:
        num = int(nb)
    except ValueError as error:
        raise (error)
    return num


def convert_coords(numbers: str) -> tuple[int, ...]:
    temp = list(numbers.split(","))
    result = list()
    if len(temp) != 2:
        raise SyntaxError(
            f"Invalid values in: {temp} Check them and try again."
            f"The expected format is: (num,num)"
        )
    try:
        for value in temp:
            result.append(int(value))
    except ValueError as error:
        raise (error)
    return tuple(result)


def cast_to_boolean(state: str) -> bool | None:
    if state == "TRUE":
        return True
    elif state == "FALSE":
        return False
    else:
        raise SyntaxError(
            f"Syntax error in: {state} expected entry: True o False"
        )


def cast_values_to_dict(raw_config: dict[str, Any]) -> dict[str, Any] | None:
    try:
        for key, value in raw_config.items():
            if key == "WIDTH":
                value = cast_to_int(value)
                raw_config.update({key: value})
            elif key == "HEIGHT":
                value = cast_to_int(value)
                raw_config.update({key: value})
            elif key == "ENTRY":
                value = convert_coords(value)
                raw_config.update({key: value})
            elif key == "EXIT":
                value = convert_coords(value)
                raw_config.update({key: value})
            elif key == "PERFECT":
                value = cast_to_boolean(value.upper())
                raw_config.update({key: value})
            elif key == "SEED":
                value = cast_to_int(value)
                raw_config.update({key: value})
    except Exception as error:
        raise (error)
    return raw_config
