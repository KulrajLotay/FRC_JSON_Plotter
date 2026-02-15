import json
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import CheckButtons


def load_arrays(json_path):
    try:
        with open(json_path, "r") as f:
            data = json.load(f)
    except FileNotFoundError:
        raise FileNotFoundError(f"Shooter map not found: {json_path}")
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON format: {e}")

    # Check for required top-level key
    if "shots" not in data:
        raise KeyError("Missing required key: 'shots'")

    shots = data["shots"]
    
    if len(shots) == 0:
        raise ValueError("No shot data found in JSON file")

    # Extract arrays from the shots list
    dist_list = []
    power_list = []
    hood_list = []

    for i, shot in enumerate(shots):
        # Validate each shot has required fields
        required_fields = ["distance", "power", "hoodAngle", "pose"]
        missing = [field for field in required_fields if field not in shot]
        if missing:
            raise KeyError(f"Shot {i} missing required fields: {missing}")
        
        # Validate pose structure
        if "pose" in shot:
            required_pose_fields = ["x", "y", "rot"]
            missing_pose = [field for field in required_pose_fields if field not in shot["pose"]]
            if missing_pose:
                raise KeyError(f"Shot {i} pose missing required fields: {missing_pose}")
        
        dist_list.append(shot["distance"])
        power_list.append(shot["power"])
        hood_list.append(shot["hoodAngle"])

    dist = np.array(dist_list)
    power = np.array(power_list)
    hood = np.array(hood_list)

    # Sort all arrays by distance
    sorted_indices = np.argsort(dist)
    dist = dist[sorted_indices]
    power = power[sorted_indices]
    hood = hood[sorted_indices]

    return dist, power, hood


def plot_with_toggles(dist, power, hood):
    fig, ax1 = plt.subplots()
    plt.subplots_adjust(left=0.3)

    # Title
    fig.suptitle("Shooter Calibration Map")

    # Power on left y-axis
    color = 'tab:blue'
    ax1.set_xlabel("Distance to Hub (meters)")
    ax1.set_ylabel("Power", color=color)
    power_line, = ax1.plot(dist, power, color=color, label="Power", marker='o')
    ax1.tick_params(axis='y', labelcolor=color)

    # Hood angle on right y-axis
    ax2 = ax1.twinx()
    color = 'tab:orange'
    ax2.set_ylabel("Hood Angle (degrees)", color=color)
    hood_line, = ax2.plot(dist, hood, color=color, label="Hood Angle", marker='s')
    ax2.tick_params(axis='y', labelcolor=color)
    
    ax1.grid(True)

    # Checkbox area
    rax = plt.axes([0.05, 0.4, 0.2, 0.2])
    labels = ["Power", "Hood"]
    visibility = [True, True]

    check = CheckButtons(rax, labels, visibility)

    def toggle(label):
        if label == "Power":
            power_line.set_visible(not power_line.get_visible())
        elif label == "Hood":
            hood_line.set_visible(not hood_line.get_visible())
        plt.draw()

    check.on_clicked(toggle)

    plt.show()


if __name__ == "__main__":
    import sys
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("shooter_map.json")

    dist, power, hood = load_arrays(path)

    plot_with_toggles(dist, power, hood)