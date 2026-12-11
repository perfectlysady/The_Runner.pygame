import os
import tempfile
import pygame

from project import (
    calculate_score,
    calculate_speed,
    collisions,
    load_high_score,
    obstacle_movement,
    save_high_score,
    spawn_interval_ms,
    update_player_physics,
)


def test_calculate_score():
    assert calculate_score(0, 0) == 0
    assert calculate_score(5500, 0) == 5
    assert calculate_score(12000, 4000) == 8
    assert calculate_score(12000, 4000, paused_duration_ms=3000) == 5
    assert calculate_score(1000, 5000) == 0


def test_calculate_speed():
    assert calculate_speed(0) == 5
    assert calculate_speed(11) == 5
    assert calculate_speed(12) == 6
    assert calculate_speed(24) == 7
    assert calculate_speed(200) == 10


def test_spawn_interval_ms():
    assert spawn_interval_ms(0) == 1400
    assert spawn_interval_ms(5) == 1360
    assert spawn_interval_ms(25) == 1200
    assert spawn_interval_ms(300) == 800


def test_obstacle_movement():
    assert obstacle_movement([]) == []
    obs_a = (pygame.Rect(100, 250, 50, 50), "slime_orange")
    obs_b = (pygame.Rect(-48, 160, 50, 40), "slime_green")
    moved = obstacle_movement([obs_a, obs_b], speed=5)
    assert len(moved) == 1
    assert moved[0][0].x == 95
    assert moved[0][1] == "slime_orange"


def test_collisions():
    player = pygame.Rect(40, 216, 48, 84)
    far_orange = (pygame.Rect(300, 252, 75, 48), "slime_orange")
    high_green = (pygame.Rect(40, 156, 65, 44), "slime_green")
    assert collisions(player, [far_orange, high_green]) is True

    hitting_green = (pygame.Rect(45, 220, 65, 44), "slime_green")
    assert collisions(player, [hitting_green]) is False

    hitting_orange = (pygame.Rect(45, 252, 75, 48), "slime_orange")
    assert collisions(player, [hitting_orange]) is False


def test_update_player_physics():
    player = pygame.Rect(40, 150, 48, 84)
    rect, gravity, on_ground = update_player_physics(player, 0.0)
    assert on_ground is False
    assert gravity == 0.85
    assert rect.y == 150  # pygame.Rect truncates +0.85 int coordinates

    falling = pygame.Rect(40, 215, 48, 84)
    rect, gravity, on_ground = update_player_physics(falling, 5.0)
    assert on_ground is True
    assert rect.bottom == 300
    assert gravity == 0


def test_high_score_persistence():
    with tempfile.TemporaryDirectory() as tmpdir:
        path = os.path.join(tmpdir, "highscore.json")
        assert load_high_score(path) == 0

        assert save_high_score(12, path) == 12
        assert load_high_score(path) == 12

        assert save_high_score(7, path) == 12
        assert load_high_score(path) == 12

        assert save_high_score(25, path) == 25
        assert load_high_score(path) == 25
