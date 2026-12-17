# 5-minute video script and likely questions

The assignment requires: title and problem, AI methodology and justification, implementation and working
demo, results, and mention of the documentation and code. Maximum 5 minutes. Rehearse once, then record
your screen (VS Code terminal) with your voice. Say the names of the group members at the start.

## Script (about 4.5 minutes)

**0:00 - 0:30 | Title and problem**
"Assalam-o-alaikum. We are <names>. Our project is the Risk-Aware Mountain Route Advisor. In northern
Pakistan the shortest road is not always the safest: high passes like Babusar close in winter, some roads
get landslides in heavy rain, and rough roads are risky for a sedan. Normal navigation ignores this. Our
system recommends a route using that knowledge and explains why."

**0:30 - 1:15 | Methodology and why**
"We combined two techniques from our course. First, an expert system: we have no dataset of accidents, but
we do have human knowledge, so we wrote IF-THEN rules. Forward chaining applies them to give every road a risk
level: low, medium, high or closed. Second, A star search: risk becomes a cost multiplier, closed roads are
removed, and A star finds the cheapest route. Its heuristic is straight-line distance, which never overestimates,
so A star stays optimal. We also compare it with BFS, DFS, iterative deepening, uniform cost and best-first search."

**1:15 - 1:45 | Implementation (show the folder in VS Code)**
"The data is in two CSV files. graph.py builds the graph, search.py has the algorithms, rules.py is the expert
system, and advisor.py runs everything."

**1:45 - 3:30 | Live demo (run these in the terminal)**
1. `python src/advisor.py Islamabad Gilgit --month 7 --weather none --vehicle sedan`
   "Summer and clear weather: it goes through Naran and the Babusar road, 525 km."
2. `python src/advisor.py Islamabad Gilgit --month 1 --weather none --vehicle sedan`
   "Same trip in January: the pass is closed by rule R1, so it uses the Karakoram Highway, 620 km."
   Point at the "Why" section: "this is backward chaining explaining the decision."
3. Run July / moderate rain with `--vehicle sedan`, then `--vehicle 4x4`.
   "In rain a sedan is sent the safer long way; a 4x4 can still use the shorter road."

**3:30 - 4:20 | Results**
Open `reports/results.md` or run `python tests/run_scenarios.py`.
"We tested six scenarios and the system changes its route with the season, the weather and the vehicle.
BFS and DFS ignore cost and can return longer routes. Best-first search is fast but not always optimal; in one
scenario it chose a route that cost 795 where A star found 735. A star always matched the optimal cost. On our
small map A star expanded the same number of nodes as uniform cost search, so the heuristic did not save any work
here; we expect the advantage to appear on a larger map."

**4:20 - 4:45 | Limits and wrap-up**
"Limitations: small map, approximate distances, rules partly based on our assumptions, no live data.
The documentation and the code are submitted with this video. Thank you."

## Likely questions (and short answers you can say in your own words)
1. **Why A\* and not Dijkstra/UCS?** A\* uses a heuristic to head toward the goal so it can expand fewer nodes; UCS gives the same optimal cost without any goal knowledge. On our small map there was no difference in nodes expanded (same count in all six scenarios), and we say so honestly.
2. **Is your heuristic admissible?** Yes: straight-line distance is never more than the road distance, and every risk multiplier is at least 1, so h never overestimates the weighted cost. `run_scenarios.py` checks it.
3. **Why an expert system, not machine learning?** We have no labelled incident dataset, but we do have expert-style knowledge, and rules can explain decisions.
4. **Where is forward chaining? Backward chaining?** Forward: `assess_segment()` fires all matching rules from the facts. Backward: `prove()` starts from a risk level and finds the rules that support it, used for explanations.
5. **What if two rules conflict?** We keep the worst risk level (conservative).
6. **What is the difference between BFS, DFS, UCS?** BFS: queue, fewest roads. DFS: stack, any path. UCS: priority queue by cost, cheapest path.
7. **Where does the data come from, and is it correct?** Distances are approximate, from maps; some road flags are assumptions (listed in `notes/sources.md`). Be honest about this.
8. **How would you improve it?** More cities, live weather data, fuzzy risk, genetic algorithm for multi-stop trips, learning risk from real incident data.
9. **What is progressive deepening?** Repeated depth-limited DFS with limits 0, 1, 2, ...; it finds the shallowest solution with small memory.
10. **Why is best-first not optimal?** It only looks at the estimate to the goal and ignores the cost already paid.

## Recording tips (free)
- Windows: Win+G (Xbox Game Bar) records your screen, or use OBS Studio (free). Phone recording of the screen also works.
- Keep the terminal font large. Practise the demo commands once so they don't fail on camera.
- Check the length is 5:00 or less before uploading to the LMS.
