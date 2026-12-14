import math


class Player:
    def __init__(self, x, y, angle=0.0, move_speed=3.0,
                 rotation_speed=2.5, radius=0.2):
        self.x = x
        self.y = y
        self.angle = angle % (2 * math.pi)
        self.move_speed = move_speed
        self.rotation_speed = rotation_speed
        self.radius = radius

    def rotate(self, delta):
        self.angle = (self.angle + delta) % (2 * math.pi)

    def direction(self):
        return math.cos(self.angle), math.sin(self.angle)

    def right(self):
        return -math.sin(self.angle), math.cos(self.angle)

    def __repr__(self):
        return f"Player(x={self.x:.2f}, y={self.y:.2f}, angle={math.degrees(self.angle):.1f} deg)"