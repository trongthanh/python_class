"""Short action cues. The main loop initializes the optional mixer."""
import pygame
from spritesheet import ASSETS

NAMES = ("jump", "punch", "hit", "food", "slash", "mallet")
sounds = {}
muted = False


def load_sounds():
    if pygame.mixer.get_init() is None:
        return
    for name in NAMES:
        sound = pygame.mixer.Sound(str(ASSETS / f"{name}.wav"))
        sound.set_volume(0.28)
        sounds[name] = sound
    pygame.mixer.music.load(str(ASSETS / "music.ogg"))
    pygame.mixer.music.set_volume(0.12)
    pygame.mixer.music.play(-1)


def toggle_sound():
    global muted
    if pygame.mixer.get_init() is None:
        return
    muted = not muted
    if muted:
        pygame.mixer.music.pause()
        pygame.mixer.stop()
    else:
        pygame.mixer.music.unpause()


def play_sound(name):
    if not muted and name in sounds:
        sounds[name].play()
