"""Классическая игра «Змейка» на pygame."""
import random

import pygame as pg

pg.init()

# Константы
GRID_SIZE = 20  # размер клетки
SCREEN_WIDTH = 640
SCREEN_HEIGHT = 480

GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE
CENTER_POSITION = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

BOARD_BACKGROUND_COLOR = (0, 0, 0)
SNAKE_COLOR = (0, 255, 0)
APPLE_COLOR = (255, 0, 0)
BODY_COLOR = (200, 200, 200)

UP = (0, -GRID_SIZE)
DOWN = (0, GRID_SIZE)
LEFT = (-GRID_SIZE, 0)
RIGHT = (GRID_SIZE, 0)

screen = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT),
                             pg.HWSURFACE | pg.DOUBLEBUF)
pg.display.set_caption('Змейка')
clock = pg.time.Clock()


class GameObject:
    """Базовый класс игровых объектов."""

    def __init__(self, position=CENTER_POSITION, body_color=BODY_COLOR):
        self.position = position
        self.body_color = body_color

    def draw(self):
        """Отрисовка объекта — переопределяется в дочерних классах."""
        raise NotImplementedError('Метод draw() должен быть реализован '
                                  'в дочернем классе.')


class Apple(GameObject):
    """Яблоко: хранит координаты и появляется в случайной клетке."""

    def __init__(self, position=CENTER_POSITION,
                 body_color=APPLE_COLOR, occupied_cells=None):
        super().__init__(position, body_color)
        self.randomize_position(occupied_cells)

    def randomize_position(self, occupied_cells=None):
        """Случайная позиция яблока с шагом сетки."""
        while True:
            new_position = (
                random.randint(0, GRID_WIDTH - 1) * GRID_SIZE,
                random.randint(0, GRID_HEIGHT - 1) * GRID_SIZE,
            )
            if not occupied_cells or new_position not in occupied_cells:
                self.position = new_position
                break

    def draw(self):
        """Отрисовка яблока на экране."""
        rect = pg.Rect(self.position, (GRID_SIZE, GRID_SIZE))
        pg.draw.rect(screen, self.body_color, rect)


class Snake(GameObject):
    """Змейка: сегменты, движение, рост и отрисовка."""

    def __init__(self, position=CENTER_POSITION, body_color=SNAKE_COLOR):
        super().__init__(position, body_color)
        self.length = 1
        self.positions = [position]
        self.direction = RIGHT
        self.next_direction = None
        self.last = position

    def get_head_position(self):
        """Возвращает координаты головы змейки."""
        return self.positions[0]

    def update_direction(self, next_direction):
        """Обновляет направление движения змейки."""
        if next_direction:
            # Нельзя развернуться на 180 градусов
            opposite = (-self.direction[0], -self.direction[1])
            if next_direction != opposite:
                self.direction = next_direction

    def move(self):
        """Перемещает змейку в текущем направлении."""
        head_x, head_y = self.get_head_position()
        dx, dy = self.direction
        new_head = (
            (head_x + dx) % SCREEN_WIDTH,
            (head_y + dy) % SCREEN_HEIGHT,
        )
        self.positions.insert(0, new_head)
        self.last = self.positions[-1]
        if len(self.positions) > self.length:
            self.positions.pop()

    def reset(self):
        """Сбрасывает состояние змейки."""
        self.length = 1
        self.positions = [CENTER_POSITION]
        self.direction = random.choice([UP, DOWN, LEFT, RIGHT])
        self.next_direction = None
        self.last = None

    def draw(self):
        """Отрисовка змейки на экране."""
        # Очищаем клетку, с которой змейка «уползла»
        if self.last:
            last_rect = pg.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pg.draw.rect(screen, BOARD_BACKGROUND_COLOR, last_rect)
        for position in self.positions:
            rect = pg.Rect(position, (GRID_SIZE, GRID_SIZE))
            pg.draw.rect(screen, self.body_color, rect)


def handle_keys(game_object):
    """Обрабатывает нажатия клавиш для управления змейкой."""
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            raise SystemExit
        elif event.type == pg.KEYDOWN:
            if event.key == pg.K_UP and game_object.direction != DOWN:
                game_object.next_direction = UP
            elif event.key == pg.K_DOWN and game_object.direction != UP:
                game_object.next_direction = DOWN
            elif event.key == pg.K_LEFT and game_object.direction != RIGHT:
                game_object.next_direction = LEFT
            elif event.key == pg.K_RIGHT and game_object.direction != LEFT:
                game_object.next_direction = RIGHT


def main():
    """Главная функция игры."""
    snake = Snake()
    apple = Apple()

    while True:
        clock.tick(20)
        handle_keys(snake)
        snake.update_direction(snake.next_direction)

        snake.move()
        # Змейка съела яблоко
        if snake.get_head_position() == apple.position:
            snake.length += 1
            apple.randomize_position(occupied_cells=snake.positions)
        # Змейка столкнулась с собой — начало новой игры
        elif snake.get_head_position() in snake.positions[1:]:
            screen.fill(BOARD_BACKGROUND_COLOR)
            snake.reset()

        apple.draw()
        snake.draw()
        pg.display.update()


if __name__ == '__main__':
    main()
