"""Braiding: turns a perfect maze into a board with loops."""
import random
from mazegen.dfs import oposite_wall
from mazegen.maze import Cell, Matrix


def count_openings(cell: Cell) -> int:
    """Count how many walls of the cell are open.

    Args:
        cell: Cell to check.

    Returns:
        Number of open walls (0 to 4). Border walls are never opened,
        so they never count.
    """
    values = cell._wall.values()
    total: int = 0
    for i in values:
        if not i:
            total += 1
    return total


def find_dead_ends(map: Matrix) -> list[Cell]:
    """List the dead ends of the maze.

    Args:
        map: Already generated maze.

    Returns:
        Valid cells (outside the 42 pattern) with exactly one opening.
    """
    dead_ends: list[Cell] = []
    for row in map._cells:
        for cell in row:
            if cell.valid and count_openings(cell) == 1:
                dead_ends.append(cell)
    return dead_ends


def can_open(cell: Cell, direction: str, map: Matrix) -> bool:
    """Tell whether the wall can be opened to create a new path.

    Args:
        cell: Source cell.
        direction: "North", "East", "South" or "West".
        map: Maze.

    Returns:
        True if the cell and its neighbour are valid (outside the 42
        pattern), the wall is closed and the neighbour is inside the grid.
    """
    if not cell.valid:
        return False
    if not cell._wall[direction]:
        return False
    nx, ny = cell._neighbors[direction]
    if not (0 <= nx < map._width and 0 <= ny < map._height):
        return False
    return map._cells[ny][nx].valid


def open_wall(cell: Cell, direction: str, map: Matrix) -> None:
    """Open the wall between the cell and its neighbour, on both sides.

    Args:
        cell: Source cell.
        direction: "North", "East", "South" or "West".
        map: Maze.
    """
    nx, ny = cell._neighbors[direction]
    next_cell = map._cells[ny][nx]
    map.carve_path(cell, direction)
    cell._wall[direction] = False
    next_cell._wall[oposite_wall(direction)] = False


def is_open_3x3(x0: int, y0: int, map: Matrix) -> bool:
    """Tell whether the 3x3 block with top-left corner at (x0, y0) is open.

    A block is open when all 12 inner walls are open. The caller makes
    sure the whole block fits inside the grid.

    Args:
        x0: Column of the block's top-left corner.
        y0: Row of the block's top-left corner.
        map: Maze.

    Returns:
        True if none of the block's inner walls is closed.
    """
    for dy in range(3):
        for dx in range(3):
            cell = map._cells[y0 + dy][x0 + dx]
            if not cell.valid:
                return False
            if dx < 2 and cell._wall["East"]:
                return False
            if dy < 2 and cell._wall["South"]:
                return False
    return True


def creates_3x3(cell: Cell, direction: str, map: Matrix) -> bool:
    """Tell whether opening this wall would create an open 3x3 area.

    Temporarily opens the wall, checks the 3x3 blocks that contain the
    cell and restores the wall to its original state before returning.

    Args:
        cell: Source cell.
        direction: "North", "East", "South" or "West".
        map: Maze.

    Returns:
        True if any 3x3 block would become fully open.
    """
    x, y = cell._cord
    nx, ny = cell._neighbors[direction]
    next_cell = map._cells[ny][nx]
    back = oposite_wall(direction)

    old_here = cell._wall[direction]
    old_there = next_cell._wall[back]
    cell._wall[direction] = False
    next_cell._wall[back] = False

    found = False
    for y0 in range(y - 2, y + 1):
        for x0 in range(x - 2, x + 1):
            inside = (0 <= x0 and x0 + 2 < map._width
                      and 0 <= y0 and y0 + 2 < map._height)
            if inside and is_open_3x3(x0, y0, map):
                found = True

    cell._wall[direction] = old_here
    next_cell._wall[back] = old_there
    return found


def braid(map: Matrix) -> None:
    """Remove dead ends by opening walls, creating loops.

    Args:
        map: Perfect maze already generated (by dfs).
    """
    dead_ends = find_dead_ends(map)
    random.shuffle(dead_ends)
    for cell in dead_ends:
        if count_openings(cell) != 1:
            continue
        options: list[str] = []
        for direction in ("North", "East", "South", "West"):
            if (can_open(cell, direction, map)
                    and not creates_3x3(cell, direction, map)):
                options.append(direction)
        if not options:
            continue
        direction = random.choice(options)
        open_wall(cell, direction, map)
