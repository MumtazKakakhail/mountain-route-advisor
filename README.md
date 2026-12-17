# Risk-Aware Mountain Route Advisor

An AI term project (Artificial Intelligence, BSCS/BSSE) that recommends a **safer route** between
cities in northern Pakistan by combining an **expert system** (rules about seasonal and weather
risk) with **A\* search** (finding the cheapest route once risk is turned into cost).

> Prototype only. Distances are approximate and the risk rules/road flags are assumptions that
> must be verified with real sources (see `notes/sources.md`). It is a decision-support demo,
> not a safety tool.

## Requirements
- Python 3.10 or newer. **No libraries to install** (standard library only).

## Run it
```
python src/advisor.py                                      # asks you questions
python src/advisor.py Islamabad Gilgit --month 7 --weather moderate --vehicle sedan
python src/advisor.py Islamabad Skardu --month 1 --weather heavy --vehicle 4x4
python tests/run_scenarios.py                              # evaluation + writes reports/results.md
```
Weather: `none`, `moderate`, `heavy`. Vehicle: `sedan`, `4x4`. Month: 1-12.
Cities and road connections load from `data/cities.csv` and `data/roads.csv`; the expanded web UI
groups destinations into five regional clusters.

## Run the web UI
```
python src/api.py
```
Open [http://127.0.0.1:8000](http://127.0.0.1:8000) in your browser. The local, standard-library-only
server provides the JSON API and serves the frontend; press Ctrl+C in the terminal to stop it.
The network includes the Chitral–Shandur–Ghizer corridor and expanded Hunza, Khunjerab, Skardu,
Deosai, and Astore destinations. Use **Prefer route via** to request a pass or town, such as Shandur
Pass, when exploring a longer alternative. Added road distances and risk flags are prototype
estimates, not verified travel or safety information. Fairy Meadows is represented by its
road-accessible trailhead; reaching the meadow requires hiking.

## Folder structure
```
mountain-route-advisor/
├── README.md
├── requirements.txt
├── data/
│   ├── cities.csv          city coordinates (used by the A* heuristic)
│   └── roads.csv           road segments: distance + attributes + source note
├── src/
│   ├── api.py              local JSON API and web UI server
│   ├── graph.py            loads data, builds the graph, straight-line heuristic
│   ├── search.py           BFS, DFS, iterative deepening, UCS, best-first, A*
│   ├── rules.py            the expert system: rules, forward + backward chaining
│   └── advisor.py          main program (command line)
├── frontend/
│   ├── index.html          accessible route-planning interface
│   ├── styles.css          responsive Glacier theme
│   └── app.js              plain JavaScript UI and interactive map
├── tests/
│   ├── run_scenarios.py    6 test scenarios + correctness checks
│   └── test_network_api.py expanded destination and waypoint checks
├── reports/
│   ├── results.md          generated results tables
│   ├── DOCUMENTATION_TEMPLATE.md
│   └── VIDEO_SCRIPT_AND_QA.md
└── notes/
    └── sources.md          what to verify, and where
```

## How it works
1. **Facts**: month, weather, vehicle.
2. **Expert system (`rules.py`)**: forward chaining fires every matching rule on every road and gives
   it a risk level: low (x1.0), medium (x1.5), high (x2.5) or closed (road removed).
   If rules disagree, the worst level wins.
3. **Search (`search.py`)**: risk levels become cost multipliers; A\* finds the cheapest route.
   The heuristic is straight-line distance, which never exceeds the road distance and every
   multiplier is at least 1, so the heuristic stays admissible and A\* stays optimal.
4. **Explanation**: backward chaining answers "why is this road risky or closed?" by finding the
   rules that prove that risk level.

Run the focused expanded-network checks with:
```
python -m unittest discover -s tests -p test_network_api.py
```

## Syllabus topics used
Problem representation, BFS, DFS, progressive deepening, uniform cost / branch-and-bound style
search, best-first search, A\* and admissible heuristics, knowledge representation, expert systems,
forward chaining, backward chaining, knowledge acquisition.
