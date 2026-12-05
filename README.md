*This project has been created as part of the 42 curriculum by vaugusto, jzumina.*

# A-Maze-ing

## Description

A-Maze-ing is a maze generator written in Python. It reads a configuration
file, builds a random maze of the requested size and writes it to an output
file as a grid of hexadecimal digits, followed by the entry, the exit and the
shortest path between them.

Two kinds of maze can be generated:

- **Perfect maze** (`PERFECT=True`): there is exactly one path between any
  two cells, with no loops.
- **Pac-Man board** (`PERFECT=False`): the maze is "braided", so it has loops
  and no real dead-ends, and every corner and the centre are reachable.

Every maze big enough (at least 10x7) has a "42" drawn in its centre with
fully closed cells. The same seed always produces the same maze.

The maze is displayed in a window (MiniLibX), where the user can generate a
new maze, show or hide the shortest path and change the wall colours.

The generation logic is packaged as a reusable pip module, `mazegen`, so it
can be imported by future projects.

## Instructions

Requirements: Python 3.10 or later, `make` and a graphical session (X11).

```bash
python3 -m venv .venv          # recommended
source .venv/bin/activate
make install                   # installs flake8, mypy, build and the MLX
make run                       # python3 a_maze_ing.py config.txt
```

`make install` also installs the MiniLibX for Python from
`display/mlx-2.2/ubuntu/mlx-2.2-py3-none-any.whl` (provided with the
subject). On Ubuntu, the MLX needs the `libxcb-keysyms1` system library:

```bash
sudo apt install libxcb-keysyms1
```

Or run it with any configuration file:

```bash
python3 a_maze_ing.py config.txt
```

| Rule               | What it does                                           |
|--------------------|--------------------------------------------------------|
| `make install`     | installs the project dependencies                      |
| `make run`         | runs the program with `config.txt`                     |
| `make debug`       | runs the program inside `pdb`                          |
| `make lint`        | runs `flake8` and `mypy` with the required flags       |
| `make lint-strict` | runs `flake8` and `mypy --strict`                      |
| `make package`     | builds the `mazegen` package and copies the `.whl` here |
| `make clean`       | removes caches and build files                         |

Any error (missing file, invalid configuration, impossible maze) is printed
as a single line on `stderr`, and the program exits with code 1.

## Configuration file

The configuration file has one `KEY=VALUE` pair per line. Lines starting with
`#` and empty lines are ignored, and spaces around keys and values are
allowed.

| Key           | Required | Format             | Example           |
|---------------|----------|--------------------|-------------------|
| `WIDTH`       | yes      | integer > 0        | `WIDTH=20`        |
| `HEIGHT`      | yes      | integer > 0        | `HEIGHT=15`       |
| `ENTRY`       | yes      | `x,y`              | `ENTRY=0,0`       |
| `EXIT`        | yes      | `x,y`              | `EXIT=19,14`      |
| `OUTPUT_FILE` | yes      | file name          | `OUTPUT_FILE=maze.txt` |
| `PERFECT`     | yes      | `True` or `False`  | `PERFECT=True`    |
| `SEED`        | no       | integer            | `SEED=42`         |
| `WALL_SIZE`   | no       | integer > 0 (pixels per cell, default 42) | `WALL_SIZE=20` |

Example:

```
# A-Maze-ing configuration
WIDTH=20
HEIGHT=15
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=True
SEED=42
WALL_SIZE=20
```

The window has `WIDTH x WALL_SIZE` by `HEIGHT x WALL_SIZE` pixels (plus the
instructions panel), so choose a `WALL_SIZE` that fits your screen.

The program refuses (with a clear error message): unknown keys, duplicated
keys, missing keys, lines without `=`, invalid values, an entry or exit
outside the maze or inside the "42", and an entry equal to the exit.

### Output file

Each cell is written as one hexadecimal digit, where each **closed** wall
sets one bit: North = 1, East = 2, South = 4, West = 8. After the grid come
an empty line, the entry, the exit and the shortest path as `N`, `E`, `S`,
`W` letters:

```
9515153
...
AC54556

0,0
19,14
SSESSE...
```

## Visual display

The maze is drawn with the MiniLibX (`display/l_graphic.py`), straight from
the `MazeGenerator` in memory (`grid`, `entry`, `exit`, `solution_path`).

1. The window opens on a start screen (`display/images/MENU.png`).
2. `SPACE` shows the maze, with an instructions panel on the left
   (`display/images/INSTRUCTIONS.png`). Both images are resized to fit the
   window, keeping their proportions.

| Key     | Action                                   |
|---------|------------------------------------------|
| `SPACE` | start (on the start screen)              |
| `R`     | generate and display a new maze          |
| `P`     | show / hide the shortest path            |
| `C`     | change the wall colours                  |
| `ESC`   | quit (closing the window also works)     |

| Colour                  | Meaning                                    |
|-------------------------|--------------------------------------------|
| yellow                  | entry                                      |
| green                   | exit                                       |
| red                     | shortest path                              |
| wall colour             | blue, cyan, magenta, purple, white, orange |
| next colour in the list | the "42" pattern (changes with `C`)        |

`R` ignores the `SEED` of the configuration after the first maze, so each
press gives a different maze. The output file keeps the first maze.

## Maze generation algorithm

### Generation: depth-first search (recursive backtracker)

1. All cells start with their four walls closed, and the "42" cells are
   marked as invalid so they are never visited.
2. Starting from the entry, the algorithm picks a random unvisited
   neighbour, breaks the wall between the two cells and moves to it.
3. When a cell has no unvisited neighbour, it goes back (using a stack)
   until it finds a cell that still has one.
4. It stops when every reachable cell has been visited.

The result is a **perfect maze**: a tree that connects every cell with
exactly one path.

**Why DFS:** it always produces a perfect maze, which is exactly what
`PERFECT=True` asks for; it is short and easy to explain; and it creates long
winding corridors, which look good and make interesting mazes. It is written
with an explicit stack instead of recursion, so big mazes do not hit Python's
recursion limit.

### Pac-Man mode: braiding

For `PERFECT=False`, the perfect maze is "braided": every dead-end (a cell
with a single opening) gets one extra wall opened towards a neighbour.
Each opened wall creates a loop. An opening is refused if it would create a
fully open 3x3 area. Dead-ends enclosed by the border and the "42" cannot be
opened and are left as they are.

### Solution: breadth-first search

The shortest path is found with BFS, which explores the maze in "waves" from
the entry, so the first time it reaches the exit it is through the shortest
path. It works for both modes, even when there are loops.

### Validation

Both modes were checked with `docs/maze_analyzer.py` (provided with the
subject) on hundreds of mazes of different sizes and seeds: perfect mazes
have no loops, and braided mazes have loops and no real dead-ends.

## Reusable module: `mazegen`

The maze generation lives in the `mazegen/` package and is shipped as a
single pip-installable file at the root of this repository:
`mazegen-1.0.0-py3-none-any.whl`.

### Build and install

```bash
python3 -m venv .venv && source .venv/bin/activate
make install        # flake8, mypy and build
make package        # builds the package and copies the .whl to the root
pip install mazegen-1.0.0-py3-none-any.whl
```

### Basic example

```python
from mazegen import MazeGenerator

gen = MazeGenerator(20, 15, entry=(0, 0), exit=(19, 14))
gen.generate()

print(gen.solution)        # "EESSE..." (N, E, S, W letters)
gen.save("maze.txt")       # hex grid + entry + exit + solution
```

### Custom parameters

```python
gen = MazeGenerator(
    width=30,              # number of columns (> 0)
    height=20,             # number of rows (> 0)
    entry=(0, 0),          # (x, y) of the entry
    exit=(29, 19),         # (x, y) of the exit
    perfect=False,         # False = braided board with loops
    seed=42,               # same seed -> same maze (None = random)
)
gen.generate()             # call again for a new maze
```

Invalid parameters raise `ValueError` (size <= 0, entry/exit outside the
maze, entry == exit, entry/exit inside the "42" pattern).

### Accessing the structure

`gen.grid[y][x]` is an `int` with one bit per **closed** wall:

| Bit | Value | Wall  |
|-----|-------|-------|
| 0   | 1     | North |
| 1   | 2     | East  |
| 2   | 4     | South |
| 3   | 8     | West  |

```python
cell = gen.grid[0][0]
has_north_wall = bool(cell & 1)
fully_closed = cell == 15      # cells of the "42" pattern
```

### Accessing the solution

```python
gen.solution         # str: shortest path as letters, e.g. "EESSW"
gen.solution_path    # list[tuple[int, int]]: cells from entry to exit
```

Accessing `grid`, `solution` or `solution_path` before `generate()` raises
`RuntimeError`.

## Team and project management

### Roles

- **vaugusto**: maze generation (`mazegen/`), configuration parser, main
  program, `mazegen` package, Makefile and documentation.
- **jzumina**: visual representation of the maze (`display/`, MiniLibX).

### Planning and how it evolved

The project started with a first version of the maze structure and the DFS
generation. In the final phase the remaining work was split into a 4-day
plan, with one Git branch per day:

1. Clean-up of the generator, robust parser and `MazeGenerator` class.
2. Pac-Man mode (braiding) without 3x3 open areas.
3. Reusable package (`pyproject.toml`, `.whl`), license and documentation.
4. Dead code removal, docstrings, README and final tests.

The generator part followed the plan. The visual part was delayed, because
part of the work stayed on one member's machine while they were unavailable,
so the display work was moved to an extra day at the end. On that day the
team fixed the MLX installation, connected the display to the
`MazeGenerator` and added the start screen, the instructions panel, the
interactions (`R`, `P`, `C`) and the coloured "42".

### What worked well and what could be improved

- **Worked well:** agreeing early on a simple interface between the two
  parts (`grid`, `entry`, `exit`, `solution_path`), so each member could work
  without waiting for the other; small commits and one branch per day.
- **Could be improved:** pushing work in progress more often, so the team
  always sees the real state of the project, and integrating the display
  earlier.

### Tools

Git and GitHub (branches and pull requests), `flake8`, `mypy`,
`docs/maze_analyzer.py`, and Claude Code (see below).

## Resources

- Graph theory (video): https://www.youtube.com/watch?v=7wnAcDsckns
- Maze generation algorithms: `docs/Maze_algorithms.txt`
- Python documentation: https://docs.python.org/3/
- Python packaging guide: https://packaging.python.org/
- PEP 257 (docstrings): https://peps.python.org/pep-0257/
- MiniLibX for Python (MLX 2.2), provided with the subject on the 42 intra
  (`display/mlx-2.2/`); its man pages are installed in `mlx/docs/`

### AI usage

AI (Claude Code) was used as a tutor and assistant:

- to read the subject and compare it with the current state of the project;
- to explain concepts (packaging, venv, git, licenses, BFS, braiding) and
  guide some implementations;
- to review our code and point out bugs;
- to write most docstrings;
- to help write this README.

Every part of this project was tested, implemented and is understood by the team.
