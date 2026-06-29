import pgzrun
import random
import math

# ── Константы ──────────────────────────────
TITLE = 'Тык-тык'
WIDTH = 800
HEIGHT = 600
BACKGROUND_COLOR = (20, 30, 40)
TEXT_COLOR = (220, 220, 220)
SECONDARY_TEXT_COLOR = (200, 200, 200)
HINT_TEXT_COLOR = (180, 180, 200)
HELP_TEXT_COLOR = (160, 160, 180)
MIN_SPEED = 1.0
MAX_SPEED = 3.0
MIN_CIRCLES = 3
MAX_CIRCLES = 7

# ── Класс Circle ───────────────────────────
class Circle:

    def __init__(self):
        self.radius = random.randint(15, 35)
        self.color = (random.randint(100, 255),
                      random.randint(100, 255),
                      random.randint(100, 255))
        self.x = random.randint(self.radius, WIDTH - self.radius)
        self.y = random.randint(self.radius, HEIGHT - self.radius)
        # Через синус и косинус задаю случайное направление движения
        speed = random.uniform(MIN_SPEED, MAX_SPEED)
        angle = random.uniform(0, 2 * math.pi)
        self.dx = math.cos(angle) * speed
        self.dy = math.sin(angle) * speed
        # Анимация лопания
        self.is_popping = False
        self.pop_progress = 0.0
        self.pop_speed = 0.2

    def move(self, multiplier):
        if self.is_popping:
            return
        # Движение шариков с учетом множителя скорости
        self.x += self.dx * multiplier
        self.y += self.dy * multiplier
        # Отскок шариуов от стен
        if self.x - self.radius < 0:
            self.x = self.radius
            self.dx = -self.dx
        if self.x + self.radius > WIDTH:
            self.x = WIDTH - self.radius
            self.dx = -self.dx
        if self.y - self.radius < 0:
            self.y = self.radius
            self.dy = -self.dy
        if self.y + self.radius > HEIGHT:
            self.y = HEIGHT - self.radius
            self.dy = -self.dy
    def update(self): # Обновляю анимацию. Возвращается True если шарик полностью исчез
        if not self.is_popping:
            return False
        self.pop_progress += self.pop_speed
        return self.pop_progress >= 1

    def draw(self):# Если еще не лопаем шрик - рисуется обычный шарик
        if not self.is_popping:
            screen.draw.filled_circle((self.x, self.y), self.radius, self.color)
            screen.draw.circle((self.x, self.y), self.radius, (255, 255, 255))
            return
        # Иначе рисуею с уменьшающимся радиусом (эффект сдувания)
        r = int(self.radius * (1 - self.pop_progress))
        if r < 1:
            r = 1
            screen.draw.filled_circle((self.x, self.y), r, self.color)

    def is_clicked(self, pos):
        # Проверяю, попали ли мы в круг
        # Вычисляю расстояние от центра до точки клика
        d = math.sqrt((self.x - pos[0]) ** 2 + (self.y - pos[1]) ** 2)
        return d <= self.radius


# ── Класс Game ─────────────────────────────
class Game:
    def __init__(self):
        self.setup_game()

    def setup_game(self):
        # Начинается новую игру
        self.circles = []  # Список всех шариков на экране
        self.score = 0  # Счет
        self.speed_multiplier = 1.0  # На сколько ускоряем игру

        count = random.randint(MIN_CIRCLES, MAX_CIRCLES) # Создаю начальные шарики
        for _ in range(count):
            self.circles.append(self.spawn_circle())

    def spawn_circle(self):
        return Circle()

    def handle_click(self, pos): # Проверяю все шарики - попали ли в какой-то
        for circle in self.circles:
            if circle.is_clicked(pos):
                circle.is_popping = True # Запускаю анимацию лопания
                self.score += 1
                self.speed_multiplier = 1 + self.score * 0.1 # С каждым очком игра ускоряется на 10%
                break

    def update(self):
        # Обновление всех шариков. Если лопнул - удаляется
        new_circles = []
        popped = 0

        for c in self.circles:
            if c.update():
                popped += 1
            else:
                new_circles.append(c)
        self.circles = new_circles
        # Создаею новые шарики вместо лопнувших (чтобы количество не менялось)
        for _ in range(popped):
            self.circles.append(self.spawn_circle())
        for c in self.circles:  # Двигаю все шарики с текущей скоростью
            c.move(self.speed_multiplier)

    def draw(self): # Отрисовка всего
        screen.fill(BACKGROUND_COLOR)
        for c in self.circles:
            c.draw()
            # Интерфейс
        screen.draw.text(f'Счет: {self.score}',
            topleft=(20, 20), fontsize=30, color=TEXT_COLOR)
        screen.draw.text(f'Скорость: x{self.speed_multiplier:.1f}',
            topright=(WIDTH-20, 20), fontsize=30, color=SECONDARY_TEXT_COLOR)
        # Подсказки внизу
        screen.draw.text(
            'Нажимай левой кнопкой мыши на шарики, чтобы лопать их',
            center=(WIDTH//2, HEIGHT-40), fontsize=24, color=HINT_TEXT_COLOR)
        screen.draw.text('R - новая игра | ESC - выход',
            center=(WIDTH//2, HEIGHT-15), fontsize=20, color=HELP_TEXT_COLOR)


# ── Pygame Zero хуки ───────────────────────
game = Game()
def update(): game.update()
def draw(): game.draw()
def on_mouse_down(pos, button):
    if button == mouse.LEFT:
        game.handle_click(pos)
def on_key_down(key):
    if key == keys.R:
        game.setup_game()
    elif key == keys.ESCAPE:
        exit()
pgzrun.go()

