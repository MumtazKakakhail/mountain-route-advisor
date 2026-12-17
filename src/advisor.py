"""
advisor.py - Main program: Risk-Aware Mountain Route Advisor.

How it works (the whole project in 4 steps):
  1. FACTS      : you give the trip facts (month, weather, vehicle).
  2. EXPERT SYSTEM (rules.py): forward chaining gives every road a risk level
                  (low / medium / high / closed) using the rules.
  3. SEARCH (search.py): risk levels become cost multipliers; closed roads are removed;
                  A* finds the cheapest safe route.
  4. EXPLANATION: backward chaining explains WHY roads are risky or closed.

Run it:
    python src/advisor.py                                   (asks you questions)
    python src/advisor.py Islamabad Gilgit --month 1 --weather none --vehicle sedan
"""
import argparse
import sys

from graph import build_graph, load_cities, load_segments, straight_line_km
from rules import assess_all, explain, multipliers_from
from search import astar, best_first, bfs, dfs, iterative_deepening, path_cost, ucs

WEATHER_CHOICES = ("none", "moderate", "heavy")
VEHICLE_CHOICES = ("sedan", "4x4")


def plan_trip(start, goal, facts):
    """Runs the full pipeline and returns everything needed to print or test the result."""
    cities = load_cities()
    segments = load_segments()
    for city in (start, goal):
        if city not in cities:
            raise ValueError(f"Unknown city '{city}'. Choose from: {', '.join(sorted(cities))}")

    assessment = assess_all(segments, facts)                      # step 2: forward chaining
    risk_graph = build_graph(segments, multipliers_from(assessment))   # closed roads removed
    plain_graph = build_graph(segments)                           # plain distances in km

    def heuristic(city):
        return straight_line_km(cities, city, goal)

    algorithms = {
        "BFS": lambda: bfs(risk_graph, start, goal),
        "DFS": lambda: dfs(risk_graph, start, goal),
        "Iterative deepening": lambda: iterative_deepening(risk_graph, start, goal),
        "Uniform cost": lambda: ucs(risk_graph, start, goal),
        "Best-first (greedy)": lambda: best_first(risk_graph, start, goal, heuristic),
        "A*": lambda: astar(risk_graph, start, goal, heuristic),
    }
    results = {name: run() for name, run in algorithms.items()}   # step 3: search

    return {
        "cities": cities, "segments": segments, "assessment": assessment,
        "risk_graph": risk_graph, "plain_graph": plain_graph,
        "results": results, "facts": facts, "start": start, "goal": goal,
    }


def real_km(plan, path):
    return path_cost(plan["plain_graph"], path)


def print_report(plan):
    start, goal, facts = plan["start"], plan["goal"], plan["facts"]
    assessment, segments = plan["assessment"], plan["segments"]
    best = plan["results"]["A*"]

    print(f"\n=== Trip: {start} -> {goal} | month {facts['month']}, "
          f"weather {facts['weather']}, vehicle {facts['vehicle']} ===")

    # Road risk table
    print("\nRoad risk assessment (expert system, forward chaining):")
    for seg in segments:
        level, fired = assessment[seg.key]
        rules_text = ", ".join(r.name for r in fired) or "-"
        print(f"  {seg.label():<24} {level.upper():<7} rules fired: {rules_text}")

    # Recommended route
    if best.path is None:
        print("\nNo safe route exists with these conditions (every route needs a closed road).")
    else:
        print("\nRecommended route (A*):")
        print("  " + " -> ".join(best.path))
        print(f"  Real distance: {real_km(plan, best.path):.0f} km | "
              f"risk-weighted cost: {best.cost:.0f} | nodes expanded: {best.expanded}")

    # Explanations (backward chaining) for the risky roads
    print("\nWhy are some roads risky or closed? (backward chaining):")
    risky = [s for s in segments if assessment[s.key][0] != "low"]
    if not risky:
        print("  All roads are low risk under these conditions.")
    for seg in risky:
        print("  " + explain(seg, facts, assessment))

    # Algorithm comparison
    print("\nAlgorithm comparison on the same risk-weighted map:")
    print(f"  {'Algorithm':<22}{'Real km':>8}{'Cost':>8}{'Expanded':>10}   Route")
    for name, res in plan["results"].items():
        if res.path is None:
            print(f"  {name:<22}{'-':>8}{'-':>8}{res.expanded:>10}   no route")
        else:
            print(f"  {name:<22}{real_km(plan, res.path):>8.0f}{res.cost:>8.0f}"
                  f"{res.expanded:>10}   {' > '.join(res.path)}")
    print()


def ask(prompt, choices=None, default=None):
    while True:
        text = input(prompt).strip() or (default or "")
        if choices is None or text in choices:
            return text
        print(f"  Please choose one of: {', '.join(choices)}")


def interactive():
    cities = sorted(load_cities())
    print("Risk-Aware Mountain Route Advisor")
    print("Cities:", ", ".join(cities))
    start = ask("Start city: ", cities)
    goal = ask("Destination city: ", cities)
    month = int(ask("Travel month (1-12): ", [str(m) for m in range(1, 13)]))
    weather = ask(f"Weather {WEATHER_CHOICES} [none]: ", WEATHER_CHOICES, "none")
    vehicle = ask(f"Vehicle {VEHICLE_CHOICES} [sedan]: ", VEHICLE_CHOICES, "sedan")
    return start, goal, {"month": month, "weather": weather, "vehicle": vehicle}


def main():
    if len(sys.argv) == 1:
        start, goal, facts = interactive()
    else:
        parser = argparse.ArgumentParser(description="Risk-Aware Mountain Route Advisor")
        parser.add_argument("start")
        parser.add_argument("goal")
        parser.add_argument("--month", type=int, choices=range(1, 13), required=True)
        parser.add_argument("--weather", choices=WEATHER_CHOICES, default="none")
        parser.add_argument("--vehicle", choices=VEHICLE_CHOICES, default="sedan")
        args = parser.parse_args()
        start, goal = args.start, args.goal
        facts = {"month": args.month, "weather": args.weather, "vehicle": args.vehicle}
    try:
        print_report(plan_trip(start, goal, facts))
    except ValueError as error:
        print("Error:", error)


if __name__ == "__main__":
    main()
