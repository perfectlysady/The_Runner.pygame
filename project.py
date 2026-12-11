import json
import os
import sys
from random import randint
import pygame


WIDTH = 800
HEIGHT = 400
GROUND_Y = 300
GRAVITY_STEP = 0.85
JUMP_VELOCITY = -20
MUSIC_VOLUME_ACTIVE = 0.25
MUSIC_VOLUME_QUIET = 0.05
HIGH_SCORE_FILE = "highscore.json"


def calculate_score(current_ticks_ms, start_ticks_ms, paused_duration_ms=0):
    """Return elapsed survival time in whole seconds, excluding paused time."""
    elapsed_ms = max(0, current_ticks_ms - start_ticks_ms - paused_duration_ms)
    return elapsed_ms // 1000


def calculate_speed(score, base_speed=5, max_speed=10):
    """Gradually increase scrolling speed as survival time grows."""
    return min(base_speed + score // 12, max_speed)


def spawn_interval_ms(score, base_interval=1400, min_interval=800):
    """Return obstacle spawn interval in milliseconds, tightening over time."""
    return max(min_interval, base_interval - (score // 5) * 40)


def obstacle_movement(obstacle_list, speed=5):
    """Move all obstacles left by speed and remove those past the left edge."""
    if not obstacle_list:
        return []
    moved = []
    for obstacle_rect, obstacle_type in obstacle_list:
        obstacle_rect.x -= speed
        if obstacle_rect.right > 0:
            moved.append((obstacle_rect, obstacle_type))
    return moved


def collisions(player_rect, obstacles):
    """Return False if the player's forgiving hitbox touches any obstacle."""
    hitbox = player_rect.inflate(-14, -10)
    for obstacle_rect, _ in obstacles:
        if hitbox.colliderect(obstacle_rect.inflate(-12, -8)):
            return False
    return True


def update_player_physics(player_rect, player_gravity, gravity_step=GRAVITY_STEP, ground_y=GROUND_Y):
    """Advance vertical player physics and clamp to the ground plane."""
    player_gravity += gravity_step
    player_rect.y += player_gravity
    on_ground = False
    if player_rect.bottom >= ground_y:
        player_rect.bottom = ground_y
        player_gravity = 0
        on_ground = True
    return player_rect, player_gravity, on_ground


def load_high_score(filepath=HIGH_SCORE_FILE):
    """Load the saved best score from disk, defaulting to 0 on missing/invalid files."""
    try:
        with open(filepath, "r", encoding="utf-8") as file:
            data = json.load(file)
            value = int(data.get("high_score", 0))
            return max(0, value)
    except (OSError, ValueError, TypeError, AttributeError):
        return 0


def save_high_score(score, filepath=HIGH_SCORE_FILE):
    """Persist the high score to disk if it beats the existing saved score."""
    best = max(load_high_score(filepath), max(0, int(score)))
    with open(filepath, "w", encoding="utf-8") as file:
        json.dump({"high_score": best}, file)
    return best


def load_frames(folder, crop_rect, target_height):
    """Load, crop, and proportionally scale all PNG animation frames in a folder."""
    frames = []
    target_width = int(crop_rect.w * (target_height / crop_rect.h))
    for filename in sorted(os.listdir(folder)):
        if filename.endswith(".png"):
            image = pygame.image.load(os.path.join(folder, filename)).convert_alpha()
            cropped = image.subsurface(crop_rect)
            frames.append(pygame.transform.smoothscale(cropped, (target_width, target_height)))
    return frames


def build_sky_surface():
    """Build the cozy twilight cave sky backdrop with hanging vines and cave rock."""
    sky = pygame.Surface((WIDTH, GROUND_Y))
    for y in range(GROUND_Y):
        t = y / GROUND_Y
        r = int(15 + t * 17)
        g = int(22 + t * 26)
        b = int(35 + t * 21)
        pygame.draw.line(sky, (r, g, b), (0, y), (WIDTH, y))

    big_rocks = pygame.image.load("graphics/Assets 1024 Cave/Cave - BigRocks1.png").convert_alpha()
    cave_rock = big_rocks.subsurface((25, 22, 729, 566))
    cave_rock = pygame.transform.smoothscale(cave_rock, (240, 186))
    cave_rock.set_alpha(90)
    sky.blit(cave_rock, (255, 130))

    hanging = pygame.image.load("graphics/Mossy Tileset/Mossy - Hanging Plants.png").convert_alpha()
    for rect, x_pos, target_h in [
        ((113, 122, 363, 1175), 35, 105),
        ((518, 116, 362, 974), 195, 82),
        ((1308, 117, 303, 819), 525, 92),
        ((913, 119, 362, 975), 625, 98),
    ]:
        vine = hanging.subsurface(rect)
        vine_w = int(rect[2] * (target_h / rect[3]))
        vine_surf = pygame.transform.smoothscale(vine, (vine_w, target_h))
        vine_surf.set_alpha(190)
        sky.blit(vine_surf, (x_pos, -4))

    return sky


def build_parallax_hills():
    """Build a seamlessly tileable midground layer of mossy hills and boulders."""
    layer = pygame.Surface((1600, 140), pygame.SRCALPHA)
    hills = pygame.image.load("graphics/Mossy Tileset/Mossy - MossyHills.png").convert_alpha()
    hill_wide = hills.subsurface((63, 1510, 1324, 451))
    hill_wide = pygame.transform.smoothscale(hill_wide, (460, 156))
    hill_wide.set_alpha(120)
    for x in (0, 420, 800, 1220):
        layer.blit(hill_wide, (x, 12))

    deco = pygame.image.load("graphics/Mossy Tileset/Mossy - Decorations&Hazards.png").convert_alpha()
    moss_rock = deco.subsurface((232, 191, 1284, 707))
    moss_rock = pygame.transform.smoothscale(moss_rock, (170, 94))
    moss_rock.set_alpha(135)
    layer.blit(moss_rock, (585, 52))
    layer.blit(moss_rock, (1385, 52))

    plant_small = pygame.image.load("graphics/Vegetation/Comp 1/PlantSmall_00000.png").convert_alpha()
    plant_small = pygame.transform.smoothscale(plant_small, (36, 36))
    plant_small.set_alpha(175)
    layer.blit(plant_small, (110, 102))
    layer.blit(plant_small, (910, 102))

    group_plant = pygame.image.load("graphics/Vegetation/Group Plant/GroupPlants_00000.png").convert_alpha()
    group_plant = pygame.transform.smoothscale(group_plant, (80, 40))
    group_plant.set_alpha(165)
    layer.blit(group_plant, (420, 100))
    layer.blit(group_plant, (1220, 100))

    return layer


def build_ground_surface():
    """Build a seamlessly tileable mossy-grass and cave-stone ground surface."""
    tileset = pygame.image.load("graphics/Mossy Tileset/Mossy - TileSet.png").convert_alpha()
    top_tile = tileset.subsurface((512, 29, 512, 483))
    top_tile = pygame.transform.smoothscale(top_tile, (160, 120))

    cave_floor = pygame.image.load("graphics/Assets 1024 Cave/Cave - Floor.png").convert_alpha()
    stone_strip = cave_floor.subsurface((68, 360, 991, 81))
    stone_strip = pygame.transform.smoothscale(stone_strip, (400, 34))

    ground = pygame.Surface((1600, 100), pygame.SRCALPHA)
    pygame.draw.rect(ground, (8, 12, 10), (0, 14, 1600, 86))
    for x in range(0, 1600, 160):
        ground.blit(top_tile, (x, 0))
    for x in range(0, 1600, 400):
        ground.blit(stone_strip, (x, 58))
    return ground


def draw_fireflies(screen, fireflies, tick_ms):
    """Draw softly drifting and pulsing fireflies across the sky."""
    for idx, (base_x, base_y, radius, speed_x) in enumerate(fireflies):
        fx = int((base_x - (tick_ms * speed_x) / 1000) % WIDTH)
        fy = int(base_y + 6 * pygame.math.Vector2(1, 0).rotate(tick_ms * 0.12 + idx * 70).y)
        pulse = 110 + int(65 * abs(pygame.math.Vector2(1, 0).rotate(tick_ms * 0.08 + idx * 45).x))
        glow = pygame.Surface((radius * 8, radius * 8), pygame.SRCALPHA)
        pygame.draw.circle(glow, (180, 245, 160, 40), (radius * 4, radius * 4), radius * 4)
        pygame.draw.circle(glow, (225, 255, 195, pulse), (radius * 4, radius * 4), radius)
        screen.blit(glow, (fx - radius * 4, fy - radius * 4))


def draw_hud(screen, score_font, small_font, score, high_score, jumps_left, muted):
    """Render the score, best score, jump pips, and shortcut hints."""
    score_surf = score_font.render(f"Score: {score}s", False, "#E9F5DB")
    best_surf = small_font.render(f"Best: {high_score}s", False, "#A3B18A")
    screen.blit(score_surf, (20, 14))
    screen.blit(best_surf, (20, 50))

    for i in range(2):
        pip_color = (125, 211, 252) if i < jumps_left else (55, 70, 85)
        pygame.draw.circle(screen, pip_color, (760 - i * 18, 26), 6)
        pygame.draw.circle(screen, (224, 242, 254), (760 - i * 18, 26), 6, 1)

    mute_label = "[M] Muted" if muted else "[M] Audio  [P] Pause"
    hint_surf = small_font.render(mute_label, False, "#94A3B8")
    screen.blit(hint_surf, hint_surf.get_rect(topright=(780, 40)))


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Blue Wizard's Cozy Run")
    clock = pygame.time.Clock()

    title_font = pygame.font.Font("font/Pixeltype.ttf", 64)
    score_font = pygame.font.Font("font/Pixeltype.ttf", 46)
    small_font = pygame.font.Font("font/Pixeltype.ttf", 28)

    sky_surface = build_sky_surface()
    hills_surface = build_parallax_hills()
    ground_surface = build_ground_surface()
    hills_x = 0.0
    ground_rect = ground_surface.get_rect(topleft=(0, GROUND_Y))

    fireflies = [
        (120, 88, 3, 12),
        (255, 62, 2, 16),
        (430, 112, 3, 10),
        (615, 76, 2, 14),
        (735, 128, 3, 11),
        (340, 154, 2, 15),
    ]

    wizard_crop = pygame.Rect(172, 120, 162, 284)
    player_walking = load_frames("graphics/BlueWizard/2BlueWizardWalk", wizard_crop, 84)
    player_jumping = load_frames("graphics/BlueWizard/2BlueWizardJump", wizard_crop, 84)
    player_idle = load_frames("graphics/BlueWizard/2BlueWizardIdle", wizard_crop, 84)
    dash_crop = pygame.Rect(142, 120, 204, 296)
    dash_effects = load_frames("graphics/BlueWizard/2BlueWizardJump/DashEffect", dash_crop, 88)

    slime_orange_frames = load_frames("graphics/SlimeOrange", pygame.Rect(32, 40, 463, 293), 48)
    slime_green_frames = load_frames("graphics/SlimeGreen", pygame.Rect(34, 25, 308, 207), 44)
    slime_orange_surface = slime_orange_frames[0]
    slime_green_surface = slime_green_frames[0]

    jump_sound = pygame.mixer.Sound("audio/jump.mp3")
    jump_sound.set_volume(0.5)
    pygame.mixer.music.load("audio/music.wav")
    pygame.mixer.music.set_volume(MUSIC_VOLUME_ACTIVE)
    pygame.mixer.music.play(-1)

    player_index = 0.0
    jump_index = 0.0
    idle_index = 0.0
    slime_orange_index = 0.0
    slime_green_index = 0.0
    dash_timer = 0
    dash_pos = (0, 0)

    player_surf = player_idle[0]
    player_rect = player_surf.get_rect(bottomleft=(40, GROUND_Y))
    player_gravity = 0.0
    jumps_left = 2

    state = "title"
    score = 0
    high_score = load_high_score()
    new_best = False
    start_ticks_ms = pygame.time.get_ticks()
    paused_duration_ms = 0
    pause_started_ms = 0
    muted = False

    obstacle_rect_list = []
    obstacle_clock = pygame.USEREVENT + 1
    current_interval = spawn_interval_ms(0)
    pygame.time.set_timer(obstacle_clock, current_interval)

    def apply_music_volume():
        if muted:
            pygame.mixer.music.set_volume(0.0)
            jump_sound.set_volume(0.0)
        elif state in ("game_over", "paused"):
            pygame.mixer.music.set_volume(MUSIC_VOLUME_QUIET)
            jump_sound.set_volume(0.5)
        else:
            pygame.mixer.music.set_volume(MUSIC_VOLUME_ACTIVE)
            jump_sound.set_volume(0.5)

    def start_new_run():
        nonlocal state, score, new_best, start_ticks_ms, paused_duration_ms
        nonlocal player_gravity, jumps_left, dash_timer, current_interval
        state = "playing"
        score = 0
        new_best = False
        paused_duration_ms = 0
        start_ticks_ms = pygame.time.get_ticks()
        obstacle_rect_list.clear()
        player_rect.bottomleft = (40, GROUND_Y)
        player_gravity = 0.0
        jumps_left = 2
        dash_timer = 0
        current_interval = spawn_interval_ms(0)
        pygame.time.set_timer(obstacle_clock, current_interval)
        apply_music_volume()

    def try_jump():
        nonlocal player_gravity, jumps_left, dash_timer, dash_pos
        if jumps_left > 0:
            is_air_jump = player_rect.bottom < GROUND_Y
            player_gravity = JUMP_VELOCITY if not is_air_jump else JUMP_VELOCITY + 2
            jumps_left -= 1
            jump_sound.play()
            if is_air_jump:
                dash_timer = len(dash_effects) - 1
                dash_pos = player_rect.center

    while True:
        now_ms = pygame.time.get_ticks()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN and event.key == pygame.K_m:
                muted = not muted
                apply_music_volume()

            if state == "title":
                if (
                    (event.type == pygame.KEYDOWN and event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w))
                    or event.type == pygame.MOUSEBUTTONDOWN
                ):
                    start_new_run()
                    try_jump()

            elif state == "playing":
                if event.type == pygame.MOUSEBUTTONDOWN:
                    try_jump()
                elif event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w):
                        try_jump()
                    elif event.key in (pygame.K_DOWN, pygame.K_s) and player_rect.bottom < GROUND_Y:
                        player_gravity = max(player_gravity, 12)
                    elif event.key in (pygame.K_p, pygame.K_ESCAPE):
                        state = "paused"
                        pause_started_ms = now_ms
                        apply_music_volume()
                elif event.type == obstacle_clock:
                    far_enough = (
                        not obstacle_rect_list
                        or obstacle_rect_list[-1][0].right < WIDTH - 140
                    )
                    if far_enough:
                        if randint(0, 1):
                            obstacle_rect_list.append(
                                (slime_orange_surface.get_rect(bottomright=(randint(860, 1020), GROUND_Y)), "slime_orange")
                            )
                        else:
                            air_y = 200 if randint(0, 2) else 245
                            obstacle_rect_list.append(
                                (slime_green_surface.get_rect(bottomright=(randint(860, 1020), air_y)), "slime_green")
                            )

            elif state == "paused":
                if event.type == pygame.KEYDOWN and event.key in (pygame.K_p, pygame.K_ESCAPE, pygame.K_SPACE):
                    paused_duration_ms += now_ms - pause_started_ms
                    state = "playing"
                    apply_music_volume()

            elif state == "game_over":
                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    start_new_run()

        if state == "title":
            screen.blit(sky_surface, (0, 0))
            screen.blit(hills_surface, (int(hills_x), 170))
            draw_fireflies(screen, fireflies, now_ms)
            screen.blit(ground_surface, ground_rect)

            idle_index = (idle_index + 0.25) % len(player_idle)
            player_surf = player_idle[int(idle_index)]
            screen.blit(player_surf, player_rect)

            title_shadow = title_font.render("Blue Wizard's Cozy Run", False, "#0B1218")
            title_surf = title_font.render("Blue Wizard's Cozy Run", False, "#E9F5DB")
            screen.blit(title_shadow, title_shadow.get_rect(center=(403, 93)))
            screen.blit(title_surf, title_surf.get_rect(center=(400, 90)))

            best_surf = score_font.render(f"Best: {high_score}s", False, "#A3B18A")
            screen.blit(best_surf, best_surf.get_rect(center=(400, 145)))

            prompt_surf = score_font.render("Press SPACE to Start", False, "#BAE6FD")
            screen.blit(prompt_surf, prompt_surf.get_rect(center=(400, 200)))

            controls_surf = small_font.render(
                "SPACE/Click: Jump (x2)   |   S/Down: Drop   |   P: Pause   |   M: Mute",
                False,
                "#CBD5E1",
            )
            controls_rect = controls_surf.get_rect(center=(400, 355))
            pill = pygame.Surface((controls_rect.w + 24, controls_rect.h + 10), pygame.SRCALPHA)
            pygame.draw.rect(pill, (10, 15, 22, 195), pill.get_rect(), border_radius=8)
            screen.blit(pill, pill.get_rect(center=controls_rect.center))
            screen.blit(controls_surf, controls_rect)

        elif state == "playing":
            score = calculate_score(now_ms, start_ticks_ms, paused_duration_ms)
            speed = calculate_speed(score)
            desired_interval = spawn_interval_ms(score)
            if desired_interval != current_interval:
                current_interval = desired_interval
                pygame.time.set_timer(obstacle_clock, current_interval)

            screen.blit(sky_surface, (0, 0))
            hills_x = (hills_x - speed * 0.25) % -800
            screen.blit(hills_surface, (int(hills_x), 170))
            draw_fireflies(screen, fireflies, now_ms)

            ground_rect.x -= speed
            if ground_rect.right <= WIDTH:
                ground_rect.left = 0
            screen.blit(ground_surface, ground_rect)

            slime_orange_index = (slime_orange_index + 0.35) % len(slime_orange_frames)
            slime_green_index = (slime_green_index + 0.35) % len(slime_green_frames)
            obstacle_rect_list = obstacle_movement(obstacle_rect_list, speed)
            orange_surf = slime_orange_frames[int(slime_orange_index)]
            green_surf = slime_green_frames[int(slime_green_index)]
            for obs_rect, obs_type in obstacle_rect_list:
                screen.blit(orange_surf if obs_type == "slime_orange" else green_surf, obs_rect)

            player_rect, player_gravity, on_ground = update_player_physics(player_rect, player_gravity)
            if on_ground:
                jumps_left = 2
                jump_index = 0.0
                player_index = (player_index + 0.35) % len(player_walking)
                player_surf = player_walking[int(player_index)]
            else:
                jump_index = (jump_index + 0.25) % len(player_jumping)
                player_surf = player_jumping[int(jump_index)]

            if dash_timer > 0:
                dash_frame = dash_effects[len(dash_effects) - 1 - dash_timer]
                screen.blit(dash_frame, dash_frame.get_rect(center=dash_pos))
                dash_timer -= 1

            screen.blit(player_surf, player_rect)
            draw_hud(screen, score_font, small_font, score, max(high_score, score), jumps_left, muted)

            if not collisions(player_rect, obstacle_rect_list):
                state = "game_over"
                if score > high_score:
                    high_score = save_high_score(score)
                    new_best = True
                apply_music_volume()

        elif state == "paused":
            screen.blit(sky_surface, (0, 0))
            screen.blit(hills_surface, (int(hills_x), 170))
            screen.blit(ground_surface, ground_rect)
            orange_surf = slime_orange_frames[int(slime_orange_index)]
            green_surf = slime_green_frames[int(slime_green_index)]
            for obs_rect, obs_type in obstacle_rect_list:
                screen.blit(orange_surf if obs_type == "slime_orange" else green_surf, obs_rect)
            screen.blit(player_surf, player_rect)
            draw_hud(screen, score_font, small_font, score, max(high_score, score), jumps_left, muted)

            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((12, 18, 26, 150))
            screen.blit(overlay, (0, 0))

            pause_surf = title_font.render("Paused", False, "#E9F5DB")
            resume_surf = score_font.render("Press P or SPACE to Resume", False, "#A3B18A")
            screen.blit(pause_surf, pause_surf.get_rect(center=(400, 165)))
            screen.blit(resume_surf, resume_surf.get_rect(center=(400, 225)))

        elif state == "game_over":
            screen.fill((24, 32, 42))
            idle_index = (idle_index + 0.25) % len(player_idle)
            idle_surf = player_idle[int(idle_index)]
            screen.blit(idle_surf, idle_surf.get_rect(center=(400, 96)))

            end_surf = title_font.render("To be continued...", False, "#E9F5DB")
            screen.blit(end_surf, end_surf.get_rect(center=(400, 178)))

            score_surf = score_font.render(f"Score: {score}s   |   Best: {high_score}s", False, "#CBD5E1")
            screen.blit(score_surf, score_surf.get_rect(center=(400, 238)))

            if new_best:
                badge_surf = score_font.render("NEW BEST!", False, "#FDE047")
                screen.blit(badge_surf, badge_surf.get_rect(center=(400, 286)))

            restart_surf = score_font.render("Press SPACE to play again", False, "#A3B18A")
            screen.blit(restart_surf, restart_surf.get_rect(center=(400, 340)))

        pygame.display.update()
        clock.tick(60)


if __name__ == "__main__":
    main()
