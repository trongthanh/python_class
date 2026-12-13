"""Collision traced from the three annotated ship_*_guide.png images.

Runtime filenames follow playable order (source strips 1, 3, 2). Ground
platforms cover every world x; floating_platforms are one-way landing tops
above that ground. Coordinates are (left_x, top_y, width) in source pixels.
Guides are reference art only and are never drawn in the game.

Read one scene at a time. Every scene dictionary uses these keys:
  ship: prepared background number (1, 2, 3)
  title/name: short screen title / longer description
  width: world width in pixels, not window width
  spawn, food, exit: (center_x, feet_y) positions; exit is a guide point
  food entries are (center_x, feet_y, kind): kind is "orange" (common, +1 HP)
    or "pig" (rare, +4 HP); feet_y should sit right on the platform surface
    so food rests low, near the ground, at foot height
  exit_gate: (left, top, width, height) rectangle that changes the scene
  platforms: ground segments (left, top, width), with no gaps
  floating_platforms: ledge tops (left, top, width); jump through from below
  pirate_waves: player x checkpoints that allow the next pirate to arrive
  boss: (center_x, feet_y, patrol_left, patrol_right), final scene only

The first two scenes have exits. The last has a boss instead. World turns
these numbers into game objects; this file only stores data.
"""

LEVELS = [
    {
        "ship": 1,
        "title": "Galley",
        "name": "Galley — escape to the deck",
        "width": 1451,
        "spawn": (52, 232),
        "exit": (1433, 149),
        "exit_gate": (1424, 88, 22, 72),  # Guide's green rectangle.
        # Both rises exceed Luffy's walk-up limit; jump onto each red guide step.
        "platforms": [(0, 232, 487), (487, 213, 52),
                      (539, 199, 351), (890, 178, 41),
                      (931, 185, 7), (938, 193, 7), (945, 201, 6),
                      (951, 209, 6), (957, 213, 35), (992, 232, 143),
                      (1135, 221, 12), (1147, 213, 21), (1168, 149, 283)],
        "floating_platforms": [(969, 151, 77)],
        "pirate_waves": [180, 320, 460, 605, 750, 885, 965],
        # Oranges sit low, right on the deck. The pig is rare and rewards
        # crossing the floating bridge above the pit (the high path).
        "food": [(455, 232, "orange"), (1220, 149, "orange"), (1008, 151, "pig")],
    },
    {
        "ship": 2,
        "title": "Lower Deck",
        "name": "Lower deck — climb to the upper deck",
        "width": 1266,
        "spawn": (45, 250),
        "exit": (1255, 173),
        "exit_gate": (1244, 120, 23, 62),  # Guide's green rectangle.
        "platforms": [(0, 250, 240), (240, 254, 8), (248, 261, 8),
                      (256, 267, 16), (272, 270, 227),
                      (499, 265, 8), (507, 260, 8), (515, 255, 13),
                      (528, 253, 209), (737, 250, 12), (749, 245, 12),
                      (761, 239, 57), (818, 243, 8), (826, 248, 8),
                      (834, 253, 13), (847, 253, 91), (938, 283, 111),
                      (1049, 173, 217)],
        "floating_platforms": [(242, 189, 62), (354, 155, 62),
                               (466, 123, 62), (817, 173, 97),
                               (988, 189, 62)],
        "pirate_waves": [215, 350, 485, 620, 755],
        # The pig sits at the top of the floating staircase: reaching it means
        # taking the high path across all three ledges instead of the floor.
        "food": [(345, 270, "orange"), (1110, 173, "orange"), (497, 123, "pig")],
    },
    {
        "ship": 3,
        "title": "Alvida's Deck",
        "name": "Upper deck — face Alvida",
        "width": 1439,
        "spawn": (45, 237),
        # There is no exit here. Alvida's completed knockout wins the game.
        "platforms": [(0, 237, 505), (505, 221, 48), (553, 206, 65),
                      (618, 174, 141), (759, 183, 8), (767, 191, 25),
                      (792, 237, 416), (1208, 221, 160),
                      (1368, 206, 33), (1401, 174, 38)],
        "floating_platforms": [(850, 129, 44), (942, 144, 135),
                               (1120, 129, 64), (1232, 129, 78)],
        "pirate_waves": [180, 310, 445, 575, 705],
        # The pig sits mid-bridge on the floating platforms over the pit.
        "food": [(570, 206, "orange"), (1160, 237, "orange"), (1009, 144, "pig")],
        "boss": (1331, 221, 1050, 1355),  # Green star; patrols the lower deck.
    },
]
