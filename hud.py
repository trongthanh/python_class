"""Pixel hearts and a fixed stage label on the 240 x 160 game screen."""
import pygame


# One 9 x 8 sprite: outline, lit pixel, red fill, shaded tip.
HEART = (" oo   oo ",
         "orrrorrro",
         "o+rrrrrro",
         "orrrrrrro",
         " orrrrro ",
         "  orrro  ",
         "   oso   ",
         "    o    ")


def heart_sprite(full):
    image = pygame.Surface((9, 8), pygame.SRCALPHA)
    colors = {'o': '#35182a', '+': '#fff1d7', 'r': '#ff435b', 's': '#b62646'}
    for y, row in enumerate(HEART):
        for x, pixel in enumerate(row):
            if pixel != ' ':
                color = colors[pixel]
                if not full and pixel != 'o':
                    color = '#645268'
                image.set_at((x, y), color)
    return image


class Hud:
    def __init__(self, size, max_hp, stage, title):
        self.heart = heart_sprite(True)
        empty = heart_sprite(False)
        self.frame = pygame.Surface(size, pygame.SRCALPHA)
        width, height = size
        font = pygame.font.Font(None, 12)
        for slot in range(max_hp):
            self.frame.blit(empty, (5 + slot * 10, 4))
        name = f'Stage {stage}: {title}'
        gold = font.render(name, True, 'gold')
        box = gold.get_rect(topright=(width - 5, 4))
        self.frame.blit(font.render(name, True, 'black'), box.move(1, 1))
        self.frame.blit(gold, box)
        pygame.draw.rect(self.frame, (0, 0, 0, 180), (0, height - 12, width, 12))
        hints = 'A/D: MOVE SPACE: JUMP J: PUNCH K: PISTOL R: RESET'
        self.frame.blit(font.render(hints, True, 'white'), (5, height - 10))
