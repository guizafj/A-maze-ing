from mazegen import MazeGenerator


def cycle_rank(maze: MazeGenerator) -> int:
    open_edges = 0
    for y, row in enumerate(maze.grid):
        for x, walls in enumerate(row):
            if (x, y) in maze.pattern:
                continue
            if x + 1 < maze.width and (x + 1, y) not in maze.pattern:
                open_edges += not walls & 2
            if y + 1 < maze.height and (x, y + 1) not in maze.pattern:
                open_edges += not walls & 4
    vertices = maze.width * maze.height - len(maze.pattern)
    return open_edges - vertices + 1


def make_maze(perfect: bool) -> MazeGenerator:
    return MazeGenerator(
        width=21,
        height=15,
        entry=(0, 0),
        exit_cell=(20, 14),
        perfect=perfect,
        seed=9,
    )


def test_perfect_maze_remains_acyclic() -> None:
    maze = make_maze(perfect=True)
    maze.generate()

    assert cycle_rank(maze) == 0


def test_nonperfect_maze_keeps_braiding_loops() -> None:
    maze = make_maze(perfect=False)
    maze.generate()

    assert cycle_rank(maze) >= 2


def test_regenerate_rebuilds_nonperfect_maze() -> None:
    maze = make_maze(perfect=False)
    maze.generate()
    first_grid = [row[:] for row in maze.grid]

    maze.regenerate()

    assert maze.grid != first_grid
    assert cycle_rank(maze) >= 2
