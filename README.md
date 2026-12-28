# Multi-Sport Data Analysis

**ENSAI — First-year team software engineering project (2025–2026) | Python**

A desktop application for exploring sports results from heterogeneous CSV datasets. The project transforms raw data into a shared object-oriented model, allowing users to browse competitions, teams, players, matches and calculated standings through a Tkinter interface.

![Original application home screen](docs/screenshots/home.png)

## What the application does

- Supports eleven dataset configurations across team sports, individual sports and esports.
- Maps different CSV schemas into reusable Python objects with sport-specific adapters.
- Organises matches into competitions, group stages and knockout rounds.
- Computes standings and team statistics, including advanced basketball metrics such as estimated possessions, offensive and defensive ratings and home/away records.
- Caches loaded competitions and separates data services from graphical views.

## Architecture

```text
CSV files → Mappings → Loaders → Sport-specific adapters → Domain objects
                                                              ↓
                                                  Statistics and Tkinter views
```

| Component | Role |
| --- | --- |
| [Domain model](src/classes/) | Players, coaches, teams, matches, competitions and phases |
| [Mappings and loaders](src/loader/) | CSV ingestion, field mapping, entity matching and data adaptation |
| [Statistics](src/classes/statistics/) | Reusable ranking and statistical calculations |
| [Interface](src/interface/) | Tkinter explorer, data services and cache |
| [Tests](tests/) | Automated tests of the domain model, loaders, adapters and services |

The original design documents are available in French: [application workflow](docs/diagrams/application-workflow.pdf) · [basketball class diagram](docs/diagrams/class-diagram-basketball.pdf) · [use cases](docs/diagrams/use-cases.pdf).

## Example: basketball

The application constructs NBA competitions, calculates conference standings and provides per-match and per-team indicators.

![Basketball competition view](docs/screenshots/competition-details.png)

![Basketball conference standings](docs/screenshots/conference-standings.png)

[Competition list](docs/screenshots/basketball-competitions.png) · [Detailed match statistics](docs/screenshots/match-statistics.png)

The screenshots above are extracted from the original team report. With the original course datasets, a later local check loaded **11 configurations, 323 competitions and 33,859 matches**, and successfully calculated standings for all 323 competitions. For the supplied NBA 2022–2023 dataset, the calculated results also matched report examples: Sacramento 120.16 points per game, Cleveland 106.46 points conceded per game, and Boston +6.60 net rating. These are dataset-specific figures.

## Running the project

The original project targets Python 3.11 and uses pandas and Tkinter. Tkinter needs a desktop environment (and on some Linux distributions the system Tk package).

```bash
python -m venv .venv
# Activate it: source .venv/bin/activate (macOS/Linux)
# or .venv\Scripts\activate (Windows)
python -m pip install -e ".[dev]"
```

The original course CSV files are not included here because their redistribution terms have not been verified. See [data instructions](data/README.md).

To try the application without those datasets, install the small **synthetic chess example**:

```bash
python examples/install_chess_demo.py
python main.py
```

Select **Chess** in the sidebar. Other sports require their own original datasets; do not select “Load all” with only the demo installed. The demo is a new, clearly separate example, not material from the original report.

## Tests

```bash
python -m pytest
python -m pytest --cov=src --cov-report=term-missing
```

The original report documents 208 passing tests and 91% coverage, excluding the graphical Tkinter module. The original automated tests and dependency configuration are preserved. The later portfolio checks ran the data-loading and standings pipeline using Python 3.12 and pandas 2.2.3; the full pytest suite and GUI have not been rerun in that environment.

## Authors

**Louis Marqué, Mathis Ledo, Timo Nogier and Romain Normand** — ENSAI, 2025–2026.

Academic supervisor: Aurélien Petitfrere.

I contributed to the group design and implementation and worked with the team on the challenges of loading heterogeneous datasets. This is a portfolio copy of the collaborative project, not a claim of sole authorship. The original implementation, tests, interface and MIT licence are retained; the portfolio changes are documentation, screenshots and a separate runnable synthetic example.

This portfolio copy is shared with the agreement of the team. The original course datasets are not included. See [LICENSE](LICENSE).
