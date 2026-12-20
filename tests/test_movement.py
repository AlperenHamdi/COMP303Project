import math

import pytest

from engine.player import Player
from engine.movement import compute_move, find_touched_tile, is_wall, move_player


TEST_MAP = [
    [1, 1, 1, 1, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 1, 1, 1, 1],
]

THIN_WALL_MAP = [
    [1, 1, 1, 1, 1, 1, 1],
    [1, 0, 0, 1, 0, 0, 1],
    [1, 1, 1, 1, 1, 1, 1],
]


def test_moves_forward():
    p = Player(1.5, 2.5)
    move_player(p, TEST_MAP, 1, 0, 0.1)
    assert p.x == pytest.approx(1.8)
    assert p.y == pytest.approx(2.5)


def test_no_input_no_move():
    assert compute_move(Player(2.5, 2.5), 0, 0, 1.0) == (0.0, 0.0)


def test_diagonal_is_not_faster():
    dx, dy = compute_move(Player(2.5, 2.5), 1, 1, 1.0)
    assert math.hypot(dx, dy) == pytest.approx(3.0)


def test_same_distance_at_any_fps():
    slow = Player(1.5, 2.5)
    fast = Player(1.5, 2.5)
    move_player(slow, TEST_MAP, 1, 0, 0.1)
    for _ in range(10):
        move_player(fast, TEST_MAP, 1, 0, 0.01)
    assert slow.x == pytest.approx(fast.x)


def test_stops_at_wall():
    p = Player(2.5, 2.5)
    for _ in range(100):
        move_player(p, TEST_MAP, 1, 0, 0.05)
    assert p.x < 4 - p.radius
    assert p.x > 3.5


def test_slides_along_wall():
    p = Player(3.7, 2.5, angle=math.radians(45))
    move_player(p, TEST_MAP, 1, 0, 0.1)
    assert p.x == pytest.approx(3.7)
    assert p.y > 2.5


def test_outside_map_is_wall():
    assert is_wall(TEST_MAP, -1, 2)
    assert is_wall(TEST_MAP, 10, 2)


def test_rotate_wraps_around():
    p = Player(2.5, 2.5)
    p.rotate(-0.1)
    assert 0 <= p.angle < 2 * math.pi
    assert p.angle == pytest.approx(2 * math.pi - 0.1)


def test_cannot_pass_thin_wall_on_lag_spike():
    p = Player(2.5, 1.5)
    move_player(p, THIN_WALL_MAP, 1, 0, 1.0)
    assert p.x < 3


def test_sprint_is_faster():
    dx, dy = compute_move(Player(2.5, 2.5), 1, 0, 1.0, 1.7)
    assert math.hypot(dx, dy) == pytest.approx(3.0 * 1.7)


DOOR_MAP = [
    [1, 1, 1, 1],
    [1, 0, 99, 1],
    [1, 1, 1, 1],
]


def test_detects_touched_door():
    assert find_touched_tile(DOOR_MAP, 1.75, 1.5, 0.2) == (1, 2)


def test_no_door_when_far_away():
    assert find_touched_tile(DOOR_MAP, 1.3, 1.5, 0.2) is None


def test_door_blocks_movement_but_is_touched():
    p = Player(1.5, 1.5)
    for _ in range(100):
        move_player(p, DOOR_MAP, 1, 0, 0.01)
    assert p.x < 2 - p.radius
    assert find_touched_tile(DOOR_MAP, p.x, p.y, p.radius) == (1, 2)
