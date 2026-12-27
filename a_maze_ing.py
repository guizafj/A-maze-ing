# ########################################################################### #
#   shebang: 0                                                                #
#                                                          :::      ::::::::  #
#   a_maze_ing.py                                        :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: fradiaz <fradiaz@student.42malaga.com>       +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/11/24 21:48:03 by fradiaz             #+#    #+#            #
#   Updated: 2026/12/27 00:29:57 by fradiaz            ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""Entry point for the A-Maze-ing maze generator."""

import sys
from typing import Any

from parser_argument.entry_point import validate_input


def main() -> None:
    """Parse CLI arguments, validate the configuration file, and run."""
    if len(sys.argv) != 2:
        print(
            "Error: invalid arguments. Usage: "
            "python3 a_maze_ing.py config.txt",
            file=sys.stderr,
        )
        sys.exit(1)

    config: dict[str, Any]
    try:
        config = validate_input(sys.argv[1])
    except (OSError, ValueError) as error:
        print(f"Configuration error: {error}", file=sys.stderr)
        sys.exit(1)
    except Exception as error:
        print(f"Unexpected error: {error}", file=sys.stderr)
        sys.exit(1)

    print(config)


if __name__ == "__main__":
    main()
