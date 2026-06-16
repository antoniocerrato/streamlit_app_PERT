"""Pure graph and CPM algorithms for the didactic PERT/CPM application."""

from __future__ import annotations

import random
import re
from collections import deque
from typing import Dict, List, Sequence, Set, Tuple

import pandas as pd

TOL = 1e-9
DETERMINISTIC_MODE = "Single duration"
PROBABILISTIC_MODE = "Three estimates"


def activity_names(n: int) -> List[str]:
    """Create readable activity names: A...Z, A1...Z1, A2..."""
    names: List[str] = []
    for i in range(n):
        letter = chr(ord("A") + (i % 26))
        suffix = "" if i < 26 else str(i // 26)
        names.append(f"{letter}{suffix}")
    return names


def split_predecessors(value: object) -> Set[str]:
    """Convert a comma/semicolon-separated cell into a clean predecessor set."""
    if value is None:
        return set()
    try:
        if pd.isna(value):
            return set()
    except (TypeError, ValueError):
        pass

    text = str(value).strip()
    if not text or text.lower() in {"none", "nan", "-", "∅", "<na>"}:
        return set()
    return {token.strip() for token in re.split(r"[,;]", text) if token.strip()}


def expected_pert_duration(optimistic: float, most_likely: float, pessimistic: float) -> float:
    """Return the beta-PERT expected activity duration."""
    return (optimistic + 4 * most_likely + pessimistic) / 6


def pert_variance(optimistic: float, pessimistic: float) -> float:
    """Return the classical PERT activity-duration variance."""
    return ((pessimistic - optimistic) / 6) ** 2


def parse_non_negative_number(
    value: object, activity: str, label: str, errors: List[str]
) -> float:
    """Parse a non-negative duration-like value and collect validation errors."""
    try:
        number = float(value)
        if number < 0:
            raise ValueError
        return number
    except (TypeError, ValueError):
        errors.append(f"Activity {activity}: {label} must be a non-negative number.")
        return 0.0


def dataframe_to_project(
    df: pd.DataFrame,
    duration_mode: str = DETERMINISTIC_MODE,
) -> Tuple[List[str], Dict[str, float], Dict[str, Set[str]], List[str], List[str]]:
    """Parse an input table and return project data, errors, and warnings."""
    errors: List[str] = []
    warnings: List[str] = []

    if duration_mode == PROBABILISTIC_MODE:
        duration_columns = {"Optimistic", "Most likely", "Pessimistic"}
    else:
        duration_columns = {"Duration"}

    required = {"Activity", "Predecessors"}.union(duration_columns)
    missing = required.difference(df.columns)
    if missing:
        return [], {}, {}, [f"Missing columns: {', '.join(sorted(missing))}."], []

    work = df.copy()
    work["Activity"] = work["Activity"].fillna("").astype(str).str.strip()
    work = work[work["Activity"] != ""].reset_index(drop=True)

    activities = work["Activity"].tolist()
    if not activities:
        return [], {}, {}, ["The project must contain at least one activity."], warnings

    duplicates = sorted({a for a in activities if activities.count(a) > 1})
    if duplicates:
        errors.append(f"Activity names must be unique. Duplicates: {', '.join(duplicates)}.")

    durations: Dict[str, float] = {}
    predecessors: Dict[str, Set[str]] = {}
    known = set(activities)

    for _, row in work.iterrows():
        activity = row["Activity"]
        if duration_mode == PROBABILISTIC_MODE:
            optimistic = parse_non_negative_number(
                row["Optimistic"], activity, "optimistic duration", errors
            )
            most_likely = parse_non_negative_number(
                row["Most likely"], activity, "most likely duration", errors
            )
            pessimistic = parse_non_negative_number(
                row["Pessimistic"], activity, "pessimistic duration", errors
            )
            if not optimistic <= most_likely <= pessimistic:
                errors.append(
                    f"Activity {activity}: duration estimates must satisfy optimistic <= "
                    "most likely <= pessimistic."
                )
            durations[activity] = expected_pert_duration(
                optimistic, most_likely, pessimistic
            )
        else:
            durations[activity] = parse_non_negative_number(
                row["Duration"], activity, "duration", errors
            )

        pred_set = split_predecessors(row["Predecessors"])
        predecessors[activity] = pred_set

        if activity in pred_set:
            errors.append(f"Activity {activity} cannot be its own predecessor.")

        unknown = sorted(pred_set.difference(known))
        if unknown:
            errors.append(
                f"Activity {activity} refers to unknown predecessor(s): {', '.join(unknown)}."
            )

    if any(duration == 0 for duration in durations.values()):
        warnings.append(
            "At least one activity has zero duration. This is mathematically valid, "
            "although zero-duration values are usually reserved for milestones or dummy nodes."
        )

    return activities, durations, predecessors, errors, warnings


def dataframe_to_pert_variances(df: pd.DataFrame) -> Dict[str, float]:
    """Return PERT variances from a three-estimate activity table."""
    variances: Dict[str, float] = {}
    if not {"Activity", "Optimistic", "Pessimistic"}.issubset(df.columns):
        return variances

    work = df.copy()
    work["Activity"] = work["Activity"].fillna("").astype(str).str.strip()
    work = work[work["Activity"] != ""].reset_index(drop=True)
    for _, row in work.iterrows():
        activity = row["Activity"]
        try:
            optimistic = float(row["Optimistic"])
            pessimistic = float(row["Pessimistic"])
        except (TypeError, ValueError):
            variances[activity] = 0.0
            continue
        variances[activity] = pert_variance(optimistic, pessimistic)
    return variances


def successor_sets(
    activities: Sequence[str], predecessors: Dict[str, Set[str]]
) -> Dict[str, Set[str]]:
    """Construct the successor function S from the predecessor function P."""
    successors = {a: set() for a in activities}
    for activity in activities:
        for pred in predecessors[activity]:
            if pred in successors:
                successors[pred].add(activity)
    return successors


def topological_layers(
    activities: Sequence[str], predecessors: Dict[str, Set[str]]
) -> Tuple[List[List[str]], List[str]]:
    r"""Set-based Kahn algorithm using L_k={a in A\Q_k | P(a) subset Q_k}."""
    processed: Set[str] = set()
    layers: List[List[str]] = []
    activity_order = {a: i for i, a in enumerate(activities)}

    while len(processed) < len(activities):
        layer = [
            a
            for a in activities
            if a not in processed and predecessors[a].issubset(processed)
        ]
        layer.sort(key=activity_order.get)
        if not layer:
            return layers, [a for a in activities if a not in processed]
        layers.append(layer)
        processed.update(layer)

    return layers, []


def transitive_reduction(
    activities: Sequence[str], predecessors: Dict[str, Set[str]]
) -> Dict[str, Set[str]]:
    """Return the unique transitive reduction of a valid DAG."""
    successors = successor_sets(activities, predecessors)
    reduced_successors = {a: set(v) for a, v in successors.items()}

    def reachable(start: str, target: str, ignored_edge: Tuple[str, str]) -> bool:
        queue = deque([start])
        visited = {start}
        while queue:
            node = queue.popleft()
            for nxt in reduced_successors[node]:
                if (node, nxt) == ignored_edge:
                    continue
                if nxt == target:
                    return True
                if nxt not in visited:
                    visited.add(nxt)
                    queue.append(nxt)
        return False

    for u in activities:
        for v in list(reduced_successors[u]):
            if reachable(u, v, (u, v)):
                reduced_successors[u].remove(v)

    reduced_predecessors = {a: set() for a in activities}
    for u in activities:
        for v in reduced_successors[u]:
            reduced_predecessors[v].add(u)
    return reduced_predecessors


def generate_random_project(
    n: int,
    min_duration: int,
    max_duration: int,
    edge_probability: float,
    seed: int,
    ensure_predecessor: bool,
    remove_redundant: bool,
    duration_mode: str = DETERMINISTIC_MODE,
) -> pd.DataFrame:
    """Generate a DAG by allowing arcs only from lower to higher indices."""
    rng = random.Random(seed)
    activities = activity_names(n)
    durations = {a: rng.randint(min_duration, max_duration) for a in activities}
    predecessors: Dict[str, Set[str]] = {a: set() for a in activities}

    for j in range(1, n):
        possible = activities[:j]
        chosen = {p for p in possible if rng.random() < edge_probability}
        if ensure_predecessor and not chosen:
            chosen.add(rng.choice(possible))
        predecessors[activities[j]] = chosen

    if remove_redundant:
        predecessors = transitive_reduction(activities, predecessors)

    data = {
        "Activity": activities,
        "Predecessors": [", ".join(sorted(predecessors[a])) for a in activities],
    }
    if duration_mode == PROBABILISTIC_MODE:
        optimistic_values = []
        most_likely_values = []
        pessimistic_values = []
        spread_limit = max(1, max_duration - min_duration)
        for activity in activities:
            most_likely = durations[activity]
            optimistic = max(
                min_duration, most_likely - rng.randint(0, spread_limit // 2 + 1)
            )
            pessimistic = min(
                max_duration, most_likely + rng.randint(0, spread_limit // 2 + 1)
            )
            optimistic_values.append(optimistic)
            most_likely_values.append(most_likely)
            pessimistic_values.append(pessimistic)
        data.update(
            {
                "Optimistic": optimistic_values,
                "Most likely": most_likely_values,
                "Pessimistic": pessimistic_values,
            }
        )
    else:
        data["Duration"] = [durations[a] for a in activities]

    return pd.DataFrame(data)


def enumerate_critical_paths(
    activities: Sequence[str],
    predecessors: Dict[str, Set[str]],
    successors: Dict[str, Set[str]],
    critical: Dict[str, bool],
    critical_edges: Set[Tuple[str, str]],
    max_paths: int = 200,
) -> List[List[str]]:
    """Enumerate source-to-sink paths in the tight zero-float subgraph."""
    critical_successors = {a: set() for a in activities}
    critical_predecessors = {a: set() for a in activities}
    for u, v in critical_edges:
        critical_successors[u].add(v)
        critical_predecessors[v].add(u)

    starts = [
        a
        for a in activities
        if critical[a] and not critical_predecessors[a] and not predecessors[a]
    ]
    ends = {
        a
        for a in activities
        if critical[a] and not critical_successors[a] and not successors[a]
    }

    paths: List[List[str]] = []

    def dfs(node: str, path: List[str]) -> None:
        if len(paths) >= max_paths:
            return
        if node in ends:
            paths.append(path.copy())
            return
        for nxt in sorted(critical_successors[node]):
            dfs(nxt, path + [nxt])

    for start in starts:
        dfs(start, [start])
    return paths


def calculate_cpm(
    activities: Sequence[str],
    durations: Dict[str, float],
    predecessors: Dict[str, Set[str]],
) -> Tuple[pd.DataFrame, Dict[str, object]]:
    """Calculate ES, EF, LS, LF, floats, and critical paths."""
    layers, cycle_nodes = topological_layers(activities, predecessors)
    if cycle_nodes:
        raise ValueError("The precedence relation contains a directed cycle.")

    topo = [a for layer in layers for a in layer]
    successors = successor_sets(activities, predecessors)

    es: Dict[str, float] = {}
    ef: Dict[str, float] = {}
    for activity in topo:
        es[activity] = max((ef[p] for p in predecessors[activity]), default=0.0)
        ef[activity] = es[activity] + durations[activity]

    final_activities = [a for a in activities if not successors[a]]
    project_duration = max((ef[a] for a in final_activities), default=0.0)

    lf: Dict[str, float] = {}
    ls: Dict[str, float] = {}
    for activity in reversed(topo):
        lf[activity] = min((ls[s] for s in successors[activity]), default=project_duration)
        ls[activity] = lf[activity] - durations[activity]

    total_float = {a: ls[a] - es[a] for a in activities}
    free_float = {
        a: min((es[s] for s in successors[a]), default=project_duration) - ef[a]
        for a in activities
    }
    critical = {a: abs(total_float[a]) <= TOL for a in activities}

    critical_edges = {
        (u, v)
        for u in activities
        for v in successors[u]
        if critical[u] and critical[v] and abs(ef[u] - es[v]) <= TOL
    }

    critical_paths = enumerate_critical_paths(
        activities, predecessors, successors, critical, critical_edges
    )

    layer_index = {a: k for k, layer in enumerate(layers) for a in layer}
    rows = [
        {
            "Activity": activity,
            "Predecessors": ", ".join(sorted(predecessors[activity])) or "∅",
            "Duration": durations[activity],
            "ES": es[activity],
            "EF": ef[activity],
            "LS": ls[activity],
            "LF": lf[activity],
            "Total float": total_float[activity],
            "Free float": free_float[activity],
            "Critical": "Yes" if critical[activity] else "No",
            "Layer": layer_index[activity],
        }
        for activity in topo
    ]

    metadata: Dict[str, object] = {
        "layers": layers,
        "topological_order": topo,
        "successors": successors,
        "initial_activities": [a for a in activities if not predecessors[a]],
        "final_activities": final_activities,
        "project_duration": project_duration,
        "critical": critical,
        "critical_edges": critical_edges,
        "critical_paths": critical_paths,
        "es": es,
        "ef": ef,
        "ls": ls,
        "lf": lf,
        "total_float": total_float,
        "free_float": free_float,
    }
    return pd.DataFrame(rows), metadata


def fmt(value: float) -> str:
    """Display integral values without decimals and other values with two decimals."""
    return str(int(round(value))) if abs(value - round(value)) <= TOL else f"{value:.2f}"
