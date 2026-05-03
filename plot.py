import csv

import matplotlib.pyplot as plt


def plot_traffic_data(folder, num):
    timesteps = []
    infected_cars = []

    with open(f"{folder}/infected_count_{num}.csv", newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader, None)
        for row in reader:
            if len(row) < 3:
                continue
            timesteps.append(float(row[0]))
            infected_cars.append(float(row[2]))

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(timesteps, infected_cars, color="tab:green")
    ax.set_xlabel("Timestep")
    ax.set_ylabel("Infected Cars")
    ax.set_title(f"Infected Cars Over Time ({num} cars)")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(f"{folder}/infected_count_{num}.png", dpi=150)
    plt.close(fig)


def plot_speed_data(folder, num):
    timesteps = []
    avg_speeds = []
    max_speeds = []
    min_speeds = []

    with open(f"{folder}/infected_count_{num}.csv", newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader, None)
        for row in reader:
            if len(row) < 7:
                continue
            timesteps.append(float(row[0]))
            avg_speeds.append(float(row[4]))
            max_speeds.append(float(row[5]))
            min_speeds.append(float(row[6]))

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(timesteps, avg_speeds, label="Average Speed", color="tab:blue")
    ax.plot(timesteps, max_speeds, label="Max Speed", color="tab:orange")
    ax.plot(timesteps, min_speeds, label="Min Speed", color="tab:red")
    ax.set_xlabel("Timestep")
    ax.set_ylabel("Speed (m/s)")
    ax.set_title(f"Speed Data Over Time ({num} cars)")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(f"{folder}/speed_data_{num}.png", dpi=150)
    plt.close(fig)


def plot_difference_last_infected_timestep(folders):
    fig, ax = plt.subplots(figsize=(8, 5))
    for folder in folders:
        num_cars = []
        last_infected_timesteps = []
        for num in range(5, 51):
            with open(
                f"{folder}/infected_count_{num}.csv", newline="", encoding="utf-8"
            ) as f:
                reader = csv.reader(f)
                next(reader, None)
                last_infected_timestep = None
                for row in reader:
                    if len(row) < 3:
                        continue
                    if float(row[2]) == 0.0:
                        last_infected_timestep = float(row[0])
                        break
                if last_infected_timestep is not None:
                    num_cars.append(num)
                    last_infected_timesteps.append(last_infected_timestep)
        ax.plot(
            num_cars, last_infected_timesteps, marker="o", label=f"Folder: {folder}"
        )
    ax.legend()
    ax.set_xlabel("Number of Cars")
    ax.set_ylabel("Last Infected Timestep")
    ax.set_title(f"Last Infected Timestep vs Number of Cars")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(f"last_infected_timestep.png", dpi=150)
    plt.close(fig)


def plot_last_average_speed_per_num_cars(folders):
    fig, ax = plt.subplots(figsize=(8, 5))
    for folder in folders:
        num_cars = []
        last_avg_speeds = []
        for num in range(5, 51):
            with open(
                f"{folder}/infected_count_{num}.csv", newline="", encoding="utf-8"
            ) as f:
                reader = csv.reader(f)
                next(reader, None)
                last_line = None
                for last_line in reader:
                    pass
                if last_line and len(last_line) >= 5:
                    num_cars.append(num)
                    last_avg_speeds.append(float(last_line[4]))
        ax.plot(num_cars, last_avg_speeds, marker="o", label=f"Folder: {folder}")
    ax.legend()
    ax.set_xlabel("Number of Cars")
    ax.set_ylabel("Last Average Speed (m/s)")
    ax.set_title(f"Last Average Speed vs Number of Cars")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(f"last_avg_speed.png", dpi=150)
    plt.close(fig)
