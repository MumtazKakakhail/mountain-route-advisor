"""
run_scenarios.py - Evaluation (project requirement 4: Results and Evaluation).

Runs several test scenarios, CHECKS the system behaves correctly, and writes the
results table to reports/results.md (paste it into your documentation).

Run:  python tests/run_scenarios.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from advisor import plan_trip, real_km          # noqa: E402
from graph import straight_line_km              # noqa: E402

SCENARIOS = [
    ("S1 Summer, clear, sedan",          "Islamabad", "Gilgit", {"month": 7,  "weather": "none",     "vehicle": "sedan"}),
    ("S2 Winter, clear, sedan",          "Islamabad", "Gilgit", {"month": 1,  "weather": "none",     "vehicle": "sedan"}),
    ("S3 Summer, moderate rain, sedan",  "Islamabad", "Gilgit", {"month": 7,  "weather": "moderate", "vehicle": "sedan"}),
    ("S4 Summer, moderate rain, 4x4",    "Islamabad", "Gilgit", {"month": 7,  "weather": "moderate", "vehicle": "4x4"}),
    ("S5 Summer, heavy rain, sedan",     "Islamabad", "Gilgit", {"month": 7,  "weather": "heavy",    "vehicle": "sedan"}),
    ("S6 Winter, moderate rain, 4x4 (Skardu)", "Islamabad", "Skardu", {"month": 12, "weather": "moderate", "vehicle": "4x4"}),
]

failures = []


def check(condition, message):
    if not condition:
        failures.append(message)


def main():
    lines = ["# Results", ""]
    summary_rows = []

    for name, start, goal, facts in SCENARIOS:
        plan = plan_trip(start, goal, facts)
        results = plan["results"]
        astar_res, ucs_res = results["A*"], results["Uniform cost"]

        # --- correctness checks -------------------------------------------------
        check(astar_res.path is not None, f"{name}: A* found no route")
        check(abs(astar_res.cost - ucs_res.cost) < 1e-6, f"{name}: A* cost differs from UCS cost (A* should be optimal)")
        closed = {k for k, (level, _) in plan["assessment"].items() if level == "closed"}
        for a, b in zip(astar_res.path, astar_res.path[1:]):
            check(tuple(sorted((a, b))) not in closed, f"{name}: route uses a closed road {a}-{b}")

        route = " > ".join(astar_res.path)
        summary_rows.append((name, route, real_km(plan, astar_res.path), astar_res.cost))

        lines += [f"## {name}", f"{start} to {goal}; facts: {facts}", "",
                  "| Algorithm | Real km | Cost | Nodes expanded | Route |", "|---|---|---|---|---|"]
        for algo, res in results.items():
            if res.path is None:
                lines.append(f"| {algo} | - | - | {res.expanded} | no route |")
            else:
                lines.append(f"| {algo} | {real_km(plan, res.path):.0f} | {res.cost:.0f} | {res.expanded} | {' > '.join(res.path)} |")
        lines.append("")

    # Heuristic admissibility: straight-line distance must never exceed the road distance
    plan = plan_trip("Islamabad", "Gilgit", SCENARIOS[0][3])
    for seg in plan["segments"]:
        check(straight_line_km(plan["cities"], seg.city_a, seg.city_b) <= seg.distance,
              f"Heuristic overestimates on {seg.label()}")

    # Same trip must give different results in different seasons
    check(summary_rows[0][1] != summary_rows[1][1], "S1 and S2 routes should differ (summer vs winter)")
    check(summary_rows[2][1] != summary_rows[3][1], "S3 and S4 routes should differ (sedan vs 4x4 in rain)")

    lines = ["# Results", "", "## Summary (A* recommended route)", "",
             "| Scenario | Route | Real km | Risk-weighted cost |", "|---|---|---|---|"] + \
            [f"| {n} | {r} | {km:.0f} | {c:.0f} |" for n, r, km, c in summary_rows] + [""] + lines[2:]

    out = ROOT / "reports" / "results.md"
    out.write_text("\n".join(lines), encoding="utf-8")

    print("\n".join(lines))
    print("-" * 60)
    if failures:
        print("CHECKS FAILED:")
        for f in failures:
            print("  -", f)
        sys.exit(1)
    print(f"All checks passed. Results saved to {out}")


if __name__ == "__main__":
    main()
