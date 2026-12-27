"""Run once. Save machine.py to try a new route."""

from pathlib import Path

import pygame
import pymunk.pygame_util

from playground import Playground


WIDTH, HEIGHT = 800, 600
STEP = 1 / 60
ROUNDS = {1: 'Missing Bridge', 2: 'Zigzag', 3: 'Rubber Jump'}
RADIUS = 30
CONTROLS = 'R replay   Space pause   Right step   S slow   G grid   Esc quit'


class Run:
    def __init__(self, playground):
        self.space, self.ball, self.target = playground.world
        self.round_number = playground.round_number
        self.result = ''
        self.steps = 0
        self.trail = []

    def advance(self):
        if self.result or self.ball is None:
            return
        body = self.ball.body
        if body.velocity.length > 1500:
            body.velocity = body.velocity.scale_to_length(1500)
        self.space.step(STEP)
        self.steps += 1
        x, y = body.position
        if self.steps % 4 == 0:
            self.trail.append((round(x), round(y)))
        if body.position.get_distance(self.target) <= RADIUS:
            self.result = 'Target hit! You win!'
        elif y > HEIGHT + 16 or x < -16 or x > WIDTH + 16:
            self.result = 'Miss! Follow the dots and add a ramp.'
        elif self.steps >= 20 * 60:
            self.result = 'Time up! Try a steeper ramp.'


def draw_board(screen, font, view, run, grid):
    screen.fill('#142033')
    if grid:
        for x in range(50, WIDTH, 50):
            pygame.draw.line(screen, '#30445a', (x, 0), (x, HEIGHT))
            if x % 100 == 0:
                screen.blit(font.render(str(x), True, 'lightslategray'), (x + 3, 4))
        for y in range(50, HEIGHT, 50):
            pygame.draw.line(screen, '#30445a', (0, y), (WIDTH, y))
            if y % 100 == 0:
                screen.blit(font.render(str(y), True, 'lightslategray'), (3, y + 3))
    if run:
        x, y = run.target
        pygame.draw.circle(screen, '#155448', run.target, RADIUS)
        pygame.draw.circle(screen, 'springgreen', run.target, RADIUS, 3)
        pygame.draw.circle(screen, 'springgreen', run.target, 6)
        screen.blit(font.render('TARGET', True, 'springgreen'), (x - 33, y - 54))
        for point in run.trail:
            pygame.draw.circle(screen, 'lightslategray', point, 2)
        run.space.debug_draw(view)


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT + 96))
    pygame.display.set_caption('The Marble Machine | Save machine.py to replay')
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 22)
    view = pymunk.pygame_util.DrawOptions(screen)
    view.flags = pymunk.SpaceDebugDrawOptions.DRAW_SHAPES
    playground = Playground(Path(__file__).with_name('machine.py'))
    run = Run(playground) if playground.world else None
    grid = True
    paused = slow = False
    elapsed = 0
    next_check = 0
    running = True
    while running:
        dt = min(clock.tick(60) / 1000, 0.1)
        replay = False
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                    playground.round_number = event.key - pygame.K_0
                    replay = True
                elif event.key == pygame.K_r:
                    replay = True
                elif event.key == pygame.K_SPACE:
                    paused = not paused
                elif event.key == pygame.K_g:
                    grid = not grid
                elif event.key == pygame.K_s:
                    slow = not slow
                elif event.key == pygame.K_RIGHT and paused and run:
                    run.advance()

        now = pygame.time.get_ticks()
        if replay or now >= next_check:
            next_check = now + 150
            if playground.poll(force=replay):
                run = Run(playground)
                elapsed = 0
                paused = False

        mouse = pygame.mouse.get_pos()
        if run and not paused:
            elapsed += dt / 4 if slow else dt
            while elapsed >= STEP:
                run.advance()
                elapsed -= STEP

        draw_board(screen, font, view, run, grid)
        pygame.draw.rect(screen, '#091322', (0, HEIGHT, WIDTH, 96))
        mode = 'Paused' if paused else 'Running'
        if slow:
            mode += '  1/4 speed'
        if run and run.result:
            mode = run.result + '  R to replay'
        if run:
            if run.ball is None:
                mode = 'Add a marble in Step 2.'
            status = f'{run.round_number}: {ROUNDS[run.round_number]}    Run {playground.revision}    {mode}'
        else:
            status = 'Step 1: Build the world in machine.py.'
        screen.blit(font.render(status, True, 'gold'), (14, 609))
        screen.blit(font.render(f'Mouse: {mouse}', True, 'white'), (615, 609))
        screen.blit(font.render(CONTROLS, True, 'white'), (14, 631))
        if playground.error:
            message = playground.error.replace('\n', ' ')
            screen.blit(font.render(message[:85], True, 'salmon'), (14, 653))
            screen.blit(font.render('Fix machine.py and save again.', True, 'salmon'), (14, 675))
        else:
            screen.blit(font.render('1-3 choose round   Save machine.py to replay. Use ramps to reach green.', True, 'aquamarine'), (14, 658))
        pygame.display.flip()
    pygame.quit()


if __name__ == '__main__':
    main()
