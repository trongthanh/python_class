"""Week 13 — your Week 12 Luffy, plus supplied combo, multi-hit and health code.

Every Week 12 method keeps its name and job. Lines marked "NEW" are supplied
this week; students read them but do not type them. Positions and hitboxes
stay in WORLD pixels; draw() still knows no camera.
"""
import pygame

from audio import play_sound

from frames import LUFFY
from spritesheet import SpriteSheet


class Luffy:
    SPEED = 105
    GRAVITY = 850
    JUMP = -350
    MAX_FALL_SPEED = 650
    STEP_HEIGHT = 12
    SHORT_TIME = 0.30
    WINDUP_TIME = 12 / LUFFY["fps"]["stretch_start"]
    LAUNCH_TIME = 0.25  # Five launch poses before the long fist.
    STRETCH_TIME = LAUNCH_TIME + 6 / LUFFY["fps"]["stretch_finish"]
    # NEW — J combo: three single punches, then a fourth press starts "rapid".
    COMBO_WINDOW = 0.22  # Seconds after a punch ends to press J again.
    RAPID_PULSE = 0.10  # One new hit every 0.10 s ...
    RAPID_PULSES = 5  # ... five times.
    RAPID_TIME = 0.65  # Including three recovery pictures.
    # NEW — health. Health timers count DOWN: "how much time is left?"
    MAX_HP = 10
    HURT_TIME = 0.36  # Hurt pose; no control.
    INVULNERABLE_TIME = 1.15  # Blinking; other hits are ignored.
    KNOCKOUT_TIME = 0.88

    def __init__(self, surface, center_x, feet_y, platforms=(), floating_platforms=()):
        self.surface = surface
        self.platforms = list(platforms)
        self.floating_platforms = list(floating_platforms)
        self.sheet = SpriteSheet(LUFFY)
        self.animations = {}
        for name in LUFFY["actions"]:
            self.animations[name] = self.sheet.load_animation(name)
        self.rect = pygame.FRect(0, 0, 23, 39)
        self.rect.midbottom = (center_x, feet_y)
        self.vy = 0.0
        self.on_ground = True
        self.space_down = False
        self.j_down = False
        self.k_down = False
        self.facing = 1
        self.animation = "idle"
        self.animation_time = 0.0
        self.frame_index = 0
        self.action = ""  # "", "punch", "rapid", "windup", or "stretch".
        self.action_time = 0.0
        self.hit_targets = []  # Objects already hit during THIS pulse.
        # NEW — combo, pulses and health.
        self.punch_count = 0  # 1, 2 or 3: which punch of the combo.
        self.combo_time = 0.0  # Time left to continue the combo.
        self.swing_sounded = False
        self.pulse = 0  # Which hit pulse of the current action.
        self.hp = self.MAX_HP
        self.hurt_time = 0.0
        self.invulnerable = 0.0
        self.knockout_time = 0.0

    def set_animation(self, name):
        if self.animation != name:
            self.animation = name
            self.animation_time = 0.0
            self.frame_index = 0

    def update(self, dt, keys=None, events=()):
        for event in events:
            self._handle_event(event)
        self.update_health(dt)  # NEW
        self.update_attack(dt)

        direction = 0
        # Attacks lock horizontal movement AND facing. NEW: so do hurt and knockout.
        # Gravity/landing still run, so an action cannot suspend Luffy in the air.
        if keys is not None and self.action == "" and self.can_act():
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                direction -= 1
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                direction += 1
            if direction != 0:
                self.facing = direction
        previous = self.rect.copy()
        self.rect.x += direction * self.SPEED * dt
        bounds = self.surface.get_rect()
        if self.rect.left < bounds.left:
            self.rect.left = bounds.left
        if self.rect.right > bounds.right:
            self.rect.right = bounds.right
        self.climb_or_block(previous, direction)
        previous_bottom = self.rect.bottom
        self.apply_gravity(dt)
        self.land(previous_bottom)
        self.choose_animation(direction, keys)
        self.update_animation(dt)

    def can_act(self):
        # NEW — a hurt or knocked-out Luffy cannot walk, jump or attack.
        return self.hp > 0 and self.hurt_time == 0

    def start_attack(self, name):
        # One grounded press starts one action, not one per frame.
        if self.action != "" or not self.on_ground or not self.can_act():
            return
        # NEW — the J combo. Too slow? The combo starts again from punch 1.
        if name == "punch":
            if self.combo_time == 0:
                self.punch_count = 0
            if self.punch_count == 3:
                name = "rapid"
                self.punch_count = 0
            else:
                self.punch_count += 1
            self.combo_time = 0.0
        self.action = name
        self.action_time = 0.0
        self.hit_targets = []
        self.pulse = 0
        self.swing_sounded = False

    def update_attack(self, dt):
        # Advance the action clock; each action ends by itself.
        if self.action == "":
            self.combo_time = max(0.0, self.combo_time - dt)  # NEW
            return
        self.action_time += dt
        if self.action == "punch" and self.action_time >= self.SHORT_TIME:
            self.action = ""
            self.combo_time = self.COMBO_WINDOW  # NEW — press J again soon!
        elif self.action == "windup" and self.action_time >= self.WINDUP_TIME:
            self.action = "stretch"
            self.action_time = 0.0
        elif self.action == "stretch" and self.action_time >= self.STRETCH_TIME:
            self.action = ""
        elif self.action == "rapid" and self.action_time >= self.RAPID_TIME:  # NEW
            self.action = ""
        # NEW — a multi-hit attack is several pulses. Each new pulse gets a
        # fresh hit list, so each target can be hit once per pulse.
        pulse = self.attack_pulse()
        if pulse != self.pulse:
            self.pulse = pulse
            self.swing_sounded = False
            self.hit_targets = []

    def attack_pulse(self):
        # NEW — which pulse is this? Single punches only have pulse 0.
        if self.action == "rapid":
            return int(self.action_time / self.RAPID_PULSE)
        if self.action == "stretch" and self.action_time >= self.LAUNCH_TIME:
            # One pulse per stretch_finish picture: the fist grows each time.
            return int((self.action_time - self.LAUNCH_TIME) * LUFFY["fps"]["stretch_finish"])
        return 0

    def cancel_windup(self):
        # Releasing early cancels; releasing after the throw does not.
        if self.action == "windup":
            self.action = ""
            self.action_time = 0.0

    def attack_rect(self):
        # A hit exists only during the active part of an action.
        reach = 0
        if self.action == "punch" and 0.10 <= self.action_time < 0.20:
            reach = 27
        # The first four finish pictures extend the rubber fist.
        elif self.action == "stretch" and self.LAUNCH_TIME <= self.action_time < self.LAUNCH_TIME + 4 / LUFFY["fps"]["stretch_finish"]:
            picture = self.animations["stretch_finish"][self.frame_index]
            reach = picture["image"].get_width() - picture["pivot"][0] - 12
        # NEW — the rapid barrage is active during its five pulses.
        elif self.action == "rapid" and self.action_time < self.RAPID_PULSES * self.RAPID_PULSE:
            reach = 40
        if reach == 0:
            return None
        box = pygame.Rect(0, 0, reach, 16)
        box.top = round(self.rect.bottom - 32)
        if self.facing == 1:
            box.left = round(self.rect.right)
        else:
            box.right = round(self.rect.left)
        return box

    def update_health(self, dt):
        # NEW — health timers count down to zero.
        self.hurt_time = max(0.0, self.hurt_time - dt)
        self.invulnerable = max(0.0, self.invulnerable - dt)
        self.knockout_time = max(0.0, self.knockout_time - dt)

    def heal(self, amount):
        if self.hp == 0 or self.hp == self.MAX_HP:
            return False
        self.hp += amount
        self.hp = min(self.hp, self.MAX_HP)
        return True

    def hurt(self, amount=1):
        # NEW — like the pirate's take_hit(), plus a protection timer.
        if self.invulnerable > 0 or self.hp == 0:
            return
        self.hp = max(0, self.hp - amount)
        self.invulnerable = self.INVULNERABLE_TIME
        self.action = ""  # A hit interrupts any punch or windup.
        self.action_time = 0.0
        self.punch_count = 0
        self.combo_time = 0.0
        if self.hp == 0:
            self.knockout_time = self.KNOCKOUT_TIME
        else:
            self.hurt_time = self.HURT_TIME

    def knockout_finished(self):
        # NEW — the World waits for the knockout pictures before game over.
        return self.hp == 0 and self.knockout_time == 0

    def climb_or_block(self, previous, direction):
        # Unchanged Week 11 terrain rule.
        for platform in self.platforms:
            rise = previous.bottom - platform.top
            if rise <= 0:
                continue
            walked_in_from_left = (direction > 0 and previous.right <= platform.left
                                   and self.rect.right > platform.left)
            walked_in_from_right = (direction < 0 and previous.left >= platform.right
                                    and self.rect.left < platform.right)
            if not walked_in_from_left and not walked_in_from_right:
                continue
            if self.on_ground and rise <= self.STEP_HEIGHT:
                self.rect.bottom = platform.top
            elif walked_in_from_left:
                self.rect.right = platform.left
            else:
                self.rect.left = platform.right

    def apply_gravity(self, dt):
        self.vy += self.GRAVITY * dt
        self.vy = min(self.vy, self.MAX_FALL_SPEED)
        self.rect.y += self.vy * dt

    def land(self, previous_bottom):
        self.on_ground = False
        if self.vy >= 0:
            for platform in self.platforms + self.floating_platforms:
                overlaps_x = self.rect.right > platform.left and self.rect.left < platform.right
                crosses_top = previous_bottom <= platform.top and self.rect.bottom >= platform.top
                if overlaps_x and crosses_top:
                    self.rect.bottom = platform.top
                    self.vy = 0.0
                    self.on_ground = True

    def jump(self):
        if self.on_ground and self.action == "" and self.can_act():
            self.vy = self.JUMP
            play_sound("jump")
            self.on_ground = False

    def choose_animation(self, direction, keys):
        # Priority: knockout > hurt (NEW) > attack > jump > walk/idle.
        if self.hp == 0:
            self.set_animation("knockout")
        elif self.hurt_time > 0:
            self.set_animation("hurt")
        elif self.action == "punch" or self.action == "rapid":
            self.set_animation(self.action)
        elif self.action == "windup":
            self.set_animation("stretch_start")
        elif self.action == "stretch":
            if self.action_time < self.LAUNCH_TIME:
                self.set_animation("stretch_start")
            else:
                self.set_animation("stretch_finish")
        elif not self.on_ground:
            self.set_animation("jump")
        elif keys is not None:
            if direction != 0:
                self.set_animation("walk")
            else:
                self.set_animation("idle")
        elif self.animation not in ("idle", "walk"):
            self.set_animation("idle")

    def _handle_event(self, event):
        # Unchanged from Week 12. J starts on a fresh press; KEYUP allows the
        # next one. K starts windup; KEYUP cancels only before the throw.
        if event.type == pygame.WINDOWFOCUSLOST:
            self.space_down = False
            self.j_down = False
            self.k_down = False
            self.cancel_windup()
        elif event.type == pygame.KEYUP:
            if event.key == pygame.K_SPACE:
                self.space_down = False
            elif event.key == pygame.K_j:
                self.j_down = False
            elif event.key == pygame.K_k:
                self.k_down = False
                self.cancel_windup()
        elif event.type == pygame.KEYDOWN and not getattr(event, "repeat", False):
            if event.key == pygame.K_SPACE and not self.space_down:
                self.space_down = True
                self.jump()
            elif event.key == pygame.K_j and not self.j_down:
                self.j_down = True
                self.start_attack("punch")
            elif event.key == pygame.K_k and not self.k_down:
                self.k_down = True
                self.start_attack("windup")

    def update_animation(self, dt):
        # Supplied art sampler: attack and health pictures play ONCE.
        self.animation_time += dt
        frames = self.animations[self.animation]
        if self.animation in ("hurt", "knockout"):
            speed = LUFFY["fps"][self.animation]
            self.frame_index = min(len(frames) - 1, int(self.animation_time * speed))
        elif self.action == "punch":
            # Left, right, left. Each jab gets its full return pose.
            first = 0
            if self.punch_count == 2:
                first = 5
            progress = self.action_time / self.SHORT_TIME
            self.frame_index = first + min(4, int(progress * 5))
        elif self.action == "rapid":
            # NEW — one picture per pulse, then three quick recovery pictures.
            if self.action_time < self.RAPID_PULSES * self.RAPID_PULSE:
                self.frame_index = int(self.action_time / self.RAPID_PULSE)
            else:
                recovery = self.action_time - self.RAPID_PULSES * self.RAPID_PULSE
                self.frame_index = min(7, 5 + int(recovery / 0.05))
        elif self.action == "windup":
            self.frame_index = min(11, int(self.action_time * LUFFY["fps"]["stretch_start"]))
        elif self.action == "stretch":
            if self.action_time < self.LAUNCH_TIME:
                self.frame_index = min(16, 12 + int(self.action_time / self.LAUNCH_TIME * 5))
            else:
                finish_time = self.action_time - self.LAUNCH_TIME
                self.frame_index = min(5, int(finish_time * LUFFY["fps"]["stretch_finish"]))
        elif self.animation == "jump":
            progress = (self.vy - self.JUMP) / (abs(self.JUMP) * 2)
            self.frame_index = max(0, min(len(frames) - 1, int(progress * len(frames))))
        else:
            speed = LUFFY["fps"][self.animation]
            self.frame_index = int(self.animation_time * speed) % len(frames)

    def draw(self):
        # NEW — blink while protected: skip drawing on every other 1/12 s.
        if self.hp > 0 and self.hurt_time == 0 and self.invulnerable > 0:
            if int(self.invulnerable * 12) % 2 == 0:
                return
        # Unchanged Week 9 foot-pivot drawing. No camera arithmetic.
        frame = self.animations[self.animation][self.frame_index]
        image = frame["image"]
        foot_x, foot_y = frame["pivot"]
        if self.facing != self.sheet.source_facing:
            image = pygame.transform.flip(image, True, False)
            foot_x = image.get_width() - 1 - foot_x
        self.surface.blit(image, (self.rect.centerx - foot_x,
                                  self.rect.bottom - foot_y))
