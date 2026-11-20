"""Build tuning / held-out test route sets from data/landmarks.json.

Usage (from the repo root):  python scripts/make_route_sets.py
Writes data/route_sets.json. Running it again with the same seed and
landmarks gives the exact same split.

- Pairs: every unordered pair of landmarks (A, B).
- Length class uses STRAIGHT-LINE distance (not any search result), so no
  algorithm output is used to build the sets.
- Split is done per length class so both sets get short/medium/long routes.
- Do NOT tune anything on the "test" set.
"""
import itertools
import json
import random
from pathlib import Path

import osmnx as ox

SEED = 42
TEST_FRACTION = 1 / 3
SHORT_MAX_M = 350   # < 350 m        -> short
MEDIUM_MAX_M = 600  # 350 m - 600 m  -> medium, >= 600 m -> long

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def length_class(d):
    if d < SHORT_MAX_M:
        return "short"
    if d < MEDIUM_MAX_M:
        return "medium"
    return "long"


def main():
    landmarks = json.loads((DATA_DIR / "landmarks.json").read_text())

    pairs = []
    for a, b in itertools.combinations(sorted(landmarks), 2):
        d = ox.distance.great_circle(
            landmarks[a]["lat"], landmarks[a]["lon"],
            landmarks[b]["lat"], landmarks[b]["lon"],
        )
        pairs.append({"start": a, "end": b,
                      "straight_line_m": round(d, 1), "length_class": length_class(d)})

    rng = random.Random(SEED)
    tuning, test = [], []
    for cls in ["short", "medium", "long"]:
        group = [p for p in pairs if p["length_class"] == cls]
        rng.shuffle(group)
        n_test = max(1, round(len(group) * TEST_FRACTION)) if group else 0
        test += group[:n_test]
        tuning += group[n_test:]

    out = {
        "seed": SEED,
        "test_fraction": TEST_FRACTION,
        "method": "unordered landmark pairs, classed by straight-line distance, "
                  "shuffled per class with random.Random(seed), first round(n*test_fraction) go to test",
        "thresholds_m": {"short": f"< {SHORT_MAX_M}", "medium": f"{SHORT_MAX_M}-{MEDIUM_MAX_M}",
                         "long": f">= {MEDIUM_MAX_M}"},
        "tuning": tuning,
        "test": test,
    }
    path = DATA_DIR / "route_sets.json"
    path.write_text(json.dumps(out, indent=2) + "\n")
    print(f"Wrote {len(tuning)} tuning + {len(test)} test routes to {path}")


if __name__ == "__main__":
    main()
