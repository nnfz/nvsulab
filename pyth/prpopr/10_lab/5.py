import pygame
import sqlite3
import random
import numpy as np
from sklearn.linear_model import Ridge
import os

pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("AI Treasure Hunter")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 24)
big_font = pygame.font.SysFont("Arial", 48)

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (50, 200, 50)
RED = (220, 50, 50)
BLUE = (50, 100, 220)
YELLOW = (255, 220, 50)
GOLD = (255, 215, 0)
PURPLE = (160, 50, 200)

DB_PATH = "treasure_game.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS treasures
                 (id INTEGER PRIMARY KEY, name TEXT, value INTEGER, color TEXT, rarity REAL)''')
    c.execute('''CREATE TABLE IF NOT EXISTS highscores
                 (id INTEGER PRIMARY KEY, player_name TEXT, score INTEGER, date TEXT)''')
    c.execute("SELECT COUNT(*) FROM treasures")
    if c.fetchone()[0] == 0:
        treasures = [
            ("Монета", 10, "YELLOW", 0.5),
            ("Кристалл", 25, "BLUE", 0.3),
            ("Золотой слиток", 50, "GOLD", 0.15),
            ("Алмаз", 100, "WHITE", 0.05),
        ]
        c.executemany("INSERT INTO treasures (name, value, color, rarity) VALUES (?, ?, ?, ?)", treasures)
    conn.commit()
    conn.close()

def get_treasures():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT name, value, color, rarity FROM treasures")
    rows = c.fetchall()
    conn.close()
    return rows

def save_score(name, score):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO highscores (player_name, score, date) VALUES (?, ?, datetime('now'))", (name, score))
    conn.commit()
    conn.close()

def get_top_scores(limit=5):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT player_name, score FROM highscores ORDER BY score DESC LIMIT ?", (limit,))
    rows = c.fetchall()
    conn.close()
    return rows


def train_ai_model(treasures_data):
    X, y = [], []
    for _ in range(300):
        dist = random.uniform(50, 400)
        value = random.choice([t[1] for t in treasures_data])
        time_left = random.uniform(5, 60)
        priority = value / (dist / 100 + 1) * (time_left / 30)
        X.append([dist, value, time_left])
        y.append(priority)
    model = Ridge(alpha=1.0)
    model.fit(np.array(X), np.array(y))
    return model

def ai_choose_target(ai_pos, treasures, model, time_left):
    if not treasures:
        return None
    best_score = -float('inf')
    best = None
    for t in treasures:
        dist = np.hypot(t['x'] - ai_pos[0], t['y'] - ai_pos[1])
        features = np.array([[dist, t['value'], time_left]])
        score = model.predict(features)[0]
        if score > best_score:
            best_score = score
            best = t
    return best

class Player:
    def __init__(self, x, y, color, is_ai=False):
        self.x = x
        self.y = y
        self.color = color
        self.radius = 15
        self.speed = 4
        self.score = 0
        self.is_ai = is_ai
        self.target = None

    def move_player(self, keys):
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.x += self.speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.y -= self.speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.y += self.speed
        self.x = max(self.radius, min(WIDTH - self.radius, self.x))
        self.y = max(self.radius, min(HEIGHT - self.radius, self.y))

    def move_ai(self, target):
        if not target:
            self.x += random.uniform(-2, 2)
            self.y += random.uniform(-2, 2)
        else:
            dx = target['x'] - self.x
            dy = target['y'] - self.y
            dist = max(1, np.hypot(dx, dy))
            self.x += (dx / dist) * self.speed
            self.y += (dy / dist) * self.speed
        self.x = max(self.radius, min(WIDTH - self.radius, self.x))
        self.y = max(self.radius, min(HEIGHT - self.radius, self.y))

    def draw(self, surface):
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius)
        if self.is_ai:
            pygame.draw.circle(surface, BLACK, (int(self.x), int(self.y)), self.radius, 2)

def spawn_treasure(treasures_db):
    rarities = [t[3] for t in treasures_db]
    chosen = random.choices(treasures_db, weights=rarities, k=1)[0]
    color_map = {
        "YELLOW": YELLOW, "BLUE": BLUE, "GOLD": GOLD, "WHITE": WHITE
    }
    return {
        'x': random.randint(30, WIDTH - 30),
        'y': random.randint(30, HEIGHT - 30),
        'name': chosen[0],
        'value': chosen[1],
        'color': color_map.get(chosen[2], YELLOW),
        'radius': 10
    }

def main():
    init_db()
    treasures_db = get_treasures()
    ai_model = train_ai_model(treasures_db)

    player = Player(100, HEIGHT // 2, GREEN)
    ai = Player(WIDTH - 100, HEIGHT // 2, RED, is_ai=True)

    treasures = []
    game_time = 60
    start_ticks = pygame.time.get_ticks()
    spawn_timer = 0
    running = True
    game_over = False
    player_name = "Игрок"

    while running:
        dt = clock.tick(60)
        elapsed = (pygame.time.get_ticks() - start_ticks) / 1000
        time_left = max(0, game_time - elapsed)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if game_over and event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                save_score(player_name, player.score)
                return main()

        if not game_over:
            spawn_timer += dt
            if spawn_timer > 1500 and len(treasures) < 8:
                treasures.append(spawn_treasure(treasures_db))
                spawn_timer = 0

            keys = pygame.key.get_pressed()
            player.move_player(keys)

            ai.target = ai_choose_target((ai.x, ai.y), treasures, ai_model, time_left)
            ai.move_ai(ai.target)

            for t in treasures[:]:
                if np.hypot(player.x - t['x'], player.y - t['y']) < player.radius + t['radius']:
                    player.score += t['value']
                    treasures.remove(t)
                elif np.hypot(ai.x - t['x'], ai.y - t['y']) < ai.radius + t['radius']:
                    ai.score += t['value']
                    treasures.remove(t)

            if time_left <= 0:
                game_over = True

        screen.fill((30, 30, 40))

        for t in treasures:
            pygame.draw.circle(screen, t['color'], (int(t['x']), int(t['y'])), t['radius'])
            pygame.draw.circle(screen, WHITE, (int(t['x']), int(t['y'])), t['radius'], 1)

        player.draw(screen)
        ai.draw(screen)

        screen.blit(font.render(f"Вы: {player.score}", True, GREEN), (10, 10))
        screen.blit(font.render(f"ИИ: {ai.score}", True, RED), (10, 40))
        screen.blit(font.render(f"Время: {int(time_left)}с", True, WHITE), (WIDTH - 150, 10))

        if game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            screen.blit(overlay, (0, 0))
            winner = "Вы победили!" if player.score > ai.score else ("Ничья!" if player.score == ai.score else "ИИ победил!")
            screen.blit(big_font.render(winner, True, GOLD), (WIDTH//2 - 180, HEIGHT//2 - 80))
            screen.blit(font.render(f"Ваш счёт: {player.score}  |  ИИ: {ai.score}", True, WHITE), (WIDTH//2 - 160, HEIGHT//2))
            screen.blit(font.render("Enter — новая игра", True, YELLOW), (WIDTH//2 - 120, HEIGHT//2 + 50))

            top = get_top_scores()
            screen.blit(font.render("Топ рекордов:", True, WHITE), (WIDTH//2 - 80, HEIGHT//2 + 100))
            for i, (name, sc) in enumerate(top):
                screen.blit(font.render(f"{i+1}. {name}: {sc}", True, WHITE), (WIDTH//2 - 80, HEIGHT//2 + 130 + i*25))

        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    main()
