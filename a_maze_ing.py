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


def write_maze(maze: MazeGenerator, path: str) -> None:
    """Write the maze to a file in the format required by the subject."""
    entry_x, entry_y = maze.entry
    exit_x, exit_y = maze.exit_cell
    with open(path, "w", encoding="utf-8", newline="\n") as file:
        for row in maze.grid:
            file.write("".join(format(cell, "x") for cell in row) + "\n")
        file.write("\n")
        file.write(f"{entry_x},{entry_y}\n")
        file.write(f"{exit_x},{exit_y}\n")
        file.write(f"{maze.path}\n")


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
        write_maze(maze, config["OUTPUT_FILE"])
        for warning in maze.warnings:
            print(f"Warning: {warning}", file=sys.stderr)

        state = SessionState(
            generator=maze,
            entry=maze.entry,
            player=maze.entry,
        )
        run_menu(state, read_key, render_maze)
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
