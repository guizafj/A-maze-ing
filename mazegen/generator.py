import random
from mazegen.algorithms import ALGORITHMS, StepCallback
from mazegen.pattern import place_pattern
from mazegen.solver import shortest_path
from mazegen.braid import braid


class MazeGenerator:
    """Generate a maze, expose its structure, and compute its shortest path.

    The grid is stored row-first as ``grid[y][x]``. Each cell is a four-bit
    mask where a set bit denotes a closed wall. With ``perfect=True``, DFS
    leaves a spanning-tree maze. Otherwise, braiding adds routes while
    avoiding open 3x3 regions. The 42 cells remain blocked in both modes.

    A seeded instance owns one ``random.Random`` object. Calling
    :meth:`generate` or :meth:`regenerate` repeatedly advances that same
    random stream, so the sequence is reproducible across program runs.
    """

    def __init__(
        self,
        width: int,
        height: int,
        entry: tuple[int, int],
        exit_cell: tuple[int, int],
        perfect: bool = False,
        seed: int | None = None,
        algorithm: str | None = None,
    ) -> None:
        """Store generation parameters and prepare the pattern and RNG.

        Args:
            width: Number of columns.
            height: Number of rows.
            entry: Entry coordinate ``(x, y)``.
            exit_cell: Exit coordinate ``(x, y)``.
            perfect: Whether to keep the DFS spanning tree unbraided.
            seed: Optional seed for a repeatable sequence of mazes.
            algorithm: Optional algorithm name; currently only ``dfs`` is
                supported.

        Raises:
            ValueError: If an endpoint lies inside the 42 or the algorithm is
                unsupported.
        """
        if width <= 0 or height <= 0:
            raise ValueError("WIDTH and HEIGHT must be greater than 0")
        for name, (x, y) in (("ENTRY", entry), ("EXIT", exit_cell)):
            if not (0 <= x < width and 0 <= y < height):
                raise ValueError(f"{name} {(x, y)} is outside the maze")
        if entry == exit_cell:
            raise ValueError("ENTRY and EXIT cannot be the same cell")
        self.width = width
        self.height = height
        self.entry = entry
        self.exit_cell = exit_cell
        self.perfect = perfect
        self.algorithm = "dfs" if algorithm is None else algorithm.lower()
        self.rng = random.Random(seed)
        self.grid: list[list[int]] = []
        self.path = ""
        self.warnings: list[str] = []
        self.pattern = place_pattern(width, height)
        if entry in self.pattern or exit_cell in self.pattern:
            raise ValueError("ENTRY and EXIT cannot be inside the 42")
        if not self.pattern:
            self.warnings.append("Maze too small: 42 pattern omitted")
        if self.algorithm not in ALGORITHMS:
            raise ValueError(f"Unknown algorithm: {algorithm}")

    def generate(self, on_step: StepCallback | None = None) -> None:
        """Generate the current maze and compute its shortest path.

        A new grid is carved using the instance RNG. Non-perfect mode then
        applies braiding before breadth-first search computes ``path``.
        The resulting grid, path, pattern, and warnings are available on the
        instance.
        """
        self.grid = ALGORITHMS[self.algorithm](
            self.width,
            self.height,
            self.pattern,
            self.rng,
            on_step,
        )
        if not self.perfect:
            braid(self.grid, self.pattern, self.rng, on_step)
        self.path = shortest_path(self.grid, self.entry, self.exit_cell)

    def regenerate(self, on_step: StepCallback | None = None) -> None:
        """Advance the instance RNG and replace the grid and shortest path.

        Reusing the same RNG gives a different next maze for a fixed seed,
        while repeating the same sequence of calls reproduces the same mazes.
        """
        self.generate(on_step)
