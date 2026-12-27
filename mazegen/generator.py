import random
from mazegen.algorithms import generate_dfs
from mazegen.pattern import place_pattern
from mazegen.solver import shortest_path
from mazegen.braid import braid


class MazeGenerator:
    """Generate a maze and its shortest solution."""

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
        """Store the parameters and check that the maze is possible."""
        self.width = width
        self.height = height
        self.entry = entry
        self.exit_cell = exit_cell
        self.perfect = perfect
        self.algorithm = algorithm
        self.rng = random.Random(seed)
        self.grid: list[list[int]] = []
        self.path = ""
        self.warnings: list[str] = []
        self.pattern = place_pattern(width, height)
        if entry in self.pattern or exit_cell in self.pattern:
            raise ValueError("ENTRY and EXIT cannot be inside the 42")
        if not self.pattern:
            self.warnings.append("Maze too small: 42 pattern omitted")
        if algorithm is not None and algorithm.lower() != "dfs":
            raise ValueError(f"Unknown algorithm: {algorithm}")

    def generate(self) -> None:
        """Create a new maze and solve it."""
        self.grid = generate_dfs(
            self.width,
            self.height,
            self.pattern,
            self.rng,
        )
        if not self.perfect:
            braid(self.grid, self.pattern, self.rng)
        self.path = shortest_path(self.grid, self.entry, self.exit_cell)

    def regenerate(self) -> None:
        """Advance self.rng and rebuild the maze and its solution."""
        self.generate()
