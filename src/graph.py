"""
graph.py - Problem representation (syllabus: "Problem Solving, Problem Representation").

The road map is a GRAPH:
  - each city is a node (a "state" in the state space)
  - each road segment is an edge (an "action" that moves us between states)
  - each edge has a cost (distance, later multiplied by a risk factor)

This file loads the data from the CSV files and builds the graph.
"""
import csv
import math
from dataclasses import dataclass
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


@dataclass
class Segment:
    """One road between two cities, with the attributes the rules look at."""
    city_a: str
    city_b: str
    distance: float
    high_pass: bool
    landslide_prone: bool
    rough_road: bool
    source: str = ""

    @property
    def key(self):
        """Roads are two-way, so (A,B) and (B,A) are the same road."""
        return tuple(sorted((self.city_a, self.city_b)))

    def label(self):
        return f"{self.city_a} - {self.city_b}"


def load_cities(path=None):
    """Returns {city: (latitude, longitude)}. Coordinates are only used for the heuristic."""
    path = path or DATA_DIR / "cities.csv"
    with open(path, newline="", encoding="utf-8") as f:
        return {row["city"]: (float(row["lat"]), float(row["lon"])) for row in csv.DictReader(f)}


def load_segments(path=None):
    """Returns a list of Segment objects read from roads.csv."""
    path = path or DATA_DIR / "roads.csv"
    yes = lambda text: text.strip().lower() == "yes"
    with open(path, newline="", encoding="utf-8") as f:
        return [
            Segment(
                row["city_a"], row["city_b"], float(row["distance_km"]),
                yes(row["high_pass"]), yes(row["landslide_prone"]), yes(row["rough_road"]),
                row.get("source", ""),
            )
            for row in csv.DictReader(f)
        ]


def build_graph(segments, risk_multipliers=None):
    """
    Builds an adjacency dictionary:  {city: [(neighbor, cost), ...]}

    - Without risk_multipliers: cost = plain distance in km.
    - With risk_multipliers ({segment key: multiplier or None}):
        cost = distance * multiplier, and a road whose multiplier is None
        (risk level "closed") is left out of the graph completely.
    """
    graph = {}
    for seg in segments:
        graph.setdefault(seg.city_a, [])
        graph.setdefault(seg.city_b, [])
        multiplier = 1.0
        if risk_multipliers is not None:
            multiplier = risk_multipliers[seg.key]
            if multiplier is None:          # closed road: no edge at all
                continue
        cost = seg.distance * multiplier
        graph[seg.city_a].append((seg.city_b, cost))
        graph[seg.city_b].append((seg.city_a, cost))
    return graph


def straight_line_km(cities, a, b):
    """Haversine (great-circle) distance in km between two cities. Used as the A* heuristic h(n)."""
    (lat1, lon1), (lat2, lon2) = cities[a], cities[b]
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = p2 - p1
    dlambda = math.radians(lon2 - lon1)
    x = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlambda / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(x))
