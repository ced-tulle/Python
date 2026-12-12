import math
import random
import pygame

SIZE, SCALE = 200, 3          # maliit na canvas, pinalaki para pixelated
WHITE, BLACK = (236, 236, 232), (15, 15, 15)

# palitan mo ito ng sarili mong mensahe
MESSAGES = ["hey...", "ikaw pa rin", "naaalala kita", "kumusta ka na?", "miss na kita"]


def wobbly(surf, points, width=2, closed=False):
    """Guhit na parang iginuhit ng kamay."""
    pts = [(x + random.uniform(-.6, .6), y + random.uniform(-.6, .6)) for x, y in points]
    pygame.draw.lines(surf, BLACK, closed, pts, width)


def face(surf, x, y, blink):
    wobbly(surf, [(x + 18 * math.cos(a / 16 * math.tau),
                   y + 18 * math.sin(a / 16 * math.tau)) for a in range(16)], 2, True)
    for ex in (x - 6, x + 6):
        if blink:
            wobbly(surf, [(ex - 3, y - 2), (ex + 3, y - 2)])
        else:
            pygame.draw.circle(surf, BLACK, (ex, y - 2), 2)
    wobbly(surf, [(x - 5, y + 9), (x, y + 6), (x + 5, y + 9)])   # malungkot


def butterfly(surf, x, y, t):
    w = 3 + 7 * abs(math.sin(t * 9))   # pagaspas ng pakpak
    for s in (-1, 1):
        pygame.draw.polygon(surf, BLACK, [(x, y), (x + s * w, y - 7), (x + s * w, y - 1)])
        pygame.draw.polygon(surf, BLACK, [(x, y), (x + s * w * .7, y + 6), (x + s, y + 4)])
    wobbly(surf, [(x, y - 4), (x, y + 5)])


def main():
    pygame.init()
    screen = pygame.display.set_mode((SIZE * SCALE, SIZE * SCALE))
    pygame.display.set_caption("I miss you...")
    canvas = pygame.Surface((SIZE, SIZE))
    font = pygame.font.SysFont("comicsansms", 18)
    clock = pygame.time.Clock()
    dots = [(random.randrange(SIZE), random.randrange(SIZE)) for _ in range(5)]
    start = pygame.time.get_ticks()

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        t = (pygame.time.get_ticks() - start) / 1000
        canvas.fill(WHITE)
        for d in dots:
            pygame.draw.circle(canvas, BLACK, d, 1)

        x = int(95 + math.sin(t * .8) * 8)
        y = int(115 + math.sin(t * 2) * 3)
        face(canvas, x, y, t % 3 > 2.8)
        butterfly(canvas, x + 42 + math.cos(t * 1.7) * 10,
                  y - 14 + math.sin(t * 2.6) * 9, t)

        # lumalabas nang isa-isa ang letra
        index, local = int(t // 3) % len(MESSAGES), t % 3
        text = MESSAGES[index][:int(local * 10)]
        img = font.render(text, False, BLACK)
        full = font.size(MESSAGES[index])[0]
        canvas.blit(img, ((SIZE - full) // 2, 60))

        pygame.transform.scale(canvas, screen.get_size(), screen)
        pygame.display.flip()
        clock.tick(12)   # mababang fps para hand-drawn ang dating

    pygame.quit()


if __name__ == "__main__":
    main()