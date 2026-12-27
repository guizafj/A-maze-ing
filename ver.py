from mazegen import MazeGenerator
from mazegen.grid import DIRECTIONS


def show(maze: MazeGenerator) -> None:
    """Check the solution and draw a plain-text example of the maze."""
    x, y = maze.entry
    cells = [maze.entry]
    for step in maze.path:
        dx, dy, bit, _ = DIRECTIONS[step]
        assert maze.grid[y][x] & bit == 0, f"Cruza un muro en {(x, y)}"
        x, y = x + dx, y + dy
        cells.append((x, y))
    assert (x, y) == maze.exit_cell, "El camino no llega a la salida"

    marks = {cell: "##" for cell in maze.pattern}
    marks.update({cell: ".." for cell in cells})
    marks[maze.entry], marks[maze.exit_cell] = "EE", "SS"
    for y, row in enumerate(maze.grid):
        print("+" + "+".join("--" if cell & 1 else "  " for cell in row) + "+")
        print("|" + "".join(
            marks.get((x, y), "  ") + ("|" if cell & 2 else " ")
            for x, cell in enumerate(row)
        ))
    print("+" + "--+" * maze.width)


if __name__ == "__main__":
    example = MazeGenerator(
        20,
        15,
        (0, 0),
        (19, 14),
        perfect=True,
        seed=42,
    )
    example.generate()
    show(example)
