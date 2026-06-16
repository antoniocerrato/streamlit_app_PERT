# Project Context For Future Sessions

## Current Repository State

- Repository: `streamlit_app_PERT`
- Branch: `main`
- Remote: `origin/main`
- Latest known commit: `6eaf3af Add probability distribution chart and clarify notation`
- This context file was added together with the calendar-date target probability update.

## Application Purpose

This is a didactic Streamlit app for PERT/CPM project-network analysis using activity-on-node precedence networks. It supports editable project data, validation, topological layers, CPM calculations, critical path extraction, theory pages, and downloads.

## Main Files

- `app.py`: Streamlit interface, Graphviz/SVG rendering, tabs, probability panel.
- `pert_core.py`: pure parsing, graph, DAG, CPM, PERT expected-duration and variance logic.
- `test_pert_core.py`: unittest coverage for core graph/CPM and three-estimate parsing.
- `TEORIA_PERT_CPM_DETALLADA.md`: main Spanish theory document used by the app.
- `THEORY.md`: shorter fallback theory document.
- `README.md`: setup and feature overview.
- `.devcontainer/devcontainer.json`: added remotely before the latest commit.

## Recent Changes

1. Added deterministic and probabilistic duration modes.
   - `Single duration`: classic CPM with one duration column.
   - `Three estimates`: PERT mode with `Optimistic`, `Most likely`, and `Pessimistic`.
   - Expected duration: `(o + 4m + p) / 6`.
   - Variance: `((p - o) / 6) ** 2`.

2. Added probabilistic outputs.
   - Expected project duration.
   - Critical-path standard deviation.
   - Target completion time probability using a normal approximation.
   - Target probability can be entered as project time or as calendar dates.
   - Calendar date mode asks for project start date and target finish date, then converts the date interval into available project time.
   - Distribution chart split into `Finish by target` and `After target`.

3. Clarified mathematical notation in theory.
   - The global activity set is now written as `\mathcal A`.
   - This avoids confusion with an activity named `A`.
   - Example activities `A`, `B`, `C`, etc. remain ordinary activity labels.

## Known Environment Issue

The local shell currently does not have a usable Python interpreter on PATH. Running:

```bash
python -m unittest test_pert_core.py
```

previously failed because `python` resolved to the Microsoft Store alias. `py`, Conda, Poetry, and uv were not found on PATH at that time.

## Verification Already Done

- `git diff --check` passed before the latest commits.
- Tests were not executed because of the Python launcher issue above.
- Pushes to GitHub succeeded after using approved network escalation.

## Useful Commands

```bash
streamlit run app.py
python -m unittest test_pert_core.py
git status --short
```

## Possible Next Work

- Run the test suite once Python is available.
- Consider replacing deprecated Streamlit `use_container_width=True` calls with `width="stretch"`.
- Review remaining mojibake in older UI/log text if it appears in the app.
- Improve the probability model later with simulation or multiple-path uncertainty if desired.
