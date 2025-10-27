import pygame
import random
import sys
import time

# --- Инициализация pygame ---
pygame.init()
pygame.mixer.init()

# --- Константы ---
WIDTH, HEIGHT = 800, 600
FPS = 60

# Цвета
WHITE = (255, 255, 255)
BLUE = (0, 120, 255)
ORANGE = (255, 140, 0)
RED = (255, 0, 0)
BLACK = (0, 0, 0)

# --- Класс Игрока ---
class Player:
    def __init__(self, x, y, width=100, height=20, speed=8):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.speed = speed

    def move(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            self.x -= self.speed
        if keys[pygame.K_RIGHT]:
            self.x += self.speed

        # Телепортация через порталы
        if self.x > WIDTH:
            self.x = -self.width
        elif self.x + self.width < 0:
            self.x = WIDTH

    def draw(self, window):
        pygame.draw.rect(window, BLUE, (self.x, self.y, self.width, self.height))

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)


# --- Класс Квадрата ---
class Square:
    def __init__(self, speed=5, size=30):
        self.size = size
        self.speed = speed
        self.x = random.randint(0, WIDTH - size)
        self.y = 0

    def fall(self):
        self.y += self.speed
        if self.y > HEIGHT:
            self.reset_position()
            return False
        return True

    def draw(self, window):
        pygame.draw.rect(window, RED, (self.x, self.y, self.size, self.size))

    def reset_position(self):
        self.y = 0
        self.x = random.randint(0, WIDTH - self.size)

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.size, self.size)


# --- Класс Игры ---
class Game:
    def __init__(self):
        self.window = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Поймай квадрат")
        self.clock = pygame.time.Clock()

        # Фон
        try:
            self.background = pygame.image.load("assets/background.jpg").convert()
            self.background = pygame.transform.scale(self.background, (WIDTH, HEIGHT))
        except:
            self.background = None

        # Звуки
        try:
            self.catch_sound = pygame.mixer.Sound("assets/catch.wav")
        except:
            self.catch_sound = None

        try:
            pygame.mixer.music.load("assets/music.mp3")
            pygame.mixer.music.set_volume(0.3)
            pygame.mixer.music.play(-1)
        except:
            pass

        # Игровые объекты
        self.player = Player(WIDTH // 2 - 50, HEIGHT - 40)
        self.square = Square()
        self.score = 0
        self.game_over = False
        self.start_time = time.time()
        self.end_time = None
        self.font = pygame.font.SysFont(None, 48)

        # Создаём порталы
        self.left_portal = self.create_portal_surface(BLUE, left=True)
        self.right_portal = self.create_portal_surface(ORANGE, left=False)

    # --- Создание градиентного портала ---
    def create_portal_surface(self, color, left=True):
        portal_width = 40
        surface = pygame.Surface((portal_width, HEIGHT), pygame.SRCALPHA)
        for i in range(portal_width):
            alpha = 255 - int((i / portal_width) * 255)
            r, g, b = color
            rect_width = 1
            if left:
                x = i  # слева направо
            else:
                x = portal_width - 1 - i  # справа налево
            rect = pygame.Rect(x, 0, rect_width, HEIGHT)
            surface.fill((r, g, b, alpha), rect)
        return surface

    def draw_portals(self):
        self.window.blit(self.left_portal, (0, 0))
        self.window.blit(self.right_portal, (WIDTH - self.left_portal.get_width(), 0))

    def reset(self):
        self.player = Player(WIDTH // 2 - 50, HEIGHT - 40)
        self.square = Square()
        self.score = 0
        self.start_time = time.time()
        self.end_time = None
        self.game_over = False

    def draw_text(self, text, size, color, x, y, center=False):
        font_obj = pygame.font.SysFont(None, size)
        surface = font_obj.render(text, True, color)
        rect = surface.get_rect()
        if center:
            rect.center = (x, y)
        else:
            rect.topleft = (x, y)
        self.window.blit(surface, rect)

    def update(self):
        self.player.move()
        alive = self.square.fall()

        if self.player.get_rect().colliderect(self.square.get_rect()):
            self.score += 1
            self.square.speed += 0.5
            self.square.reset_position()
            if self.catch_sound:
                self.catch_sound.play()
        elif not alive:
            self.score -= 1

        if self.score < 0:
            self.game_over = True
            self.end_time = time.time()

    def draw(self):
        if self.background:
            self.window.blit(self.background, (0, 0))
        else:
            self.window.fill(WHITE)

        self.draw_portals()

        if not self.game_over:
            self.player.draw(self.window)
            self.square.draw(self.window)
            elapsed = time.time() - self.start_time
            self.draw_text(f"Score: {self.score}", 40, BLACK, 10, 10)
            self.draw_text(f"Time: {elapsed:.1f}s", 32, BLACK, 10, 60)
        else:
            self.draw_text("GAME OVER", 72, RED, WIDTH // 2, HEIGHT // 2 - 80, center=True)
            self.draw_text(f"Final Score: {self.score}", 48, BLACK, WIDTH // 2, HEIGHT // 2 - 20, center=True)
            total_time = self.end_time - self.start_time if self.end_time else 0
            self.draw_text(f"Time: {total_time:.1f}s", 36, BLACK, WIDTH // 2, HEIGHT // 2 + 30, center=True)
            self.draw_text("Press SPACE to restart", 36, (80, 80, 80), WIDTH // 2, HEIGHT // 2 + 90, center=True)

        pygame.display.flip()

    def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                if self.game_over and event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    self.reset()

            if not self.game_over:
                self.update()

            self.draw()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()


# --- Запуск ---
if __name__ == "__main__":
    game = Game()
    game.run()