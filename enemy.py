"""Pirates patrol the deck after entering from the right."""
import pygame

from audio import play_sound

from frames import PIRATE
from spritesheet import SpriteSheet


class Enemy:
    DAMAGE = 1
    MAX_HP = 5
    PUSH_DISTANCE = 65
    HURT_TIME = 0.30
    KNOCKOUT_TIME = 0.90
    SPEED = 45  # World pixels per second.
    NOTICE_DISTANCE = 37  # Centre to centre.
    WINDUP = 0.45  # Warning: the sword goes back.
    STRIKE = 0.18  # The only time the sword can hurt.
    RECOVERY = 0.22  # Back to normal.
    REACH = 18

    def __init__(self, surface, center_x, feet_y, left_x, right_x):
        self.surface = surface
        self.sheet = SpriteSheet(PIRATE)
        self.animations = {}
        for name in PIRATE["actions"]:
            self.animations[name] = self.sheet.load_animation(name)
        self.rect = pygame.FRect(0, 0, 23, 39)
        self.rect.midbottom = (center_x, feet_y)
        self.left_x = left_x  # Bounds for the centre of the body.
        self.right_x = right_x
        self.direction = -1  # Patrol direction, separate from attack facing.
        self.facing = -1
        self.hp = self.MAX_HP
        self.hurt_time = 0.0  # Time left in the hurt pose.
        self.push_speed = 0
        self.knockout_time = 0.0  # Time left lying on the deck.
        self.attack_time = 0.0  # Time left in the whole attack.
        self.hit_this_strike = False
        self.animation_time = 0.0
        self.drawn_x = center_x  # Where the last picture was drawn.


    def take_hit(self):
        # STEP 1 — lose one HP; a hit interrupts the pirate's own attack.
        if self.hp == 0:
            return
        self.hp -= 1
        self.push_speed = 0
        self.attack_time = 0.0
        if self.hp == 0:
            self.knockout_time = self.KNOCKOUT_TIME
        else:
            self.hurt_time = self.HURT_TIME

    def update(self, dt, keys=None, player=None):
        self.animation_time += dt  # Supplied: idle/walk pictures keep playing.
        # STEP 1 — while knocked out or hurt, count down and do nothing else.
        if self.hp == 0:
            self.knockout_time = max(0.0, self.knockout_time - dt)
            return
        if self.hurt_time > 0:
            self.slide(min(dt, self.hurt_time))
            self.hurt_time = max(0.0, self.hurt_time - dt)
            return
        # STEP 3 — finish the current attack, or decide to start one.
        if self.attack_time > 0:
            previous = self.attack_time
            self.attack_time = max(0.0, self.attack_time - dt)
            if self.attack_time <= self.STRIKE + self.RECOVERY < previous:
                play_sound("slash")
            return
        if player is not None:
            distance_x = player.rect.centerx - self.rect.centerx
            same_height = abs(player.rect.centery - self.rect.centery) <= 12
            if same_height and abs(distance_x) <= self.NOTICE_DISTANCE:
                self.facing = 1
                if distance_x < 0:
                    self.facing = -1
                self.attack_time = self.WINDUP + self.STRIKE + self.RECOVERY
                self.hit_this_strike = False
                return
        self.patrol(dt)

    def push_away(self, direction):
        self.push_speed = direction * self.PUSH_DISTANCE / self.HURT_TIME

    def slide(self, dt):
        if self.push_speed == 0:
            return
        self.rect.x += self.push_speed * dt
        self.rect.clamp_ip(self.surface.get_rect())
        self.left_x = min(self.left_x, self.rect.centerx)
        self.right_x = max(self.right_x, self.rect.centerx)

    def follow_floor(self, platforms):
        for floor in platforms:
            if floor.left <= self.rect.centerx < floor.right:
                self.rect.bottom = floor.top
                return

    def patrol(self, dt):
        # STEP 2 — walk; at either end, stop exactly on the end and turn.
        self.rect.centerx += self.direction * self.SPEED * dt
        if self.rect.centerx <= self.left_x:
            self.rect.centerx = self.left_x
            self.direction = 1
        elif self.direction == 1 and self.rect.centerx >= self.right_x:
            self.rect.centerx = self.right_x
            self.direction = -1
        self.facing = self.direction

    def danger_rect(self):
        # STEP 4 — the sword box exists only during the strike, in front.
        if self.RECOVERY < self.attack_time <= self.STRIKE + self.RECOVERY:
            box = pygame.FRect(0, 0, self.REACH, 16)
            box.centery = self.rect.centery
            if self.facing == 1:
                box.left = self.rect.right
            else:
                box.right = self.rect.left
            return box
        return None

    def is_warning(self):
        # Supplied: the windup part of the attack countdown.
        return self.hp > 0 and self.attack_time > self.STRIKE + self.RECOVERY

    def choose_picture(self):
        # Supplied: pick a picture from the timers your code changes.
        if self.hp == 0:
            spent = self.KNOCKOUT_TIME - self.knockout_time
            return "knockout", min(1, int(spent * PIRATE["fps"]["knockout"]))
        if self.hurt_time > 0:
            return "hurt", 0
        if self.is_warning():
            spent = self.WINDUP + self.STRIKE + self.RECOVERY - self.attack_time
            return "attack", min(1, int(spent / self.WINDUP * 2))  # Pictures 0–1.
        if self.attack_time > self.RECOVERY:
            spent = self.STRIKE + self.RECOVERY - self.attack_time
            return "attack", 2 + min(1, int(spent / self.STRIKE * 2))  # Pictures 2–3.
        if self.attack_time > 0:
            return "attack", 4
        # Walk pictures only if the body really moved since the last drawing.
        action = "idle"
        if self.rect.centerx != self.drawn_x:
            action = "walk"
        frames = self.animations[action]
        return action, int(self.animation_time * PIRATE["fps"][action]) % len(frames)

    def draw(self):
        # Same foot-pivot drawing as Week 12, now with a chosen picture.
        action, index = self.choose_picture()
        self.drawn_x = self.rect.centerx
        frame = self.animations[action][index]
        image = frame["image"]
        foot_x, foot_y = frame["pivot"]
        if self.facing != PIRATE["source_facing"]:
            image = pygame.transform.flip(image, True, False)
            foot_x = image.get_width() - 1 - foot_x
        self.surface.blit(image, (self.rect.centerx - foot_x,
                                  self.rect.bottom - foot_y))
        if self.hp == 0:
            return
        if self.is_warning():
            pygame.draw.rect(self.surface, "orange", self.rect, 2)
