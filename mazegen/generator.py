"""MazeGenerator: public entry point of the mazegen package."""
import random
from typing import Optional

from mazegen.bfs import bfs
from mazegen.dfs import dfs
from mazegen.maze import Matrix
from mazegen.braid import braid

NORTH: int = 1
EAST: int = 2
SOUTH: int = 4
WEST: int = 8

_STEP_LETTER: dict[tuple[int, int], str] = {
    (0, -1): "N",
    (1, 0): "E",
    (0, 1): "S",
    (-1, 0): "W",
}


class MazeGenerator:
    """Generate a maze and compute the shortest path from entry to exit.

    Internally uses the package's existing pieces: ``Matrix`` (grid and
    42 pattern), ``dfs`` (generation) and ``bfs`` (solving).

    Example:
        >>> gen = MazeGenerator(20, 15, (0, 0), (19, 14), seed=42)
        >>> gen.generate()
        >>> gen.grid[0][0]       # walls of cell (0, 0) as an integer
        >>> gen.solution         # e.g. "EESSWS..."

    Attributes:
        width: Number of columns.
        height: Number of rows.
        entry: (x, y) coordinate of the entry.
        exit: (x, y) coordinate of the exit.
        perfect: True for a perfect maze (single path).
        seed: Seed used for generation (None = random).
    """
    def __init__(
            self,
            width: int,
            height: int,
            entry: tuple[int, int],
            exit: tuple[int, int],
            perfect: bool = True,
            seed: Optional[int] = None
    ) -> None:
        """Store the parameters and validate what does not need the grid.

        Args:
            width: Number of columns (> 0).
            height: Number of rows (> 0).
            entry: (x, y) coordinate of the entry.
            exit: (x, y) coordinate of the exit.
            perfect: True for a perfect maze.
            seed: Integer to reproduce the same maze.

        Raises:
            ValueError: If the size, entry or exit is invalid.
        """
        if width <= 0 or height <= 0:
            raise ValueError("WIDTH and HEIGHT must be greater than 0")
        self.width: int = width
        self.height: int = height
        self.entry: tuple[int, int] = entry
        self.exit: tuple[int, int] = exit
        self.perfect: bool = perfect
        self.seed: Optional[int] = seed
        self._matrix: Optional[Matrix] = None
        self._path: list[tuple[int, int]] = []
        self._check_inside(entry, "ENTRY")
        self._check_inside(exit, "EXIT")
        if entry == exit:
            raise ValueError("ENTRY and EXIT must be different")

    def _check_inside(self, cord: tuple[int, int], name: str) -> None:
        """Make sure the coordinate is inside the grid.

        Args:
            cord: (x, y) coordinate.
            name: Name used in the error message.

        Raises:
            ValueError: If the coordinate is outside the grid.
        """
        x, y = cord
        if not (0 <= x < self.width and 0 <= y < self.height):
            raise ValueError(f"{name} {cord} is outside the maze")

    def generate(self) -> None:
        """Generate a new maze and compute its solution.

        Can be called again to generate another maze (with the same
        seed the result is the same).

        Raises:
            ValueError: If ENTRY or EXIT falls inside the 42 pattern.
        """
        matrix = Matrix(self.width, self.height)
        matrix.build()
        for cord, name in ((self.entry, "ENTRY"), (self.exit, "EXIT")):
            x, y = cord
            if not matrix._cells[y][x].valid:
                raise ValueError(f"{name} {cord} is inside the 42 pattern")

        if self.seed is not None:
            random.seed(self.seed)
        dfs(self.entry, matrix)
        if not self.perfect:
            braid(matrix)
        self._matrix = matrix
        self._path = bfs(self.entry, self.exit, matrix)

    def _require_matrix(self) -> Matrix:
        """Return the generated grid.

        Returns:
            The generated ``Matrix``.

        Raises:
            RuntimeError: If ``generate()`` has not been called yet.
        """
        if self._matrix is None:
            raise RuntimeError("Call generate() first")
        return self._matrix

    @property
    def grid(self) -> list[list[int]]:
        """Walls of each cell, ``grid[y][x]``.

        Each value adds up the bits of the closed walls: NORTH=1, EAST=2,
        SOUTH=4, WEST=8 (e.g. 15 = fully closed cell).
        """
        matrix = self._require_matrix()
        return [
            [int(matrix.code_wall(cell._wall), 16) for cell in row]
            for row in matrix._cells
        ]

    @property
    def solution_path(self) -> list[tuple[int, int]]:
        """Shortest path as a list of (x, y) coordinates, entry to exit."""
        self._require_matrix()
        return list(self._path)

    @property
    def solution(self) -> str:
        """Shortest path as N, E, S, W letters (e.g. ``"EESSW"``)."""
        self._require_matrix()
        letters: list[str] = []
        for (x1, y1), (x2, y2) in zip(self._path, self._path[1:]):
            letters.append(_STEP_LETTER[(x2 - x1, y2 - y1)])
        return "".join(letters)

    def to_text(self) -> str:
        """Build the output file content required by the subject.

        Returns:
            Hex rows, an empty line, entry, exit and solution.
        """
        lines = ["".join(f"{value:X}" for value in row) for row in self.grid]
        lines.append("")
        lines.append(f"{self.entry[0]},{self.entry[1]}")
        lines.append(f"{self.exit[0]},{self.exit[1]}")
        lines.append(self.solution)
        return "\n".join(lines) + "\n"

    def save(self, file: str) -> None:
        """Write the maze to a file in the subject's format.

        Args:
            file: Path of the output file.
        """
        with open(file, "w") as fl:
            fl.write(self.to_text())
