# Didactic PERT / CPM Streamlit application

This application constructs and analyses an activity-on-node project network from a list of activities, durations, and direct predecessors.

## Main features

- random generation of valid directed acyclic project networks;
- editable activity table;
- validation of unknown predecessors, self-dependencies, duplicate names, and cycles;
- optional transitive reduction to remove redundant precedence arcs;
- set-based topological layers;
- deterministic one-duration mode and probabilistic three-estimate PERT mode;
- forward-pass calculation of ES and EF;
- backward-pass calculation of LS and LF;
- total float and free float;
- identification of critical activities, critical arcs, and multiple critical paths;
- Graphviz activity-on-node diagram;
- PERT expected durations, variances, critical-path standard deviation, and target-date probability;
- step-by-step explanation for a selected activity;
- downloadable input and result tables;
- integrated mathematical theory.

## Installation

Create and activate a Python virtual environment, then install the dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
streamlit run app.py
```

## Input format

The editable table can be used in two duration modes.

In single-duration mode it contains three columns:

- `Activity`: a unique identifier;
- `Duration`: a non-negative numeric duration;
- `Predecessors`: comma-separated direct predecessor names.

In three-estimate mode it contains five columns:

- `Activity`: a unique identifier;
- `Optimistic`: the best-case duration estimate;
- `Most likely`: the modal duration estimate;
- `Pessimistic`: the worst-case duration estimate;
- `Predecessors`: comma-separated direct predecessor names.

The probabilistic mode uses the classical PERT formulas:

```text
expected duration = (optimistic + 4 * most likely + pessimistic) / 6
variance = ((pessimistic - optimistic) / 6) ** 2
```

Example:

| Activity | Duration | Predecessors |
|---|---:|---|
| A | 4 | |
| B | 3 | A |
| C | 5 | A |
| D | 2 | B, C |

## Files

- `app.py`: Streamlit user interface;
- `pert_core.py`: pure set-theoretic graph and CPM algorithms;
- `THEORY.md`: mathematical theory and formulas;
- `example_project.csv`: sample input;
- `requirements.txt`: Python dependencies;
- `test_pert_core.py`: unit tests for the calculation engine.

Run the tests with:

```bash
python -m unittest test_pert_core.py
```

## Deployment on Streamlit Community Cloud

1. Upload these files to a GitHub repository.
2. Create a new Streamlit application.
3. Select the repository and choose `app.py` as the entry point.

The diagram uses `st.graphviz_chart`, so no additional Python Graphviz package is required in the project dependencies.
