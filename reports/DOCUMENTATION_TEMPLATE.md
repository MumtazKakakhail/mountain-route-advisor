# Risk-Aware Mountain Route Advisor
**An Expert System with A\* Search for Safer Travel in Northern Pakistan**

**Course:** Artificial Intelligence (BSCS/BSSE) - Term Project (Assignment #03)
**Group members:** <Name 1 (Roll no.)>, <Name 2 (Roll no.)>   <- REQUIRED by the assignment; write your own names
**Date:** <submission date>

---

## 1. Problem identification
Navigation tools usually pick the shortest or fastest route. In mountain regions such as Gilgit-Baltistan
the safest route depends on the season, the weather and the vehicle: high passes close in winter, some
roads are prone to landslides in heavy rain, and rough roads are risky for sedans. Travellers often rely on
word of mouth. This project builds a small AI system that chooses a route using that kind of knowledge and
explains its choice.

## 2. Methodology and justification
- **Expert system (rule-based, knowledge representation):** there is no labelled dataset of road
  incidents, but there is human knowledge about seasonal and weather risk. Rules capture that knowledge, and,
  unlike a black-box model, can explain every decision.
- **Forward chaining:** facts (month, weather, vehicle, road attributes) -> rules fire -> each road gets a risk level.
- **A\* search:** once risk becomes a cost multiplier, finding the best route is a shortest-path problem.
  A\* is optimal when its heuristic is admissible and expands fewer nodes than blind search.
- **Backward chaining:** to explain why a road is risky, we start from the conclusion and find the rules that support it.
- **Baselines for comparison:** BFS, DFS, iterative deepening, uniform cost search, best-first search.

## 3. Design and implementation
**Problem representation.** Nodes = 11 cities; edges = 12 road segments with distance and attributes
(high pass, landslide-prone, rough road). Data is in `data/roads.csv` and `data/cities.csv`.

**Rule base (`src/rules.py`).**
| Rule | Condition | Conclusion |
|---|---|---|
| R1 | high pass and month in Dec-Mar | closed |
| R2 | high pass, moderate/heavy rain, sedan | high |
| R3 | high pass, moderate/heavy rain, 4x4 | medium |
| R4 | landslide-prone, heavy rain | high |
| R5 | landslide-prone, moderate rain | medium |
| R6 | rough road, sedan | medium |

If several rules fire, the highest risk is kept (conservative conflict resolution).
Multipliers: low x1.0, medium x1.5, high x2.5, closed = road removed.

**Search (`src/search.py`).** Edge cost = distance x multiplier. Heuristic h(n) = straight-line distance to the
goal. It never exceeds the road distance and all multipliers are >= 1, so h is admissible (the test script checks this).

**Program flow (`src/advisor.py`).** Input facts -> forward chaining -> risk-weighted graph -> A\* ->
route + explanations + algorithm comparison.

## 4. Results and evaluation
Paste the tables from `reports/results.md` here (run `python tests/run_scenarios.py` first).

Key findings from the test scenarios (check them against your own generated results.md):
- Same trip, different conditions, different route: summer/clear -> Naran-Babusar route (525 km);
  winter -> Karakoram Highway via Besham (620 km), because the pass is closed.
- Vehicle matters: in moderate rain a sedan is routed via Besham (620 km, cost 735) while a 4x4 uses the shorter
  Babusar road (525 km, cost 655).
- BFS/DFS/iterative deepening ignore cost; in clear summer they return the 620 km route while UCS and A\* return the
  525 km route.
- Best-first search is fastest (fewest nodes) but not optimal: in scenario S3 it picks a route with
  cost 795 while A\* finds cost 735.
- A\* always matched uniform-cost search's route cost (optimality check passed). In our six scenarios it expanded the
  same number of nodes as UCS (e.g. 8 vs 8 in S1-S5, 10 vs 10 in S6). On a map this small the heuristic saves nothing;
  its advantage would only appear on a larger map. We report this honestly instead of claiming A\* is faster here.

## 5. Limitations
- Small map; distances approximate; some rules and road flags are assumptions and not independently verified.
- Seasonal rules are static; there is no live weather or road-closure data.
- No large user study; validation is by scenarios and (optionally) a small number of traveller opinions.
- It is a prototype decision-support tool, not a safety guarantee.

## 6. Future work
Larger map; real weather feed; fuzzy risk levels (handling uncertainty); genetic algorithm for multi-stop trips;
machine-learned risk from real incident data; mobile or web interface.

## 7. Conclusion
Combining rules and search gives routes that are not simply the shortest, and the system can explain why.

## Appendix: how to run
See `README.md`. Code files: `src/graph.py`, `src/search.py`, `src/rules.py`, `src/advisor.py`, `tests/run_scenarios.py`.
