"""Estruturas do labirinto: paredes (Wall), celulas (Cell) e grade (Matrix)."""
import sys

PATTERN_42 = [
                "#...###",
                "#.....#",
                "###.###",
                "..#.#..",
                "..#.###",
            ]


# Parede e uma fronteira entre cellOne e cellTwo, podendo estar de pe ou nao
class Wall():
    """Parede entre duas celulas vizinhas, usada no desenho (print_matrix).

    Attributes:
        _cellOne: Coordenada da primeira celula.
        _cellTwo: Coordenada da segunda celula.
        _up: True se a parede esta de pe.
        _rep: Texto usado para desenhar a parede (vermelho se de pe).
    """
    def __init__(
            self,
            cellOne: tuple[int, int],
            cellTwo: tuple[int, int],
            rep: str = " "
    ) -> None:
        """Cria uma parede fechada entre as duas celulas.

        Args:
            cellOne: Coordenada (x, y) da primeira celula.
            cellTwo: Coordenada (x, y) da segunda celula.
            rep: Texto usado para desenhar a parede.
        """
        self._cellOne: tuple[int, int] = cellOne
        self._cellTwo: tuple[int, int] = cellTwo
        self._up: bool = True
        self._original_rep = rep
        self._rep: str = f"\033[91m{rep}\033[0m"

    def break_wall(self) -> None:
        """Derruba a parede e tira a cor do desenho."""
        self._up = False
        self._rep = self._original_rep

    def regenerate(self) -> None:
        """Levanta a parede de novo e volta a pintar o desenho."""
        self._up = True
        self._rep = f"\033[91m{self._original_rep}\033[0m"


class Cell():
    """Uma celula do labirinto, com suas 4 paredes.

    Attributes:
        _cord: Coordenada (x, y) da celula.
        _visited: True se ja foi visitada pelo DFS.
        _valid: False se a celula faz parte do padrao 42.
        _neighbors: Coordenada do vizinho em cada direcao.
        _wall: Estado de cada parede (True = fechada, False = aberta).
    """
    def __init__(self, x: int, y: int) -> None:
        """Cria uma celula com as 4 paredes fechadas.

        Args:
            x: Coluna da celula.
            y: Linha da celula.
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
        """True se a celula ja foi visitada ou faz parte do 42."""
        if not self._valid:
            return True
        return self._visited

    @property
    def valid(self) -> bool:
        """True se a celula nao faz parte do padrao 42."""
        return self._valid

    def has_wall(self, direction: str) -> bool:
        """Diz se a parede da direcao esta fechada.

        Args:
            direction: "North", "East", "South" ou "West".

        Returns:
            True se a parede esta fechada.
        """
        return self._wall[direction]

    def break_wall(self, cordenate: str) -> None:
        """Abre a parede da direcao (so do lado desta celula).

        Args:
            cordenate: "North", "East", "South" ou "West".
        """
        self._wall[cordenate] = False

    def visit(self) -> None:
        """Marca a celula como visitada."""
        self._visited = True

    def invalid(self) -> None:
        """Marca a celula como parte do 42 (fechada e fora do labirinto)."""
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
    """Grade de celulas do labirinto.

    Attributes:
        _width: Numero de colunas.
        _height: Numero de linhas.
        _cells: Celulas, acessadas como _cells[y][x].
        _x_walls: Paredes verticais (entre colunas), para o desenho.
        _y_walls: Paredes horizontais (entre linhas), para o desenho.
    """
    def __init__(
            self,
            width: int,  # x
            height: int  # y
    ) -> None:
        """Cria uma grade vazia; chame build() para preenche-la.

        Args:
            width: Numero de colunas (x).
            height: Numero de linhas (y).
        """
        self._width: int = width
        self._height: int = height
        self._cells: list[list[Cell]] = []
        self._x_walls: list[list[Wall]] = []
        self._y_walls: list[list[Wall]] = []

    @property
    def size(self) -> tuple[int, int]:
        """Tamanho da grade como (largura, altura)."""
        return self._width, self._height

    def _draw_42(self) -> None:
        """Marca as celulas do padrao 42, centralizado na grade.

        Se a grade for pequena demais (menos de 10x7), avisa no stderr e
        nao desenha o padrao.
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
        """Cria todas as celulas da grade, linha por linha."""
        for y in range(self._height):
            row = []
            for x in range(self._width):
                row.append(Cell(x, y))
            self._cells.append(row)

    def frontier_walls(self) -> None:
        """Cria as paredes de desenho entre celulas vizinhas."""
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
        """Monta a grade completa: celulas, paredes e padrao 42."""
        self.populate_cells()
        self.frontier_walls()
        self._draw_42()

    def print_matrix(self) -> None:
        """Imprime a grade no terminal (usado para debug)."""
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
        """Converte as paredes de uma celula em um digito hexadecimal.

        Cada parede fechada soma um bit: N=1, E=2, S=4, W=8.

        Args:
            wall: Estado das paredes da celula (True = fechada).

        Returns:
            Um caractere de "0" a "f".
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
        """Derruba a parede de desenho entre a celula e o vizinho.

        Args:
            cellOne: Celula de origem.
            direction: "North", "East", "South" ou "West".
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
