from __future__ import annotations

from datetime import date, timedelta
import html
import math
import re
from pathlib import Path
from typing import Dict, List, Sequence, Set, Tuple

import pandas as pd
import streamlit as st

from pert_core import (
    DETERMINISTIC_MODE,
    PROBABILISTIC_MODE,
    TOL,
    calculate_cpm,
    dataframe_to_pert_variances,
    dataframe_to_project,
    expected_pert_duration,
    fmt,
    generate_random_project,
    topological_layers,
)

APP_DIR = Path(__file__).resolve().parent


def dot_id(name: str) -> str:
    return '"' + name.replace("\\", "\\\\").replace('"', '\\"') + '"'


def tex_name(name: str) -> str:
    """Escape an activity name for simple use inside a LaTeX subscript."""
    escaped = (
        name.replace("\\", r"\backslash ")
        .replace("_", r"\_")
        .replace("&", r"\&")
        .replace("%", r"\%")
        .replace("#", r"\#")
        .replace("$", r"\$")
        .replace("{", r"\{")
        .replace("}", r"\}")
    )
    return rf"\text{{{escaped}}}"


def latex_set(items: Sequence[str]) -> str:
    """Build a display-safe LaTeX set from already escaped items."""
    return r"\left\{" + ", ".join(items) + r"\right\}"


def strip_inline_math(text: str) -> str:
    text = text.strip()
    if text.startswith(r"\(") and text.endswith(r"\)"):
        return text[2:-2].strip()
    return text


def split_markdown_table_row(row: str) -> List[str]:
    return [cell.strip() for cell in row.strip().strip("|").split("|")]


def render_glossary_table(table: str) -> None:
    rows = [
        split_markdown_table_row(line)
        for line in table.splitlines()
        if line.startswith("|") and not set(line.replace("|", "").strip()) <= {"-"}
    ]
    if len(rows) < 2:
        st.markdown(table)
        return

    header = rows[0]
    h1, h2, h3 = st.columns([1.2, 1.7, 2.2])
    h1.markdown(f"**{header[0]}**")
    h2.markdown(f"**{header[1]}**")
    h3.markdown(f"**{header[2]}**")

    for symbol, reading, meaning in rows[1:]:
        c1, c2, c3 = st.columns([1.2, 1.7, 2.2])
        c1.latex(strip_inline_math(symbol))
        c2.markdown(reading)
        c3.markdown(meaning)


def render_markdown_text(markdown: str) -> None:
    glossary = re.compile(
        r"(## 25\. Glosario[^\n]*\n\n)(\|[^\n]*\|\n\|[-| ]+\|\n(?:\|.*\|\n?)+)",
        re.MULTILINE,
    )
    position = 0

    for match in glossary.finditer(markdown):
        before = markdown[position : match.start()]
        if before.strip():
            st.markdown(before)

        st.markdown(match.group(1))
        render_glossary_table(match.group(2))
        position = match.end()

    rest = markdown[position:]
    if rest.strip():
        st.markdown(rest)


def render_markdown_with_display_math(markdown: str) -> None:
    r"""Render Markdown and send display math blocks through st.latex."""
    display_math = re.compile(
        r"(?<!\\)(?:\\\[(.*?)(?<!\\)\\\]|\$\$(.*?)(?<!\\)\$\$)",
        re.DOTALL,
    )
    position = 0

    for match in display_math.finditer(markdown):
        text = markdown[position : match.start()]
        if text.strip():
            render_markdown_text(text)

        latex_block = match.group(1) if match.group(1) is not None else match.group(2)
        st.latex(latex_block.strip())
        position = match.end()

    rest = markdown[position:]
    if rest.strip():
        render_markdown_text(rest)


def build_dot(
    activities: Sequence[str],
    durations: Dict[str, float],
    predecessors: Dict[str, Set[str]],
    metadata: Dict[str, object],
) -> str:
    es = metadata["es"]
    ef = metadata["ef"]
    ls = metadata["ls"]
    lf = metadata["lf"]
    total_float = metadata["total_float"]
    critical = metadata["critical"]
    critical_edges = metadata["critical_edges"]
    layers = metadata["layers"]

    lines = [
        "digraph PERT {",
        '  graph [rankdir="LR", bgcolor="transparent", pad="0.2", nodesep="0.45", ranksep="0.75", splines="spline"];',
        '  node [shape="plain", fontname="Arial"];',
        '  edge [fontname="Arial", arrowsize="0.75", penwidth="1.6"];',
    ]

    for activity in activities:
        is_critical = bool(critical[activity])
        bg = "#FDECEC" if is_critical else "#EEF5FF"
        border = "#C62828" if is_critical else "#355C8A"
        name = html.escape(activity)
        label = f'''<
<TABLE BORDER="0" CELLBORDER="1" CELLSPACING="0" CELLPADDING="5" COLOR="{border}" BGCOLOR="{bg}">
  <TR><TD COLSPAN="2"><B>{name}</B></TD><TD><B>d={fmt(durations[activity])}</B></TD></TR>
  <TR><TD>ES<BR/><B>{fmt(es[activity])}</B></TD><TD>EF<BR/><B>{fmt(ef[activity])}</B></TD><TD ROWSPAN="2">TF<BR/><B>{fmt(total_float[activity])}</B></TD></TR>
  <TR><TD>LS<BR/><B>{fmt(ls[activity])}</B></TD><TD>LF<BR/><B>{fmt(lf[activity])}</B></TD></TR>
</TABLE>>'''
        lines.append(f"  {dot_id(activity)} [label={label}];")

    for activity in activities:
        for pred in sorted(predecessors[activity]):
            if (pred, activity) in critical_edges:
                lines.append(
                    f'  {dot_id(pred)} -> {dot_id(activity)} [color="#C62828", penwidth="3.2"];'
                )
            else:
                lines.append(f'  {dot_id(pred)} -> {dot_id(activity)} [color="#6B7280"];')

    for layer in layers:
        lines.append("  { rank=same; " + "; ".join(dot_id(a) for a in layer) + "; }")

    lines.append("}")
    return "\n".join(lines)


def build_svg(
    activities: Sequence[str],
    durations: Dict[str, float],
    predecessors: Dict[str, Set[str]],
    metadata: Dict[str, object],
) -> str:
    es = metadata["es"]
    ef = metadata["ef"]
    ls = metadata["ls"]
    lf = metadata["lf"]
    total_float = metadata["total_float"]
    critical = metadata["critical"]
    critical_edges = metadata["critical_edges"]
    layers = metadata["layers"]

    node_w = 190
    node_h = 118
    x_gap = 95
    y_gap = 48
    margin = 36
    layer_sizes = [len(layer) for layer in layers]
    width = max(360, margin * 2 + len(layers) * node_w + max(0, len(layers) - 1) * x_gap)
    height = max(260, margin * 2 + max(layer_sizes, default=1) * node_h + max(0, max(layer_sizes, default=1) - 1) * y_gap)

    positions: Dict[str, Tuple[float, float]] = {}
    for layer_index, layer in enumerate(layers):
        column_h = len(layer) * node_h + max(0, len(layer) - 1) * y_gap
        y0 = (height - column_h) / 2
        x = margin + layer_index * (node_w + x_gap)
        for row_index, activity in enumerate(layer):
            positions[activity] = (x, y0 + row_index * (node_h + y_gap))

    svg: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        "<defs>",
        '<marker id="arrow-gray" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="#6B7280"/></marker>',
        '<marker id="arrow-red" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="#C62828"/></marker>',
        "</defs>",
        '<rect width="100%" height="100%" fill="#ffffff"/>',
    ]

    for activity in activities:
        x2, y2 = positions[activity]
        for pred in sorted(predecessors[activity]):
            x1, y1 = positions[pred]
            color = "#C62828" if (pred, activity) in critical_edges else "#6B7280"
            marker = "arrow-red" if (pred, activity) in critical_edges else "arrow-gray"
            stroke_width = 3.0 if (pred, activity) in critical_edges else 1.8
            start_x = x1 + node_w
            start_y = y1 + node_h / 2
            end_x = x2
            end_y = y2 + node_h / 2
            mid_x = (start_x + end_x) / 2
            path = f"M {start_x:.1f} {start_y:.1f} C {mid_x:.1f} {start_y:.1f}, {mid_x:.1f} {end_y:.1f}, {end_x:.1f} {end_y:.1f}"
            svg.append(
                f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{stroke_width}" marker-end="url(#{marker})"/>'
            )

    for activity in activities:
        x, y = positions[activity]
        is_critical = bool(critical[activity])
        fill = "#FDECEC" if is_critical else "#EEF5FF"
        stroke = "#C62828" if is_critical else "#355C8A"
        name = html.escape(activity)
        svg.extend(
            [
                f'<rect x="{x}" y="{y}" width="{node_w}" height="{node_h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="2"/>',
                f'<line x1="{x}" y1="{y + 34}" x2="{x + node_w}" y2="{y + 34}" stroke="{stroke}" stroke-width="1"/>',
                f'<line x1="{x + node_w / 2}" y1="{y + 34}" x2="{x + node_w / 2}" y2="{y + node_h}" stroke="{stroke}" stroke-width="1"/>',
                f'<text x="{x + node_w / 2}" y="{y + 23}" text-anchor="middle" font-family="Arial" font-size="14" font-weight="700">{name} · d={fmt(durations[activity])}</text>',
                f'<text x="{x + 16}" y="{y + 57}" font-family="Arial" font-size="12">ES <tspan font-weight="700">{fmt(es[activity])}</tspan></text>',
                f'<text x="{x + node_w / 2 + 16}" y="{y + 57}" font-family="Arial" font-size="12">EF <tspan font-weight="700">{fmt(ef[activity])}</tspan></text>',
                f'<text x="{x + 16}" y="{y + 82}" font-family="Arial" font-size="12">LS <tspan font-weight="700">{fmt(ls[activity])}</tspan></text>',
                f'<text x="{x + node_w / 2 + 16}" y="{y + 82}" font-family="Arial" font-size="12">LF <tspan font-weight="700">{fmt(lf[activity])}</tspan></text>',
                f'<text x="{x + node_w / 2}" y="{y + 106}" text-anchor="middle" font-family="Arial" font-size="12">TF <tspan font-weight="700">{fmt(total_float[activity])}</tspan></text>',
            ]
        )

    svg.append("</svg>")
    return "\n".join(svg)


def explain_activity(
    activity: str,
    durations: Dict[str, float],
    predecessors: Dict[str, Set[str]],
    metadata: Dict[str, object],
    duration_label: str = "Duration",
) -> None:
    successors = metadata["successors"]
    es = metadata["es"]
    ef = metadata["ef"]
    ls = metadata["ls"]
    lf = metadata["lf"]
    total_float = metadata["total_float"]
    a_tex = tex_name(activity)

    st.subheader(f"Calculation for activity {activity}")
    st.markdown(f"**{duration_label}:** `{fmt(durations[activity])}`")

    pred = sorted(predecessors[activity])
    if pred:
        pred_terms = [rf"EF_{{{tex_name(p)}}}" for p in pred]
        st.latex(
            rf"ES_{{{a_tex}}}=\max {latex_set(pred_terms)}={fmt(es[activity])}"
        )
        st.caption(
            "Predecessor finish times: "
            + ", ".join(f"EF({p}) = {fmt(ef[p])}" for p in pred)
            + "."
        )
    else:
        st.latex(rf"ES_{{{a_tex}}}=0")
        st.caption("This activity has no predecessors, so it may start at project time zero.")

    st.latex(
        rf"EF_{{{a_tex}}}=ES_{{{a_tex}}}+d_{{{a_tex}}}"
        rf"={fmt(es[activity])}+{fmt(durations[activity])}={fmt(ef[activity])}"
    )

    succ = sorted(successors[activity])
    if succ:
        succ_terms = [rf"LS_{{{tex_name(s)}}}" for s in succ]
        st.latex(
            rf"LF_{{{a_tex}}}=\min {latex_set(succ_terms)}={fmt(lf[activity])}"
        )
        st.caption(
            "Successor late-start limits: "
            + ", ".join(f"LS({s}) = {fmt(ls[s])}" for s in succ)
            + "."
        )
    else:
        st.latex(rf"LF_{{{a_tex}}}=T={fmt(lf[activity])}")
        st.caption("This is a final activity, so its late finish equals the project duration.")

    st.latex(
        rf"LS_{{{a_tex}}}=LF_{{{a_tex}}}-d_{{{a_tex}}}"
        rf"={fmt(lf[activity])}-{fmt(durations[activity])}={fmt(ls[activity])}"
    )
    st.latex(
        rf"TF_{{{a_tex}}}=LS_{{{a_tex}}}-ES_{{{a_tex}}}={fmt(total_float[activity])}"
    )

    if abs(total_float[activity]) <= TOL:
        st.error("This activity is critical because its total float is zero.")
    else:
        st.info(
            f"This activity is not critical. It can be delayed by up to "
            f"{fmt(total_float[activity])} time units without delaying the project."
        )


def display_theory() -> None:
    theory_file = APP_DIR / "TEORIA_PERT_CPM_DETALLADA.md"
    if not theory_file.exists():
        theory_file = APP_DIR / "THEORY.md"

    if theory_file.exists():
        render_markdown_with_display_math(theory_file.read_text(encoding="utf-8"))
    else:
        st.warning("No theory Markdown file was found.")


def as_float(value: object, default: float = 0.0) -> float:
    try:
        if pd.isna(value):
            return default
    except (TypeError, ValueError):
        pass
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def normalize_duration_columns(df: pd.DataFrame, duration_mode: str) -> pd.DataFrame:
    """Keep the editable table shape aligned with the selected duration model."""
    work = df.copy()
    if "Activity" not in work.columns:
        work["Activity"] = []
    if "Predecessors" not in work.columns:
        work["Predecessors"] = ""

    if duration_mode == PROBABILISTIC_MODE:
        if not {"Optimistic", "Most likely", "Pessimistic"}.issubset(work.columns):
            base = work["Duration"] if "Duration" in work.columns else [1.0] * len(work)
            values = [as_float(value, 1.0) for value in base]
            work["Optimistic"] = values
            work["Most likely"] = values
            work["Pessimistic"] = values
        return work[["Activity", "Optimistic", "Most likely", "Pessimistic", "Predecessors"]]

    if "Duration" not in work.columns:
        durations = []
        for _, row in work.iterrows():
            durations.append(
                expected_pert_duration(
                    as_float(row.get("Optimistic"), 1.0),
                    as_float(row.get("Most likely"), 1.0),
                    as_float(row.get("Pessimistic"), 1.0),
                )
            )
        work["Duration"] = durations
    return work[["Activity", "Duration", "Predecessors"]]


def normal_cdf(value: float, mean: float, std_dev: float) -> float:
    if std_dev <= TOL:
        return 1.0 if value >= mean else 0.0
    z = (value - mean) / std_dev
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def normal_pdf(value: float, mean: float, std_dev: float) -> float:
    if std_dev <= TOL:
        return 0.0
    z = (value - mean) / std_dev
    return math.exp(-0.5 * z * z) / (std_dev * math.sqrt(2 * math.pi))


def probability_distribution_data(
    mean: float, std_dev: float, target: float
) -> pd.DataFrame:
    """Build a normal-density table split at the target completion time."""
    if std_dev <= TOL:
        return pd.DataFrame()

    lower = max(0.0, min(mean - 4 * std_dev, target - 2 * std_dev))
    upper = max(mean + 4 * std_dev, target + 2 * std_dev)
    if upper <= lower:
        upper = lower + 1.0

    points = 160
    step = (upper - lower) / (points - 1)
    times = [lower + i * step for i in range(points)]
    if lower < target < upper:
        times.append(target)
        times.sort()

    rows = []
    for time in times:
        density = normal_pdf(time, mean, std_dev)
        rows.append(
            {
                "Time": time,
                "Finish by target": density if time <= target else 0.0,
                "After target": density if time > target else 0.0,
            }
        )
    return pd.DataFrame(rows)


st.set_page_config(
    page_title="Didactic PERT / CPM — Activity on Node",
    page_icon="🕸️",
    layout="wide",
)

st.title("Didactic PERT / CPM analysis")
st.caption(
    "Activity-on-node network construction, validation, forward and backward passes, "
    "floats, and critical-path identification."
)

with st.sidebar:
    st.header("Duration model")
    duration_mode = st.radio(
        "Duration input",
        [DETERMINISTIC_MODE, PROBABILISTIC_MODE],
        help=(
            "Use one known duration, or three PERT estimates: optimistic, most likely, "
            "and pessimistic."
        ),
    )
    if "duration_mode" not in st.session_state:
        st.session_state.duration_mode = duration_mode
    elif st.session_state.duration_mode != duration_mode and "project_df" in st.session_state:
        st.session_state.project_df = normalize_duration_columns(
            st.session_state.project_df, duration_mode
        )
        st.session_state.duration_mode = duration_mode

    st.divider()
    st.header("Random project generator")
    n = st.slider("Number of activities", min_value=4, max_value=25, value=9)
    min_duration = st.number_input("Minimum duration", min_value=1, max_value=50, value=1)
    max_duration = st.number_input("Maximum duration", min_value=1, max_value=100, value=12)
    edge_probability = st.slider(
        "Precedence density", min_value=0.05, max_value=0.80, value=0.25, step=0.05
    )
    seed = st.number_input("Random seed", min_value=0, max_value=999999, value=42)
    ensure_predecessor = st.checkbox(
        "Avoid isolated later activities",
        value=True,
        help="Every activity after the first receives at least one predecessor.",
    )
    remove_redundant = st.checkbox(
        "Remove redundant precedence arcs",
        value=True,
        help="Applies the transitive reduction so the input contains direct predecessors only.",
    )
    generate = st.button("Generate random project", type="primary", use_container_width=True)

    st.divider()
    st.markdown("**Node notation**")
    st.markdown(
        "`d`: duration  \n"
        "`ES`: early start  \n"
        "`EF`: early finish  \n"
        "`LS`: late start  \n"
        "`LF`: late finish  \n"
        "`TF`: total float"
    )

if "project_df" not in st.session_state or generate:
    if min_duration > max_duration:
        min_duration, max_duration = max_duration, min_duration
    st.session_state.project_df = generate_random_project(
        n=int(n),
        min_duration=int(min_duration),
        max_duration=int(max_duration),
        edge_probability=float(edge_probability),
        seed=int(seed),
        ensure_predecessor=ensure_predecessor,
        remove_redundant=remove_redundant,
        duration_mode=duration_mode,
    )
    st.session_state.project_df = normalize_duration_columns(
        st.session_state.project_df, duration_mode
    )
    st.session_state.duration_mode = duration_mode
else:
    st.session_state.project_df = normalize_duration_columns(
        st.session_state.project_df, duration_mode
    )

input_tab, network_tab, calculations_tab, theory_tab = st.tabs(
    [
        "1 · Input and validation",
        "2 · Network and critical path",
        "3 · Calculations",
        "4 · Theory",
    ]
)

with input_tab:
    st.header("Project activity list")
    if duration_mode == PROBABILISTIC_MODE:
        st.markdown(
            "Enter one activity per row with PERT duration estimates. In **Predecessors**, "
            "use comma-separated activity names."
        )
        column_config = {
            "Activity": st.column_config.TextColumn(
                "Activity", help="Unique activity identifier, for example A or Excavation."
            ),
            "Optimistic": st.column_config.NumberColumn(
                "Optimistic", min_value=0.0, step=1.0, format="%.2f"
            ),
            "Most likely": st.column_config.NumberColumn(
                "Most likely", min_value=0.0, step=1.0, format="%.2f"
            ),
            "Pessimistic": st.column_config.NumberColumn(
                "Pessimistic", min_value=0.0, step=1.0, format="%.2f"
            ),
            "Predecessors": st.column_config.TextColumn(
                "Predecessors", help="Comma-separated direct predecessors, for example A, C."
            ),
        }
    else:
        st.markdown(
            "Enter one activity per row. In **Predecessors**, use comma-separated activity names. "
            "An empty predecessor set means that the activity can start at time zero."
        )
        column_config = {
            "Activity": st.column_config.TextColumn(
                "Activity", help="Unique activity identifier, for example A or Excavation."
            ),
            "Duration": st.column_config.NumberColumn(
                "Duration", min_value=0.0, step=1.0, format="%.2f"
            ),
            "Predecessors": st.column_config.TextColumn(
                "Predecessors", help="Comma-separated direct predecessors, for example A, C."
            ),
        }

    edited_df = st.data_editor(
        st.session_state.project_df,
        num_rows="dynamic",
        use_container_width=True,
        hide_index=True,
        column_config=column_config,
        key=f"activity_editor_{duration_mode}",
    )
    st.session_state.project_df = edited_df

    activities, durations, predecessors, errors, warnings = dataframe_to_project(
        edited_df, duration_mode
    )
    for warning in warnings:
        st.warning(warning)
    for error in errors:
        st.error(error)

    if not errors:
        layers, cycle_nodes = topological_layers(activities, predecessors)
        if cycle_nodes:
            st.error(
                "The graph contains a directed cycle. The unresolved activities are: "
                + ", ".join(cycle_nodes)
                + "."
            )
        else:
            st.success("The input is valid and defines a directed acyclic graph (DAG).")
            st.markdown("**Topological layers:**")
            st.code("  →  ".join("{" + ", ".join(layer) + "}" for layer in layers))
            st.caption(
                "All predecessors of an activity appear in an earlier layer. These layers are "
                "logical levels, not project times."
            )

    st.download_button(
        "Download current input as CSV",
        data=edited_df.to_csv(index=False).encode("utf-8"),
        file_name="pert_project_input.csv",
        mime="text/csv",
    )

valid_project = False
results_df: pd.DataFrame | None = None
metadata: Dict[str, object] | None = None
activity_variances: Dict[str, float] = {}
critical_path_variances: List[float] = []
activities, durations, predecessors, errors, warnings = dataframe_to_project(
    st.session_state.project_df, duration_mode
)
if not errors:
    _, cycle_nodes = topological_layers(activities, predecessors)
    valid_project = not cycle_nodes
if valid_project:
    results_df, metadata = calculate_cpm(activities, durations, predecessors)
    if duration_mode == PROBABILISTIC_MODE:
        activity_variances = dataframe_to_pert_variances(st.session_state.project_df)
        critical_path_variances = [
            sum(activity_variances.get(activity, 0.0) for activity in path)
            for path in metadata["critical_paths"]
        ]
        estimate_columns = ["Activity", "Optimistic", "Most likely", "Pessimistic"]
        estimates = st.session_state.project_df[estimate_columns].set_index("Activity")
        results_df.insert(
            2, "Optimistic", results_df["Activity"].map(estimates["Optimistic"])
        )
        results_df.insert(
            3, "Most likely", results_df["Activity"].map(estimates["Most likely"])
        )
        results_df.insert(
            4, "Pessimistic", results_df["Activity"].map(estimates["Pessimistic"])
        )
        results_df = results_df.rename(columns={"Duration": "Expected duration"})
        results_df["Variance"] = results_df["Activity"].map(activity_variances)

with network_tab:
    if not valid_project or results_df is None or metadata is None:
        st.warning("Correct the input errors in the first tab before building the network.")
    else:
        if duration_mode == PROBABILISTIC_MODE:
            c1, c2, c3, c4, c5 = st.columns(5)
            project_variance = max(critical_path_variances, default=0.0)
            c1.metric("Expected duration", fmt(float(metadata["project_duration"])))
            c2.metric("Std. deviation", fmt(math.sqrt(project_variance)))
            c3.metric("Activities", len(activities))
            c4.metric("Critical activities", sum(bool(v) for v in metadata["critical"].values()))
            c5.metric("Critical paths found", len(metadata["critical_paths"]))
        else:
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Project duration", fmt(float(metadata["project_duration"])))
            c2.metric("Activities", len(activities))
            c3.metric("Critical activities", sum(bool(v) for v in metadata["critical"].values()))
            c4.metric("Critical paths found", len(metadata["critical_paths"]))

        st.subheader("Activity-on-node network")
        dot_graph = build_dot(activities, durations, predecessors, metadata)
        svg_graph = build_svg(activities, durations, predecessors, metadata)
        st.graphviz_chart(
            dot_graph,
            use_container_width=True,
        )
        st.download_button(
            "Download network as SVG",
            data=svg_graph.encode("utf-8"),
            file_name="pert_cpm_network.svg",
            mime="image/svg+xml",
        )
        st.caption(
            "Red nodes have zero total float. A red arc belongs to a continuous critical chain "
            "because the predecessor finishes exactly when the successor starts."
        )

        st.subheader("Critical path")
        paths: List[List[str]] = metadata["critical_paths"]
        if paths:
            for i, path in enumerate(paths, start=1):
                st.error(f"Critical path {i}: " + " → ".join(path))
            if len(paths) > 1:
                st.info(
                    "The project has more than one critical path. Delaying any one of them can "
                    "delay the project completion date."
                )
        else:
            st.warning(
                "No complete critical path was enumerated. Check for zero-duration special cases."
            )

        st.subheader("Why is the critical path important?")
        st.markdown(
            "A critical activity has **zero total float**. Therefore, any delay in that activity "
            "propagates to the project finish unless another intervention recovers the lost time. "
            "The critical path is not necessarily the path with the greatest number of activities; "
            "it is the path whose total duration determines the project duration."
        )

        if duration_mode == PROBABILISTIC_MODE:
            st.subheader("Target-date probability")
            project_mean = float(metadata["project_duration"])
            project_variance = max(critical_path_variances, default=0.0)
            project_std_dev = math.sqrt(project_variance)
            target_mode = st.radio(
                "Target type",
                ["Project time", "Calendar date"],
                horizontal=True,
            )
            if target_mode == "Calendar date":
                today = date.today()
                default_target_date = today + timedelta(days=max(0, round(project_mean)))
                date_col1, date_col2 = st.columns(2)
                start_date = date_col1.date_input("Project start date", value=today)
                target_date = date_col2.date_input(
                    "Target finish date", value=default_target_date
                )
                if target_date < start_date:
                    st.warning(
                        "The target finish date is before the project start date, "
                        "so the available project time is treated as zero."
                    )
                target = max(0.0, float((target_date - start_date).days))
                st.caption(
                    f"The selected date allows `{fmt(target)}` project time units. "
                    "Calendar dates assume the project durations are expressed in days."
                )
            else:
                target = st.number_input(
                    "Target completion time",
                    min_value=0.0,
                    value=float(round(project_mean, 2)),
                    step=1.0,
                )
            probability = normal_cdf(float(target), project_mean, project_std_dev)
            metric_col, chart_col = st.columns([1, 2])
            metric_col.metric(
                "Approx. probability of finishing by target", f"{probability:.1%}"
            )
            metric_col.markdown(f"Target time: `{fmt(float(target))}`")
            metric_col.markdown(f"Mean: `{fmt(project_mean)}`")
            metric_col.markdown(f"Std. deviation: `{fmt(project_std_dev)}`")

            distribution = probability_distribution_data(
                project_mean, project_std_dev, float(target)
            )
            if distribution.empty:
                chart_col.info(
                    "The critical-path variance is zero, so the finish-time distribution "
                    "collapses to a single value."
                )
            else:
                chart_col.area_chart(
                    distribution,
                    x="Time",
                    y=["Finish by target", "After target"],
                    height=280,
                )
            st.caption(
                "This approximation uses the expected critical path duration and the summed "
                "PERT variances along the most variable critical path."
            )

with calculations_tab:
    if not valid_project or results_df is None or metadata is None:
        st.warning("Correct the input errors in the first tab before calculating the schedule.")
    else:
        st.header("Forward pass, backward pass, and floats")
        numeric_formats = {
            "Duration": "{:.2f}",
            "Expected duration": "{:.2f}",
            "Optimistic": "{:.2f}",
            "Most likely": "{:.2f}",
            "Pessimistic": "{:.2f}",
            "Variance": "{:.4f}",
            "ES": "{:.2f}",
            "EF": "{:.2f}",
            "LS": "{:.2f}",
            "LF": "{:.2f}",
            "Total float": "{:.2f}",
            "Free float": "{:.2f}",
        }
        numeric_formats = {
            column: fmt_string
            for column, fmt_string in numeric_formats.items()
            if column in results_df.columns
        }
        styled = results_df.style.format(numeric_formats).map(
            lambda value: "font-weight: bold; background-color: #fdecec;"
            if value == "Yes"
            else "",
            subset=["Critical"],
        )
        st.dataframe(styled, use_container_width=True, hide_index=True)

        st.download_button(
            "Download calculation table as CSV",
            data=results_df.to_csv(index=False).encode("utf-8"),
            file_name="pert_cpm_results.csv",
            mime="text/csv",
        )

        st.divider()
        st.subheader("Step-by-step activity explanation")
        selected = st.selectbox("Choose an activity", metadata["topological_order"])
        explain_activity(
            selected,
            durations,
            predecessors,
            metadata,
            "Expected duration" if duration_mode == PROBABILISTIC_MODE else "Duration",
        )

        st.divider()
        st.subheader("Calculation sequence")
        st.markdown(
            "1. **Topological ordering:** ensures that predecessors are calculated first.  \n"
            "2. **Forward pass:** calculates `ES` and `EF` from project start to finish.  \n"
            "3. **Backward pass:** calculates `LF` and `LS` from project finish to start.  \n"
            "4. **Float calculation:** identifies scheduling flexibility.  \n"
            "5. **Critical-path extraction:** keeps zero-float activities connected by tight precedence arcs."
        )

with theory_tab:
    display_theory()
