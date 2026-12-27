from mazegen import MazeGenerator
from mazegen.grid import DIRECTIONS


def show(maze: MazeGenerator) -> None:
    """Check the solution and draw the maze (temporary viewer)."""
    x, y = maze.entry
    cells = [maze.entry]
    for step in maze.path:
        dx, dy, bit, _ = DIRECTIONS[step]
        assert maze.grid[y][x] & bit == 0, f"Cruza un muro en {(x, y)}"
        x, y = x + dx, y + dy
        cells.append((x, y))
    assert (x, y) == maze.exit_cell, "El camino no llega a la salida"

    marks = {cell: "##" for cell in maze.pattern}
    marks.update({cell: "··" for cell in cells})
    marks[maze.entry], marks[maze.exit_cell] = "EE", "SS"
    for y, row in enumerate(maze.grid):
        print("+" + "+".join("--" if c & 1 else "  " for c in row) + "+")
        print("|" + "".join(
            marks.get((x, y), "  ") + ("|" if c & 2 else " ")
            for x, c in enumerate(row)))
    print("+" + "--+" * maze.width)
    print(f"Camino correcto: {len(maze.path)} pasos")
    print(maze.path)


if __name__ == "__main__":
    demo = MazeGenerator(20, 15, (0, 0), (19, 14), perfect=True, seed=42)
    demo.generate()
    show(demo)
