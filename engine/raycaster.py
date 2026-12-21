import math


DEFAULT_FOV_DEG = 66.0


class RayHit:
    """Stores the result of one ray hitting a wall."""

    def __init__(
        self,
        column,
        distance,
        wall_type,
        side,
        wall_x,
        map_x,
        map_y,
        ray_dir_x,
        ray_dir_y,
        hit_x,
        hit_y,
    ):
        self.column = column
        self.distance = distance
        self.wall_type = wall_type
        self.side = side
        self.wall_x = wall_x
        self.map_x = map_x
        self.map_y = map_y
        self.ray_dir_x = ray_dir_x
        self.ray_dir_y = ray_dir_y
        self.hit_x = hit_x
        self.hit_y = hit_y


class Raycaster:
    """2D grid raycaster using the DDA algorithm."""

    def __init__(self, fov_degrees=DEFAULT_FOV_DEG):
        self.set_fov(fov_degrees)

    def set_fov(self, fov_degrees):
        if fov_degrees < 10.0 or fov_degrees > 150.0:
            raise ValueError("FOV must be between 10 and 150 degrees.")
        self.fov_degrees = float(fov_degrees)
        self.plane_scale = math.tan(math.radians(self.fov_degrees) / 2.0)

    def cast_ray(self, player, game_map, ray_dir_x, ray_dir_y, column=0):
        """Cast a single ray from the player's position until it hits a wall."""
        map_height = len(game_map)
        map_width = len(game_map[0])

        pos_x = player.x
        pos_y = player.y
        map_x = int(math.floor(pos_x))
        map_y = int(math.floor(pos_y))

        # How far the ray travels to cross 1 grid cell in X or Y
        delta_dist_x = abs(1.0 / ray_dir_x) if ray_dir_x != 0.0 else 1e30
        delta_dist_y = abs(1.0 / ray_dir_y) if ray_dir_y != 0.0 else 1e30

        # Step direction and distance to the first grid line
        if ray_dir_x < 0.0:
            step_x = -1
            side_dist_x = (pos_x - map_x) * delta_dist_x
        else:
            step_x = 1
            side_dist_x = (map_x + 1.0 - pos_x) * delta_dist_x

        if ray_dir_y < 0.0:
            step_y = -1
            side_dist_y = (pos_y - map_y) * delta_dist_y
        else:
            step_y = 1
            side_dist_y = (map_y + 1.0 - pos_y) * delta_dist_y

        side = 0
        wall_type = 1

        # DDA loop: step cell by cell until hitting a non-zero wall
        for _ in range(map_width + map_height + 16):
            if side_dist_x < side_dist_y:
                side_dist_x += delta_dist_x
                map_x += step_x
                side = 0
            else:
                side_dist_y += delta_dist_y
                map_y += step_y
                side = 1

            if map_y < 0 or map_y >= map_height or map_x < 0 or map_x >= map_width:
                wall_type = 1
                break

            if game_map[map_y][map_x] != 0:
                wall_type = game_map[map_y][map_x]
                break

        # Perpendicular distance prevents the fisheye effect
        if side == 0:
            perp_dist = side_dist_x - delta_dist_x
        else:
            perp_dist = side_dist_y - delta_dist_y

        if perp_dist < 0.0001:
            perp_dist = 0.0001

        # Exact hit point along the wall face (0.0 to 1.0) for texturing
        if side == 0:
            wall_x = pos_y + perp_dist * ray_dir_y
        else:
            wall_x = pos_x + perp_dist * ray_dir_x
        wall_x = wall_x - math.floor(wall_x)

        hit_x = pos_x + perp_dist * ray_dir_x
        hit_y = pos_y + perp_dist * ray_dir_y

        return RayHit(
            column=column,
            distance=perp_dist,
            wall_type=wall_type,
            side=side,
            wall_x=wall_x,
            map_x=map_x,
            map_y=map_y,
            ray_dir_x=ray_dir_x,
            ray_dir_y=ray_dir_y,
            hit_x=hit_x,
            hit_y=hit_y,
        )

    def cast_rays(self, player, game_map, num_rays):
        """Cast `num_rays` rays across the camera plane from left to right."""
        if num_rays <= 0:
            return []

        dir_x, dir_y = player.direction()
        right_x, right_y = player.right()
        plane_x = right_x * self.plane_scale
        plane_y = right_y * self.plane_scale

        hits = []
        for col in range(num_rays):
            camera_x = 2.0 * (col + 0.5) / num_rays - 1.0
            ray_dir_x = dir_x + plane_x * camera_x
            ray_dir_y = dir_y + plane_y * camera_x
            hits.append(self.cast_ray(player, game_map, ray_dir_x, ray_dir_y, column=col))

        return hits
