import math

import pytest

from engine.player import Player
from engine.raycaster import Raycaster


SIMPLE_MAP = [
    [1, 1, 1, 1, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 1, 1, 1, 1],
]


def test_ray_hits_east_wall_at_exact_distance():
    raycaster = Raycaster(fov_degrees=60.0)
    player = Player(1.5, 2.5, angle=0.0)
    hit = raycaster.cast_ray(player, SIMPLE_MAP, 1.0, 0.0)

    assert hit.distance == pytest.approx(2.5)
    assert hit.side == 0
    assert hit.map_x == 4
    assert hit.map_y == 2
    assert hit.wall_type == 1
    assert hit.wall_x == pytest.approx(0.5)


def test_ray_hits_south_wall_on_y_side():
    raycaster = Raycaster(fov_degrees=60.0)
    player = Player(2.5, 1.5, angle=math.pi / 2.0)
    hit = raycaster.cast_ray(player, SIMPLE_MAP, 0.0, 1.0)

    assert hit.distance == pytest.approx(2.5)
    assert hit.side == 1
    assert hit.map_x == 2
    assert hit.map_y == 4


def test_perpendicular_distance_avoids_fisheye():
    raycaster = Raycaster(fov_degrees=66.0)
    player = Player(1.5, 2.5, angle=0.0)
    hits = raycaster.cast_rays(player, SIMPLE_MAP, 21)

    # All center-ish rays hitting the flat vertical east wall (x=4)
    # should report the exact same perpendicular distance (2.5)
    east_hits = [h for h in hits if h.map_x == 4 and h.side == 0]
    assert len(east_hits) >= 5
    for hit in east_hits:
        assert hit.distance == pytest.approx(2.5, abs=1e-6)


def test_cast_rays_returns_requested_count_and_ordered_columns():
    raycaster = Raycaster(fov_degrees=66.0)
    player = Player(2.5, 2.5, angle=0.4)
    hits = raycaster.cast_rays(player, SIMPLE_MAP, 120)

    assert len(hits) == 120
    assert [h.column for h in hits] == list(range(120))
    assert all(0.0 <= h.wall_x < 1.0 for h in hits)
    assert all(h.distance > 0.0 for h in hits)


def test_raycaster_detects_different_wall_types():
    custom_map = [
        [1, 1, 1, 1, 1],
        [1, 0, 0, 2, 1],
        [1, 1, 1, 1, 1],
    ]
    raycaster = Raycaster()
    player = Player(1.5, 1.5, angle=0.0)
    hit = raycaster.cast_ray(player, custom_map, 1.0, 0.0)

    assert hit.wall_type == 2
    assert hit.distance == pytest.approx(1.5)


def test_invalid_fov_raises():
    with pytest.raises(ValueError):
        Raycaster(fov_degrees=5.0)
    with pytest.raises(ValueError):
        Raycaster(fov_degrees=170.0)
