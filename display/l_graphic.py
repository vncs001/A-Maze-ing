from mlx import Mlx
from typing import Any, Literal

MENU_IMAGE = "display/images/MENU.png"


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
        self.started: bool = False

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

    def draw_path(
            self,
            cord: str,
            path: list[tuple[int, int]],
            color: str) -> None:
        initial_x = self.x
        initial_y = self.y
        temp: int = 0
        for col in range(self.height):
            # if (temp) == len(cord):
            #    break
            for row in range(self.width):
                self.x = row * self.rect_w
                self.y = col * self.rect_h
                if (row, col) in path:
                    self.draw_rect(color)
                    # if (cord[temp] == 'S'):
                    #     self.draw_south(color)
                    # if (cord[temp] == 'N'):
                    #     self.draw_west(color)
                    # if (cord[temp] == 'E'):
                    #     self.draw_north(color)
                    # if (cord[temp] == 'W'):
                    #     self.draw_east(color)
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

    def on_key(self, keycode: int, param: Any) -> None:
        if keycode == 65307:
            self.m.mlx_loop_exit(self.mlx_ptr)
        if keycode == 32 and not self.started:
            self.started = True
            self.m.mlx_clear_window(self.mlx_ptr, self.window)
            self.m.mlx_put_image_to_window(self.mlx_ptr, self.window,
                                           self.image, 0, 0)

    def on_close(self, param: Any) -> None:
        self.m.mlx_loop_exit(self.mlx_ptr)

    def scale_menu(self) -> None:
        win_w = self.width * self.rect_w
        win_h = self.height * self.rect_h
        scale = min(win_w / self.menu_w, win_h / self.menu_h)
        new_w = int(self.menu_w * scale)
        new_h = int(self.menu_h * scale)
        self.menu = self.m.mlx_new_image(self.mlx_ptr, new_w, new_h)
        dst_addr, _, dst_line, _ = self.m.mlx_get_data_addr(self.menu)
        for y in range(new_h):
            sy = int(y / scale)
            for x in range(new_w):
                sx = int(x / scale)
                src = sy * self.menu_line + sx * 4
                dst = y * dst_line + x * 4
                dst_addr[dst:dst + 4] = self.menu_addr[src:src + 4]
        self.menu_new_w = new_w
        self.menu_new_h = new_h

    def run_program(self, cord: str, path: list[tuple[int, int]]) -> None:
        self.m = Mlx()
        self.mlx_ptr = self.m.mlx_init()
        self.window = self.m.mlx_new_window(
                self.mlx_ptr,
                self.width * self.rect_w,
                self.height * self.rect_h, "Amazing"
                )
        self.image = self.m.mlx_new_image(
            self.mlx_ptr, self.width * self.rect_w, self.height * self.rect_h)
        addr, bpp, size_line, endian = self.m.mlx_get_data_addr(self.image)
        self.address = memoryview(addr).cast('B')
        # print("Tipo = ", type(addr))
        self.bpp = bpp
        self.size_line = size_line
        if (endian == 1):
            self.endian = "big"
        else:
            self.endian = "little"
        self.menu_src, self.menu_w, self.menu_h = self.m.mlx_png_file_to_image(
            self.mlx_ptr, MENU_IMAGE)
        if not self.menu_src:
            raise OSError(f"menu image not found: {MENU_IMAGE}")
        src_addr, _, self.menu_line, _ = self.m.mlx_get_data_addr(
            self.menu_src)
        self.menu_addr = src_addr
        self.scale_menu()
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
        x = (self.width * self.rect_w - self.menu_new_w) // 2
        y = (self.height * self.rect_h - self.menu_new_h) // 2
        self.m.mlx_put_image_to_window(self.mlx_ptr, self.window,
                                       self.menu, x, y)
        # self.m.mlx_put_image_to_window(self.mlx_ptr, self.window,
        #                                self.image, 0, 0)
        self.m.mlx_key_hook(self.window, self.on_key, None)
        self.m.mlx_hook(self.window, 33, 0, self.on_close, None)
        self.m.mlx_loop(self.mlx_ptr)
        self.m.mlx_destroy_window(self.mlx_ptr, self.window)
