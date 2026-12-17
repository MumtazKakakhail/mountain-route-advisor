# Results

## Summary (A* recommended route)

| Scenario | Route | Real km | Risk-weighted cost |
|---|---|---|---|
| S1 Summer, clear, sedan | Islamabad > Abbottabad > Mansehra > Naran > Chilas > Gilgit | 525 | 595 |
| S2 Winter, clear, sedan | Islamabad > Abbottabad > Mansehra > Besham > Chilas > Gilgit | 620 | 620 |
| S3 Summer, moderate rain, sedan | Islamabad > Abbottabad > Mansehra > Besham > Chilas > Gilgit | 620 | 735 |
| S4 Summer, moderate rain, 4x4 | Islamabad > Abbottabad > Mansehra > Naran > Chilas > Gilgit | 525 | 655 |
| S5 Summer, heavy rain, sedan | Islamabad > Abbottabad > Mansehra > Naran > Chilas > Gilgit | 525 | 915 |
| S6 Winter, moderate rain, 4x4 (Skardu) | Islamabad > Abbottabad > Mansehra > Besham > Chilas > Gilgit > Skardu | 855 | 1088 |

## S1 Summer, clear, sedan
Islamabad to Gilgit; facts: {'month': 7, 'weather': 'none', 'vehicle': 'sedan'}

| Algorithm | Real km | Cost | Nodes expanded | Route |
|---|---|---|---|---|
| BFS | 620 | 620 | 11 | Islamabad > Abbottabad > Mansehra > Besham > Chilas > Gilgit |
| DFS | 620 | 620 | 6 | Islamabad > Abbottabad > Mansehra > Besham > Chilas > Gilgit |
| Iterative deepening | 620 | 620 | 25 | Islamabad > Abbottabad > Mansehra > Besham > Chilas > Gilgit |
| Uniform cost | 525 | 595 | 12 | Islamabad > Abbottabad > Mansehra > Naran > Chilas > Gilgit |
| Best-first (greedy) | 525 | 595 | 5 | Islamabad > Abbottabad > Mansehra > Naran > Chilas > Gilgit |
| A* | 525 | 595 | 8 | Islamabad > Abbottabad > Mansehra > Naran > Chilas > Gilgit |

## S2 Winter, clear, sedan
Islamabad to Gilgit; facts: {'month': 1, 'weather': 'none', 'vehicle': 'sedan'}

| Algorithm | Real km | Cost | Nodes expanded | Route |
|---|---|---|---|---|
| BFS | 620 | 620 | 11 | Islamabad > Abbottabad > Mansehra > Besham > Chilas > Gilgit |
| DFS | 620 | 620 | 5 | Islamabad > Abbottabad > Mansehra > Besham > Chilas > Gilgit |
| Iterative deepening | 620 | 620 | 25 | Islamabad > Abbottabad > Mansehra > Besham > Chilas > Gilgit |
| Uniform cost | 620 | 620 | 12 | Islamabad > Abbottabad > Mansehra > Besham > Chilas > Gilgit |
| Best-first (greedy) | 620 | 620 | 6 | Islamabad > Abbottabad > Mansehra > Besham > Chilas > Gilgit |
| A* | 620 | 620 | 8 | Islamabad > Abbottabad > Mansehra > Besham > Chilas > Gilgit |

## S3 Summer, moderate rain, sedan
Islamabad to Gilgit; facts: {'month': 7, 'weather': 'moderate', 'vehicle': 'sedan'}

| Algorithm | Real km | Cost | Nodes expanded | Route |
|---|---|---|---|---|
| BFS | 620 | 735 | 11 | Islamabad > Abbottabad > Mansehra > Besham > Chilas > Gilgit |
| DFS | 620 | 735 | 6 | Islamabad > Abbottabad > Mansehra > Besham > Chilas > Gilgit |
| Iterative deepening | 620 | 735 | 25 | Islamabad > Abbottabad > Mansehra > Besham > Chilas > Gilgit |
| Uniform cost | 620 | 735 | 13 | Islamabad > Abbottabad > Mansehra > Besham > Chilas > Gilgit |
| Best-first (greedy) | 525 | 795 | 5 | Islamabad > Abbottabad > Mansehra > Naran > Chilas > Gilgit |
| A* | 620 | 735 | 9 | Islamabad > Abbottabad > Mansehra > Besham > Chilas > Gilgit |

## S4 Summer, moderate rain, 4x4
Islamabad to Gilgit; facts: {'month': 7, 'weather': 'moderate', 'vehicle': '4x4'}

| Algorithm | Real km | Cost | Nodes expanded | Route |
|---|---|---|---|---|
| BFS | 620 | 735 | 11 | Islamabad > Abbottabad > Mansehra > Besham > Chilas > Gilgit |
| DFS | 620 | 735 | 6 | Islamabad > Abbottabad > Mansehra > Besham > Chilas > Gilgit |
| Iterative deepening | 620 | 735 | 25 | Islamabad > Abbottabad > Mansehra > Besham > Chilas > Gilgit |
| Uniform cost | 525 | 655 | 13 | Islamabad > Abbottabad > Mansehra > Naran > Chilas > Gilgit |
| Best-first (greedy) | 525 | 655 | 5 | Islamabad > Abbottabad > Mansehra > Naran > Chilas > Gilgit |
| A* | 525 | 655 | 9 | Islamabad > Abbottabad > Mansehra > Naran > Chilas > Gilgit |

## S5 Summer, heavy rain, sedan
Islamabad to Gilgit; facts: {'month': 7, 'weather': 'heavy', 'vehicle': 'sedan'}

| Algorithm | Real km | Cost | Nodes expanded | Route |
|---|---|---|---|---|
| BFS | 620 | 965 | 11 | Islamabad > Abbottabad > Mansehra > Besham > Chilas > Gilgit |
| DFS | 620 | 965 | 6 | Islamabad > Abbottabad > Mansehra > Besham > Chilas > Gilgit |
| Iterative deepening | 620 | 965 | 25 | Islamabad > Abbottabad > Mansehra > Besham > Chilas > Gilgit |
| Uniform cost | 525 | 915 | 13 | Islamabad > Abbottabad > Mansehra > Naran > Chilas > Gilgit |
| Best-first (greedy) | 525 | 915 | 5 | Islamabad > Abbottabad > Mansehra > Naran > Chilas > Gilgit |
| A* | 525 | 915 | 10 | Islamabad > Abbottabad > Mansehra > Naran > Chilas > Gilgit |

## S6 Winter, moderate rain, 4x4 (Skardu)
Islamabad to Skardu; facts: {'month': 12, 'weather': 'moderate', 'vehicle': '4x4'}

| Algorithm | Real km | Cost | Nodes expanded | Route |
|---|---|---|---|---|
| BFS | 855 | 1088 | 15 | Islamabad > Abbottabad > Mansehra > Besham > Chilas > Gilgit > Skardu |
| DFS | 855 | 1088 | 11 | Islamabad > Abbottabad > Mansehra > Besham > Chilas > Gilgit > Skardu |
| Iterative deepening | 855 | 1088 | 41 | Islamabad > Abbottabad > Mansehra > Besham > Chilas > Gilgit > Skardu |
| Uniform cost | 855 | 1088 | 25 | Islamabad > Abbottabad > Mansehra > Besham > Chilas > Gilgit > Skardu |
| Best-first (greedy) | 855 | 1088 | 8 | Islamabad > Abbottabad > Mansehra > Besham > Chilas > Gilgit > Skardu |
| A* | 855 | 1088 | 22 | Islamabad > Abbottabad > Mansehra > Besham > Chilas > Gilgit > Skardu |
