import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from agent import Car


class TrafficSimulation:
    def __init__(
        self, num_cars, max_speed, braking_dist, braking_strength, track_length
    ):
        self.max_speed = max_speed
        self.braking_dist = braking_dist
        self.braking_strength = braking_strength
        self.track_length = track_length
        self.dt = 0.1
        self.cars = []

        self.fig, self.ax = plt.subplots(figsize=(8, 8))
        self.scat = self.ax.scatter([], [], c="blue", s=30)
        self.highlight_scat = self.ax.scatter([], [], c="red", s=50)

    def step(self):
        raise NotImplementedError("Must be implemented by subclasses")

    def get_2d_coordinates(self):
        raise NotImplementedError("Must be implemented by subclasses")

    def update_plot(self, frame):
        self.step()
        coords = self.get_2d_coordinates()

        if len(coords) > 0:
            self.scat.set_offsets(coords)
            if hasattr(self, "target_car") and self.target_car in self.cars:
                idx = self.cars.index(self.target_car)
                self.highlight_scat.set_offsets([coords[idx]])
            else:
                self.highlight_scat.set_offsets(np.empty((0, 2)))

        return self.scat, self.highlight_scat

    def run(self):
        ani = animation.FuncAnimation(
            self.fig, self.update_plot, frames=600, interval=20, blit=True
        )
        plt.show()


class WrappedTrafficSim(TrafficSimulation):
    def __init__(
        self,
        num_cars,
        max_speed=25.0,
        braking_dist=2.0,
        braking_strength=1.5,
        track_length=800.0,
    ):
        super().__init__(
            num_cars, max_speed, braking_dist, braking_strength, track_length
        )

        spacing = self.track_length / num_cars
        for i in range(num_cars):
            pos = self.track_length - (i * spacing) - spacing
            speed = 0.0 if i == 0 else self.max_speed
            car = Car(
                pos, speed, self.max_speed, self.braking_dist, self.braking_strength
            )
            self.cars.append(car)

        self.target_car = self.cars[0]

        self.radius = self.track_length / (2 * np.pi)
        self.ax.set_xlim(-self.radius - 20, self.radius + 20)
        self.ax.set_ylim(-self.radius - 20, self.radius + 20)
        self.ax.set_title("Wrapped Traffic Simulation")
        self.ax.axis("off")

    def step(self):
        gaps = []
        delta_vs = []
        for i, car in enumerate(self.cars):
            lead_car = self.cars[i - 1]

            gap = (lead_car.pos - car.pos - car.length) % self.track_length
            delta_v = car.speed - lead_car.speed
            gaps.append(gap)
            delta_vs.append(delta_v)

        for i, car in enumerate(self.cars):
            car.step(self.dt, gaps[i], delta_vs[i])
            car.pos %= self.track_length

    def get_2d_coordinates(self):
        angles = (
            2 * np.pi * np.array([car.pos for car in self.cars]) / self.track_length
        )
        x = self.radius * np.cos(angles)
        y = self.radius * np.sin(angles)
        return np.column_stack((x, y))


class OpenTrafficSim(TrafficSimulation):
    def __init__(
        self,
        num_cars_on_screen,
        buffer_size,
        max_speed=25.0,
        braking_dist=2.0,
        braking_strength=1.5,
        track_length=800.0,
    ):
        super().__init__(
            num_cars_on_screen, max_speed, braking_dist, braking_strength, track_length
        )
        self.buffer_size = buffer_size
        self.spawn_point = 0.0
        self.spacing = 30.0

        for i in range(num_cars_on_screen):
            pos = (self.track_length * 0.6) - (i * self.spacing)
            speed = 0.0 if i == 0 else self.max_speed
            car = Car(
                pos, speed, self.max_speed, self.braking_dist, self.braking_strength
            )
            self.cars.append(car)

        self.target_car = self.cars[0]

        self.ax.set_xlim(0, self.track_length)
        self.ax.set_ylim(-1, 1)
        self.ax.set_title(f"Open Traffic Simulation (Buffer: {self.buffer_size})")
        self.ax.get_yaxis().set_visible(False)

    def step(self):
        gaps = []
        delta_vs = []
        for i, car in enumerate(self.cars):
            if i == 0:
                gaps.append(np.inf)
                delta_vs.append(0)
            else:
                lead_car = self.cars[i - 1]
                gap = lead_car.pos - car.pos - car.length
                delta_v = car.speed - lead_car.speed
                gaps.append(gap)
                delta_vs.append(delta_v)

        for i, car in enumerate(self.cars):
            car.step(self.dt, gaps[i], delta_vs[i])

        if self.cars and self.cars[0].pos > self.track_length:
            self.cars.pop(0)

        if self.buffer_size > 0 and self.cars:
            if self.cars[-1].pos > self.spawn_point + self.spacing:
                new_car = Car(
                    self.spawn_point,
                    self.max_speed,
                    self.max_speed,
                    self.braking_dist,
                    self.braking_strength,
                )
                self.cars.append(new_car)
                self.buffer_size -= 1
                self.ax.set_title(
                    f"Open Traffic Simulation (Buffer: {self.buffer_size})"
                )

    def get_2d_coordinates(self):
        x = np.array([car.pos for car in self.cars])
        y = np.zeros_like(x)
        return np.column_stack((x, y))
