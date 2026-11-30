"""
Street Racer - a simple top-down racing game made with pygame.

Install:  pip install pygame
Run:      python racing_game.py

Controls:
  LEFT / RIGHT or A / D  - steer
  UP / W                 - accelerate
  DOWN / S               - brake
  SPACE                  - restart after a crash
  ESC                    - quit
"""
import random
import sys

import pygame

pygame.init()

# ---------- Settings ----------
WIDTH, HEIGHT = 480, 720
FPS = 60
ROAD_LEFT, ROAD_RIGHT = 60, 420
LANES = 4
LANE_W = (ROAD_RIGHT - ROAD_LEFT) // LANES

GRASS = (34, 139, 34)
ROAD = (50, 50, 50)
WHITE = (240, 240, 240)
YELLOW = (255, 215, 0)
RED = (220, 40, 40)
CAR_COLORS = [(60, 120, 255), (255, 140, 0), (160, 60, 200), (0, 190, 190), (230, 230, 60)]

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Street Racer")
clock = pygame.time.Clock()
font = pygame.font.SysFont("arial", 24, bold=True)
big_font = pygame.font.SysFont("arial", 48, bold=True)


def draw_car(surface, rect, color):
    """Draw a simple car using shapes."""
    pygame.draw.rect(surface, color, rect, border_radius=8)
    # windshield + rear window
    pygame.draw.rect(surface, (180, 220, 255),
                     (rect.x + 6, rect.y + rect.h * 0.22, rect.w - 12, rect.h * 0.2), border_radius=4)
    pygame.draw.rect(surface, (140, 180, 220),
                     (rect.x + 6, rect.y + rect.h * 0.65, rect.w - 12, rect.h * 0.15), border_radius=4)
    # wheels
    for wx in (rect.x - 3, rect.right - 5):
        for wy in (rect.y + 8, rect.bottom - 22):
            pygame.draw.rect(surface, (20, 20, 20), (wx, wy, 8, 16), border_radius=3)


class Player:
    def __init__(self):
        self.rect = pygame.Rect(0, 0, 40, 70)
        self.reset()

    def reset(self):
        self.rect.center = (WIDTH // 2, HEIGHT - 110)
        self.speed = 6.0  # forward speed (affects scroll + score)

    def update(self, keys):
        steer = 5 + self.speed * 0.3
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.rect.x -= steer
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.rect.x += steer
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.speed = min(self.speed + 0.08, 16)
        elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.speed = max(self.speed - 0.2, 3)
        else:
            self.speed = max(self.speed - 0.01, 6)  # drift back to cruise speed

        # stay on the road
        self.rect.left = max(self.rect.left, ROAD_LEFT + 4)
        self.rect.right = min(self.rect.right, ROAD_RIGHT - 4)

    def draw(self, surface):
        draw_car(surface, self.rect, RED)


class Traffic:
    def __init__(self, scroll_speed):
        lane = random.randrange(LANES)
        x = ROAD_LEFT + lane * LANE_W + (LANE_W - 40) // 2
        self.rect = pygame.Rect(x, -90, 40, 70)
        self.color = random.choice(CAR_COLORS)
        self.speed = random.uniform(2, 5)  # traffic moves forward slower than you

    def update(self, player_speed):
        self.rect.y += player_speed - self.speed + 2

    def draw(self, surface):
        draw_car(surface, self.rect, self.color)


def draw_road(offset):
    screen.fill(GRASS)
    pygame.draw.rect(screen, ROAD, (ROAD_LEFT, 0, ROAD_RIGHT - ROAD_LEFT, HEIGHT))
    pygame.draw.rect(screen, WHITE, (ROAD_LEFT - 4, 0, 4, HEIGHT))
    pygame.draw.rect(screen, WHITE, (ROAD_RIGHT, 0, 4, HEIGHT))
    # dashed lane lines
    for i in range(1, LANES):
        x = ROAD_LEFT + i * LANE_W - 2
        for y in range(-80, HEIGHT, 80):
            pygame.draw.rect(screen, YELLOW if i == LANES // 2 else WHITE, (x, y + offset % 80, 4, 40))


def main():
    player = Player()
    traffic = []
    offset = 0.0
    distance = 0.0
    best = 0
    spawn_timer = 0
    game_over = False

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                if event.key == pygame.K_SPACE and game_over:
                    player.reset()
                    traffic.clear()
                    distance = 0
                    game_over = False

        keys = pygame.key.get_pressed()

        if not game_over:
            player.update(keys)
            offset += player.speed
            distance += player.speed / 20

            # spawn traffic more often as you go faster
            spawn_timer -= 1
            if spawn_timer <= 0:
                traffic.append(Traffic(player.speed))
                spawn_timer = max(20, int(70 - player.speed * 2.5)) + random.randint(0, 20)

            for car in traffic:
                car.update(player.speed)
            traffic = [c for c in traffic if c.rect.top < HEIGHT + 20]

            # collision (slightly forgiving hitbox)
            hitbox = player.rect.inflate(-8, -8)
            if any(hitbox.colliderect(c.rect.inflate(-8, -8)) for c in traffic):
                game_over = True
                best = max(best, int(distance))

        # ---------- Draw ----------
        draw_road(offset)
        for car in traffic:
            car.draw(screen)
        player.draw(screen)

        screen.blit(font.render(f"Distance: {int(distance)} m", True, WHITE), (10, 10))
        screen.blit(font.render(f"Speed: {int(player.speed * 10)} km/h", True, WHITE), (10, 40))
        screen.blit(font.render(f"Best: {best} m", True, YELLOW), (WIDTH - 140, 10))

        if game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150))
            screen.blit(overlay, (0, 0))
            text = big_font.render("CRASH!", True, RED)
            screen.blit(text, text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 40)))
            sub = font.render(f"You drove {int(distance)} m", True, WHITE)
            screen.blit(sub, sub.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 10)))
            hint = font.render("Press SPACE to restart", True, WHITE)
            screen.blit(hint, hint.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 50)))

        pygame.display.flip()
        clock.tick(FPS)


if __name__ == "__main__":
    main()