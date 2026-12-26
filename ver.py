import random

from mazegen.algorithms import generate_dfs
from mazegen.grid import DIRECTIONS
from mazegen.pattern import place_pattern
from mazegen.solver import shortest_path

SEED = 42
width, height = 20, 15
entry, exit_cell = (0, 0), (width - 1, height - 1)

pattern = place_pattern(width, height)
grid = generate_dfs(width, height, pattern, random.Random(SEED))
path = shortest_path(grid, entry, exit_cell)

# Recorre el camino paso a paso y comprueba cada muro
x, y = entry
cells = [entry]
for step in path:
    dx, dy, bit, _ = DIRECTIONS[step]
    assert grid[y][x] & bit == 0, f"El camino cruza un muro en {(x, y)}"
    x, y = x + dx, y + dy
    cells.append((x, y))
assert (x, y) == exit_cell, "El camino no llega a la salida"
assert len(cells) == len(set(cells)), "El camino repite celdas"

# Dibuja el laberinto
marks = {cell: "##" for cell in pattern}
marks.update({cell: "··" for cell in cells})
marks[entry], marks[exit_cell] = "EE", "SS"
for y, row in enumerate(grid):
    print("+" + "+".join("--" if c & 1 else "  " for c in row) + "+")
    print("|" + "".join(marks.get((x, y), "  ") + ("|" if c & 2 else " ")
                        for x, c in enumerate(row)))
print("+" + "--+" * width)
print(f"Camino correcto: {len(path)} pasos")
print(path)
