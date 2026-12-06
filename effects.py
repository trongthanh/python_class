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
        # TODO 1b: move, then let gravity pull. TODO 1c: count down life.
        pass

    def draw(self):
        # TODO 1a: a white spark with a dark outline. TODO 1c: fade its color.
        pass
