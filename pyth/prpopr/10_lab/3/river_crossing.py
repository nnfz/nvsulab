import random
import time
import tkinter as tk

W = 800
H = 600
BANK = 70
RIVER_TOP = BANK
RIVER_BOTTOM = H - BANK
BOAT_W = 26
BOAT_H = 46
BOAT_SPEED = 170

LEFT_KEYS = {"Left", "a", "A", "Cyrillic_ef", "Cyrillic_EF"}
RIGHT_KEYS = {"Right", "d", "D", "Cyrillic_ve", "Cyrillic_VE"}
UP_KEYS = {"Up", "w", "W", "Cyrillic_tse", "Cyrillic_TSE"}
DOWN_KEYS = {"Down", "s", "S", "Cyrillic_yeru", "Cyrillic_YERU"}
RESTART_KEYS = {"r", "R", "Cyrillic_ka", "Cyrillic_KA"}


class RiverGame:
    def __init__(self, root):
        self.root = root
        root.title("Переправься через реку")
        root.resizable(False, False)
        self.canvas = tk.Canvas(root, width=W, height=H, bg="#1e6fa8", highlightthickness=0)
        self.canvas.pack()
        self.keys = set()
        self.release_jobs = {}
        root.bind("<KeyPress>", self.key_down)
        root.bind("<KeyRelease>", self.key_up)
        self.waves = [
            [random.uniform(0, W), random.uniform(RIVER_TOP + 8, RIVER_BOTTOM - 8)] for _ in range(80)
        ]
        self.reset()
        self.last = time.monotonic()
        self.loop()

    def key_down(self, event):
        key = event.keysym
        if key in RESTART_KEYS:
            self.reset()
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
        self.level = 1
        self.lives = 3
        self.score = 0
        self.over = False
        self.flash = 0.0
        self.message = ""
        self.message_time = 0.0
        self.build_level()
        self.reset_boat()

    def build_level(self):
        self.base_current = 50.0 + 15.0 * (self.level - 1)
        self.rocks = []
        for _ in range(min(4 + self.level, 14)):
            radius = random.uniform(14, 26)
            self.rocks.append(
                {
                    "x": random.uniform(40, W - 40),
                    "y": random.uniform(RIVER_TOP + 70, RIVER_BOTTOM - 70),
                    "r": radius,
                }
            )
        self.logs = []
        for _ in range(min(3 + self.level, 10)):
            self.logs.append(
                {
                    "x": random.uniform(0, W),
                    "y": random.uniform(RIVER_TOP + 40, RIVER_BOTTOM - 40),
                    "w": random.uniform(90, 160),
                    "h": 18.0,
                    "k": random.uniform(0.8, 1.5),
                }
            )

    def reset_boat(self):
        self.bx = W / 2
        self.by = H - BANK / 2

    def current_at(self, y):
        center = (RIVER_TOP + RIVER_BOTTOM) / 2
        half = (RIVER_BOTTOM - RIVER_TOP) / 2
        factor = 1.0 - 0.6 * ((y - center) / half) ** 2
        return self.base_current * factor

    def boat_rect(self):
        return (
            self.bx - BOAT_W / 2 + 3,
            self.by - BOAT_H / 2 + 4,
            self.bx + BOAT_W / 2 - 3,
            self.by + BOAT_H / 2 - 4,
        )

    def hits_rock(self, rock, rect):
        left, top, right, bottom = rect
        nx = min(max(rock["x"], left), right)
        ny = min(max(rock["y"], top), bottom)
        return (nx - rock["x"]) ** 2 + (ny - rock["y"]) ** 2 < rock["r"] ** 2

    def hits_log(self, log, rect):
        left, top, right, bottom = rect
        return not (
            log["x"] + log["w"] < left
            or log["x"] > right
            or log["y"] + log["h"] < top
            or log["y"] > bottom
        )

    def crash(self):
        self.lives -= 1
        self.flash = 0.8
        if self.lives <= 0:
            self.over = True
        else:
            self.reset_boat()

    def update(self, dt):
        for wave in self.waves:
            wave[0] += self.current_at(wave[1]) * 0.9 * dt
            if wave[0] > W:
                wave[0] = -20
        if self.over:
            return
        if self.flash > 0:
            self.flash -= dt
        if self.message_time > 0:
            self.message_time -= dt
        for log in self.logs:
            log["x"] += self.current_at(log["y"]) * log["k"] * dt
            if log["x"] > W:
                log["x"] = -log["w"]
        dx = int(bool(self.keys & RIGHT_KEYS)) - int(bool(self.keys & LEFT_KEYS))
        dy = int(bool(self.keys & DOWN_KEYS)) - int(bool(self.keys & UP_KEYS))
        in_river = RIVER_TOP < self.by < RIVER_BOTTOM
        drift = self.current_at(self.by) if in_river else 0.0
        self.bx += (dx * BOAT_SPEED + drift) * dt
        self.by += dy * BOAT_SPEED * dt
        self.bx = min(max(self.bx, BOAT_W / 2), W - BOAT_W / 2)
        self.by = min(max(self.by, BOAT_H / 2), H - BOAT_H / 2)
        rect = self.boat_rect()
        if self.flash <= 0.4:
            for rock in self.rocks:
                if self.hits_rock(rock, rect):
                    self.crash()
                    return
            for log in self.logs:
                if self.hits_log(log, rect):
                    self.crash()
                    return
        if self.by - BOAT_H / 2 <= RIVER_TOP:
            self.score += 100 * self.level
            self.level += 1
            self.message = f"Берег! Уровень {self.level}: течение сильнее"
            self.message_time = 2.0
            self.build_level()
            self.reset_boat()

    def draw(self):
        c = self.canvas
        c.delete("all")
        for wave in self.waves:
            c.create_line(wave[0], wave[1], wave[0] + 18, wave[1], fill="#4f9dd0", width=2)
        c.create_rectangle(0, 0, W, BANK, fill="#5d8a3c", outline="")
        c.create_rectangle(0, H - BANK, W, H, fill="#8a7a4a", outline="")
        c.create_line(0, BANK, W, BANK, fill="#3e5f26", width=4)
        c.create_line(0, H - BANK, W, H - BANK, fill="#5e5230", width=4)
        c.create_text(W / 2, BANK / 2, text="ПРИСТАНЬ", fill="white", font=("Arial", 16, "bold"))
        c.create_text(W / 2, H - BANK / 2 + 36, text="СТАРТ", fill="#fff3c4", font=("Arial", 12, "bold"))
        for log in self.logs:
            c.create_rectangle(
                log["x"], log["y"], log["x"] + log["w"], log["y"] + log["h"],
                fill="#6d4c2f", outline="#3e2a18", width=2,
            )
            for i in range(1, 4):
                lx = log["x"] + log["w"] * i / 4
                c.create_line(lx, log["y"] + 3, lx, log["y"] + log["h"] - 3, fill="#8a6540")
        for rock in self.rocks:
            r = rock["r"]
            c.create_oval(
                rock["x"] - r, rock["y"] - r, rock["x"] + r, rock["y"] + r,
                fill="#78808a", outline="#454b52", width=2,
            )
            c.create_oval(
                rock["x"] - r * 0.5, rock["y"] - r * 0.6, rock["x"] - r * 0.1, rock["y"] - r * 0.2,
                fill="#a4adb8", outline="",
            )
        blink = self.flash > 0 and int(self.flash * 20) % 2 == 0
        if not blink and not self.over:
            self.draw_boat()
        hud = f"Уровень: {self.level}    Жизни: {'♥' * max(self.lives, 0)}    Очки: {self.score}"
        c.create_text(12, 12, text=hud, anchor="nw", fill="white", font=("Arial", 14, "bold"))
        speed = self.current_at((RIVER_TOP + RIVER_BOTTOM) / 2)
        c.create_text(
            W - 12, 12, text=f"Течение → {speed:4.0f} px/с", anchor="ne", fill="white", font=("Arial", 12)
        )
        c.create_text(
            W / 2, H - 14, text="Стрелки / WASD — управление, R — заново",
            fill="#fff3c4", font=("Arial", 10),
        )
        if self.message_time > 0:
            c.create_text(W / 2, H / 2, text=self.message, fill="white", font=("Arial", 20, "bold"))
        if self.over:
            c.create_rectangle(W / 2 - 170, H / 2 - 55, W / 2 + 170, H / 2 + 55, fill="#000000", outline="white")
            c.create_text(W / 2, H / 2 - 14, text="ЛОДКА РАЗБИТА", fill="white", font=("Arial", 20, "bold"))
            c.create_text(
                W / 2, H / 2 + 20, text=f"Очки: {self.score}. R — заново", fill="#cfd8dc", font=("Arial", 12)
            )

    def draw_boat(self):
        c = self.canvas
        x = self.bx
        y = self.by
        hw = BOAT_W / 2
        hh = BOAT_H / 2
        c.create_polygon(
            x, y - hh, x + hw, y - hh * 0.2, x + hw - 2, y + hh, x - hw + 2, y + hh, x - hw, y - hh * 0.2,
            fill="#f5e6c8", outline="#6d4c2f", width=3,
        )
        c.create_line(x, y - hh + 8, x, y + hh - 4, fill="#c9b48a", width=2)
        c.create_oval(x - 5, y - 4, x + 5, y + 6, fill="#d84315", outline="")
        c.create_line(x - hw - 6, y + 2, x - hw + 4, y - 6, fill="#6d4c2f", width=3)
        c.create_line(x + hw + 6, y + 2, x + hw - 4, y - 6, fill="#6d4c2f", width=3)

    def loop(self):
        now = time.monotonic()
        dt = min(now - self.last, 0.033)
        self.last = now
        self.update(dt)
        self.draw()
        self.root.after(16, self.loop)


def main():
    root = tk.Tk()
    RiverGame(root)
    root.mainloop()


if __name__ == "__main__":
    main()
