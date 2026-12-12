import random
import numpy as np
from sklearn.linear_model import Ridge

history = []

def collect_training_data(num_samples=500):
    """Собираем данные для обучения модели отдыха."""
    global history
    history = []
    for _ in range(num_samples):
        energy = random.uniform(0, 100)
        distance = random.uniform(0, 150)
        # Эвристика: отдыхать, если энергии мало относительно расстояния
        should_rest = 1 if energy < (distance * 0.15 + 5) else 0
        if random.random() < 0.1:  # немного шума
            should_rest = 1 - should_rest
        history.append((energy, distance, should_rest))

def train_rest_model():
    """Обучаем Ridge-модель предсказывать необходимость отдыха."""
    global history
    X = np.array([(e, d) for e, d, _ in history])
    y = np.array([r for _, _, r in history])

    model = Ridge(alpha=1.0)
    model.fit(X, y)
    return model

class AIHunter:
    def __init__(self, pos_x, pos_y, energy, model):
        self.pos_x = pos_x
        self.pos_y = pos_y
        self.energy = energy
        self.model = model
        self.moves = 0
        self.rests = 0

    def move_towards_prey(self, prey_pos):
        dx = prey_pos[0] - self.pos_x
        dy = prey_pos[1] - self.pos_y

        if abs(dx) > abs(dy):
            step_x = int(dx / abs(dx)) if dx != 0 else 0
            step_y = 0
        else:
            step_x = 0
            step_y = int(dy / abs(dy)) if dy != 0 else 0

        return (self.pos_x + step_x, self.pos_y + step_y)

    def rest_and_recover_energy(self):
        self.energy += 10
        self.rests += 1
        print("Охотник (ИИ) восстанавливает силы.")

    def should_rest_ai(self, prey_pos):
        """Решение об отдыхе принимает обученная модель."""
        distance = ((prey_pos[0] - self.pos_x) ** 2 +
                    (prey_pos[1] - self.pos_y) ** 2) ** 0.5
        features = np.array([[self.energy, distance]])
        prediction = self.model.predict(features)[0]
        return prediction > 0.5 or self.energy <= 0

    def update_position(self, new_pos):
        self.pos_x, self.pos_y = new_pos
        self.energy -= 1
        self.moves += 1

    def hunt(self, prey_pos, max_steps=500):
        steps = 0
        while steps < max_steps:
            distance_to_prey = ((prey_pos[0] - self.pos_x) ** 2 +
                                (prey_pos[1] - self.pos_y) ** 2) ** 0.5

            if distance_to_prey < 5:
                print("Охотник настиг добычу!")
                print(f"Статистика ИИ: ходов={self.moves}, отдыхов={self.rests}, "
                      f"энергия={self.energy:.1f}, расстояние={distance_to_prey:.1f}")
                return True

            if self.should_rest_ai(prey_pos):
                self.rest_and_recover_energy()
                continue

            next_move = self.move_towards_prey(prey_pos)
            self.update_position(next_move)
            print(f"Охотник (ИИ) переместился в точку {next_move}, энергия={self.energy:.1f}")
            steps += 1

        print("Охота не удалась")
        return False

def run_ai_test(name, pos_x, pos_y, energy, prey_x, prey_y, model):
    print(f"\n{'='*60}")
    print(f"ТЕСТ ИИ: {name}")
    print(f"Охотник: ({pos_x}, {pos_y}), энергия={energy}")
    print(f"Добыча: ({prey_x}, {prey_y})")
    print('='*60)
    hunter = AIHunter(pos_x, pos_y, energy, model)
    hunter.hunt((prey_x, prey_y))

if __name__ == "__main__":
    print("ОБУЧЕНИЕ МОДЕЛИ ИИ...")
    collect_training_data()
    model = train_rest_model()
    print(f"Модель обучена. Коэффициенты: {model.coef_}, intercept: {model.intercept_:.2f}")

    print("\nЧАСТЬ 2: МОДИФИЦИРОВАННЫЙ СЦЕНАРИЙ С БИБЛИОТЕКОЙ ИИ (Scikit-learn)")
    run_ai_test("Близко, много энергии", 10, 10, 100, 15, 15, model)
    run_ai_test("Далеко, средняя энергия", 0, 0, 50, 80, 90, model)
    run_ai_test("Далеко, мало энергии", 5, 5, 20, 95, 95, model)
    run_ai_test("Среднее расстояние, энергия 30", 20, 30, 30, 70, 60, model)
