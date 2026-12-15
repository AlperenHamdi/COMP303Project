from functools import wraps
import math
import time

import pygame

from engine.textures import SHADE_LEVELS


def measure_time(attr_name):
    """Decorator that records execution duration (in ms) on `self.<attr_name>`."""

    def decorator(func):
        @wraps(func)
        def wrapper(self, *args, **kwargs):
            start = time.perf_counter()
            result = func(self, *args, **kwargs)
            setattr(self, attr_name, (time.perf_counter() - start) * 1000.0)
            return result

        return wrapper

    return decorator


def _lerp_color(c1, c2, t):
    t = max(0.0, min(1.0, t))
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )


class Renderer3D:
    """First-person 3D raycast renderer using textured vertical wall slices."""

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

        self._bg_size = None
        self._bg_surface = None

    def _get_background(self, width, height):
        if self._bg_surface is not None and self._bg_size == (width, height):
            return self._bg_surface

        bg = pygame.Surface((width, height))
        half_h = height // 2

        ceiling_top = (28, 34, 52)
        horizon_color = (18, 20, 28)
        floor_bottom = (64, 56, 48)

        for y in range(half_h):
            t = y / max(1, half_h - 1)
            color = _lerp_color(ceiling_top, horizon_color, t)
            pygame.draw.line(bg, color, (0, y), (width - 1, y))

        for y in range(half_h, height):
            t = (y - half_h) / max(1, height - half_h - 1)
            color = _lerp_color(horizon_color, floor_bottom, t)
            pygame.draw.line(bg, color, (0, y), (width - 1, y))

        self._bg_size = (width, height)
        self._bg_surface = bg
        return bg

    @measure_time("last_raycast_ms")
    def _cast_frame_rays(self, player, game_map, num_rays):
        return self.raycaster.cast_rays(player, game_map, num_rays)

    def _compute_shade_index(self, hit):
        fog = hit.distance / self.max_fog_distance
        side_offset = 0.22 if hit.side == 1 else 0.0
        intensity = max(0.0, min(1.0, fog + side_offset))
        return int(round(intensity * (SHADE_LEVELS - 1)))

    @staticmethod
    def _texture_u(hit):
        u = hit.wall_x
        if (hit.side == 0 and hit.ray_dir_x < 0.0) or (
            hit.side == 1 and hit.ray_dir_y > 0.0
        ):
            u = 1.0 - u
        return u

    @measure_time("last_render_ms")
    def render(self, surface, player, game_map):
        """Render the 3D scene onto `surface` and return the cast RayHits."""
        width, height = surface.get_size()
        surface.blit(self._get_background(width, height), (0, 0))

        num_rays = max(1, (width + self.ray_step - 1) // self.ray_step)
        hits = self._cast_frame_rays(player, game_map, num_rays)

        half_h = height * 0.5
        scale = pygame.transform.scale

        for idx, hit in enumerate(hits):
            screen_x = idx * self.ray_step
            slice_w = min(self.ray_step, width - screen_x)
            if slice_w <= 0:
                break

            dist = max(hit.distance, 0.05)
            line_height = height / dist
            draw_start = half_h - line_height * 0.5
            draw_end = half_h + line_height * 0.5

            shade_idx = self._compute_shade_index(hit)

            if not self.textured:
                brightness = 1.0 - (shade_idx / max(1, SHADE_LEVELS - 1)) * 0.82
                base = (180, 92, 74) if hit.wall_type == 1 else (120, 130, 145)
                color = tuple(max(0, min(255, int(c * brightness))) for c in base)
                top = max(0, int(draw_start))
                bottom = min(height, int(draw_end))
                if bottom > top:
                    pygame.draw.rect(surface, color, (screen_x, top, slice_w, bottom - top))
                continue

            texture = self.texture_manager.get(hit.wall_type)
            tex_size = texture.size
            col_surface = texture.get_column(self._texture_u(hit), shade_idx)

            if line_height <= height:
                dest_h = max(1, int(round(line_height)))
                scaled = scale(col_surface, (slice_w, dest_h))
                surface.blit(scaled, (screen_x, int(round(draw_start))))
            else:
                # Clip to visible screen rows, aligned to texel boundaries to avoid vertical jitter
                tex_y0 = ((0.0 - draw_start) / line_height) * tex_size
                tex_y1 = ((height - draw_start) / line_height) * tex_size
                t0 = max(0, int(math.floor(tex_y0)))
                t1 = min(tex_size, int(math.ceil(tex_y1)))
                if t1 <= t0:
                    t1 = min(tex_size, t0 + 1)

                aligned_top = draw_start + (t0 / tex_size) * line_height
                aligned_bottom = draw_start + (t1 / tex_size) * line_height
                aligned_h = max(1, int(round(aligned_bottom - aligned_top)))

                sub_col = col_surface.subsurface((0, t0, 1, t1 - t0))
                scaled = scale(sub_col, (slice_w, aligned_h))
                surface.blit(scaled, (screen_x, int(round(aligned_top))))

        return hits
