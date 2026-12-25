"""Asıl testte kullanılmayan yollardan 10 pilot vaka üretir: python pilot.py -> pilot_cases.json"""
import itertools
import json
import random

from generate import MOVES, N_STEPS, NAMES, make_case, solve

# 4 adımlı kuzey ve güney yollarının tamamı asıl testte kullanıldı, bu yüzden pilotta yoklar.
TARGETS = ["east", "west"] + ["northeast", "northwest", "southeast", "southwest"] * 2


def main():
    rng = random.Random(7)
    with open("cases.json", encoding="utf-8") as f:
        used = {tuple(r["direction"] for r in c["relations"]) for c in json.load(f)}
    cases = []
    for i, target in enumerate(TARGETS):
        free = [d for d in itertools.product(MOVES, repeat=N_STEPS)
                if d not in used and solve(d) == target]
        directions = rng.choice(free)
        used.add(directions)
        case = make_case(i + 1, directions, rng.sample(list(NAMES), N_STEPS + 1), rng)
        case["id"] = f"pilot_{i + 1:02d}"
        cases.append(case)
    with open("pilot_cases.json", "w", encoding="utf-8") as f:
        json.dump(cases, f, ensure_ascii=False, indent=2)
    print(len(cases), "pilot vaka yazıldı.")


if __name__ == "__main__":
    main()
