"""
rules.py - The EXPERT SYSTEM (syllabus: Knowledge Representation, Expert Systems,
Forward Chaining, Backward Chaining).

Knowledge base   = the list of RULES below (IF conditions THEN risk level).
Working memory   = the FACTS about this trip (month, weather, vehicle) plus the
                   attributes of each road segment (high pass, landslide-prone ...).
Inference engine = assess_segment() fires every rule whose conditions are true
                   (forward chaining: facts -> conclusions).
Explanation      = prove() works backwards from a conclusion ("why is this road HIGH risk?")
                   to the rules that support it (backward chaining: goal -> supporting rules).

IMPORTANT: these rules are a PROTOTYPE knowledge base. The thresholds and road flags are
assumptions that must be verified with real sources (see notes/sources.md).
"""
from dataclasses import dataclass
from typing import Callable

# Risk levels from safest to worst. Their order matters: a higher index = worse.
LEVELS = ["low", "medium", "high", "closed"]

# How much each risk level multiplies the cost of a road. "closed" has no multiplier:
# the road is removed from the map. All multipliers are >= 1, which keeps the
# straight-line heuristic admissible in A* (see README).
MULTIPLIER = {"low": 1.0, "medium": 1.5, "high": 2.5, "closed": None}

WINTER_MONTHS = {12, 1, 2, 3}


@dataclass
class Rule:
    name: str
    description: str                              # plain-English text shown in explanations
    condition: Callable[[object, dict], bool]     # (segment, facts) -> True/False
    level: str                                    # the risk level this rule concludes


RULES = [
    Rule("R1", "high mountain pass in winter (Dec-Mar) -> CLOSED",
         lambda seg, f: seg.high_pass and f["month"] in WINTER_MONTHS, "closed"),

    Rule("R2", "high mountain pass with rain/snow and a sedan -> HIGH risk",
         lambda seg, f: seg.high_pass and f["weather"] in ("moderate", "heavy") and f["vehicle"] == "sedan", "high"),

    Rule("R3", "high mountain pass with rain/snow and a 4x4 -> MEDIUM risk",
         lambda seg, f: seg.high_pass and f["weather"] in ("moderate", "heavy") and f["vehicle"] == "4x4", "medium"),

    Rule("R4", "landslide-prone road with heavy rain -> HIGH risk",
         lambda seg, f: seg.landslide_prone and f["weather"] == "heavy", "high"),

    Rule("R5", "landslide-prone road with moderate rain -> MEDIUM risk",
         lambda seg, f: seg.landslide_prone and f["weather"] == "moderate", "medium"),

    Rule("R6", "rough road with a sedan (any weather) -> MEDIUM risk",
         lambda seg, f: seg.rough_road and f["vehicle"] == "sedan", "medium"),
]


def assess_segment(seg, facts):
    """
    FORWARD CHAINING for one road.
    Fires every rule whose condition is true. If several rules fire and disagree,
    we keep the WORST level (conflict resolution: the conservative choice).
    Returns (risk_level, [rules that fired]). If nothing fires the road is "low" risk.
    """
    fired = [rule for rule in RULES if rule.condition(seg, facts)]
    level = "low"
    for rule in fired:
        if LEVELS.index(rule.level) > LEVELS.index(level):
            level = rule.level
    return level, fired


def assess_all(segments, facts):
    """Runs assess_segment on every road. Returns {segment key: (level, fired rules)}."""
    return {seg.key: assess_segment(seg, facts) for seg in segments}


def multipliers_from(assessment):
    """Turns the risk levels into the {segment key: multiplier} dictionary that graph.build_graph needs."""
    return {key: MULTIPLIER[level] for key, (level, _) in assessment.items()}


def prove(seg, goal_level, facts):
    """
    BACKWARD CHAINING for one road.
    Goal: "is this road at risk level X?"  We work backwards: which rules conclude X,
    and are their conditions true? Returns the list of rules that prove the goal
    (empty list = the goal cannot be proven).
    """
    return [r for r in RULES if r.level == goal_level and r.condition(seg, facts)]


def explain(seg, facts, assessment):
    """Plain-English reason for a road's risk level, using backward chaining."""
    level, _ = assessment[seg.key]
    if level == "low":
        return f"{seg.label()}: LOW risk (no rule fired)."
    reasons = prove(seg, level, facts)
    text = "; ".join(f"{r.name}: {r.description}" for r in reasons)
    return f"{seg.label()}: {level.upper()} risk because {text}"
