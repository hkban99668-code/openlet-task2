"""Summarize round scores, optional log timing and 5W demonstration commands."""
import argparse
import json
import re
from datetime import datetime
from pathlib import Path


def first_window(log):
    pattern = r"^([0-9:, -]+) - .*?Step (\d+): Executing action \[([^\]]+)\]"
    times, lateral = [], []
    for stamp, step, values in re.findall(pattern, log, re.MULTILINE):
        action = list(map(float, values.split()))
        if len(action) != 39 or int(step) != len(times):
            raise ValueError("Expected consecutive 5W commands starting at step 0")
        times.append(datetime.strptime(stamp, "%Y-%m-%d %H:%M:%S,%f"))
        lateral.append(action[-2])
        if len(times) == 21:
            break
    if len(times) != 21:
        raise ValueError("Need steps 0 through 20")
    intervals = [(b - a).total_seconds() for a, b in zip(times, times[1:])]
    integral = sum(v * dt for v, dt in zip(lateral, intervals))
    return f"{sum(intervals):.3f} {sum(lateral[:20])/10:.3f} {integral:.3f}"


def training_reference(root):
    import numpy as np
    import pyarrow.parquet as pq

    info = json.loads((root / "meta/info.json").read_text())
    names = info["features"]["action"]["names"]["action_names"]
    if info["fps"] != 10 or names[-3:] != ["vx", "vy", "vyaw"]:
        raise ValueError("Expected 10 Hz 5W base commands")
    table = pq.read_table(root / "data", columns=["episode_index", "frame_index", "action"])
    episodes = table["episode_index"].to_numpy()
    mask = (episodes < 450) & (table["frame_index"].to_numpy() < 20)
    if not np.array_equal(np.bincount(episodes[mask]), np.full(450, 20)):
        raise ValueError("Incomplete training windows")
    vy = np.array(table["action"].filter(mask).to_pylist())[:, -2]
    totals = np.bincount(episodes[mask], weights=vy) / 10
    print("Training vy integral p10/p50/p90", np.percentile(totals, [10, 50, 90]))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("results", type=Path, nargs="?", default=Path("results/round2"))
    parser.add_argument("--data", type=Path)
    args = parser.parse_args()
    print("group rounds grasp base place penalty_cap score_sum [first20_s vy_10Hz vy_logged]")
    paths = sorted(args.results.glob("*/average.json"))
    if not paths:
        parser.error("No average.json files found")
    for path in paths:
        rounds = json.loads(path.read_text())["rounds"]
        scores = [r["score_values"]["components"] for r in rounds]
        counts = [sum(s[k] > 0 for s in scores) for k in ("grasp", "base_arrivals", "place")]
        log = next(path.parent.glob("*.log"), None)
        timing = first_window(log.read_text()) if log else ""
        print(path.parent.name, len(rounds), *counts, sum(s["time_penalty"] == -20 for s in scores),
              sum(r["score"] for r in rounds), timing)
    if args.data:
        training_reference(args.data)


if __name__ == "__main__":
    main()
