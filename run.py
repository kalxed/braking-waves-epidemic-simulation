from simulation import WrappedTrafficSim
from simulation import OpenTrafficSim
from plot import (
    plot_traffic_data,
    plot_speed_data,
    plot_last_average_speed_per_num_cars,
    plot_difference_last_infected_timestep,
)

if __name__ == "__main__":
    MAX_SPEED = 29.0
    BRAKING_DIST = 2.0
    BRAKING_STRENGTH = 3.0
    SIMULATION_TIME = 1000.0
    EPSILON = 0.5
    CRAWL_SPEED = 0.1
    SMART_CAR_PERCENTAGE = 0.25
    TIME_HEADWAY = 1.5
    MAX_ACCEL = 1.5
    INTERPOLATION = 0.75

    print(
        "Starting Wrapped Simulation. Close the window to proceed to the Open Simulation."
    )
    folders = []
    for smart_car_percentage in [0.0, 1.0]:
        if smart_car_percentage == 0.0:
            interpolations = [0.0]
        else:
            interpolations = [0.5, 0.75, 0.9]
        for interpolation in interpolations:
            folder = f"circle_{int(SIMULATION_TIME)}ts_{interpolation}interpolation_{int(smart_car_percentage*100)}smart_cars"
            folders.append(folder)
            for i in range(5, 51):
                sim1 = WrappedTrafficSim(
                    num_cars=i,
                    max_speed=MAX_SPEED,
                    crawl_speed=CRAWL_SPEED,
                    epsilon=EPSILON,
                    braking_dist=BRAKING_DIST,
                    braking_strength=BRAKING_STRENGTH,
                    simulation_time=SIMULATION_TIME,
                    smart_car_percentage=smart_car_percentage,
                    time_headway=TIME_HEADWAY,
                    max_accel=MAX_ACCEL,
                    interpolation=interpolation,
                )
                sim1.run()
                plot_traffic_data(folder, i)
                plot_speed_data(folder, i)
    plot_last_average_speed_per_num_cars(folders)
    plot_difference_last_infected_timestep(folders)
    # print("Starting Open Simulation. Close the window to end.")
    # sim2 = OpenTrafficSim(
    #     num_cars_on_screen=15,
    #     buffer_size=50,
    #     max_speed=MAX_SPEED,
    #     braking_dist=BRAKING_DIST,
    #     braking_strength=BRAKING_STRENGTH,
    #     simulation_time=SIMULATION_TIME,
    #     crawl_speed=CRAWL_SPEED,
    #     epsilon=EPSILON,
    # )
    # sim2.run()
