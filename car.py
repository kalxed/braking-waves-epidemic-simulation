import numpy as np


class Car:
    def __init__(
        self,
        pos,
        speed,
        max_speed,
        braking_dist,
        braking_strength,
        max_accel=2.0,
        time_headway=1.5,
    ):
        self.pos = pos
        self.speed = speed
        self.max_speed = max_speed
        self.braking_dist = braking_dist
        self.braking_strength = braking_strength
        self.max_accel = max_accel
        self.time_headway = time_headway
        self.length = 4.0

    def calculate_acceleration(self, gap, delta_v):
        if gap is None or gap == np.inf:
            return self.max_accel * (1.0 - (self.speed / self.max_speed) ** 4)

        desired_gap = (
            self.braking_dist
            + (self.speed * self.time_headway)
            + (self.speed * delta_v)
            / (2 * np.sqrt(self.max_accel * self.braking_strength))
        )

        accel = self.max_accel * (
            1.0
            - (self.speed / self.max_speed) ** 4
            - (desired_gap / max(gap, 0.1)) ** 2
        )
        return accel

    def step(self, dt, gap, delta_v):
        accel = self.calculate_acceleration(gap, delta_v)
        self.speed += accel * dt
        self.speed = max(0, self.speed)
        self.pos += self.speed * dt
