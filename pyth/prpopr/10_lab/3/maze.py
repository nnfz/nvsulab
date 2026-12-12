import random
import sys
import tkinter as tk
from collections import deque

sys.setrecursionlimit(10000)

CELL = 28
MARGIN = 20
DIRS = {"N": (0, -1), "S": (0, 1), "W": (-1, 0), "E": (1, 0)}
OPPOSITE = {"N": "S", "S": "N", "W": "E", "E": "W"}

KEYMAP = {
    "Up": "N", "Down": "S", "Left": "W", "Right": "E",
    "w": "N", "s": "S", "a": "W", "d": "E",
    "W": "N", "S": "S", "A": "W", "D": "E",
    "Cyrillic_tse": "N", "Cyrillic_yeru": "S", "Cyrillic_ef": "W", "Cyrillic_ve": "E",
}
SOLVE_KEYS = {"h", "H", "Cyrillic_er", "Cyrillic_ER"}
NEW_KEYS = {"n", "N", "Cyrillic_te", "Cyrillic_TE"}
AUTO_KEYS = {"space"}


class Maze:
    def __init__(self, cols, rows):
        self.cols = cols
        self.rows = rows
        self.walls = [[set(DIRS) for _ in range(cols)] for _ in range(rows)]
        self.generate()

    def inside(self, x, y):
        return 0 <= x < self.cols and 0 <= y < self.rows

    def generate(self):
        visited = [[False] * self.cols for _ in range(self.rows)]
        sx = random.randrange(self.cols)
        sy = random.randrange(self.rows)
        visited[sy][sx] = True
        stack = [(sx, sy)]
        while stack:
            x, y = stack[-1]
            options = []
            for d, (dx, dy) in DIRS.items():
                nx = x + dx
                ny = y + dy
                if self.inside(nx, ny) and not visited[ny][nx]:
                    options.append((d, nx, ny))
            if not options:
                stack.pop()
                continue
            d, nx, ny = random.choice(options)
            self.walls[y][x].discard(d)
            self.walls[ny][nx].discard(OPPOSITE[d])
            visited[ny][nx] = True
            stack.append((nx, ny))
        extra = (self.cols * self.rows) // 25
        for _ in range(extra):
            x = random.randrange(self.cols)
            y = random.randrange(self.rows)
            d = random.choice(list(DIRS))
            dx, dy = DIRS[d]
            if self.inside(x + dx, y + dy):
                self.walls[y][x].discard(d)
                self.walls[y + dy][x + dx].discard(OPPOSITE[d])

    def neighbors(self, x, y):
        for d, (dx, dy) in DIRS.items():
            if d not in self.walls[y][x]:
                yield x + dx, y + dy

    def solve(self, start, goal):
        queue = deque([start])
        parent = {start: None}
        while queue:
            cur = queue.popleft()
            if cur == goal:
                break
            for nxt in self.neighbors(*cur):
                if nxt not in parent:
                    parent[nxt] = cur
                    queue.append(nxt)
        if goal not in parent:
            return []
        path = []
        node = goal
        while node is not None:
            path.append(node)
            node = parent[node]
        path.reverse()
        return path


class MazeGame:
    def __init__(self, root):
        self.root = root
        root.title("Лабиринт")
        root.resizable(False, False)
        self.size_var = tk.IntVar(value=2)
        top = tk.Frame(root)
        top.pack(fill="x", padx=8, pady=6)
        tk.Label(top, text="Размер:").pack(side="left")
        for value, label in ((1, "Малый"), (2, "Средний"), (3, "Большой")):
            tk.Radiobutton(top, text=label, variable=self.size_var, value=value, command=self.new_game).pack(side="left")
        tk.Button(top, text="Новый (N)", command=self.new_game).pack(side="left", padx=6)
        tk.Button(top, text="Подсказка (H)", command=self.toggle_hint).pack(side="left", padx=6)
        tk.Button(top, text="Авто-прохождение (Пробел)", command=self.toggle_auto).pack(side="left", padx=6)
        self.canvas = tk.Canvas(root, bg="#fafafa", highlightthickness=0)
        self.canvas.pack(padx=8, pady=(0, 8))
        self.status = tk.Label(root, text="", anchor="w")
        self.status.pack(fill="x", padx=8, pady=(0, 6))
        root.bind("<Key>", self.on_key)
        self.auto_id = None
        self.new_game()

    def new_game(self):
        if self.auto_id is not None:
            self.root.after_cancel(self.auto_id)
            self.auto_id = None
        cols, rows = {1: (16, 11), 2: (26, 17), 3: (36, 23)}[self.size_var.get()]
        self.maze = Maze(cols, rows)
        self.start = (0, 0)
        self.goal = (cols - 1, rows - 1)
        self.pos = self.start
        self.trail = [self.start]
        self.moves = 0
        self.hint = False
        self.auto = False
        self.won = False
        self.canvas.config(width=cols * CELL + 2 * MARGIN, height=rows * CELL + 2 * MARGIN)
        self.shortest = len(self.maze.solve(self.start, self.goal)) - 1
        self.draw()

    def toggle_hint(self):
        self.hint = not self.hint
        self.draw()

    def toggle_auto(self):
        if self.won:
            return
        self.auto = not self.auto
        if self.auto:
            self.hint = True
            self.auto_step()
        elif self.auto_id is not None:
            self.root.after_cancel(self.auto_id)
            self.auto_id = None
        self.draw()

    def auto_step(self):
        if not self.auto or self.won:
            return
        path = self.maze.solve(self.pos, self.goal)
        if len(path) > 1:
            self.move_to(path[1])
        self.auto_id = self.root.after(60, self.auto_step)

    def move_to(self, cell):
        self.pos = cell
        self.moves += 1
        self.trail.append(cell)
        if cell == self.goal:
            self.won = True
            self.auto = False
        self.draw()

    def on_key(self, event):
        key = event.keysym
        if key in NEW_KEYS:
            self.new_game()
        elif key in SOLVE_KEYS:
            self.toggle_hint()
        elif key in AUTO_KEYS:
            self.toggle_auto()
        elif key in KEYMAP and not self.won and not self.auto:
            d = KEYMAP[key]
            if d not in self.maze.walls[self.pos[1]][self.pos[0]]:
                dx, dy = DIRS[d]
                self.move_to((self.pos[0] + dx, self.pos[1] + dy))

    def cell_box(self, x, y, inset=0):
        x1 = MARGIN + x * CELL + inset
        y1 = MARGIN + y * CELL + inset
        return x1, y1, x1 + CELL - 2 * inset, y1 + CELL - 2 * inset

    def center(self, cell):
        x1, y1, x2, y2 = self.cell_box(*cell)
        return (x1 + x2) / 2, (y1 + y2) / 2

    def draw(self):
        c = self.canvas
        c.delete("all")
        sx1, sy1, sx2, sy2 = self.cell_box(*self.start, inset=3)
        c.create_rectangle(sx1, sy1, sx2, sy2, fill="#c8e6c9", outline="")
        gx1, gy1, gx2, gy2 = self.cell_box(*self.goal, inset=3)
        c.create_rectangle(gx1, gy1, gx2, gy2, fill="#ffcdd2", outline="")
        if len(self.trail) > 1:
            flat = []
            for cell in self.trail:
                flat.extend(self.center(cell))
            c.create_line(*flat, fill="#90caf9", width=4, capstyle="round", joinstyle="round")
        if self.hint and not self.won:
            path = self.maze.solve(self.pos, self.goal)
            if len(path) > 1:
                flat = []
                for cell in path:
                    flat.extend(self.center(cell))
                c.create_line(*flat, fill="#ffb300", width=3, dash=(6, 4), capstyle="round")
        for y in range(self.maze.rows):
            for x in range(self.maze.cols):
                x1, y1, x2, y2 = self.cell_box(x, y)
                walls = self.maze.walls[y][x]
                if "N" in walls:
                    c.create_line(x1, y1, x2, y1, width=2, fill="#263238", capstyle="round")
                if "W" in walls:
                    c.create_line(x1, y1, x1, y2, width=2, fill="#263238", capstyle="round")
                if x == self.maze.cols - 1 and "E" in walls:
                    c.create_line(x2, y1, x2, y2, width=2, fill="#263238", capstyle="round")
                if y == self.maze.rows - 1 and "S" in walls:
                    c.create_line(x1, y2, x2, y2, width=2, fill="#263238", capstyle="round")
        px, py = self.center(self.pos)
        r = CELL * 0.3
        c.create_oval(px - r, py - r, px + r, py + r, fill="#1976d2", outline="#0d47a1", width=2)
        fx, fy = self.center(self.goal)
        c.create_text(fx, fy, text="★", fill="#c62828", font=("Arial", int(CELL * 0.6)))
        if self.won:
            extra = self.moves - self.shortest
            text = f"Выход найден! Ходов: {self.moves}, кратчайший путь: {self.shortest}"
            if extra == 0:
                text += " — идеально!"
            self.status.config(text=text + "   (N — новый лабиринт)", fg="#2e7d32")
        else:
            mode = "авто-прохождение" if self.auto else "ручное управление"
            self.status.config(
                text=f"Ходов: {self.moves}   Режим: {mode}   Стрелки/WASD — идти, H — подсказка (BFS), Пробел — авто",
                fg="#37474f",
            )


def main():
    root = tk.Tk()
    MazeGame(root)
    root.mainloop()


if __name__ == "__main__":
    main()
