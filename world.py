"""Three decks. Change TEST_BOSS below, save, then run main.py again."""
import pygame

from alvida import Alvida
from audio import play_sound
from effects import HitParticle
from enemy import Enemy
from hud import Hud
from items import Food
from levels import LEVELS
from luffy import Luffy
from spritesheet import ASSETS

WIDTH = 240
HEIGHT = 160

# Testing shortcut: skip straight to the part we are working on.
# Change True to False to play from the beginning.
TEST_BOSS = True


class World:
    def __init__(self):
        self.debug = False
        self.show_map = False
        self.sky = pygame.image.load(str(ASSETS / "sky.png")).convert()
        self.font = pygame.font.Font(None, 12)
        self.big_font = pygame.font.Font(None, 24)
        self.reset()

    def reset(self):
        if TEST_BOSS:
            self.load_level(2, Luffy.MAX_HP)
        else:
            self.load_level(0, Luffy.MAX_HP)

    def load_level(self, index, hp):
        # Like Box Pusher: rebuild everything except the health we carried in.
        self.level_index = index
        self.scene = LEVELS[index]
        filename = "ship_" + str(self.scene["ship"]) + ".png"
        self.background = pygame.image.load(str(ASSETS / filename)).convert_alpha()
        self.surface = pygame.Surface(self.background.get_size(), pygame.SRCALPHA)
        self.hud = Hud((WIDTH, HEIGHT), Luffy.MAX_HP, index + 1, self.scene["title"])
        self.platforms = []
        self.floating_platforms = []
        bottom = self.surface.get_height()
        for left, top, width in self.scene["platforms"]:
            self.platforms.append(pygame.Rect(left, top, width, bottom - top))
        for left, top, width in self.scene["floating_platforms"]:
            self.floating_platforms.append(pygame.Rect(left, top, width, 6))

        x, feet = self.scene["spawn"]
        self.next_wave = 0
        self.wave_timer = 0
        if TEST_BOSS and "boss" in self.scene:
            x, feet = 1230, 221
            self.next_wave = len(self.scene["pirate_waves"])  # Skip earlier pirates.
        self.player = Luffy(self.surface, x, feet, self.platforms, self.floating_platforms)
        self.player.hp = hp
        self.targets = []
        self.boss = None
        self.exit_gate = None
        if "boss" in self.scene:
            x, feet, left, right = self.scene["boss"]
            self.boss = Alvida(self.surface, x, feet, left, right, self.platforms)
            self.targets.append(self.boss)
        else:
            self.exit_gate = pygame.Rect(self.scene["exit_gate"])
        self.foods = []
        for x, feet, kind in self.scene["food"]:
            self.foods.append(Food(self.surface, x, feet, kind))
        self.camera = pygame.Rect(0, 0, WIDTH, HEIGHT)
        self.done = False
        self.game_over = False
        self.particles = []
        self.follow_player()

    def send_pirate(self, dt):
        self.wave_timer = max(0, self.wave_timer - dt)
        waves = self.scene["pirate_waves"]
        if self.next_wave >= len(waves) or self.wave_timer > 0:
            return
        if self.player.rect.centerx < waves[self.next_wave]:
            return
        pirates = 0
        for target in self.targets:
            if target is not self.boss:
                pirates += 1
        if pirates >= 3:
            return
        # Enter just outside the view, then patrol near the checkpoint.
        x = self.camera.right + 25
        if x + 14 > self.surface.get_width():
            return
        center = self.player.rect.centerx + 85
        for floor in self.platforms:
            if floor.left <= x < floor.right:
                pirate = Enemy(self.surface, x, floor.top, center - 38, center + 38)
                self.targets.append(pirate)
                self.next_wave += 1
                self.wave_timer = 1.2
                return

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
        self.follow_player()
        self.send_pirate(dt)
        self.hit_targets()
        for target in self.targets:
            target.update(dt, player=self.player)
            if target is not self.boss:
                target.follow_floor(self.platforms)
            self.hit_player(target)
            if self.player.hp == 0:
                break
        self.remove_finished_knockouts()
        if self.player.hp == 0:
            return
        self.collect_food()
        if self.boss is not None:
            self.done = self.boss.defeated()
        elif self.player.rect.colliderect(self.exit_gate):
            self.load_level(self.level_index + 1, self.player.hp)

    def collect_food(self):
        remaining = []
        for food in self.foods:
            eaten = food.collect(self.player)
            if eaten:
                play_sound("food")
            else:
                remaining.append(food)
        self.foods = remaining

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
                    if self.player.action == "stretch" and target is not self.boss:
                        target.push_away(self.player.facing)
                self.player.hit_targets.append(target)

    def hit_player(self, target):
        # STEP 5 — the pirate's strike box against Luffy's body, once per strike.
        danger = target.danger_rect()
        if danger is None or target.hit_this_strike:
            return
        if self.player.rect.colliderect(danger):
            target.hit_this_strike = True
            previous_hp = self.player.hp
            self.player.hurt(target.DAMAGE)
            if self.player.hp < previous_hp:
                self.show_hit(self.player.rect.clip(danger).center)

    def show_hit(self, contact):
        play_sound("hit")
        x, y = contact
        for vx, vy in HitParticle.VELOCITIES:
            self.particles.append(HitParticle(self.surface, x, y, vx, vy))

    def update_particles(self, dt):
        remaining = []
        for particle in self.particles:
            particle.update(dt)
            if particle.life > 0:
                remaining.append(particle)
        self.particles = remaining

    def draw_particles(self):
        for particle in self.particles:
            particle.draw()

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
        if self.exit_gate is not None:
            pygame.draw.rect(self.surface, "gold", self.exit_gate, 2)
            label = self.font.render("EXIT", True, "gold")
            self.surface.blit(label, (self.exit_gate.left, self.exit_gate.top - 10))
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

    def draw_debug(self):
        for platform in self.platforms + self.floating_platforms:
            pygame.draw.rect(self.surface, "lime", platform, 1)
        pygame.draw.rect(self.surface, "cyan", self.player.rect, 1)
        for target in self.targets:
            pygame.draw.rect(self.surface, "white", target.rect, 1)
            if target is not self.boss:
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
        for slot in range(self.player.hp):
            x = 5 + slot * 10
            screen.blit(self.hud.heart, (x, 4))

    def draw_banner(self, screen):
        shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 150))
        screen.blit(shade, (0, 0))
        message = "KNOCKED OUT!" if self.game_over else "ALVIDA DEFEATED!"
        label = self.big_font.render(message, True, "gold")
        screen.blit(label, label.get_rect(center=(WIDTH // 2, 68)))
        label = self.font.render("R: restart", True, "white")
        screen.blit(label, label.get_rect(center=(WIDTH // 2, 91)))
