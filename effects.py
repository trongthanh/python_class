"""One world-space hit spark. Each impact sends six in different directions."""
import pygame


class HitParticle:
    VELOCITIES = ((-70, -55), (-32, -85), (20, -90), (75, -45), (-65, 25), (62, 30))

    def __init__(self, surface, x, y, vx, vy):
        self.surface = surface
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.life = 0.24

    def update(self, dt):
        self.life -= dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += 140 * dt

    def draw(self):
        color = "white"
        if self.life < 0.08:
            color = "orange"
        elif self.life < 0.16:
            color = "yellow"
        pygame.draw.rect(self.surface, "black", (self.x - 1, self.y - 1, 4, 4))
        pygame.draw.rect(self.surface, color, (self.x, self.y, 2, 2))
