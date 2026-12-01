"""MazeGenerator: ponto de entrada publico do pacote mazegen."""
import random
from typing import Optional

from mazegen.bfs import bfs
from mazegen.dfs import dfs
from mazegen.maze import Matrix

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
    """Gera um labirinto e calcula o menor caminho entre entrada e saida.

    Usa por dentro as pecas ja existentes do pacote: ``Matrix`` (grade e
    padrao 42), ``dfs`` (geracao) e ``bfs`` (solucao).

    Example:
        >>> gen = MazeGenerator(20, 15, (0, 0), (19, 14), seed=42)
        >>> gen.generate()
        >>> gen.grid[0][0]       # paredes da celula (0, 0) como inteiro
        >>> gen.solution         # ex.: "EESSWS..."

    Attributes:
        width: Numero de colunas.
        height: Numero de linhas.
        entry: Coordenada (x, y) da entrada.
        exit: Coordenada (x, y) da saida.
        perfect: True para labirinto perfeito (caminho unico).
        seed: Seed usada na geracao (None = aleatoria).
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
        """Guarda os parametros e valida o que nao depende da grade.

        Args:
            width: Numero de colunas (> 0).
            height: Numero de linhas (> 0).
            entry: Coordenada (x, y) da entrada.
            exit: Coordenada (x, y) da saida.
            perfect: True para labirinto perfeito.
            seed: Inteiro para reproduzir o mesmo labirinto.

        Raises:
            ValueError: Se tamanho, entrada ou saida forem invalidos.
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
        """Garante que a coordenada esta dentro da grade.

        Args:
            cord: Coordenada (x, y).
            name: Nome usado na mensagem de erro.

        Raises:
            ValueError: Se a coordenada estiver fora da grade.
        """
        x, y = cord
        if not (0 <= x < self.width and 0 <= y < self.height):
            raise ValueError(f"{name} {cord} is outside the maze")

    def generate(self) -> None:
        """Gera um novo labirinto e calcula a solucao.

        Pode ser chamado de novo para gerar outro labirinto (com a mesma
        seed o resultado e o mesmo).

        Raises:
            ValueError: Se ENTRY ou EXIT cairem no padrao 42.
            NotImplementedError: Se ``perfect`` for False (ainda nao feito).
        """
        if not self.perfect:
            raise NotImplementedError("PERFECT=False is not implemented yet")

        matrix = Matrix(self.width, self.height)
        matrix.build()
        for cord, name in ((self.entry, "ENTRY"), (self.exit, "EXIT")):
            x, y = cord
            if not matrix._cells[y][x].valid:
                raise ValueError(f"{name} {cord} is inside the 42 pattern")

        if self.seed is not None:
            random.seed(self.seed)
        dfs(self.entry, matrix)

        self._matrix = matrix
        self._path = bfs(self.entry, self.exit, matrix)

    def _require_matrix(self) -> Matrix:
        """Devolve a grade gerada.

        Returns:
            A ``Matrix`` gerada.

        Raises:
            RuntimeError: Se ``generate()`` ainda nao foi chamado.
        """
        if self._matrix is None:
            raise RuntimeError("Call generate() first")
        return self._matrix

    @property
    def grid(self) -> list[list[int]]:
        """Paredes de cada celula, ``grid[y][x]``.

        Cada valor soma os bits das paredes fechadas: NORTH=1, EAST=2,
        SOUTH=4, WEST=8 (ex.: 15 = celula toda fechada).
        """
        matrix = self._require_matrix()
        return [
            [int(matrix.code_wall(cell._wall), 16) for cell in row]
            for row in matrix._cells
        ]

    @property
    def solution_path(self) -> list[tuple[int, int]]:
        """Menor caminho como lista de coordenadas (x, y), entrada a saida."""
        self._require_matrix()
        return list(self._path)

    @property
    def solution(self) -> str:
        """Menor caminho como letras N, E, S, W (ex.: ``"EESSW"``)."""
        self._require_matrix()
        letters: list[str] = []
        for (x1, y1), (x2, y2) in zip(self._path, self._path[1:]):
            letters.append(_STEP_LETTER[(x2 - x1, y2 - y1)])
        return "".join(letters)

    def to_text(self) -> str:
        """Monta o conteudo do arquivo de saida pedido pelo subject.

        Returns:
            Linhas em hex, linha vazia, entrada, saida e solucao.
        """
        lines = ["".join(f"{value:X}" for value in row) for row in self.grid]
        lines.append("")
        lines.append(f"{self.entry[0]},{self.entry[1]}")
        lines.append(f"{self.exit[0]},{self.exit[1]}")
        lines.append(self.solution)
        return "\n".join(lines) + "\n"

    def save(self, file: str) -> None:
        """Grava o labirinto no formato do subject.

        Args:
            file: Caminho do arquivo de saida.
        """
        with open(file, "w") as fl:
            fl.write(self.to_text())
