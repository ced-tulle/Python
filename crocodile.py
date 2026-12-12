import math
import pygame

WIDTH, HEIGHT = 900, 700
BG = (8, 12, 20)
BONE = (225, 228, 232)
JOINT = (170, 175, 185)

NUM = 22        # bilang ng vertebrae
SEG = 14        # haba ng bawat segment
SPEED = 3.2     # bilis ng lagarto
V = pygame.Vector2


def polar(angle, length):
    return V(math.cos(angle), math.sin(angle)) * length


def wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


class Leg:
    def __init__(self, side, idx, front):
        self.side, self.idx, self.front = side, idx, front
        self.foot = V()
        self.start, self.end = V(), V()
        self.t = 1.0    # 1.0 = nakatapak

    def target(self, spine, angles):
        a = angles[self.idx]
        return spine[self.idx] + polar(a, 30) + polar(a + self.side * math.pi / 2, 68)

    def update(self, spine, angles, partner):
        goal = self.target(spine, angles)
        if self.t >= 1 and partner.t >= 1 and self.foot.distance_to(goal) > 55:
            self.start = V(self.foot)
            self.end = goal + polar(angles[self.idx], 22)
            self.t = 0.0
        if self.t < 1:
            self.t = min(1.0, self.t + 0.11)
            self.foot = self.start.lerp(self.end, self.t)

    def draw(self, screen, spine, angles):
        a = angles[self.idx]
        hip = spine[self.idx] + polar(a + self.side * math.pi / 2, 12)

        # 2-bone inverse kinematics
        l1, l2 = 46, 50
        d = self.foot - hip
        dist = max(8, min(d.length(), l1 + l2 - 0.1))
        base = math.atan2(d.y, d.x)
        foot = hip + polar(base, dist)
        cos_a = (l1 * l1 + dist * dist - l2 * l2) / (2 * l1 * dist)
        bend = self.side if self.front else -self.side
        knee = hip + polar(base + bend * math.acos(max(-1, min(1, cos_a))), l1)

        pygame.draw.line(screen, BONE, spine[self.idx], hip, 5)
        pygame.draw.line(screen, BONE, hip, knee, 5)
        pygame.draw.line(screen, BONE, knee, foot, 4)
        for p, r in ((hip, 6), (knee, 5), (foot, 4)):
            pygame.draw.circle(screen, JOINT, p, r)

        # mga daliri
        for off in (-0.6, 0, 0.6):
            tip = foot + polar(a + self.side * 0.5 + off, 15)
            pygame.draw.line(screen, BONE, foot, tip, 2)
            pygame.draw.circle(screen, BONE, tip, 3)


def draw_skull(screen, pos, a):
    def pt(x, y):
        return pos + polar(a, x) + polar(a + math.pi / 2, y)

    outline = [(-4, -14), (14, -17), (38, -7), (42, 0), (38, 7), (14, 17), (-4, 14)]
    pygame.draw.polygon(screen, BONE, [pt(x, y) for x, y in outline])
    for s in (-1, 1):
        pygame.draw.circle(screen, BG, pt(12, 8 * s), 5)    # mata
        pygame.draw.circle(screen, BG, pt(33, 3 * s), 2)    # ilong


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Procedural na Lagarto")
    clock = pygame.time.Clock()

    spine = [V(WIDTH // 2 - i * SEG, HEIGHT // 2) for i in range(NUM)]
    angles = [0.0] * NUM
    legs = [Leg(-1, 4, True), Leg(1, 4, True),
            Leg(-1, 13, False), Leg(1, 13, False)]
    for leg in legs:
        leg.foot = leg.target(spine, angles)
    # magkapares para salit-salit ang hakbang
    partners = [legs[1], legs[0], legs[3], legs[2]]

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False

        # sumunod ang ulo sa mouse
        to_mouse = V(pygame.mouse.get_pos()) - spine[0]
        if to_mouse.length() > 50:
            want = math.atan2(to_mouse.y, to_mouse.x)
            angles[0] += max(-0.07, min(0.07, wrap(want - angles[0])))
            spine[0] += polar(angles[0], SPEED)

        # sumunod ang katawan, may limit sa pagbaluktot
        for i in range(1, NUM):
            d = spine[i - 1] - spine[i]
            diff = wrap(math.atan2(d.y, d.x) - angles[i - 1])
            angles[i] = angles[i - 1] + max(-0.28, min(0.28, diff))
            spine[i] = spine[i - 1] - polar(angles[i], SEG)

        for leg, partner in zip(legs, partners):
            leg.update(spine, angles, partner)

        screen.fill(BG)

        # tadyang (ribs)
        for i in range(3, 15):
            length = 16 + 22 * math.sin((i - 2) / 13 * math.pi)
            for s in (-1, 1):
                mid = spine[i] + polar(angles[i] + s * 1.6, length * 0.6)
                tip = mid + polar(angles[i] + s * 2.2, length * 0.5)
                pygame.draw.lines(screen, JOINT, False, [spine[i], mid, tip], 2)

        for leg in legs:
            leg.draw(screen, spine, angles)

        # gulugod at buntot
        for i in range(NUM - 1):
            pygame.draw.line(screen, BONE, spine[i], spine[i + 1], max(2, 7 - i // 4))
        for i in range(1, NUM):
            pygame.draw.circle(screen, BONE, spine[i], max(2, 8 - i // 3))

        draw_skull(screen, spine[0], angles[0])
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()