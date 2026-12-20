"""Week 01: The Shape Pool. Run this file; today's code goes in pool.py."""

import pygame
import pymunk
import pymunk.pygame_util

import pool
from hand import Hand


WIDTH = 800
HEIGHT = 670
STEP = 1 / 60
MAX_SPEED = 1500
HELP = "Drag: grab and throw   Right-click: add a shape   Space: kick   R: reset   Esc: quit"


def limit_speed(space):
    # Safety net: anything faster could skip through a wall in one step.
    for body in space.bodies:
        if body.velocity.length > MAX_SPEED:
            body.velocity = body.velocity.scale_to_length(MAX_SPEED)


def draw_status(screen, font, space):
    shapes = [body for body in space.bodies if body.body_type == pymunk.Body.DYNAMIC]
    if not shapes:
        hint = font.render("The space is empty. Add a ball in pool.py (Step 1).", True, "orange")
        screen.blit(hint, hint.get_rect(center=(WIDTH / 2, 300)))
    screen.blit(font.render(HELP, True, "white"), (16, HEIGHT - 44))
    gravity = space.gravity
    status = f"Shapes: {len(shapes)}    Gravity: ({gravity.x:.0f}, {gravity.y:.0f})"
    screen.blit(font.render(status, True, "white"), (16, HEIGHT - 22))


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("The Shape Pool")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 22)
    # Pymunk draws every shape for us: walls, balls, boxes and polygons.
    pymunk_view = pymunk.pygame_util.DrawOptions(screen)
    pymunk_view.flags = pymunk.SpaceDebugDrawOptions.DRAW_SHAPES

    space = pool.build_space()
    hand = Hand()

    elapsed = 0
    running = True
    while running:
        elapsed += min(clock.tick(60) / 1000, 0.1)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    hand.release(space)
                    space = pool.build_space()
                elif event.key == pygame.K_SPACE:
                    pool.kick(space)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    hand.grab(space, event.pos)
                elif event.button == 3:
                    pool.add_random_shape(space, event.pos[0], event.pos[1])
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                hand.release(space)

        hand.move(pygame.mouse.get_pos())

        # Physics moves in equal small steps, even if drawing slows down.
        while elapsed >= STEP:
            limit_speed(space)
            space.step(STEP)
            elapsed -= STEP

        screen.fill("gray12")
        space.debug_draw(pymunk_view)
        hand.draw(screen, font)
        draw_status(screen, font, space)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
