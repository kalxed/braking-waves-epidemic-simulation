from environment import WrappedTrafficSim
from environment import OpenTrafficSim

if __name__ == "__main__":
    MAX_SPEED = 30.0
    BRAKING_DIST = 5.0
    BRAKING_STRENGTH = 5.0

    print(
        "Starting Wrapped Simulation. Close the window to proceed to the Open Simulation."
    )
    sim1 = WrappedTrafficSim(
        num_cars=25,
        max_speed=MAX_SPEED,
        braking_dist=BRAKING_DIST,
        braking_strength=BRAKING_STRENGTH,
    )
    sim1.run()

    print("Starting Open Simulation. Close the window to end.")
    sim2 = OpenTrafficSim(
        num_cars_on_screen=15,
        buffer_size=50,
        max_speed=MAX_SPEED,
        braking_dist=BRAKING_DIST,
        braking_strength=BRAKING_STRENGTH,
    )
    sim2.run()
