"""Week 15: read the distance, decide, then commit to one swing."""
import pygame

from audio import play_sound

from alvida_frames import ALVIDA
from spritesheet import SpriteSheet


class Alvida:
    MAX_HP = 20
    DAMAGE = 2
    SPEED = 40
    ATTACK_DISTANCE = 48
    REACH = 48
    WINDUP = 0.75
    STRIKE = 0.20
    RECOVER = 0.85
    KO = 1.10

    def __init__(self, surface, x, feet, left, right, platforms):
        self.surface = surface
        sheet = SpriteSheet(ALVIDA)
        self.animations = {}
        for name in ALVIDA['actions']:
            self.animations[name] = sheet.load_animation(name)
        self.rect = pygame.FRect(0, 0, 36, 52)
        self.rect.midbottom = (x, feet)
        self.left = left
        self.right = right
        self.platforms = platforms
        self.walk_time = 0
        self.hp = self.MAX_HP
        self.state = 'idle'
        self.time_left = 0.0
        self.knockout_time = 0.0
        self.hit_this_strike = False
        self.facing = -1

    def take_hit(self):
        # TODO 1: like the pirate's take_hit, but a boss doesn't flinch. Begin knockout only once.
        pass

    def draw_health(self):
        # TODO 2: replace the number with a 60-pixel bar. Use hp / MAX_HP for width and color.
        font = pygame.font.Font(None, 12)
        label = font.render(f'Alvida: {self.hp}', True, 'white')
        box = label.get_rect(midbottom=(self.rect.centerx, self.rect.top - 8))
        pygame.draw.rect(self.surface, 'black', box.inflate(4, 2))
        self.surface.blit(label, box)

    def decide(self, player, dt):
        # TODO 3: face Luffy. Far away: walk toward him. Close and level: start the windup.
        pass

    def update(self, dt, keys=None, player=None):
        if self.hp == 0:
            self.knockout_time = max(0.0, self.knockout_time - dt)
            return
        if self.state != 'idle':
            self.time_left = max(0.0, self.time_left - dt)
            if self.time_left == 0:
                self.next_phase()
            return
        if player is None:
            return
        # Supplied: Alvida decides, then her feet stay on the deck.
        old_x = self.rect.centerx
        self.decide(player, dt)
        self.stay_on_deck()
        if self.rect.centerx != old_x:
            self.walk_time += dt  # She really moved: play walk pictures.
        else:
            self.walk_time = 0

    def stay_on_deck(self):
        # Don't chase Luffy out of the arena. Use the floor under our feet.
        self.rect.centerx = max(self.left, min(self.right, self.rect.centerx))
        for floor in self.platforms:
            if floor.left <= self.rect.centerx < floor.right:
                self.rect.bottom = floor.top
                return

    def next_phase(self):
        # TODO 4: windup -> strike (mallet sound) -> recover -> idle. Give each timed phase a clock.
        pass

    def danger_rect(self):
        # TODO 5: reuse Enemy.danger_rect from enemy.py: keep the box, ask the state instead of the clock.
        return None

    def defeated(self):
        # TODO 6: zero HP alone is too soon to celebrate.
        return False

    def draw(self):
        frames = self.animations[self.state]
        index = 0
        if self.state == 'idle' and self.walk_time > 0:
            frames = self.animations['walk']
            index = int(self.walk_time * ALVIDA['fps']['walk']) % len(frames)
        durations = {'windup': self.WINDUP, 'strike': self.STRIKE, 'recover': self.RECOVER}
        if self.state == 'knockout':
            progress = 1 - self.knockout_time / self.KO
            index = min(len(frames) - 1, int(progress * len(frames)))
        elif self.state in durations:
            progress = 1 - self.time_left / durations[self.state]
            index = min(len(frames) - 1, int(progress * len(frames)))
        frame = frames[index]
        image = frame['image']
        foot_x, foot_y = frame['pivot']
        if self.facing != ALVIDA['source_facing']:
            image = pygame.transform.flip(image, True, False)
            foot_x = image.get_width() - 1 - foot_x
        self.surface.blit(image, (self.rect.centerx - foot_x, self.rect.bottom - foot_y))
        if self.state == 'windup':
            pygame.draw.rect(self.surface, 'orange', self.rect, 2)
        if self.hp > 0:
            self.draw_health()
