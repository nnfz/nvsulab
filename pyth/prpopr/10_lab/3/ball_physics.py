import math
import time
import tkinter as tk

W = 900
H = 520
RADIUS = 24
MAX_SPEED = 3000.0
TRAIL_LENGTH = 60


class BallSimulation:
    def __init__(self, root):
        self.root = root
        root.title("Физика шарика: гравитация, трение, упругость")
        root.resizable(False, False)
        self.canvas = tk.Canvas(root, width=W, height=H, bg="#f4f6f8", highlightthickness=0)
        self.canvas.pack()
        self.gravity = tk.DoubleVar(value=900)
        self.elasticity = tk.DoubleVar(value=0.8)
        self.friction = tk.DoubleVar(value=0.3)
        self.air = tk.DoubleVar(value=0.1)
        self.trail_on = tk.BooleanVar(value=True)
        panel = tk.Frame(root)
        panel.pack(fill="x", padx=8, pady=6)
        self.add_scale(panel, "Гравитация, px/с²", self.gravity, 0, 2000, 10)
        self.add_scale(panel, "Упругость", self.elasticity, 0, 1, 0.01)
        self.add_scale(panel, "Трение", self.friction, 0, 1, 0.01)
        self.add_scale(panel, "Сопротивление воздуха", self.air, 0, 2, 0.01)
        tk.Checkbutton(panel, text="След", variable=self.trail_on).pack(side="left", padx=6)
        tk.Button(panel, text="Сброс", command=self.reset).pack(side="left", padx=6)
        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        self.reset()
        self.last = time.monotonic()
        self.loop()

    def add_scale(self, parent, label, variable, low, high, step):
        tk.Scale(
            parent,
            label=label,
            variable=variable,
            from_=low,
            to=high,
            resolution=step,
            orient="horizontal",
            length=170,
        ).pack(side="left", padx=4)

    def reset(self):
        self.x = W / 2
        self.y = 100.0
        self.vx = 220.0
        self.vy = 0.0
        self.angle = 0.0
        self.dragging = False
        self.history = []
        self.trail = []

    def clamp_position(self, x, y):
        return min(max(x, RADIUS), W - RADIUS), min(max(y, RADIUS), H - RADIUS)

    def on_press(self, event):
        self.dragging = True
        self.vx = 0.0
        self.vy = 0.0
        self.x, self.y = self.clamp_position(event.x, event.y)
        self.history = [(time.monotonic(), self.x, self.y)]
        self.trail = []

    def on_drag(self, event):
        if not self.dragging:
            return
        self.x, self.y = self.clamp_position(event.x, event.y)
        self.history.append((time.monotonic(), self.x, self.y))
        self.history = self.history[-6:]

    def on_release(self, event):
        if not self.dragging:
            return
        self.dragging = False
        if len(self.history) >= 2:
            t0, x0, y0 = self.history[0]
            t1, x1, y1 = self.history[-1]
            dt = t1 - t0
            if dt > 0.005:
                self.vx = (x1 - x0) / dt
                self.vy = (y1 - y0) / dt
        speed = math.hypot(self.vx, self.vy)
        if speed > MAX_SPEED:
            self.vx *= MAX_SPEED / speed
            self.vy *= MAX_SPEED / speed

    def step(self, dt):
        if self.dragging:
            return
        g = self.gravity.get()
        e = self.elasticity.get()
        mu = self.friction.get()
        air = self.air.get()
        self.vy += g * dt
        damping = max(0.0, 1.0 - air * dt)
        self.vx *= damping
        self.vy *= damping
        self.x += self.vx * dt
        self.y += self.vy * dt
        if self.x < RADIUS:
            self.x = RADIUS
            self.vx = -self.vx * e
            self.vy *= 1.0 - mu * 0.2
        elif self.x > W - RADIUS:
            self.x = W - RADIUS
            self.vx = -self.vx * e
            self.vy *= 1.0 - mu * 0.2
        if self.y < RADIUS:
            self.y = RADIUS
            self.vy = -self.vy * e
            self.vx *= 1.0 - mu * 0.2
        rest_limit = max(25.0, g * dt * 2.5)
        on_ground = False
        if self.y >= H - RADIUS:
            self.y = H - RADIUS
            if self.vy > 0:
                self.vy = -self.vy * e
                if abs(self.vy) < rest_limit:
                    self.vy = 0.0
            if abs(self.vy) < rest_limit:
                on_ground = True
        if on_ground:
            decel = mu * max(g, 200.0) * dt
            if abs(self.vx) <= decel:
                self.vx = 0.0
            else:
                self.vx -= math.copysign(decel, self.vx)
            self.angle += self.vx * dt / RADIUS
        else:
            self.angle += self.vx * dt / RADIUS * 0.25
        if self.trail_on.get():
            self.trail.append((self.x, self.y))
            self.trail = self.trail[-TRAIL_LENGTH:]
        else:
            self.trail = []

    def draw(self):
        c = self.canvas
        c.delete("all")
        c.create_line(0, H - 2, W, H - 2, fill="#37474f", width=3)
        if len(self.trail) > 1:
            flat = [value for point in self.trail for value in point]
            c.create_line(*flat, fill="#b0bec5", width=2, smooth=True)
        height = max(0.0, H - (self.y + RADIUS))
        scale = max(0.25, 1.0 - height / H)
        sw = RADIUS * 1.3 * scale
        sh = 6 * scale
        c.create_oval(self.x - sw, H - 6 - sh, self.x + sw, H - 6 + sh, fill="#cfd8dc", outline="")
        c.create_oval(
            self.x - RADIUS, self.y - RADIUS, self.x + RADIUS, self.y + RADIUS,
            fill="#ef5350", outline="#b71c1c", width=3,
        )
        for shift in (0.0, math.pi / 2):
            ax = math.cos(self.angle + shift) * RADIUS
            ay = math.sin(self.angle + shift) * RADIUS
            c.create_line(self.x - ax, self.y - ay, self.x + ax, self.y + ay, fill="#ffcdd2", width=2)
        speed = math.hypot(self.vx, self.vy)
        info = (
            f"Скорость: {speed:6.0f} px/с    vx = {self.vx:7.0f}    vy = {self.vy:7.0f}    "
            f"Высота: {max(0, H - self.y - RADIUS):5.0f} px"
        )
        c.create_text(10, 10, text=info, anchor="nw", fill="#37474f", font=("Consolas", 11))
        c.create_text(
            10, 32, text="Нажмите и тяните мышью, чтобы бросить шарик", anchor="nw",
            fill="#78909c", font=("Arial", 10),
        )

    def loop(self):
        now = time.monotonic()
        dt = min(now - self.last, 0.033)
        self.last = now
        self.step(dt)
        self.draw()
        self.root.after(16, self.loop)


def main():
    root = tk.Tk()
    BallSimulation(root)
    root.mainloop()


if __name__ == "__main__":
    main()
