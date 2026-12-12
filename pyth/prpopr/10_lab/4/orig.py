import random

class Hunter:
    def __init__(self, pos_x, pos_y, energy):
        self.pos_x = pos_x
        self.pos_y = pos_y
        self.energy = energy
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
        print("Охотник восстанавливает силы.")

    def is_exhausted(self):
        return self.energy <= 0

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
                print(f"Статистика: ходов={self.moves}, отдыхов={self.rests}, "
                      f"энергия={self.energy:.1f}, расстояние={distance_to_prey:.1f}")
                return True

            elif self.is_exhausted():
                self.rest_and_recover_energy()
                continue

            next_move = self.move_towards_prey(prey_pos)
            self.update_position(next_move)
            print(f"Охотник переместился в точку {next_move}, энергия={self.energy}")
            steps += 1

        print("Охота не удалась (превышен лимит шагов)")
        return False

def run_test(name, pos_x, pos_y, energy, prey_x, prey_y):
    print(f"\n{'='*60}")
    print(f"ТЕСТ: {name}")
    print(f"Охотник: ({pos_x}, {pos_y}), энергия={energy}")
    print(f"Добыча: ({prey_x}, {prey_y})")
    print('='*60)
    hunter = Hunter(pos_x, pos_y, energy)
    hunter.hunt((prey_x, prey_y))

if __name__ == "__main__":
    print("ЧАСТЬ 1: ТЕСТИРОВАНИЕ ОРИГИНАЛЬНОГО СЦЕНАРИЯ")
    run_test("Близко, много энергии", 10, 10, 100, 15, 15)
    run_test("Далеко, средняя энергия", 0, 0, 50, 80, 90)
    run_test("Далеко, мало энергии", 5, 5, 20, 95, 95)
    run_test("Среднее расстояние, энергия 30", 20, 30, 30, 70, 60)
