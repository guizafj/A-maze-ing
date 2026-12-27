# ########################################################################### #
#   shebang: 0                                                                #
#                                                          :::      ::::::::  #
#   a_maze_ing.py                                        :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: fradiaz <fradiaz@student.42malaga.com>       +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/11/24 21:48:03 by fradiaz             #+#    #+#            #
#   Updated: 2026/12/27 04:18:15 by fradiaz            ###   ########.fr      #
#                                                                             #
# ########################################################################### #

"""Entry point for the A-Maze-ing maze generator."""

import sys
from typing import Any

from mazegen import MazeGenerator
from menu_controller import SessionState, run_menu
from parser_argument.entry_point import validate_input
from play import read_key
from terminal_display import render_maze


def build_generator(config: dict[str, Any]) -> MazeGenerator:
    """Translate the validated configuration into a maze generator."""
    return MazeGenerator(
        width=config["WIDTH"],
        height=config["HEIGHT"],
        entry=config["ENTRY"],
        exit_cell=config["EXIT"],
        perfect=config["PERFECT"],
        seed=config["SEED"],
        algorithm=config["ALGORITHM"],
    )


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
        maze = build_generator(config)
        maze.generate()
        for warning in maze.warnings:
            print(f"Warning: {warning}", file=sys.stderr)

        state = SessionState(
            generator=maze,
            entry=maze.entry,
            player=maze.entry,
        )
        run_menu(state, read_key, render_maze)sdsssdawdawdawdaw
    except KeyboardInterrupt:
        print("\nBye!")
    except (OSError, ValueError) as error:
        print(f"Configuration error: {error}", file=sys.stderr)
        sys.exit(1)
    except Exception as error:
        print(f"Unexpected error: {error}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
