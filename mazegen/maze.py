"""Maze structures: walls (Wall), cells (Cell) and grid (Matrix)."""
import sys

PATTERN_42 = [
                "#...###",
                "#.....#",
                "###.###",
                "..#.#..",
                "..#.###",
            ]


# A wall is a border between cellOne and cellTwo, which may be up or not
class Wall():
    """Wall between two neighbouring cells, used for drawing (print_matrix).

    Attributes:
        _cellOne: Coordinate of the first cell.
        _cellTwo: Coordinate of the second cell.
        _up: True if the wall is up.
        _rep: Text used to draw the wall (red when up).
    """
    def __init__(
            self,
            cellOne: tuple[int, int],
            cellTwo: tuple[int, int],
            rep: str = " "
    ) -> None:
        """Create a closed wall between the two cells.

        Args:
            cellOne: (x, y) coordinate of the first cell.
            cellTwo: (x, y) coordinate of the second cell.
            rep: Text used to draw the wall.
        """
        self._cellOne: tuple[int, int] = cellOne
        self._cellTwo: tuple[int, int] = cellTwo
        self._up: bool = True
        self._original_rep = rep
        self._rep: str = f"\033[91m{rep}\033[0m"

    def break_wall(self) -> None:
        """Knock the wall down and remove its colour from the drawing."""
        self._up = False
        self._rep = self._original_rep

    def regenerate(self) -> None:
        """Raise the wall again and colour the drawing again."""
        self._up = True
        self._rep = f"\033[91m{self._original_rep}\033[0m"


class Cell():
    """A maze cell, with its 4 walls.

    Attributes:
        _cord: (x, y) coordinate of the cell.
        _visited: True if it has already been visited by the DFS.
        _valid: False if the cell is part of the 42 pattern.
        _neighbors: Neighbour coordinate in each direction.
        _wall: State of each wall (True = closed, False = open).
    """
    def __init__(self, x: int, y: int) -> None:
        """Create a cell with all 4 walls closed.

        Args:
            x: Column of the cell.
            y: Row of the cell.
        """
        self._visited: bool = False
        self._cord: tuple[int, int] = (x, y)
        self._valid: bool = True
        self._neighbors = {
            "North": (x, y - 1),
            "East": (x + 1, y),
            "South": (x, y + 1),
            "West": (x - 1, y),
        }
        self._wall: dict[str, bool] = {
            "North": True,
            "East": True,
            "South": True,
            "West": True,
        }

    @property
    def visited(self) -> bool:
        """True if the cell was already visited or is part of the 42."""
        if not self._valid:
            return True
        return self._visited

    @property
    def valid(self) -> bool:
        """True if the cell is not part of the 42 pattern."""
        return self._valid

    def has_wall(self, direction: str) -> bool:
        """Tell whether the wall in that direction is closed.

        Args:
            direction: "North", "East", "South" or "West".

        Returns:
            True if the wall is closed.
        """
        return self._wall[direction]

    def break_wall(self, cordenate: str) -> None:
        """Open the wall in that direction (only on this cell's side).

        Args:
            cordenate: "North", "East", "South" or "West".
        """
        self._wall[cordenate] = False

    def visit(self) -> None:
        """Mark the cell as visited."""
        self._visited = True

    def invalid(self) -> None:
        """Mark the cell as part of the 42 (closed and outside the maze)."""
        self._valid = False


#        x=0     x=1     x=2     x=3
#     ┌───────┬───────┬───────┬───────┐
# y=0 │ (0,0) │ (1,0) │ (2,0) │ (3,0) │
#     ├───────┼───────┼───────┼───────┤
# y=1 │ (0,1) │ (1,1) │ (2,1) │ (3,1) │
#     ├───────┼───────┼───────┼───────┤
# y=2 │ (0,2) │ (1,2) │ (2,2) │ (3,2) │
#     ├───────┼───────┼───────┼───────┤
# y=3 │ (0,3) │ (1,3) │ (2,3) │ (3,3) │
#     └───────┴───────┴───────┴───────┘
# 0  1  0  0
# W, S, E, N
class Matrix():
    """Grid of maze cells.

    Attributes:
        _width: Number of columns.
        _height: Number of rows.
        _cells: Cells, accessed as _cells[y][x].
        _x_walls: Vertical walls (between columns), for drawing.
        _y_walls: Horizontal walls (between rows), for drawing.
    """
    def __init__(
            self,
            width: int,  # x
            height: int  # y
    ) -> None:
        """Create an empty grid; call build() to fill it.

        Args:
            width: Number of columns (x).
            height: Number of rows (y).
        """
        self._width: int = width
        self._height: int = height
        self._cells: list[list[Cell]] = []
        self._x_walls: list[list[Wall]] = []
        self._y_walls: list[list[Wall]] = []

    @property
    def size(self) -> tuple[int, int]:
        """Grid size as (width, height)."""
        return self._width, self._height

    def _draw_42(self) -> None:
        """Mark the cells of the 42 pattern, centred on the grid.

        If the grid is too small (less than 10x7), prints a warning to
        stderr and does not draw the pattern.
        """
        width, height = self.size
        if height < 7 or width < 10:
            print("The maze is too small to draw the 42", file=sys.stderr)
            return
        start_x = (width - 7) // 2
        start_y = (height - 5) // 2
        for dy, row in enumerate(PATTERN_42):
            for dx, char in enumerate(row):
                if char == "#":
                    self._cells[start_y + dy][start_x + dx].invalid()

    def populate_cells(self) -> None:
        """Create every cell of the grid, row by row."""
        for y in range(self._height):
            row = []
            for x in range(self._width):
                row.append(Cell(x, y))
            self._cells.append(row)

    def frontier_walls(self) -> None:
        """Create the drawing walls between neighbouring cells."""
        self._x_walls = []
        self._y_walls = []

        for y in range(self._height):
            row_x = []
            row_y = []

            for x in range(self._width):
                cell = self._cells[y][x]

                if x + 1 < self._width:
                    east_cell = self._cells[y][x + 1]
                    row_x.append(Wall(cell._cord, east_cell._cord, " | "))

                if y + 1 < self._height:
                    south_cell = self._cells[y + 1][x]
                    row_y.append(
                        Wall(cell._cord, south_cell._cord, "+-----+  ")
                    )

            self._x_walls.append(row_x)
            self._y_walls.append(row_y)

    def build(self) -> None:
        """Build the full grid: cells, walls and the 42 pattern."""
        self.populate_cells()
        self.frontier_walls()
        self._draw_42()

    def print_matrix(self) -> None:
        """Print the grid to the terminal (used for debugging)."""
        for y in range(self._height):
            for x in range(self._width):
                if self._cells[y][x].valid:
                    print(self._cells[y][x]._cord, end="")
                else:
                    print(f"\033[91m{self._cells[y][x]._cord}\033[0m", end="")

                if x + 1 < self._width:
                    print(self._x_walls[y][x]._rep, end="")

            print("\n")

            if y + 1 < self._height:
                for x in range(self._width):
                    print(self._y_walls[y][x]._rep, end="")
            print("\n")

    def code_wall(self, wall: dict[str, bool]) -> str:
        """Convert a cell's walls into one hexadecimal digit.

        Each closed wall adds one bit: N=1, E=2, S=4, W=8.

        Args:
            wall: State of the cell's walls (True = closed).

        Returns:
            One character from "0" to "f".
        """
        h_value: int
        h_value = 0
        hX_simbols = {10: "a", 11: "b", 12: "c", 13: "d", 14: "e", 15: "f"}
        if (wall["North"]):
            h_value = h_value + 1
        if (wall["East"]):
            h_value = h_value + 2
        if (wall["South"]):
            h_value = h_value + 4
        if (wall["West"]):
            h_value = h_value + 8
        if h_value in [10, 11, 12, 13, 14, 15]:
            return hX_simbols[h_value]
        else:
            return str(h_value)

    def carve_path(self, cellOne: Cell, direction: str) -> None:
        """Knock down the drawing wall between the cell and its neighbour.

        Args:
            cellOne: Source cell.
            direction: "North", "East", "South" or "West".
        """
        x, y = cellOne._cord

        if direction == "North":
            self._y_walls[y - 1][x].break_wall()
        elif direction == "South":
            self._y_walls[y][x].break_wall()
        elif direction == "East":
            self._x_walls[y][x].break_wall()
        elif direction == "West":
            self._x_walls[y][x - 1].break_wall()
