import random
import tkinter as tk

COLS = 10
ROWS = 20
CELL = 30
PANEL = 190

SHAPES = {
    "I": [(0, 1), (1, 1), (2, 1), (3, 1)],
    "O": [(1, 0), (2, 0), (1, 1), (2, 1)],
    "T": [(1, 0), (0, 1), (1, 1), (2, 1)],
    "S": [(1, 0), (2, 0), (0, 1), (1, 1)],
    "Z": [(0, 0), (1, 0), (1, 1), (2, 1)],
    "J": [(0, 0), (0, 1), (1, 1), (2, 1)],
    "L": [(2, 0), (0, 1), (1, 1), (2, 1)],
}
COLORS = {
    "I": "#26c6da",
    "O": "#fdd835",
    "T": "#ab47bc",
    "S": "#66bb6a",
    "Z": "#ef5350",
    "J": "#42a5f5",
    "L": "#ffa726",
}
LINE_POINTS = {0: 0, 1: 100, 2: 300, 3: 500, 4: 800}

LEFT_KEYS = {"Left", "a", "A", "Cyrillic_ef", "Cyrillic_EF"}
RIGHT_KEYS = {"Right", "d", "D", "Cyrillic_ve", "Cyrillic_VE"}
ROTATE_KEYS = {"Up", "w", "W", "Cyrillic_tse", "Cyrillic_TSE"}
DOWN_KEYS = {"Down", "s", "S", "Cyrillic_yeru", "Cyrillic_YERU"}
PAUSE_KEYS = {"p", "P", "Cyrillic_ze", "Cyrillic_ZE"}
RESTART_KEYS = {"r", "R", "Cyrillic_ka", "Cyrillic_KA"}


def rotate(cells):
    rotated = [(-y, x) for x, y in cells]
    min_x = min(x for x, _ in rotated)
    min_y = min(y for _, y in rotated)
    return [(x - min_x, y - min_y) for x, y in rotated]


class Tetris:
    def __init__(self, root):
        self.root = root
        root.title("Падение блоков")
        root.resizable(False, False)
        self.canvas = tk.Canvas(
            root, width=COLS * CELL + PANEL, height=ROWS * CELL, bg="#101018", highlightthickness=0
        )
        self.canvas.pack()
        root.bind("<Key>", self.on_key)
        self.after_id = None
        self.new_game()

    def new_game(self):
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
        self.board = [[None] * COLS for _ in range(ROWS)]
        self.score = 0
        self.lines = 0
        self.level = 1
        self.over = False
        self.paused = False
        self.bag = []
        self.next_kind = self.take_kind()
        self.spawn()
        self.draw()
        self.schedule()

    def take_kind(self):
        if not self.bag:
            self.bag = list(SHAPES)
            random.shuffle(self.bag)
        return self.bag.pop()

    def spawn(self):
        self.kind = self.next_kind
        self.next_kind = self.take_kind()
        self.cells = list(SHAPES[self.kind])
        self.px = COLS // 2 - 2
        self.py = 0
        if not self.fits(self.cells, self.px, self.py):
            self.over = True

    def fits(self, cells, px, py):
        for x, y in cells:
            nx = px + x
            ny = py + y
            if nx < 0 or nx >= COLS or ny >= ROWS:
                return False
            if ny >= 0 and self.board[ny][nx] is not None:
                return False
        return True

    def delay(self):
        return max(80, 600 - (self.level - 1) * 50)

    def schedule(self):
        self.after_id = self.root.after(self.delay(), self.tick)

    def tick(self):
        if not self.over and not self.paused:
            self.step_down()
        self.draw()
        self.schedule()

    def step_down(self):
        if self.fits(self.cells, self.px, self.py + 1):
            self.py += 1
            return True
        self.lock()
        return False

    def lock(self):
        for x, y in self.cells:
            gx = self.px + x
            gy = self.py + y
            if 0 <= gy < ROWS:
                self.board[gy][gx] = self.kind
        self.clear_lines()
        self.spawn()

    def clear_lines(self):
        kept = [row for row in self.board if any(cell is None for cell in row)]
        cleared = ROWS - len(kept)
        if cleared:
            self.board = [[None] * COLS for _ in range(cleared)] + kept
            self.score += LINE_POINTS[cleared] * self.level
            self.lines += cleared
            self.level = self.lines // 10 + 1

    def try_rotate(self):
        rotated = rotate(self.cells)
        for shift in (0, -1, 1, -2, 2):
            if self.fits(rotated, self.px + shift, self.py):
                self.cells = rotated
                self.px += shift
                return

    def hard_drop(self):
        distance = 0
        while self.fits(self.cells, self.px, self.py + 1):
            self.py += 1
            distance += 1
        self.score += 2 * distance
        self.lock()

    def ghost_y(self):
        gy = self.py
        while self.fits(self.cells, self.px, gy + 1):
            gy += 1
        return gy

    def on_key(self, event):
        key = event.keysym
        if key in RESTART_KEYS:
            self.new_game()
            return
        if key in PAUSE_KEYS and not self.over:
            self.paused = not self.paused
            self.draw()
            return
        if self.over or self.paused:
            return
        if key in LEFT_KEYS and self.fits(self.cells, self.px - 1, self.py):
            self.px -= 1
        elif key in RIGHT_KEYS and self.fits(self.cells, self.px + 1, self.py):
            self.px += 1
        elif key in ROTATE_KEYS:
            self.try_rotate()
        elif key in DOWN_KEYS:
            if self.step_down():
                self.score += 1
        elif key == "space":
            self.hard_drop()
        self.draw()

    def draw_cell(self, gx, gy, color, ox=0, oy=0, size=CELL, hollow=False):
        x1 = ox + gx * size
        y1 = oy + gy * size
        if hollow:
            self.canvas.create_rectangle(
                x1 + 2, y1 + 2, x1 + size - 2, y1 + size - 2, outline=color, width=2
            )
        else:
            self.canvas.create_rectangle(
                x1 + 1, y1 + 1, x1 + size - 1, y1 + size - 1, fill=color, outline="#1a1a26"
            )

    def draw(self):
        c = self.canvas
        c.delete("all")
        for gx in range(COLS + 1):
            c.create_line(gx * CELL, 0, gx * CELL, ROWS * CELL, fill="#1b1b2a")
        for gy in range(ROWS + 1):
            c.create_line(0, gy * CELL, COLS * CELL, gy * CELL, fill="#1b1b2a")
        for gy in range(ROWS):
            for gx in range(COLS):
                kind = self.board[gy][gx]
                if kind is not None:
                    self.draw_cell(gx, gy, COLORS[kind])
        if not self.over:
            ghost = self.ghost_y()
            for x, y in self.cells:
                self.draw_cell(self.px + x, ghost + y, COLORS[self.kind], hollow=True)
            for x, y in self.cells:
                if self.py + y >= 0:
                    self.draw_cell(self.px + x, self.py + y, COLORS[self.kind])
        left = COLS * CELL + 20
        c.create_text(left, 24, text="СЛЕДУЮЩАЯ", anchor="w", fill="#9aa0b5", font=("Arial", 11, "bold"))
        for x, y in SHAPES[self.next_kind]:
            self.draw_cell(x, y, COLORS[self.next_kind], ox=left, oy=44, size=24)
        c.create_text(left, 190, text=f"Очки: {self.score}", anchor="w", fill="white", font=("Arial", 14, "bold"))
        c.create_text(left, 225, text=f"Линии: {self.lines}", anchor="w", fill="white", font=("Arial", 13))
        c.create_text(left, 255, text=f"Уровень: {self.level}", anchor="w", fill="white", font=("Arial", 13))
        help_text = "← →  движение\n↑  поворот\n↓  ускорить\nПробел  сбросить\nP  пауза\nR  заново"
        c.create_text(left, 300, text=help_text, anchor="nw", fill="#9aa0b5", font=("Arial", 11))
        if self.over:
            self.draw_overlay("ИГРА ОКОНЧЕНА", "R — начать заново")
        elif self.paused:
            self.draw_overlay("ПАУЗА", "P — продолжить")

    def draw_overlay(self, title, subtitle):
        cx = COLS * CELL / 2
        cy = ROWS * CELL / 2
        self.canvas.create_rectangle(cx - 130, cy - 50, cx + 130, cy + 50, fill="#000000", outline="#9aa0b5")
        self.canvas.create_text(cx, cy - 12, text=title, fill="white", font=("Arial", 16, "bold"))
        self.canvas.create_text(cx, cy + 18, text=subtitle, fill="#9aa0b5", font=("Arial", 11))


def main():
    root = tk.Tk()
    Tetris(root)
    root.mainloop()


if __name__ == "__main__":
    main()
