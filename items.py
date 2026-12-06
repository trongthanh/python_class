"""A stationary orange on the ship."""
import pygame

from spritesheet import ASSETS


class Food:
    def __init__(self, surface, x, feet):
        self.surface = surface
        self.image = pygame.image.load(str(ASSETS / "food.png")).convert_alpha()
        self.rect = self.image.get_rect(midbottom=(x, feet))
        self.amount = 3

    def draw(self):
        # TODO 3: draw on the ship, not the screen.
        pass

    def collect(self, player):
        # TODO 4: only ask Luffy to heal if his body overlaps the orange.
        return False
