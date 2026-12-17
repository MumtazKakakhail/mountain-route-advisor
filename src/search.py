"""
search.py - The SEARCH ALGORITHMS (syllabus weeks 2-5).

Every function takes:
    graph  : {city: [(neighbor, cost), ...]}   (built in graph.py)
    start, goal : city names
and returns a SearchResult(path, cost, expanded):
    path     : list of cities from start to goal (None if no route exists)
    cost     : total cost of that path in the graph that was searched
    expanded : how many nodes the algorithm expanded (a measure of effort)

Uninformed:  bfs, dfs, iterative_deepening      (ignore costs / use no heuristic)
Cost-based:  ucs                                (finds the cheapest path)
Informed:    best_first, astar                  (use the heuristic h(n))
"""
import heapq
import itertools
from collections import deque, namedtuple

SearchResult = namedtuple("SearchResult", ["path", "cost", "expanded"])


def path_cost(graph, path):
    """Adds up the edge costs along a path."""
    total = 0.0
    for a, b in zip(path, path[1:]):
        total += min(cost for nb, cost in graph[a] if nb == b)
    return total


def _no_route(expanded):
    return SearchResult(None, None, expanded)


# ---------------------------------------------------------------- BFS
def bfs(graph, start, goal):
    """Breadth-First Search: explores level by level using a QUEUE (first in, first out).
    Finds the path with the FEWEST roads, not the cheapest."""
    frontier = deque([[start]])
    visited, expanded = set(), 0
    while frontier:
        path = frontier.popleft()
        node = path[-1]
        if node == goal:
            return SearchResult(path, path_cost(graph, path), expanded)
        if node in visited:
            continue
        visited.add(node)
        expanded += 1
        for neighbor, _ in graph.get(node, []):
            if neighbor not in visited:
                frontier.append(path + [neighbor])
    return _no_route(expanded)


# ---------------------------------------------------------------- DFS
def dfs(graph, start, goal):
    """Depth-First Search: goes as deep as possible first using a STACK (last in, first out).
    Finds A path, not necessarily a short or cheap one."""
    frontier = [[start]]
    visited, expanded = set(), 0
    while frontier:
        path = frontier.pop()
        node = path[-1]
        if node == goal:
            return SearchResult(path, path_cost(graph, path), expanded)
        if node in visited:
            continue
        visited.add(node)
        expanded += 1
        for neighbor, _ in reversed(graph.get(node, [])):
            if neighbor not in visited:
                frontier.append(path + [neighbor])
    return _no_route(expanded)


# ---------------------------------------------------------------- Progressive deepening
def iterative_deepening(graph, start, goal, max_depth=20):
    """Progressive (iterative) deepening: run depth-limited DFS with limit 0, 1, 2 ...
    Combines DFS's small memory use with BFS's 'fewest roads' result."""
    expanded = 0
    for limit in range(max_depth + 1):
        path, expanded = _depth_limited(graph, [start], goal, limit, expanded)
        if path:
            return SearchResult(path, path_cost(graph, path), expanded)
    return _no_route(expanded)


def _depth_limited(graph, path, goal, limit, expanded):
    node = path[-1]
    if node == goal:
        return path, expanded
    if limit == 0:
        return None, expanded
    expanded += 1
    for neighbor, _ in graph.get(node, []):
        if neighbor not in path:                       # avoid loops
            found, expanded = _depth_limited(graph, path + [neighbor], goal, limit - 1, expanded)
            if found:
                return found, expanded
    return None, expanded


# ---------------------------------------------------------------- Priority-queue search
def _priority_search(graph, start, goal, heuristic, use_cost):
    """
    One engine for three algorithms. The frontier is a PRIORITY QUEUE ordered by:
        priority = g(n) + h(n)   (use_cost=True,  heuristic given)  -> A*
        priority = g(n)          (use_cost=True,  h = 0)            -> Uniform Cost Search
        priority = h(n)          (use_cost=False)                   -> Best-First (greedy)
    where g(n) = real cost from the start to n, and h(n) = estimated cost from n to the goal.
    """
    tie_breaker = itertools.count()      # stops heapq from comparing paths when priorities tie
    frontier = [(heuristic(start), next(tie_breaker), 0.0, [start])]
    best_g, expanded = {}, 0
    while frontier:
        _, _, g, path = heapq.heappop(frontier)
        node = path[-1]
        if node == goal:
            return SearchResult(path, g, expanded)
        if node in best_g and (not use_cost or best_g[node] <= g):
            continue                                   # already reached this city more cheaply
        best_g[node] = g
        expanded += 1
        for neighbor, cost in graph.get(node, []):
            g_new = g + cost
            priority = (g_new if use_cost else 0) + heuristic(neighbor)
            heapq.heappush(frontier, (priority, next(tie_breaker), g_new, path + [neighbor]))
    return _no_route(expanded)


def ucs(graph, start, goal):
    """Uniform Cost Search (the cost-ordered, branch-and-bound style search): always expands
    the cheapest path so far. Optimal, but it has no idea where the goal is."""
    return _priority_search(graph, start, goal, lambda n: 0.0, use_cost=True)


def astar(graph, start, goal, heuristic):
    """A* search: priority = g(n) + h(n). Optimal when h never overestimates (admissible),
    and it usually expands fewer nodes than UCS because h points it toward the goal."""
    return _priority_search(graph, start, goal, heuristic, use_cost=True)


def best_first(graph, start, goal, heuristic):
    """Best-First (greedy) search: priority = h(n) only. Fast, but NOT guaranteed optimal."""
    return _priority_search(graph, start, goal, heuristic, use_cost=False)
