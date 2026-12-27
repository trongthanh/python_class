"""The Marble Machine. Run main.py once. Save here to replay. Keys 1-3 choose a round."""

import pygame
import pymunk


def build_space(round_number):
    """Build a fresh world for the selected puzzle."""
    space = pymunk.Space()
    # TODO 3: Turn on gravity here.
    # TODO 1: Set up the board and return the pieces.


def add_marble(space, x, y):
    """Make one red marble."""
    # TODO 2: Give the marble a body, shape and properties.


def add_ramp(space, start, end, material="wood"):
    """Build one ramp. Wood is the default."""
    # TODO 4: Build a gold wooden segment.
    # TODO 5: Ice is cyan and slippery.
    # TODO 7: Rubber is lime and bouncy.


def add_ramps(space, round_number):
    """Keep each solution in its own round."""
    # TODO 4: Round 1 - Missing Bridge.
    # TODO 5 and 6: Round 2 - Zigzag.
    # TODO 7: Round 3 - Rubber Jump.


# Supplied puzzles: each setup adds fixed blue rails and returns its target.
def setup_round(space, round_number):
    if round_number == 1:
        return missing_bridge(space)
    if round_number == 2:
        return zigzag(space)
    if round_number == 3:
        return rubber_jump(space)
    raise ValueError("Choose round 1, 2 or 3.")


def missing_bridge(space):
    add_rail(space, (40, 110), (250, 170))
    return (165, 570)


def zigzag(space):
    add_rail(space, (40, 110), (250, 170))
    add_rail(space, (60, 350), (400, 420))
    return (300, 570)


def rubber_jump(space):
    add_rail(space, (40, 110), (250, 170))
    add_rail(space, (590, 400), (750, 400))
    add_rail(space, (435, 83), (435, 380))
    return (650, 355)


def add_rail(space, start, end):
    shape = pymunk.Segment(space.static_body, start, end, 8)
    shape.color = pygame.Color("deepskyblue")
    shape.elasticity = 0.3
    shape.friction = 0.8
    space.add(shape)
