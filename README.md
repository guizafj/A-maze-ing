*This project has been created as part of the 42 curriculum by saruiz-g, fradiaz.*

# A-Maze-ing

## Description

A-Maze-ing is a maze generator written in Python. It reads a configuration
file, builds a random maze, finds the shortest path from the entry to the exit,
writes the result to a file using hexadecimal digits, and shows the maze in the
terminal, where you can also walk through it.

Main features:

- **Two modes.** `PERFECT=True` creates a maze with a single path between any
  two cells. `PERFECT=False` creates a board with several routes and no
  avoidable dead ends, usable by a Pac-Man-like game.
- **Reproducible.** The same seed and parameters always give the same maze.
- **"42" pattern** drawn with fully closed cells in the middle of the maze.
- **Interactive terminal view** with ANSI colours.
- **Reusable generator**, distributed as the `mazegen` package.

## Instructions

Requirements: Python 3.10 or later, [uv](https://docs.astral.sh/uv/), and a
Linux or macOS terminal (the keyboard input uses `termios`).

```bash
make install    # create the environment and install the tools
make run        # run the program with config.txt
```

The program can also be run directly:

```bash
python3 a_maze_ing.py config.txt
```

| Rule | What it does |
|---|---|
| `make install` | Installs the dependencies with uv |
| `make run` | Runs the program with `config.txt` |
| `make debug` | Runs the program with `pdb` |
| `make lint` | Runs `flake8` and `mypy` with the required options |
| `make lint-strict` | Runs `flake8` and `mypy --strict` |
| `make tests` | Runs the test suite with `pytest` |
| `make clean` | Removes caches |

### Controls

| Key | Action |
|---|---|
| `W` `A` `S` `D` | Move up, left, down, right |
| `R` | Generate a new maze |
| `P` | Show or hide the shortest path |
| `C` | Change the wall colour |
| `F` | Change the 42 pattern colour |
| `Q` | Quit |

In the drawing, `@@` is the player, `EE` the entry, `XX` the exit, `..` the
shortest path and `##` the "42" pattern.

## Configuration file

The file contains one `KEY=VALUE` pair per line. Empty lines and lines starting
with `#` are ignored. Keys are not case-sensitive. Unknown or repeated keys are
rejected with an error message.

| Key | Required | Description | Example |
|---|---|---|---|
| `WIDTH` | Yes | Number of columns, greater than 0 | `WIDTH=21` |
| `HEIGHT` | Yes | Number of rows, greater than 0 | `HEIGHT=15` |
| `ENTRY` | Yes | Entry cell as `x,y` | `ENTRY=0,0` |
| `EXIT` | Yes | Exit cell as `x,y`, different from the entry | `EXIT=20,14` |
| `OUTPUT_FILE` | Yes | File where the maze is written | `OUTPUT_FILE=maze.txt` |
| `PERFECT` | Yes | `True` or `False` | `PERFECT=False` |
| `SEED` | No | Integer, 0 or greater. Random if omitted | `SEED=42` |
| `ALGORITHM` | No | Algorithm name (defaults to `dfs`) | `ALGORITHM=dfs` |
| `ANIMATE` | No | `True` or `False`. Animate carving steps (defaults to `False`) | `ANIMATE=True` |

Complete example:

```
# Default maze
WIDTH=21
HEIGHT=15
ENTRY=0,0
EXIT=20,14
OUTPUT_FILE=maze.txt
PERFECT=False
SEED=42
```

Limits to keep in mind:

- The origin `(0, 0)` is the top-left cell. `x` grows to the right and `y`
  grows downwards.
- The "42" needs at least 9x7 cells. In smaller mazes it is omitted and a
  warning is printed.
- The entry and the exit cannot be inside the "42".
- With `PERFECT=False`, the maze must have room for two loops. Otherwise the
  program reports an error (for example, with 2x2).

## Output file

Each cell is one hexadecimal digit that says which walls are **closed**:

| Bit | Value | Wall |
|---|---|---|
| 0 | 1 | North |
| 1 | 2 | East |
| 2 | 4 | South |
| 3 | 8 | West |

For example, `d` (13 = 1 + 4 + 8) has the north, south and west walls closed
and the east wall open. A fully closed cell is `f`.

The file contains one line per row, an empty line, the entry, the exit and the
shortest path written with `N`, `E`, `S` and `W`. It stores the first maze
generated; pressing `R` does not change it.

## Maze generation algorithm

The maze is generated with **depth-first search (DFS)**, also known as the
*recursive backtracker*:

1. Start with every wall closed and mark the first cell as visited.
2. Pick a random unvisited neighbour, open the wall between both cells and move
   there.
3. If there are no unvisited neighbours, go back to the previous cell.
4. Finish when there is nowhere left to go back to.

The cells of the "42" are marked as visited from the beginning, so the
algorithm never enters them.

With `PERFECT=False`, a second step called **braiding** is applied. For each
dead end, one more wall is opened, which removes the dead end and creates a
loop. If opening that wall would leave an open 3x3 area, it is closed again and
another one is tried.

The shortest path is found with **breadth-first search (BFS)**, which visits
the cells in order of distance from the entry.

### Why we chose it

- It always produces a perfect maze: it only opens walls towards unvisited
  cells, so it cannot create loops and it reaches every cell.
- It creates long, winding corridors, which are more interesting to explore.
- It is short and easy to explain.
- Avoiding the "42" only requires marking its cells as visited.
- Braiding can be added afterwards without changing the algorithm.

We use an explicit stack instead of recursion, because Python limits the
recursion depth and large mazes would exceed it.

## Reusable module

The `mazegen` package contains everything needed to generate and solve a maze.
It does not depend on the configuration file, the terminal view or any external
library, so it can be used in another project.

Install it from the file at the root of the repository:

```bash
pip install mazegen-1.0.0-py3-none-any.whl
```

Basic example:

```python
from mazegen import MazeGenerator

maze = MazeGenerator(
    width=21,
    height=15,
    entry=(0, 0),
    exit_cell=(20, 14),
    perfect=False,
    seed=42,
)
maze.generate()

print(maze.grid[0][0])  # walls of the cell x=0, y=0
print(maze.path)        # shortest path, here "EESEEES..."
```

Parameters:

| Parameter | Type | Default |
|---|---|---|
| `width`, `height` | `int` | Required |
| `entry`, `exit_cell` | `tuple[int, int]` as `(x, y)` | Required |
| `perfect` | `bool` | `False` |
| `seed` | `int` or `None` | `None` (random) |
| `algorithm` | `str` or `None` | `None` (DFS) |

After calling `generate()`:

| Attribute | Content |
|---|---|
| `grid` | Rows of integers from 0 to 15, read as `grid[y][x]`, with the wall values shown in *Output file* |
| `path` | Shortest path from the entry to the exit, as a string |
| `pattern` | Set of `(x, y)` cells that form the "42"; empty if it does not fit |
| `warnings` | List of messages that the application should show |

Call `generate()` again to get a different maze. With a fixed seed, the sequence
of mazes is always the same. Impossible parameters raise a `ValueError`.

To build the package from the sources:

```bash
uv build
cp dist/mazegen-1.0.0-py3-none-any.whl .
```

## Project structure

| File | Purpose |
|---|---|
| `a_maze_ing.py` | Entry point: connects the modules, writes the output file and handles errors |
| `parser_argument/` | Reads and validates the configuration file |
| `mazegen/` | Reusable generator: grid, "42" pattern, DFS, braiding and BFS |
| `terminal_display.py` | Draws the maze with ANSI colours and generation animation |
| `menu_controller.py` | Handles key actions (WASD, R, P, C, F, Q) and interactive session state |

## Team and project management

### Roles

| Member | Responsibility |
|---|---|
| fradiaz | Configuration parser, terminal view, menu and their tests |
| saruiz-g | Maze generation, "42" pattern, both `PERFECT` modes, shortest path, output file and package |
| Both | Data contract between the modules, integration and review |

### Planning and how it evolved

We first wrote a data contract that defined what each module receives and
returns, so that each of us could work on our own part. The initial plan had six
phases: environment, contracts, generator, visualisation, packaging and bonuses.

The plan changed along the way:

- **From MiniLibX to the terminal.** The first idea was a graphical window with
  MiniLibX. We dropped it because the package was a local file missing from the
  repository, so other copies of the project could not be installed.
- **A class instead of a dictionary.** The generator was going to return a
  dictionary. We changed it to the `MazeGenerator` class, as the subject
  requires.
- **Shape of the "42".** We considered larger digits to avoid two enclosed dead
  ends, but kept the 3x5 digits shown in the subject.
- **A playable maze.** Moving through the maze with the keyboard was not in the
  original plan.

The parser was developed first, at the beginning of December. Most of the
generator, the view and the integration were done at the end of the month.

### What worked well

- Agreeing on the contract early let us develop the parser and the generator
  separately and connect them with a small function.
- Small modules made each part easy to test on its own.
- Checking the results automatically found mistakes that were not visible in
  the drawing.

### What could be improved

- We worked on separate branches for too long. Some merges lost code or left
  conflict marks, and we had to repair them.
- We should have run `make lint` and the program before every commit.
- The work should have been spread more evenly over the month.

### Tools

- **uv** for the environment and the package.
- **flake8**, **mypy** and **pytest** for code quality and tests.
- **Git** and **GitHub** for version control.
- **maze_analyzer.py**, provided with the subject, to check the output files.

## Bonus

- **No avoidable dead ends.** With `PERFECT=False`, the only dead ends left are
  the two enclosed by the "42", which the provided script accepts:

  ```bash
  python3 maze_analyzer.py maze.txt --max-dead-ends 0
  ```

## Resources

### References

- [Maze generation algorithm (Wikipedia)](https://en.wikipedia.org/wiki/Maze_generation_algorithm)
- [Braiding mazes, from *Mazes for Programmers* (O'Reilly)](https://www.oreilly.com/library/view/mazes-for-programmers/9781680501315/f_0066.html)
- [Breadth-first search (Wikipedia)](https://en.wikipedia.org/wiki/Breadth-first_search)
- [ANSI escape code (Wikipedia)](https://en.wikipedia.org/wiki/ANSI_escape_code)
- [Python `collections.deque`](https://docs.python.org/3/library/collections.html#collections.deque)
- [Python `termios`](https://docs.python.org/3/library/termios.html)
- [PEP 257, docstring conventions](https://peps.python.org/pep-0257/)
- [Packaging Python projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)

### Use of AI

**saruiz-g** used Claude (Anthropic) as a guide during the development of the
generator:

- **Learning:** explanations of bit masks, DFS, BFS and terminal input, with
  examples.
- **Guided coding:** for the grid, the shortest path, the `MazeGenerator` class
  and the player movement, the AI proposed the structure and saruiz-g completed
  it, sometimes with the AI's help.
- **Generated code:** the "42" placement, the final version of the DFS function,
  the braiding module and the output file writer were written by the AI and then
  integrated by saruiz-g.
- **Review:** checking the repository, finding errors after merges and testing
  many mazes automatically.
- **Documentation:** the revision of the data contract and the draft of this
  README.

**fradiaz** used GitHub Copilot as a programming and code-review assistant:

- **Architecture and contracts:** defining clean module interfaces and data
  contracts between configuration parsing, terminal rendering, and maze generation.
- **Parser and validation:** structuring input validation rules, line parsing,
  type conversion, and boundary checks without crashes.
- **Terminal display and interactivity:** implementing the pure ANSI renderer,
  generation step animation (`make_animator`), non-blocking keyboard input loop
  using `termios`/`tty`, player movement, and color palette cycling (walls and
  42 pattern).
- **Testing and quality:** developing test suites for the parser, menu actions,
  animation frame limits, and terminal restoration (`pytest`), as well as fixing
  `flake8` and strict `mypy` issues.
- **Refactoring and integration:** resolving merge conflicts across branches,
  cleaning up docstrings, and aligning packaging and configuration.

## License

This project is distributed under the MIT License, which allows anyone to reuse
and distribute it. See [LICENSE.md](LICENSE.md).
