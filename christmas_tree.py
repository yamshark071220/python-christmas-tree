import math
import random
from datetime import datetime

try:
    import pygame
except ImportError:
    raise SystemExit("缺少 pygame，请先运行：python -m pip install pygame")


WIDTH, HEIGHT = 1120, 800
FPS = 60
TAU = math.tau
FOCAL = 1100.0

BG_TOP = (3, 9, 24)
BG_BOTTOM = (11, 28, 43)

FOLIAGE_COLORS = (
    (12, 82, 57),
    (17, 108, 70),
    (25, 135, 82),
    (40, 158, 96),
    (72, 184, 111),
)

LIGHT_COLORS = (
    (255, 201, 76),
    (255, 111, 72),
    (86, 215, 255),
    (255, 82, 132),
    (255, 242, 203),
)


def clamp(value, low, high):
    return max(low, min(high, value))


def build_particles():
    rng = random.Random(20261225)
    particles = []

    def add(x, y, z, color, size, glow=False, twinkle=0.0, phase=0.0):
        particles.append((x, y, z, color, size, glow, twinkle, phase))

    # 分层树叶
    for _ in range(2300):
        t = rng.random() ** 0.88
        y = -238.0 + t * 430.0 + rng.uniform(-5.0, 5.0)

        tier_progress = (t * 7.0) % 1.0
        tier_bulge = 0.82 + 0.20 * (1.0 - tier_progress)

        max_radius = 228.0 * (1.0 - t) ** 0.91
        radius = (
            max_radius
            * tier_bulge
            * (0.22 + 0.78 * math.sqrt(rng.random()))
        )

        angle = rng.uniform(0.0, TAU)
        x = radius * math.cos(angle)
        z = radius * math.sin(angle)

        base = rng.choice(FOLIAGE_COLORS)
        lift = 0.78 + 0.32 * t + rng.uniform(-0.09, 0.09)
        color = tuple(
            int(clamp(channel * lift, 0, 255)) for channel in base
        )

        add(
            x, y, z, color,
            rng.uniform(1.05, 2.15),
            twinkle=0.06,
            phase=rng.uniform(0.0, TAU),
        )

    # 彩色螺旋灯带
    for index in range(470):
        t = index / 469.0
        y = -238.0 + t * 431.0
        radius = 224.0 * (1.0 - t) ** 0.91 + 3.0
        angle = t * TAU * 6.75 + 0.35

        x = radius * math.cos(angle)
        z = radius * math.sin(angle)

        color = LIGHT_COLORS[(index // 14) % len(LIGHT_COLORS)]

        add(
            x, y, z, color,
            rng.uniform(2.35, 3.1),
            glow=True,
            twinkle=0.34,
            phase=index * 0.27,
        )

    # 暖白色辅助灯带
    for index in range(165):
        t = index / 164.0
        y = -231.0 + t * 420.0
        radius = 211.0 * (1.0 - t) ** 0.92
        angle = -t * TAU * 4.65 + 1.6

        x = radius * math.cos(angle)
        z = radius * math.sin(angle)

        add(
            x, y, z, (255, 231, 166),
            rng.uniform(1.55, 2.15),
            glow=True,
            twinkle=0.28,
            phase=index * 0.41,
        )

    # 树顶星周围的发光粒子
    for _ in range(105):
        angle = rng.uniform(0.0, TAU)
        radius = abs(rng.gauss(0.0, 13.0))

        add(
            radius * math.cos(angle),
            208.0 + rng.gauss(0.0, 12.0),
            radius * math.sin(angle),
            rng.choice((
                (255, 222, 112),
                (255, 244, 195),
                (255, 175, 62),
            )),
            rng.uniform(1.2, 2.5),
            glow=True,
            twinkle=0.42,
            phase=rng.uniform(0.0, TAU),
        )

    # 树干
    for _ in range(185):
        y = rng.uniform(-298.0, -228.0)
        radius = 31.0 * math.sqrt(rng.random())
        angle = rng.uniform(0.0, TAU)

        choose = rng.random()
        if choose < 0.34:
            color = (93, 52, 30)
        elif choose < 0.67:
            color = (120, 72, 39)
        else:
            color = (72, 40, 25)

        add(
            radius * math.cos(angle),
            y,
            radius * math.sin(angle),
            color,
            rng.uniform(1.4, 2.6),
        )

    # 地面光环
    for index in range(330):
        angle = (index / 330.0) * TAU
        radius = 246.0 + rng.uniform(-8.0, 8.0)

        if index % 5 == 0:
            color = (255, 208, 105)
        elif index % 3 == 0:
            color = (91, 203, 230)
        else:
            color = (119, 165, 185)

        add(
            radius * math.cos(angle),
            -291.0 + rng.uniform(-2.0, 2.0),
            radius * math.sin(angle),
            color,
            rng.uniform(1.0, 1.8),
            glow=index % 2 == 0,
            twinkle=0.22,
            phase=index * 0.31,
        )

    return particles


def make_background():
    background = pygame.Surface((WIDTH, HEIGHT))

    for y in range(HEIGHT):
        t = y / (HEIGHT - 1)
        color = tuple(
            int(BG_TOP[c] + (BG_BOTTOM[c] - BG_TOP[c]) * t)
            for c in range(3)
        )
        pygame.draw.line(background, color, (0, y), (WIDTH, y))

    rng = random.Random(1225)

    for _ in range(145):
        x = rng.randrange(0, WIDTH)
        y = rng.randrange(0, int(HEIGHT * 0.82))
        value = rng.randrange(80, 175)
        color = (
            value,
            value + rng.randrange(0, 24),
            min(255, value + 28),
        )

        if rng.random() < 0.16:
            pygame.draw.circle(background, color, (x, y), 2)
        else:
            background.set_at((x, y), color)

    return background


def make_snow():
    rng = random.Random(2512)
    snow = []

    for _ in range(135):
        snow.append([
            rng.uniform(-40.0, WIDTH + 40.0),
            rng.uniform(-HEIGHT, HEIGHT),
            rng.uniform(31.0, 92.0),
            rng.uniform(1.0, 3.1),
            rng.uniform(-13.0, 13.0),
            rng.uniform(0.0, TAU),
            rng.uniform(45.0, 150.0),
        ])

    return snow


def main():
    pygame.init()
    pygame.display.set_caption("Particle Christmas Tree")

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()

    background = make_background()
    particles = build_particles()
    snow = make_snow()

    snow_surface = pygame.Surface(
        (WIDTH, HEIGHT), pygame.SRCALPHA
    )
    glow_small = pygame.Surface((WIDTH // 4, HEIGHT // 4))

    shadow = pygame.Surface((590, 96), pygame.SRCALPHA)
    pygame.draw.ellipse(shadow, (0, 0, 0, 72), shadow.get_rect())

    title_font = pygame.font.SysFont("georgia", 27, bold=True)
    small_font = pygame.font.SysFont("segoeui", 16)

    hint = (
        "Drag: rotate   Wheel: zoom   SPACE: pause   "
        "R: reset   F12: screenshot   ESC: quit"
    )
    hint_surface = small_font.render(hint, True, (172, 194, 204))
    hint_shadow = small_font.render(hint, True, (0, 0, 0))

    yaw = 0.42
    pitch = 0.11
    zoom = 1.0

    auto_spin = True
    dragging = False
    last_mouse = (0, 0)

    toast = ""
    toast_left = 0.0
    elapsed = 0.0
    running = True

    while running:
        dt = min(clock.tick(FPS) / 1000.0, 0.05)
        elapsed += dt
        toast_left = max(0.0, toast_left - dt)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_q):
                    running = False

                elif event.key == pygame.K_SPACE:
                    auto_spin = not auto_spin
                    toast = (
                        "Auto rotation resumed"
                        if auto_spin
                        else "Auto rotation paused"
                    )
                    toast_left = 1.4

                elif event.key == pygame.K_r:
                    yaw = 0.42
                    pitch = 0.11
                    zoom = 1.0
                    auto_spin = True
                    toast = "View reset"
                    toast_left = 1.2

                elif event.key == pygame.K_F12:
                    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    filename = f"christmas_tree_{stamp}.png"
                    pygame.image.save(screen, filename)
                    toast = f"Screenshot saved: {filename}"
                    toast_left = 2.5

            elif event.type == pygame.MOUSEWHEEL:
                zoom = clamp(zoom + event.y * 0.07, 0.72, 1.42)

            elif (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
            ):
                dragging = True
                last_mouse = event.pos

            elif (
                event.type == pygame.MOUSEBUTTONUP
                and event.button == 1
            ):
                dragging = False

            elif event.type == pygame.MOUSEMOTION and dragging:
                dx = event.pos[0] - last_mouse[0]
                dy = event.pos[1] - last_mouse[1]

                yaw += dx * 0.008
                pitch = clamp(
                    pitch + dy * 0.0045, -0.36, 0.42
                )

                last_mouse = event.pos

        if auto_spin and not dragging:
            yaw += dt * 0.42

        # 更新雪花
        for flake in snow:
            flake[0] += (
                flake[4]
                + math.sin(elapsed * 0.8 + flake[5]) * 12.0
            ) * dt
            flake[1] += flake[2] * dt

            if flake[1] > HEIGHT + 8:
                flake[1] = -8.0

            if flake[0] < -45:
                flake[0] = WIDTH + 35
            elif flake[0] > WIDTH + 45:
                flake[0] = -35

        screen.blit(background, (0, 0))

        # 地面阴影
        shadow_size = (
            int(590 * zoom),
            int(96 * zoom),
        )
        scaled_shadow = pygame.transform.smoothscale(
            shadow, shadow_size
        )
        center_y = HEIGHT * 0.48125
        ground_y = center_y + 291.0 * zoom

        screen.blit(
            scaled_shadow,
            (
                WIDTH // 2 - shadow_size[0] // 2,
                int(ground_y - shadow_size[1] * 0.5),
            ),
        )

        cos_y = math.cos(yaw)
        sin_y = math.sin(yaw)
        cos_x = math.cos(pitch)
        sin_x = math.sin(pitch)

        center_x = WIDTH / 2.0

        glow_small.fill((0, 0, 0))
        rendered = []

        for x, y, z, color, size, glow, twinkle, phase in particles:
            rotated_x = x * cos_y - z * sin_y
            rotated_z = x * sin_y + z * cos_y

            tilted_y = y * cos_x - rotated_z * sin_x
            depth = y * sin_x + rotated_z * cos_x

            perspective = FOCAL / (FOCAL + depth)

            if perspective <= 0.15:
                continue

            scale = perspective * zoom

            screen_x = center_x + rotated_x * scale
            screen_y = center_y - tilted_y * scale

            if (
                screen_x < -12
                or screen_x > WIDTH + 12
                or screen_y < -12
                or screen_y > HEIGHT + 12
            ):
                continue

            depth_light = clamp(
                0.68 + (250.0 - depth) / 540.0 * 0.34,
                0.56,
                1.04,
            )

            pulse = 1.0

            if twinkle:
                pulse += twinkle * math.sin(
                    elapsed * 3.25 + phase
                )

            final_color = tuple(
                int(clamp(channel * depth_light * pulse, 0, 255))
                for channel in color
            )

            radius = max(1, round(size * scale))

            rendered.append((
                depth,
                screen_x,
                screen_y,
                radius,
                final_color,
                glow,
            ))

        # 远处的粒子先画
        rendered.sort(key=lambda item: item[0], reverse=True)

        for _, sx, sy, radius, color, glow in rendered:
            point = (round(sx), round(sy))

            pygame.draw.circle(screen, color, point, radius)

            if glow:
                pygame.draw.circle(
                    glow_small,
                    color,
                    (round(sx / 4.0), round(sy / 4.0)),
                    max(1, round(radius * 0.5)),
                )

        # 始终面向镜头的五角星
        star_y = 209.0
        star_depth = star_y * sin_x

        star_scale = (
            FOCAL / (FOCAL + star_depth) * zoom
        )

        star_x = center_x
        star_screen_y = (
            center_y - star_y * cos_x * star_scale
        )

        outer_radius = 39.0 * star_scale
        inner_radius = 14.5 * star_scale

        def star_points(multiplier=1.0):
            points = []

            for index in range(10):
                angle = -math.pi / 2.0 + index * math.pi / 5.0

                radius = (
                    outer_radius
                    if index % 2 == 0
                    else inner_radius
                ) * multiplier

                points.append((
                    star_x + radius * math.cos(angle),
                    star_screen_y + radius * math.sin(angle),
                ))

            return points

        outer_star = star_points()
        inner_star = star_points(0.58)

        pygame.draw.polygon(screen, (255, 186, 43), outer_star)
        pygame.draw.polygon(screen, (255, 232, 126), inner_star)
        pygame.draw.lines(
            screen, (255, 249, 211), True, outer_star, 2
        )

        pygame.draw.circle(
            screen,
            (255, 250, 220),
            (round(star_x), round(star_screen_y)),
            max(3, round(7.0 * star_scale)),
        )

        star_glow = [
            (round(px / 4.0), round(py / 4.0))
            for px, py in star_points(1.65)
        ]
        pygame.draw.polygon(
            glow_small, (190, 123, 24), star_glow
        )

        # 将低分辨率辉光放大并叠加
        glow = pygame.transform.smoothscale(
            glow_small, (WIDTH, HEIGHT)
        )
        screen.blit(
            glow,
            (0, 0),
            special_flags=pygame.BLEND_RGB_ADD,
        )

        # 绘制雪花
        snow_surface.fill((0, 0, 0, 0))

        for x, y, _, size, _, _, opacity in snow:
            pygame.draw.circle(
                snow_surface,
                (226, 241, 255, int(opacity)),
                (round(x), round(y)),
                max(1, round(size)),
            )

        screen.blit(snow_surface, (0, 0))

        # 界面文字
        title = title_font.render(
            "MERRY CHRISTMAS", True, (255, 232, 178)
        )
        title_shadow = title_font.render(
            "MERRY CHRISTMAS", True, (0, 0, 0)
        )

        screen.blit(title_shadow, (38, 28))
        screen.blit(title, (36, 25))

        state = (
            "AUTO ROTATE: ON"
            if auto_spin
            else "AUTO ROTATE: PAUSED"
        )
        state_surface = small_font.render(
            state, True, (151, 205, 209)
        )

        screen.blit(
            state_surface,
            (WIDTH - state_surface.get_width() - 30, 30),
        )

        screen.blit(hint_shadow, (32, HEIGHT - 32))
        screen.blit(hint_surface, (30, HEIGHT - 34))

        if toast_left > 0:
            toast_surface = small_font.render(
                toast, True, (255, 236, 175)
            )
            box = toast_surface.get_rect(
                center=(WIDTH // 2, HEIGHT - 70)
            ).inflate(28, 14)

            box_surface = pygame.Surface(
                box.size, pygame.SRCALPHA
            )
            pygame.draw.rect(
                box_surface,
                (3, 10, 18, 190),
                box_surface.get_rect(),
                border_radius=10,
            )

            screen.blit(box_surface, box)
            screen.blit(
                toast_surface,
                toast_surface.get_rect(center=box.center),
            )

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()