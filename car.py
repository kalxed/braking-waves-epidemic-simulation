import numpy as np


class Car:
    def __init__(
        self,
        pos,
        speed,
        max_speed,
        braking_dist,
        braking_strength,
        epsilon,
        crawl_speed,
        smart_car=False,
        max_accel=1.5,
        time_headway=1.5,
        interpolation=0.0,
    ):
        self.pos = pos
        self.speed = speed
        self.max_speed = max_speed
        self.braking_dist = braking_dist
        self.braking_strength = braking_strength
        self.length = 2.0  # Average car length in meters
        self.epsilon = 0.1
        self.crawl_speed = 0.1
        self.smart_car = smart_car
        self.max_accel = max_accel
        self.time_headway = time_headway
        self.state = 0
        self.interpolation = interpolation

    def calculate_acceleration(self, gap_1, gap_2, delta_v):
        if gap_1 is None or gap_1 == np.inf:
            return self.max_accel * (1.0 - (self.speed / self.max_speed) ** 4)

        # One portion of reaction distance, reaction_time multiplied by speed
        # Braking distance is added to that. Your speed squared divided by 2 * max decelleration

        desired_gap_2 = (
            self.braking_dist
            + (self.speed * self.time_headway)
            + (self.speed * delta_v)
            / (2 * np.sqrt(self.max_accel * self.braking_strength))
        )

        accel_2 = self.max_accel * (
            1.0
            - (self.speed / self.max_speed) ** 4
            - (desired_gap_2 / max(gap_2, 0.1)) ** 2
        )

        desired_gap_1 = (
            self.braking_dist
            + (self.speed * self.time_headway)
            + (self.speed * delta_v)
            / (2 * np.sqrt(self.max_accel * self.braking_strength))
        )

        accel_1 = self.max_accel * (
            1.0
            - (self.speed / self.max_speed) ** 4
            - (desired_gap_1 / max(gap_1, 0.1)) ** 2
        )
        return accel_1, accel_2

    def step(self, dt, gap_1, gap_2, delta_v):
        accel_1, accel_2 = self.calculate_acceleration(gap_1, gap_2, delta_v)
        accel = (self.interpolation * accel_1) + ((1 - self.interpolation) * accel_2)
        self.speed += accel * dt
        self.speed = max(0, self.speed)
        self.pos += self.speed * dt
        if accel <= -self.epsilon and self.state == 0:
            self.state = 1
        elif abs(accel) < self.epsilon:
            self.state = 0
