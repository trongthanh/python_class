"""Week 14 — food and three pirates on the lower deck; no scene transitions."""
from pathlib import Path

import pygame

from hud import Hud

from audio import play_sound
from effects import HitParticle
from enemy import Enemy
from items import Food
from luffy import Luffy

ASSETS = Path(__file__).resolve().parent / "assets"
WIDTH = 240
HEIGHT = 160

# Same terrain. Enemy entries are centre x, feet y, left limit, right limit.
SCENE = {'stage': 2, 'title': 'Lower Deck',
  'picture': 'ship_2.png',
  'spawn': (45, 250),
  'floor': [(0, 250, 240),
            (240, 254, 8),
            (248, 261, 8),
            (256, 267, 16),
            (272, 270, 227),
            (499, 265, 8),
            (507, 260, 8),
            (515, 255, 13),
            (528, 253, 209),
            (737, 250, 12),
            (749, 245, 12),
            (761, 239, 57),
            (818, 243, 8),
            (826, 248, 8),
            (834, 253, 13),
            (847, 253, 91),
            (938, 283, 111),
            (1049, 173, 220)],
  'ledges': [(242, 189, 62), (354, 155, 62), (466, 123, 62), (817, 173, 97), (988, 189, 62)],
  'exit': (1242, 120, 23, 62),
  # Near the start, mid-deck, and on the upper deck before the EXIT.
  'food': [(196, 250), (590, 253), (860, 173)],
  'enemies': [(105, 250, 75, 155), (690, 253, 650, 725), (1150, 173, 1100, 1200)]}


class World:
    def __init__(self):
        self.scene = SCENE
        self.background = pygame.image.load(str(ASSETS / self.scene["picture"])).convert_alpha()
        self.sky = pygame.image.load(str(ASSETS / "sky.png")).convert()
        self.surface = pygame.Surface(self.background.get_size(), pygame.SRCALPHA)
        self.platforms = []
        self.floating_platforms = []
        bottom = self.surface.get_height()
        for left, top, width in self.scene["floor"]:
            self.platforms.append(pygame.Rect(left, top, width, bottom - top))
        for left, top, width in self.scene["ledges"]:
            self.floating_platforms.append(pygame.Rect(left, top, width, 6))
        self.debug = False
        self.show_map = False
        self.hud = Hud((WIDTH, HEIGHT), Luffy.MAX_HP, self.scene["stage"], self.scene["title"])
        self.font = pygame.font.Font(None, 12)
        self.big_font = pygame.font.Font(None, 24)
        self.reset()

    def reset(self):
        x, feet = self.scene["spawn"]
        self.player = Luffy(self.surface, x, feet, platforms=self.platforms,
                            floating_platforms=self.floating_platforms)
        self.targets = []
        for x, feet, left, right in self.scene["enemies"]:
            self.targets.append(Enemy(self.surface, x, feet, left, right))
        self.foods = []
        for x, feet in self.scene["food"]:
            self.foods.append(Food(self.surface, x, feet))
        self.camera = pygame.Rect(0, 0, WIDTH, HEIGHT)
        self.done = False
        self.game_over = False
        self.particles = []
        self.follow_player()

    def update(self, dt, keys=None, events=()):
        if self.done or self.game_over:
            return
        self.update_particles(dt)
        if self.player.hp == 0:
            self.player.update(dt)  # Finish the supplied knockout pictures.
            self.follow_player()
            if self.player.knockout_finished():
                self.game_over = True
            return
        self.player.update(dt, keys, events)
        self.hit_targets()
        for target in self.targets:
            target.update(dt, player=self.player)
            self.hit_player(target)
            if self.player.hp == 0:
                break
        self.remove_finished_knockouts()
        self.collect_food()
        self.follow_player()
        gate = pygame.Rect(self.scene["exit"])
        if self.player.hp > 0 and self.player.rect.colliderect(gate):
            self.done = True

    def collect_food(self):
        # TODO 4: keep uneaten food; play the food sound for eaten food.
        pass

    def hit_targets(self):
        # Unchanged from Week 12: once per target per action PULSE.
        box = self.player.attack_rect()
        if box is None:
            return
        if not self.player.swing_sounded:
            play_sound("punch")
            self.player.swing_sounded = True
        for target in self.targets:
            if box.colliderect(target.rect) and target not in self.player.hit_targets:
                previous_hp = target.hp
                target.take_hit()
                if target.hp < previous_hp:
                    self.show_hit(box.clip(target.rect).center)
                self.player.hit_targets.append(target)

    def hit_player(self, target):
        # STEP 5 — the pirate's strike box against Luffy's body, once per strike.
        danger = target.danger_rect()
        if danger is None or target.hit_this_strike:
            return
        if self.player.rect.colliderect(danger):
            target.hit_this_strike = True
            previous_hp = self.player.hp
            self.player.hurt()
            if self.player.hp < previous_hp:
                self.show_hit(self.player.rect.clip(danger).center)

    def show_hit(self, contact):
        play_sound("hit")
        # TODO 1a: add six sparks at the contact point.

    def update_particles(self, dt):
        # TODO 1b: move every spark. TODO 1c: keep only live ones.
        pass

    def draw_particles(self):
        # TODO 1a: draw every spark on the world surface.
        pass

    def remove_finished_knockouts(self):
        remaining = []
        for target in self.targets:
            if target.hp > 0 or target.knockout_time > 0:
                remaining.append(target)
        self.targets = remaining

    def follow_player(self):
        self.camera.centerx = self.player.rect.centerx
        self.camera.top = self.player.rect.bottom - 120
        self.camera.clamp_ip(self.surface.get_rect())

    def draw(self, screen):
        self.draw_sky(screen)
        self.surface.fill((0, 0, 0, 0))
        self.surface.blit(self.background, (0, 0))
        self.draw_exit()
        for food in self.foods:
            food.draw()
        for target in self.targets:
            target.draw()
        self.player.draw()
        self.draw_particles()
        if self.debug:
            self.draw_debug()
        screen.blit(self.surface, (0, 0), self.camera)
        if self.show_map:
            self.draw_map(screen)
        self.draw_hud(screen)
        if self.done or self.game_over:
            self.draw_banner(screen)

    def draw_sky(self, screen):
        screen.fill("skyblue")
        sky_x = -self.camera.x // 5
        sky_y = -self.camera.y // 5
        screen.blit(self.sky, (sky_x, sky_y))

    def draw_exit(self):
        gate = pygame.Rect(self.scene["exit"])
        pygame.draw.rect(self.surface, "gold", gate, 2)
        label = self.font.render("EXIT", True, "gold")
        self.surface.blit(label, (gate.left, gate.top - 10))

    def draw_debug(self):
        for platform in self.platforms + self.floating_platforms:
            pygame.draw.rect(self.surface, "lime", platform, 1)
        pygame.draw.rect(self.surface, "cyan", self.player.rect, 1)
        for target in self.targets:
            pygame.draw.rect(self.surface, "white", target.rect, 1)
            pygame.draw.line(self.surface, "yellow", (target.left_x, target.rect.bottom - 1),
                             (target.right_x, target.rect.bottom - 1))
            danger = target.danger_rect()
            if danger is not None:
                pygame.draw.rect(self.surface, "orangered", danger, 1)
        box = self.player.attack_rect()
        if box is not None:
            pygame.draw.rect(self.surface, "red", box, 1)

    def draw_map(self, screen):
        scale = WIDTH / self.surface.get_width()
        size = (WIDTH, round(self.surface.get_height() * scale))
        pygame.draw.rect(screen, "midnightblue", ((0, 0), size))
        screen.blit(pygame.transform.scale(self.surface, size), (0, 0))
        view = pygame.Rect(self.camera.x * scale, self.camera.y * scale,
                           self.camera.width * scale, self.camera.height * scale)
        pygame.draw.rect(screen, "yellow", view, 1)

    def draw_hud(self, screen):
        screen.blit(self.hud.frame, (0, 0))
        self.draw_hearts(screen)

    def draw_hearts(self, screen):
        # TODO 2: fill one heart slot per HP.
        pass

    def draw_banner(self, screen):
        shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 150))
        screen.blit(shade, (0, 0))
        message = "KNOCKED OUT!" if self.game_over else "SCENE CLEAR!"
        label = self.big_font.render(message, True, "gold")
        screen.blit(label, label.get_rect(center=(WIDTH // 2, 68)))
        label = self.font.render("R: restart the encounter", True, "white")
        screen.blit(label, label.get_rect(center=(WIDTH // 2, 91)))
