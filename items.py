"""Oranges restore one heart. The rare roast restores four."""
import pygame

from spritesheet import ASSETS


class Food:
    def __init__(self, surface, x, feet, kind="orange"):
        self.surface = surface
        filename = "food.png"
        self.amount = 1
        if kind == "pig":
            filename = "food2.png"
            self.amount = 4
        self.image = pygame.image.load(str(ASSETS / filename)).convert_alpha()
        self.rect = self.image.get_rect(midbottom=(x, feet))

    def draw(self):
        self.surface.blit(self.image, self.rect)

    def collect(self, player):
        if self.rect.colliderect(player.rect):
            return player.heal(self.amount)
        return False
