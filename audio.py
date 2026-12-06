"""Short action cues. The main loop initializes the optional mixer."""
import pygame
from spritesheet import ASSETS

NAMES = ("jump", "punch", "hit", "food", "slash")
sounds = {}


def load_sounds():
    if pygame.mixer.get_init() is None:
        return
    for name in NAMES:
        sound = pygame.mixer.Sound(str(ASSETS / f"{name}.wav"))
        sound.set_volume(0.28)
        sounds[name] = sound


def play_sound(name):
    if name in sounds:
        sounds[name].play()
