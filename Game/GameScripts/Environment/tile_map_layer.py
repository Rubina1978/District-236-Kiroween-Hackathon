from .environment_obj import EnvrionmentObject
from settings import TILE_SIZE, EDGE_OF_MAP, EDGE_FADE_TILES
import random, math
import pygame


def build_tiles(rows=18 * 8, cols=32 * 8):
    """Return a rows x cols grid filled with 0 or EnvironmentObject."""

    tile_map = [[0 for _ in range(cols)] for _ in range(rows)]

    for r in range(rows):
        for c in range(cols):
            x = (c - r) * (60 / 2)
            y = (c + r) * (30 / 2)

            tile_map[r][c] = generate_tile(x, y)
    
    # Colour the edge of the map, fading from full colour at the very edge to
    # plain grass a few rows inside, so the end of the field is easy to see.
    for r in range(rows):
        for c in range(cols):
            tile = tile_map[r][c]

            # How many rows/columns this tile is from the nearest edge (0 = edge).
            distance = min(r, rows - 1 - r, c, cols - 1 - c)

            # Only the outer ring is a wall the ant cannot walk through.
            if distance == 0:
                tile.set_boundary()

            # Tiles near the edge get tinted and must be drawn (main.py draws
            # only these; the rest of the ground is the repeating floor pattern).
            tile.is_edge_area = distance < EDGE_FADE_TILES
            if tile.is_edge_area:
                tile.image = _edge_picture(tile.image, distance)
    return tile_map


# Tinted pictures, made once per (grass picture, distance from the edge) and
# shared. All grass tiles of one kind share a picture, so tinting that shared
# picture directly would recolour every tile on the map.
_edge_pictures = {}


def _edge_picture(picture, distance):
    """`picture` with EDGE_OF_MAP added: full strength at the edge, weaker inside."""
    key = (id(picture), distance)
    if key not in _edge_pictures:
        strength = 1 - distance / EDGE_FADE_TILES       # 1.0, 0.75, 0.5, 0.25 ...
        colour = tuple(int(part * strength) for part in EDGE_OF_MAP)
        tinted = picture.copy()
        tinted.fill(colour, special_flags=pygame.BLEND_RGB_ADD)
        _edge_pictures[key] = tinted
    return _edge_pictures[key]


def generate_tile(x, y):
    """Create one random environment object placed at pixel position (x, y)."""

    obj_type_array = [
        "grass1",
        "grass2",
        "grass3"
    ]

    random_type = random.choice(obj_type_array)

    return EnvrionmentObject(
        type=random_type,
        artwork=random_type,
        x=x,
        y=y,
        animator=None
    )