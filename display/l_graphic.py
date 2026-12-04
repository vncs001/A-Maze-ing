from mlx import Mlx
from typing import Any, Literal


class ml_graphic():
    def __init__(self, param: dict):
        self.height = param['height']
        self.width = param['width']
        self.rect_w = param['x_size']
        self.rect_h = param['y_size']
        self.address: Any
        self.size_line = 0
        self.bpp = 0
        self.x = 0
        self.y = 0
        self.endian: Literal["little", "big"] = "little"

    def colors(self, color: str) -> int:
        self.l_colors = {
           'red':     0xFFFF0000,
           'green':   0xFF00FF00,
           'blue':    0xFF0000FF,
           'yellow':  0xFFFFFF00,
           'cyan':    0xFF00FFFF,
           'magenta': 0xFFFF00FF,
           'orange':  0xFFFF8000,
           'purple':  0xFF8000FF,
           'pink':    0xFFFF69B4,
           'white':   0xFFFFFFFF
        }
        return self.l_colors[color]

    def draw_west(self, color: str) -> None:
        bpp = self.bpp // 8
        color_bytes = self.colors(color).to_bytes(bpp, byteorder=self.endian)
        offset = self.x * bpp
        for y in range(self.y, self.y + self.rect_h):
            start = (y * self.size_line) + offset
            self.address[start: start + bpp] = color_bytes

    def draw_east(self, color: str) -> None:
        bpp = self.bpp // 8
        color_bytes = self.colors(color).to_bytes(
            bpp,
            byteorder=self.endian
                )
        offset = (self.x + self.rect_w - 1) * bpp
        for y in range(self.y, self.y + self.rect_h):
            start = (y * self.size_line) + offset
            self.address[start: start + bpp] = color_bytes

    def draw_north(self,  color: str) -> None:
        bpp = self.bpp // 8
        color_bytes = self.colors(color).to_bytes(
            bpp,
            byteorder=self.endian
        )
        offset = self.y * self.size_line
        for x in range(self.x, self.x + self.rect_w + 1):
            start = offset + (x * bpp)
            self.address[start: start + bpp] = color_bytes

    def draw_south(self,  color: str) -> None:
        bpp = self.bpp // 8
        color_bytes = self.colors(color).to_bytes(
            bpp,
            byteorder=self.endian
         )
        offset = (self.y + self.rect_h - 1) * self.size_line
        for x in range(self.x, self.x + self.rect_w):
            start = offset + (x * bpp)
            self.address[start: start + bpp] = color_bytes

    def draw_rect(self, color: str) -> None:
        bpp = self.bpp // 8
        color_bytes = self.colors(color).to_bytes(bpp, byteorder=self.endian)

        for row in range(self.y, self.y + int(self.rect_w/2)):
            for col in range(self.x, self.x + int(self.rect_h/2)):
                offset = (row * self.size_line) + (col * bpp)
                self.address[offset: offset + bpp] = color_bytes

    """def array_matrix(self, matrix: str) -> list:
        array: list = []
        m_content: list
        with open(matrix, "r") as mt:
            m_content = mt.read().split('\n')
        for line in m_content:
            temp: list = []
            for index in range(len(line)):
                temp.append(int(line[index]))
            array.append(temp)
        return array

    def draw_42(self, mask: str):
        pass

    def drawpath(self, path_mask: str):
        pass

    def draw_maze(self, file: str):
        pass"""
    def get_maze(self, maze: str) -> str:
        res: str
        with open(maze, "r") as file:
            res = file.read()
        # Apenas a grade: para na linha vazia (antes de entry/exit/caminho)
        res = res.split("\n\n")[0]
        return res.replace("\n", "").replace(" ", "")

    def hexa_decoder(self, hexa: str) -> str:
        h_values = {
               "0": "0000", "1": "0001", "2": "0010", "3": "0011", "4": "0100",
               "5": "0101", "6": "0110", "7": "0111", "8": "1000", "9": "1001",
               "a": "1010", "b": "1011", "c": "1100", "d": "1101", "e": "1110",
               "f": "1111"
          }
        return h_values[hexa.lower()]

    def draw_path(self, cord: str, path: list[tuple[int, int]], color: str):
        initial_x = self.x
        initial_y = self.y
        temp: int = 0
        for col in range(self.height):
            #if (temp) == len(cord):
            #    break
            for row in range(self.width):
                self.x = row * self.rect_w
                self.y = col * self.rect_h
                if (row, col) in path:
                    self.draw_rect('red')
                    #self.draw_south(color)
                    #if (cord[temp] == 'S'):
                    #self.draw_west(color)
                    #if (cord[temp] == 'N'):
                    #self.draw_north(color)
                    #if (cord[temp] == 'E'):
                    #self.draw_east(color)
                    #if (cord[temp] == 'W'):
                    temp += 1
            
        self.x = initial_x
        self.y = initial_y

    def draw_maze(self, maze: str, color: str) -> None:
        width = self.width
        count = 0
        self.x = 0
        self.y = 0
        for i in range(self.height):
            for j in range(width):
                count = i * width + j
                if count >= len(maze):
                    return
                self.x = j * self.rect_w
                self.y = i * self.rect_h
                temp: str = self.hexa_decoder(maze[count])
                if (temp[2] == "1"):
                    self.draw_east(color)
                if (temp[1] == "1"):
                    self.draw_south(color)
                if (temp[0] == "1"):
                    self.draw_west(color)
                if (temp[3] == "1"):
                    self.draw_north(color)
        self.x = 0
        self.y = 0

    def run_program(self, cord: str, path: list[tuple[int, int]]) -> None:
        m = Mlx()
        mlx_ptr = m.mlx_init()
        window = m.mlx_new_window(
                mlx_ptr,
                self.width * self.rect_w,
                self.height * self.rect_h, "Amazing"
                )
        image = m.mlx_new_image(
            mlx_ptr, self.width * self.rect_w, self.height * self.rect_h)
        addr, bpp, size_line, endian = m.mlx_get_data_addr(image)
        self.address = memoryview(addr).cast('B')
        print("Tipo = ", type(addr))
        self.bpp = bpp
        self.size_line = size_line
        if (endian == 1):
            self.endian = "big"
        else:
            self.endian = "little"
        bpp = self.bpp // 8
        """Menu implementation"""
        """print("=== A-MAZE-ing ===")
        print("1. Re-generate a new maze")
        print("2. Show / Hide the shortest path")
        print("3. Rotate the wall colours")
        print("4. Quit")
        print(input("Choice? (1-4): _"))"""
        maze = self.get_maze("maze.txt")
        self.draw_maze(maze, 'blue')
        self.draw_path(cord, path, 'red')
        m.mlx_put_image_to_window(mlx_ptr, window, image, 0, 0)
        # m.mlx_key_hook(window, close_window, None)
        m.mlx_loop(mlx_ptr)
        m.mlx_destroy_window(mlx_ptr)


config = {
    'height': 20,
    'width': 25,
    'x_size': 29,
    'y_size': 29,
}


"""def close_window(keycode):
    if keycode == 65307:
        m.mlx_loop_exit(mlx_ptr)"""


"""----------------------------ZONA DE TESTES----------------------------"""
"""try:
    m = Mlx()
    mlx_ptr = m.mlx_init()
    window = m.mlx_new_window(
        mlx_ptr, config['width'], config['height'], "Amazing")

    image = m.mlx_new_image(mlx_ptr, config['width'], config['height'])
    addr, bpp, size_line, endian = m.mlx_get_data_addr(image)
    Por executar as funcoes North, East, West and East
    m.mlx_put_image_to_window(mlx_ptr, window, image, 0, 0)
    m.mlx_key_hook(window, close_window, None)
    m.mlx_loop(mlx_ptr)
    m.mlx_destroy_window(mlx_ptr)
except RuntimeError as e:
    print(e)"""

if __name__ == "__main__":
    ml = ml_graphic(config)

    # ls = ml.array_matrix('mask.txt')
    ml.run_program()
# for i in ls:
#    print(i)
"""print("Tipo de dado: ", type(0xFF0000))"""


"""
import pygame


class maze_graphics():
    def get_maze(self, maze: str) -> str:
        res: str
        with open(maze, "r") as file:
            res = file.read()
        return res.replace("\n", "").replace(" ", "")

    def hexa_decoder(self, hexa: str) -> str:
        h_values = {
           "0": "0000", "1": "0001", "2": "0010", "3": "0011", "4": "0100",
           "5": "0101", "6": "0110", "7": "0111", "8": "1000", "9": "1001",
           "a": "1010", "b": "1011", "c": "1100", "d": "1101", "e": "1110",
           "f": "1111"
        }
        return h_values[hexa]

    def draw_maze(self, maze: str, color: str) -> None:
        width = self.param["width"]
        count = 0
        x = 0
        y = 0
        cl = self.color(color)
        self.draw_retangles("green")
        for i in range(self.param["height"]):
            for j in range(width):
                count = i * width + j
                if count >= len(maze):
                    return
                x = j * self.rect_w
                y = i * self.rect_h
                temp: str = self.hexa_decoder(maze[count])
                if (temp[2] == "1"):
                    # East
                if (temp[1] == "1"):
                    # South
                if (temp[0] == "1"):
                    # West
                if (temp[3] == "1"):
                    # North



"""
