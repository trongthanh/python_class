"""Supplied mouse hand: grab a shape, drag it and throw it.

The hand is an invisible body that follows the mouse. A pin joins it to the
point you clicked, so the shape is lifted and carried by that point.
MAX_FORCE is how strong the hand is: strong enough for every shape today.
"""

import pygame
import pymunk


class Hand:
    MAX_FORCE = 1000000
    # The hand stays inside the pool, so it can't press shapes through a wall.
    REACH = pygame.Rect(60, 60, 680, 520)

    def __init__(self):
        self.mouse_body = pymunk.Body(body_type=pymunk.Body.KINEMATIC)
        self.pin = None

    def grab(self, space, position):
        self.release(space)
        found = space.point_query_nearest(position, 8, pymunk.ShapeFilter())
        if found is None or found.shape.body.body_type != pymunk.Body.DYNAMIC:
            return
        body = found.shape.body
        point = position
        if found.distance > 0:
            point = found.point
        self.mouse_body.position = position
        self.pin = pymunk.PivotJoint(self.mouse_body, body, (0, 0), body.world_to_local(point))
        self.pin.max_force = self.MAX_FORCE
        self.pin.error_bias = (1 - 0.5) ** 60
        space.add(self.pin)

    def release(self, space):
        if self.pin is not None and self.pin in space.constraints:
            space.remove(self.pin)
        self.pin = None

    def move(self, position):
        # Moving the hand body with the mouse's own speed keeps the shape
        # right under the cursor, instead of trailing behind it.
        old = self.mouse_body.position
        x = min(max(position[0], self.REACH.left), self.REACH.right)
        y = min(max(position[1], self.REACH.top), self.REACH.bottom)
        self.mouse_body.position = (x, y)
        self.mouse_body.velocity = (self.mouse_body.position - old) * 60

    def grabbed_body(self):
        if self.pin is None:
            return None
        return self.pin.b

    def draw(self, screen, font):
        body = self.grabbed_body()
        if body is None:
            return
        label = font.render(f"mass {body.mass:.0f}", True, "gold")
        screen.blit(label, self.mouse_body.position + (14, -20))
