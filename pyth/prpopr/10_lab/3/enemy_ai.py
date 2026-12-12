import math
import random
import time
import tkinter as tk
from collections import deque

CELL = 32
COLS = 25
ROWS = 17
W = COLS * CELL
H = ROWS * CELL
PLAYER_SPEED = 150.0
PATROL_SPEED = 80.0
CHASE_SPEED = 135.0
SEARCH_SPEED = 100.0
VISION_RANGE = 6.0 * CELL
VISION_HALF_ANGLE = math.radians(55)
HEARING_RANGE = 2.2 * CELL
LOSE_SIGHT_TIME = 3.0
CATCH_DISTANCE = 20.0

MAP = [
    "#########################",
    "#.......#.......#.......#",
    "#.......#.......#.......#",
    "#...##..........#...##..#",
    "#...##..###.###.....##..#",
    "#.......#.......#.......#",
    "#.......#.......#.......#",
    "####.####.......####.####",
    "#.......................#",
    "#.......................#",
    "####.####.......####.####",
    "#.......#.......#.......#",
    "#..##...#..###..#...##..#",
    "#..##.......#.......##..#",
    "#.......#...#...#.......#",
    "#.......#.......#.......#",
    "#########################",
]

PATROL_POINTS = [(2, 2), (13, 2), (21, 2), (21, 8), (21, 14), (13, 14), (2, 14), (2, 8)]

KEYS = {
    "Left": (-1, 0), "Right": (1, 0), "Up": (0, -1), "Down": (0, 1),
    "a": (-1, 0), "d": (1, 0), "w": (0, -1), "s": (0, 1),
    "A": (-1, 0), "D": (1, 0), "W": (0, -1), "S": (0, 1),
    "Cyrillic_ef": (-1, 0), "Cyrillic_ve": (1, 0), "Cyrillic_tse": (0, -1), "Cyrillic_yeru": (0, 1),
}
RESTART_KEYS = {"r", "R", "Cyrillic_ka", "Cyrillic_KA"}

STATE_COLORS = {"PATROL": "#43a047", "CHASE": "#e53935", "SEARCH": "#fb8c00"}
STATE_NAMES = {"PATROL": "патруль", "CHASE": "преследование", "SEARCH": "поиск"}


def is_wall(gx, gy):
    return not (0 <= gx < COLS and 0 <= gy < ROWS) or MAP[gy][gx] == "#"


def to_grid(x, y):
    return int(x // CELL), int(y // CELL)


def cell_center(gx, gy):
    return gx * CELL + CELL / 2, gy * CELL + CELL / 2


def circle_hits_wall(x, y, r):
    for gy in range(int((y - r) // CELL), int((y + r) // CELL) + 1):
        for gx in range(int((x - r) // CELL), int((x + r) // CELL) + 1):
            if is_wall(gx, gy):
                left = gx * CELL
                top = gy * CELL
                nx = min(max(x, left), left + CELL)
                ny = min(max(y, top), top + CELL)
                if (x - nx) ** 2 + (y - ny) ** 2 < r * r:
                    return True
    return False


def line_of_sight(x1, y1, x2, y2):
    distance = math.hypot(x2 - x1, y2 - y1)
    steps = max(1, int(distance / 6))
    for i in range(1, steps):
        t = i / steps
        gx, gy = to_grid(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t)
        if is_wall(gx, gy):
            return False
    return True


def find_path(start, goal):
    if start == goal:
        return [start]
    queue = deque([start])
    parent = {start: None}
    while queue:
        cur = queue.popleft()
        if cur == goal:
            break
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nxt = (cur[0] + dx, cur[1] + dy)
            if nxt not in parent and not is_wall(*nxt):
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


def random_open_cell_near(center, radius):
    options = []
    for gy in range(center[1] - radius, center[1] + radius + 1):
        for gx in range(center[0] - radius, center[0] + radius + 1):
            if not is_wall(gx, gy):
                options.append((gx, gy))
    return random.choice(options)


class Enemy:
    def __init__(self):
        self.x, self.y = cell_center(*PATROL_POINTS[0])
        self.angle = 0.0
        self.state = "PATROL"
        self.patrol_index = 0
        self.path = []
        self.target = None
        self.last_seen = None
        self.lost_timer = 0.0
        self.search_timer = 0.0
        self.repath_timer = 0.0
        self.alert = 0.0

    def can_see(self, px, py):
        dx = px - self.x
        dy = py - self.y
        distance = math.hypot(dx, dy)
        if distance > VISION_RANGE:
            return False
        if distance < HEARING_RANGE and line_of_sight(self.x, self.y, px, py):
            return True
        diff = (math.atan2(dy, dx) - self.angle + math.pi) % (2 * math.pi) - math.pi
        if abs(diff) > VISION_HALF_ANGLE:
            return False
        return line_of_sight(self.x, self.y, px, py)

    def plan_to(self, goal):
        self.path = find_path(to_grid(self.x, self.y), goal)[1:]

    def follow_path(self, speed, dt):
        if not self.path:
            return True
        tx, ty = cell_center(*self.path[0])
        dx = tx - self.x
        dy = ty - self.y
        distance = math.hypot(dx, dy)
        step = speed * dt
        self.angle = self.turn_towards(math.atan2(dy, dx), dt)
        if distance <= step:
            self.x, self.y = tx, ty
            self.path.pop(0)
        else:
            self.x += dx / distance * step
            self.y += dy / distance * step
        return not self.path

    def turn_towards(self, target, dt):
        diff = (target - self.angle + math.pi) % (2 * math.pi) - math.pi
        limit = 7.0 * dt
        return self.angle + max(-limit, min(limit, diff))

    def update(self, px, py, dt):
        sees = self.can_see(px, py)
        if sees:
            self.last_seen = to_grid(px, py)
            self.lost_timer = LOSE_SIGHT_TIME
            if self.state != "CHASE":
                self.state = "CHASE"
                self.alert = 0.6
            self.repath_timer = 0.0
        elif self.state == "CHASE":
            self.lost_timer -= dt
            if self.lost_timer <= 0:
                self.state = "SEARCH"
                self.search_timer = 4.0
                self.plan_to(self.last_seen)
        if self.alert > 0:
            self.alert -= dt
        if self.state == "CHASE":
            self.repath_timer -= dt
            if self.repath_timer <= 0:
                self.repath_timer = 0.25
                goal = to_grid(px, py) if sees else self.last_seen
                self.plan_to(goal)
            if sees and line_of_sight(self.x, self.y, px, py) and math.hypot(px - self.x, py - self.y) < CELL * 2:
                dx = px - self.x
                dy = py - self.y
                distance = math.hypot(dx, dy)
                self.angle = self.turn_towards(math.atan2(dy, dx), dt)
                step = CHASE_SPEED * dt
                nx = self.x + dx / distance * step
                ny = self.y + dy / distance * step
                if not circle_hits_wall(nx, ny, 9):
                    self.x, self.y = nx, ny
            else:
                self.follow_path(CHASE_SPEED, dt)
        elif self.state == "SEARCH":
            arrived = self.follow_path(SEARCH_SPEED, dt)
            if arrived:
                self.search_timer -= dt
                self.angle += 2.2 * dt
                if self.search_timer <= 0:
                    self.state = "PATROL"
                    self.path = []
                elif self.search_timer % 1.2 < dt:
                    self.plan_to(random_open_cell_near(to_grid(self.x, self.y), 3))
        else:
            if not self.path:
                self.patrol_index = (self.patrol_index + 1) % len(PATROL_POINTS)
                self.plan_to(PATROL_POINTS[self.patrol_index])
                if not self.path:
                    return
            self.follow_path(PATROL_SPEED, dt)


class Game:
    def __init__(self, root):
        self.root = root
        root.title("Интеллект врага: патруль и преследование")
        root.resizable(False, False)
        self.canvas = tk.Canvas(root, width=W, height=H, bg="#14161c", highlightthickness=0)
        self.canvas.pack()
        self.keys = set()
        self.release_jobs = {}
        root.bind("<KeyPress>", self.key_down)
        root.bind("<KeyRelease>", self.key_up)
        self.show_path = True
        self.reset()
        self.last = time.monotonic()
        self.loop()

    def key_down(self, event):
        key = event.keysym
        if key in RESTART_KEYS:
            self.reset()
            return
        if key in ("p", "P", "Cyrillic_ze", "Cyrillic_ZE"):
            self.show_path = not self.show_path
            return
        job = self.release_jobs.pop(key, None)
        if job is not None:
            self.root.after_cancel(job)
        self.keys.add(key)

    def key_up(self, event):
        key = event.keysym
        self.release_jobs[key] = self.root.after(25, lambda: self.release(key))

    def release(self, key):
        self.keys.discard(key)
        self.release_jobs.pop(key, None)

    def reset(self):
        self.px, self.py = cell_center(12, 8)
        self.enemy = Enemy()
        self.start_time = time.monotonic()
        self.survived = 0.0
        self.best = getattr(self, "best", 0.0)
        self.caught = False

    def update(self, dt):
        if self.caught:
            return
        self.survived = time.monotonic() - self.start_time
        dx = dy = 0
        for key in self.keys:
            if key in KEYS:
                dx += KEYS[key][0]
                dy += KEYS[key][1]
        dx = max(-1, min(1, dx))
        dy = max(-1, min(1, dy))
        if dx or dy:
            length = math.hypot(dx, dy)
            vx = dx / length * PLAYER_SPEED * dt
            vy = dy / length * PLAYER_SPEED * dt
            if not circle_hits_wall(self.px + vx, self.py, 9):
                self.px += vx
            if not circle_hits_wall(self.px, self.py + vy, 9):
                self.py += vy
        self.enemy.update(self.px, self.py, dt)
        if math.hypot(self.px - self.enemy.x, self.py - self.enemy.y) < CATCH_DISTANCE:
            self.caught = True
            self.best = max(self.best, self.survived)

    def draw_vision(self):
        e = self.enemy
        points = [e.x, e.y]
        steps = 36
        for i in range(steps + 1):
            a = e.angle - VISION_HALF_ANGLE + 2 * VISION_HALF_ANGLE * i / steps
            distance = 0.0
            while distance < VISION_RANGE:
                nx = e.x + math.cos(a) * (distance + 6)
                ny = e.y + math.sin(a) * (distance + 6)
                if is_wall(*to_grid(nx, ny)):
                    break
                distance += 6
            points.extend([e.x + math.cos(a) * distance, e.y + math.sin(a) * distance])
        color = {"PATROL": "#2e4a33", "CHASE": "#5a2626", "SEARCH": "#5a4426"}[e.state]
        self.canvas.create_polygon(*points, fill=color, outline="", stipple="gray50")

    def draw(self):
        c = self.canvas
        c.delete("all")
        for gy in range(ROWS):
            for gx in range(COLS):
                x1 = gx * CELL
                y1 = gy * CELL
                if MAP[gy][gx] == "#":
                    c.create_rectangle(x1, y1, x1 + CELL, y1 + CELL, fill="#2c3140", outline="#3a4155")
                else:
                    c.create_rectangle(x1, y1, x1 + CELL, y1 + CELL, fill="#1b1e27", outline="#20242e")
        for gx, gy in PATROL_POINTS:
            x, y = cell_center(gx, gy)
            c.create_oval(x - 3, y - 3, x + 3, y + 3, fill="#3b4a3d", outline="")
        e = self.enemy
        self.draw_vision()
        if self.show_path and e.path:
            flat = [e.x, e.y]
            for cell in e.path:
                flat.extend(cell_center(*cell))
            if len(flat) >= 4:
                c.create_line(*flat, fill=STATE_COLORS[e.state], dash=(4, 4), width=2)
        color = STATE_COLORS[e.state]
        c.create_oval(e.x - 12, e.y - 12, e.x + 12, e.y + 12, fill=color, outline="white", width=2)
        c.create_line(e.x, e.y, e.x + math.cos(e.angle) * 16, e.y + math.sin(e.angle) * 16, fill="white", width=3)
        if e.alert > 0:
            c.create_text(e.x, e.y - 26, text="!", fill="#ffeb3b", font=("Arial", 22, "bold"))
        elif e.state == "SEARCH":
            c.create_text(e.x, e.y - 24, text="?", fill="#ffb74d", font=("Arial", 20, "bold"))
        c.create_oval(self.px - 9, self.py - 9, self.px + 9, self.py + 9, fill="#42a5f5", outline="white", width=2)
        c.create_text(
            10, 8, anchor="nw", fill="white", font=("Consolas", 12, "bold"),
            text=f"Состояние врага: {STATE_NAMES[e.state].upper()}   Время: {self.survived:5.1f} c   Рекорд: {self.best:5.1f} c",
        )
        c.create_text(
            W - 10, H - 8, anchor="se", fill="#9aa0b5", font=("Arial", 10),
            text="Стрелки/WASD — движение, P — показать путь врага, R — заново",
        )
        if self.caught:
            c.create_rectangle(W / 2 - 170, H / 2 - 55, W / 2 + 170, H / 2 + 55, fill="#000000", outline="white")
            c.create_text(W / 2, H / 2 - 14, text="ВАС ПОЙМАЛИ", fill="#ef5350", font=("Arial", 22, "bold"))
            c.create_text(
                W / 2, H / 2 + 22, text=f"Продержались {self.survived:.1f} c. R — заново",
                fill="#cfd8dc", font=("Arial", 12),
            )

    def loop(self):
        now = time.monotonic()
        dt = min(now - self.last, 0.033)
        self.last = now
        self.update(dt)
        self.draw()
        self.root.after(16, self.loop)


def main():
    root = tk.Tk()
    Game(root)
    root.mainloop()


if __name__ == "__main__":
    main()
