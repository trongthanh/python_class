"""Week 13 — Week 12's practice pirate gets HP, a patrol and a strike.

Students write take_hit(), update(), patrol() and danger_rect().
The pictures come from the same pirate sheet; choose_picture() is supplied.
"""
import pygame

from frames import PIRATE
from spritesheet import SpriteSheet


class Enemy:
    MAX_HP = 5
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
        self.knockout_time = 0.0  # Time left lying on the deck.
        self.attack_time = 0.0  # Time left in the whole attack.
        self.hit_this_strike = False
        self.animation_time = 0.0
        self.drawn_x = center_x  # Where the last picture was drawn.
        self.font = pygame.font.Font(None, 12)

    def take_hit(self):
        # STEP 1 — TODO: lose one HP; start the hurt or knockout countdown.
        pass

    def update(self, dt, keys=None, player=None):
        self.animation_time += dt  # Supplied: idle/walk pictures keep playing.
        # STEP 1 — TODO: count down knockout/hurt time; do nothing else then.
        # STEP 3 — TODO: finish the current attack, or decide to start one.
        self.patrol(dt)

    def patrol(self, dt):
        # STEP 2 — TODO: walk; at either end, stop exactly on the end and turn.
        pass

    def danger_rect(self):
        # STEP 4 — TODO: return a front box during the strike only.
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
        label = self.font.render(f"HP: {self.hp}", True, "white")
        label_box = label.get_rect(midbottom=(self.rect.centerx, self.rect.top - 3))
        pygame.draw.rect(self.surface, "black", label_box.inflate(4, 2))
        self.surface.blit(label, label_box)
