"""Run this file. Week 15: Alvida's last stand."""
import pygame

from audio import load_sounds, toggle_sound
from world import HEIGHT, WIDTH, World

SCALE = 3
LOOP_FPS = 60


def main():
    pygame.display.init()
    pygame.font.init()
    try:
        pygame.mixer.init()
    except pygame.error:
        pass  # No audio device: keep playing without sound.
    load_sounds()  # Once per game, not once per reset.
    window = pygame.display.set_mode((WIDTH * SCALE, HEIGHT * SCALE), vsync=1)
    pygame.display.set_caption("Week 15 - Defeat Alvida")
    screen = pygame.Surface((WIDTH, HEIGHT))
    clock = pygame.time.Clock()
    world = World()  # See TEST_BOSS in world.py to choose where to start.

    running = True
    while running:
        dt = min(clock.tick(LOOP_FPS) / 1000, 0.05)
        events = pygame.event.get()  # Collect once; forward player events below.
        player_events = []
        reset_requested = False
        for event in events:
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_F1:
                world.debug = not world.debug
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_F2:
                world.show_map = not world.show_map
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_m:
                toggle_sound()
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                reset_requested = True
            else:
                player_events.append(event)
        if not running:
            break
        if reset_requested:
            world.reset()
            player_events = []  # Old punches/jumps must not affect the fresh player.

        keys = pygame.key.get_pressed()
        world.update(dt, keys, player_events)
        world.draw(screen)
        pygame.transform.scale(screen, window.get_size(), window)
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    main()
