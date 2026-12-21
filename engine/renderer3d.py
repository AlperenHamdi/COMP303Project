import time

import pygame


CEILING_COLOR = (24, 28, 42)
FLOOR_COLOR = (54, 48, 42)


class Renderer3D:
    """Draws a first-person 3D view from raycast hits."""

    def __init__(
        self,
        raycaster,
        texture_manager,
        ray_step=2,
        max_fog_distance=10.0,
        textured=True,
    ):
        self.raycaster = raycaster
        self.texture_manager = texture_manager
        self.ray_step = max(1, int(ray_step))
        self.max_fog_distance = float(max_fog_distance)
        self.textured = textured

        self.last_raycast_ms = 0.0
        self.last_render_ms = 0.0

    @staticmethod
    def _texture_u(hit):
        u = hit.wall_x
        if (hit.side == 0 and hit.ray_dir_x < 0.0) or (
            hit.side == 1 and hit.ray_dir_y > 0.0
        ):
            u = 1.0 - u
        return u

    def _draw_background(self, surface, width, height):
        half_h = height // 2
        pygame.draw.rect(surface, CEILING_COLOR, (0, 0, width, half_h))
        pygame.draw.rect(surface, FLOOR_COLOR, (0, half_h, width, height - half_h))

    def render(self, surface, player, game_map):
        """Render the 3D scene onto `surface` and return the RayHit list."""
        render_start = time.perf_counter()
        width, height = surface.get_size()
        self._draw_background(surface, width, height)

        num_rays = max(1, (width + self.ray_step - 1) // self.ray_step)

        ray_start = time.perf_counter()
        hits = self.raycaster.cast_rays(player, game_map, num_rays)
        self.last_raycast_ms = (time.perf_counter() - ray_start) * 1000.0

        half_h = height // 2
        fog_pixel = pygame.Surface((1, 1), pygame.SRCALPHA)

        for idx, hit in enumerate(hits):
            screen_x = idx * self.ray_step
            slice_w = min(self.ray_step, width - screen_x)
            if slice_w <= 0:
                break

            # Clamp very small distances so line_height stays bounded
            dist = max(hit.distance, 0.12)
            line_height = max(1, int(height / dist))
            draw_start = half_h - line_height // 2

            fog_ratio = min(1.0, dist / self.max_fog_distance)

            if not self.textured:
                base = (180, 92, 74) if hit.wall_type == 1 else (120, 130, 145)
                shade = 0.72 if hit.side == 1 else 1.0
                shade *= 1.0 - fog_ratio * 0.75
                color = (
                    int(base[0] * shade),
                    int(base[1] * shade),
                    int(base[2] * shade),
                )
                top = max(0, draw_start)
                bottom = min(height, draw_start + line_height)
                if bottom > top:
                    pygame.draw.rect(surface, color, (screen_x, top, slice_w, bottom - top))
                continue

            texture = self.texture_manager.get(hit.wall_type)
            col_surface = texture.get_column(self._texture_u(hit), hit.side)
            scaled = pygame.transform.scale(col_surface, (slice_w, line_height))
            surface.blit(scaled, (screen_x, draw_start))

            # Simple distance fog overlay for far walls
            fog_alpha = int(fog_ratio * 185)
            if fog_alpha > 12:
                top = max(0, draw_start)
                bottom = min(height, draw_start + line_height)
                if bottom > top:
                    fog_pixel.fill((18, 20, 28, fog_alpha))
                    fog_strip = pygame.transform.scale(fog_pixel, (slice_w, bottom - top))
                    surface.blit(fog_strip, (screen_x, top))

        self.last_render_ms = (time.perf_counter() - render_start) * 1000.0
        return hits
