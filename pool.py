"""The Shape Pool: every physics rule from today's class lives in this file.

Run main.py to play. Positions are pixels; y grows downward, like Pygame.
"""

import math
import random

import pygame
import pymunk


POOL_LEFT = 30
POOL_RIGHT = 770
POOL_TOP = 30
POOL_BOTTOM = 610


def build_space():
    # The space is the whole physics world. Everything we add lives in it.
    space = pymunk.Space()
    # STEP 1 — TODO: one ball, drifting sideways.
    # STEP 2 — TODO: gravity pulls everything down.
    # STEP 3 — TODO: a floor.
    # STEP 4 — TODO: left wall, right wall and a lid.
    # STEP 5 — TODO: fill the pool.
    return space


def add_ball(space, x, y, radius, color="dodgerblue"):
    # STEP 1 — TODO: a body that can move, and a circle that can touch.
    # STEP 3 — TODO: how bouncy and how grippy is this ball?
    pass


def add_wall(space, start, end):
    # STEP 3 — TODO: a thick line fixed to the space's static body.
    pass


def fill_pool(space):
    # STEP 5 — TODO: a grid of starting places: 5 rows × 9 columns.
    pass


def add_random_shape(space, x, y):
    # STEP 5 — TODO: a ball of a random size.
    # STEP 6 — TODO: sometimes a box or a plank instead.
    # STEP 7 — TODO: polygons with 3 to 8 sides.
    pass


def add_box(space, x, y, width, height):
    # STEP 6 — TODO: a box, turned to a random angle.
    pass


def add_polygon(space, x, y, radius, sides):
    # STEP 7 — TODO: corners spread evenly around a circle.
    pass


def kick(space):
    # STEP 8 — TODO: the same upward push for every moving body.
    pass
