import random
import time
import tkinter as tk

W = 900
H = 560
GROUND = H - 70
MAX_DROPS = 2500


class Drop:
    __slots__ = ("x", "y", "vy", "vx", "length", "bounces", "bouncing", "alpha")

    def __init__(self, x, y, vy, vx, length):
        self.x = x
        self.y = y
        self.vy = vy
        self.vx = vx
        self.length = length
        self.bounces = 0
        self.bouncing = False
        self.alpha = 1.0


class RainSimulation:
    def __init__(self, root):
        self.root = root
        root.title("Имитация дождя")
        root.resizable(False, False)
        self.canvas = tk.Canvas(root, width=W, height=H, bg="#1b2433", highlightthickness=0)
        self.canvas.pack()
        self.intensity = tk.IntVar(value=250)
        self.wind = tk.DoubleVar(value=0)
        self.bounce = tk.DoubleVar(value=0.35)
        panel = tk.Frame(root)
        panel.pack(fill="x", padx=8, pady=6)
        self.add_scale(panel, "Интенсивность, капель/с", self.intensity, 0, 1500, 10)
        self.add_scale(panel, "Ветер", self.wind, -200, 200, 5)
        self.add_scale(panel, "Упругость отскока", self.bounce, 0, 0.7, 0.01)
        self.drops = []
        self.splashes = []
        self.ripples = []
        self.puddle = 0.0
        self.carry = 0.0
        self.canvas.bind("<Button-1>", self.on_click)
        self.last = time.monotonic()
        self.loop()

    def add_scale(self, parent, label, variable, low, high, step):
        tk.Scale(
            parent, label=label, variable=variable, from_=low, to=high,
            resolution=step, orient="horizontal", length=220,
        ).pack(side="left", padx=6)

    def on_click(self, event):
        for _ in range(30):
            self.drops.append(
                Drop(event.x + random.uniform(-25, 25), event.y, random.uniform(300, 600), 0.0, random.uniform(8, 16))
            )

    def spawn(self, dt):
        self.carry += self.intensity.get() * dt
        count = int(self.carry)
        self.carry -= count
        wind = self.wind.get()
        spread = abs(wind) * 1.0
        for _ in range(count):
            if len(self.drops) >= MAX_DROPS:
                break
            depth = random.random()
            vy = 500 + 450 * depth
            length = 8 + 14 * depth
            start_x = random.uniform(-spread, W + spread)
            self.drops.append(Drop(start_x, random.uniform(-40, 0), vy, wind * (0.6 + 0.4 * depth), length))

    def update(self, dt):
        self.spawn(dt)
        e = self.bounce.get()
        alive = []
        for drop in self.drops:
            drop.x += drop.vx * dt
            drop.y += drop.vy * dt
            if drop.bouncing:
                drop.vy += 900 * dt
            if drop.y >= GROUND and drop.vy > 0:
                self.splash(drop, e)
                if drop.bounces == 0 and e > 0.05:
                    drop.bounces = 1
                    drop.bouncing = True
                    drop.y = GROUND
                    drop.vy = -abs(drop.vy) * e
                    drop.vx = drop.vx * 0.3 + random.uniform(-60, 60)
                    drop.length = 4
                    alive.append(drop)
                continue
            if -60 < drop.x < W + 60:
                alive.append(drop)
        self.drops = alive
        alive_splashes = []
        for s in self.splashes:
            s["life"] -= dt
            s["x"] += s["vx"] * dt
            s["y"] += s["vy"] * dt
            s["vy"] += 700 * dt
            if s["life"] > 0 and s["y"] < GROUND + 2:
                alive_splashes.append(s)
        self.splashes = alive_splashes
        alive_ripples = []
        for r in self.ripples:
            r["age"] += dt
            if r["age"] < r["life"]:
                alive_ripples.append(r)
        self.ripples = alive_ripples
        self.puddle = min(self.puddle + self.intensity.get() * dt * 0.0007, 14.0)
        self.puddle = max(0.0, self.puddle - 0.15 * dt)

    def splash(self, drop, e):
        if len(self.splashes) < 1200:
            for _ in range(random.randint(2, 4)):
                self.splashes.append(
                    {
                        "x": drop.x,
                        "y": GROUND,
                        "vx": random.uniform(-90, 90),
                        "vy": -random.uniform(60, 230) * (0.4 + e),
                        "life": random.uniform(0.25, 0.5),
                    }
                )
        if len(self.ripples) < 150 and random.random() < 0.5:
            self.ripples.append({"x": drop.x, "age": 0.0, "life": 0.6})

    def draw(self):
        c = self.canvas
        c.delete("all")
        for i in range(0, 5):
            y = i * 40
            c.create_rectangle(0, y, W, y + 40, fill=("#1b2433", "#1e2838", "#222d3d", "#263243", "#2a3648")[i], outline="")
        puddle_top = GROUND - self.puddle
        c.create_rectangle(0, GROUND, W, H, fill="#2e2b26", outline="")
        if self.puddle > 0.5:
            c.create_rectangle(0, puddle_top, W, GROUND + 4, fill="#2f4a66", outline="")
            c.create_line(0, puddle_top, W, puddle_top, fill="#6f9cc4", width=2)
        c.create_line(0, GROUND, W, GROUND, fill="#5c554a", width=3)
        for r in self.ripples:
            t = r["age"] / r["life"]
            rx = 4 + 20 * t
            ry = 1.5 + 5 * t
            shade = int(150 - 90 * t)
            color = "#%02x%02x%02x" % (shade, shade + 20, min(255, shade + 50))
            c.create_oval(r["x"] - rx, puddle_top - ry, r["x"] + rx, puddle_top + ry, outline=color)
        for drop in self.drops:
            if drop.bouncing:
                c.create_oval(drop.x - 1.5, drop.y - 1.5, drop.x + 1.5, drop.y + 1.5, fill="#9ec7ee", outline="")
            else:
                speed = (drop.vx ** 2 + drop.vy ** 2) ** 0.5
                nx = drop.vx / speed
                ny = drop.vy / speed
                c.create_line(
                    drop.x, drop.y, drop.x - nx * drop.length, drop.y - ny * drop.length,
                    fill="#8fb8e0", width=1,
                )
        for s in self.splashes:
            c.create_oval(s["x"] - 1.5, s["y"] - 1.5, s["x"] + 1.5, s["y"] + 1.5, fill="#cfe6fb", outline="")
        c.create_text(
            10, 10, anchor="nw", fill="#cfd8dc", font=("Consolas", 11),
            text=f"Капель в воздухе: {len(self.drops):4d}   Брызг: {len(self.splashes):4d}   Клик — ливень в точке",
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
    RainSimulation(root)
    root.mainloop()


if __name__ == "__main__":
    main()
