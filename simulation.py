import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from car import Car
import random
import math
import os


class TrafficSimulation:
    def __init__(
        self,
        num_cars,
        max_speed,
        braking_dist,
        braking_strength,
        track_length,
        simulation_time,
        max_accel=1.5,
        time_headway=1.5,
        interpolation=0.0,
        smart_car_percentage=0.0,
    ):
        self.max_speed = max_speed
        self.braking_dist = braking_dist
        self.braking_strength = braking_strength
        self.track_length = track_length
        self.dt = 0.1
        self.cars = []
        self.target_car = None
        self.simulation_time = simulation_time
        self.max_accel = max_accel
        self.time_headway = time_headway
        self.interpolation = interpolation
        self.time = 0
        self.fig, self.ax = plt.subplots(figsize=(8, 8))
        self.scat = self.ax.scatter([], [], c="blue", s=30)
        self.highlight_scat = self.ax.scatter([], [], c="red", s=50)
        self.infected_scat = self.ax.scatter([], [], c="#00ff00", s=30)
        self.smart_car_scat = self.ax.scatter([], [], c="cyan", s=10)
        self.recovered_scat = self.ax.scatter([], [], c="orange", s=30)
        self.curr_infected = 0
        self.prev_logged_infected = None
        self.prev_logged_time = None
        self.filename = f"circle_{int(simulation_time)}ts_{interpolation}interpolation_{int(smart_car_percentage*100)}smart_cars/infected_count_{num_cars}.csv"
        self.graphical = True
        self.smart_car_percentage = smart_car_percentage
        print(
            f"Initialized simulation with {num_cars} cars, {smart_car_percentage*100}% smart cars, interpolation: {interpolation}"
        )
        os.makedirs(
            f"circle_{int(simulation_time)}ts_{interpolation}interpolation_{int(smart_car_percentage*100)}smart_cars",
            exist_ok=True,
        )
        with open(self.filename, "w", encoding="utf-8") as f:
            f.write(
                "Time, Total_Cars, Infected, Derivative, Avg Speed, Max Speed, Min Speed\n"
            )

    def step(self):
        raise NotImplementedError("Must be implemented by subclasses")

    def get_2d_coordinates(self):
        raise NotImplementedError("Must be implemented by subclasses")

    def update_plot(self, frame):
        self.step()
        prev_time = math.floor(self.time)
        self.time += self.dt
        if math.floor(self.time) > prev_time:
            self.curr_infected = self.count_infected()
        coords = self.get_2d_coordinates()

        if len(coords) > 0:
            self.scat.set_offsets(coords)
            if hasattr(self, "target_car") and self.target_car in self.cars:
                idx = self.cars.index(self.target_car)
                self.highlight_scat.set_offsets([coords[idx]])
            else:
                self.highlight_scat.set_offsets(np.empty((0, 2)))
            infected_car_idx = [i for i, car in enumerate(self.cars) if car.state == 1]
            if infected_car_idx:
                self.infected_scat.set_offsets(coords[infected_car_idx])
            else:
                self.infected_scat.set_offsets(np.empty((0, 2)))
            smart_car_idx = [i for i, car in enumerate(self.cars) if car.smart_car]
            if smart_car_idx:
                self.smart_car_scat.set_offsets(coords[smart_car_idx])
            else:
                self.smart_car_scat.set_offsets(np.empty((0, 2)))
        if (
            hasattr(self, "total_frames")
            and not getattr(self, "end_reported", False)
            and frame == self.total_frames - 1
        ):
            infected_count = self.count_infected()
            if infected_count > 0:
                print(
                    f"Simulation ended with {infected_count} infected car(s) still on the track."
                )
            self.end_reported = True
            self.ani.event_source.stop()
            plt.close(self.fig)

        return (
            self.scat,
            self.highlight_scat,
            self.infected_scat,
            self.smart_car_scat,
            self.recovered_scat,
        )

    def run(self):
        if self.graphical:
            total_frames = max(1, int(np.ceil(self.simulation_time / self.dt)))
            self.total_frames = total_frames
            self.end_reported = False
            self.ani = animation.FuncAnimation(
                self.fig,
                self.update_plot,
                frames=total_frames,
                interval=1,
                blit=True,
                repeat=False,
            )
            plt.show()
        else:
            while self.time < self.simulation_time:
                self.step()
                prev_time = math.floor(self.time)
                self.time += self.dt
                if math.floor(self.time) > prev_time:
                    self.curr_infected = self.count_infected()

    def count_infected(self):
        infected = 0
        min_speed = float("inf")
        max_speed = 0
        avg_speed = 0

        for car in self.cars:
            if car.state == 1:
                infected += 1
            avg_speed += car.speed
            if car.speed < min_speed:
                min_speed = car.speed
            if car.speed > max_speed:
                max_speed = car.speed
        avg_speed /= len(self.cars) if self.cars else 1
        if self.prev_logged_infected is None or self.prev_logged_time is None:
            infected_derivative = 0.0
        else:
            delta_t = self.time - self.prev_logged_time
            if delta_t > 0:
                infected_derivative = (infected - self.prev_logged_infected) / delta_t
            else:
                infected_derivative = 0.0

        with open(self.filename, "a", encoding="utf-8") as f:
            f.write(
                f"{math.floor(self.time)}, {len(self.cars)}, {infected}, {infected_derivative}, {avg_speed}, {max_speed}, {min_speed}\n"
            )

        self.prev_logged_infected = infected
        self.prev_logged_time = self.time
        return infected


class WrappedTrafficSim(TrafficSimulation):
    def __init__(
        self,
        num_cars,
        max_speed=25.0,
        braking_dist=2.0,
        braking_strength=1.5,
        track_length=800.0,
        simulation_time=1000.0,
        max_accel=1.5,
        time_headway=1.5,
        interpolation=0.0,
        epsilon=0.1,
        crawl_speed=0.1,
        smart_car_percentage=0.0,
    ):
        super().__init__(
            num_cars,
            max_speed,
            braking_dist,
            braking_strength,
            track_length,
            simulation_time,
            max_accel,
            time_headway,
            interpolation,
            smart_car_percentage,
        )
        self.crawl_speed = crawl_speed
        self.epsilon = epsilon

        spacing = self.track_length / num_cars
        for i in range(num_cars):
            pos = self.track_length - (i * spacing) - spacing
            speed = 0.0 if i == 0 else self.max_speed
            if random.random() < smart_car_percentage:
                smart_car = True
            else:
                smart_car = False
            car = Car(
                pos,
                speed,
                self.max_speed,
                self.braking_dist,
                self.braking_strength,
                self.epsilon,
                self.crawl_speed,
                smart_car,
                self.max_accel,
                self.time_headway,
                self.interpolation,
            )
            self.cars.append(car)

        self.target_car = self.cars[0]

        self.radius = self.track_length / (2 * np.pi)
        self.ax.set_xlim(-self.radius - 20, self.radius + 20)
        self.ax.set_ylim(-self.radius - 20, self.radius + 20)
        self.ax.set_title("Wrapped Traffic Simulation")
        self.ax.axis("off")

    def step(self):
        if not self.cars:
            return

        gaps = []
        delta_vs = []
        for i, car in enumerate(self.cars):
            lead_car = self.cars[i - 1]

            gap = (lead_car.pos - car.pos - car.length) % self.track_length
            delta_v = car.speed - lead_car.speed
            gaps.append(gap)
            delta_vs.append(delta_v)

        for i, car in enumerate(self.cars):
            if car.smart_car:
                car.step(self.dt, gaps[i], gaps[i - 1], delta_vs[i])
            else:
                car.step(self.dt, gaps[i], gaps[i], delta_vs[i])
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
        simulation_time=1000.0,
        crawl_speed=0.1,
        epsilon=0.1,
    ):
        super().__init__(
            num_cars_on_screen,
            max_speed,
            braking_dist,
            braking_strength,
            track_length,
            simulation_time,
        )
        self.buffer_size = buffer_size
        self.spawn_point = 0.0
        self.spacing = 30.0
        self.crawl_speed = crawl_speed
        self.epsilon = epsilon

        for i in range(num_cars_on_screen):
            pos = (self.track_length * 0.6) - (i * self.spacing)
            speed = 0.0 if i == 0 else self.max_speed
            car = Car(
                pos,
                speed,
                self.max_speed,
                self.braking_dist,
                self.braking_strength,
                self.crawl_speed,
                self.epsilon,
            )
            self.cars.append(car)

        self.target_car = self.cars[0]

        self.ax.set_xlim(0, self.track_length)
        self.ax.set_ylim(-1, 1)
        self.ax.set_title(f"Open Traffic Simulation (Buffer: {self.buffer_size})")
        self.ax.get_yaxis().set_visible(False)

    def step(self):
        if not self.cars:
            return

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
            car.step(self.dt, gaps[i], gaps[i - 1], delta_vs[i])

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
