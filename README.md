# Prioritising Risks in Agile IT Projects

**A model-based ranking of risk factors, checked against practitioner judgement of importance and manageability.**

Naima Zahur · MS Project Management · Computer Applications in Project Management, Fall 2026

Agile teams cannot address every risk at once. This project ranks project risk factors with a machine-learning model trained on 1,381 agile IT project records. It then checks that ranking against practitioners' ratings of each risk's **importance** and **controllability**, and combines the two into an action grid: *act first, escalate, fix if cheap, accept and watch*.

| Stage | Status | Headline |
|---|---|---|
| 1. Model (simulated agile IT projects) | Done | Logistic regression: macro F1 **0.600** vs **0.138** for the baseline, in all 5 splits (H1 supported) |
| 2. Practitioner survey (adopted published instrument) | Planned | Analysis script ready; no data collected yet |
| Tool | Done | Interactive dashboard: predict a project's risk and get an ordered action plan |

## Method in brief

**Data.** 1,381 agile IT projects (Scrum, Agile, Kanban), each described by 48 factors and labelled with a risk level (Low, Medium, High or Critical).

**Testing.**
- Each run uses a stratified 70/30 split: 966 projects for training and 415 for testing.
- The study is repeated with five fixed random seeds (11, 22, 33, 44, 55).
- Numeric factors are standardised using values from the training projects only. Categorical factors are one-hot encoded.

**Models.**
- **Logistic regression** (main model): multinomial; 400 gradient-descent iterations; learning rate 0.5; L2 penalty 0.001.
- **Random forest** (comparison model): 100 trees; Gini splits; maximum depth 10; minimum leaf size 3; 6 factors tried at each split. All settings were fixed in advance, not tuned.

**Evaluation.**
- Main measure: macro F1, compared with a majority-class baseline (H1).
- H1 is tested with an exact McNemar test and a bootstrap 95% confidence interval.

**Factor ranking.**
- Permutation importance: the drop in macro F1 when a factor is shuffled, averaged over 3 repeats.
- The ranking is checked against Spearman's ρ associations and for stability across the five seeds.

**Stage 2** (planned).
- Instrument: the 53 risk items of Wallace & Keil (2004), rated for importance and control (Keil et al., 1998).
- Analysis: Cronbach's α, Kendall's W, Fleiss' κ and Cohen's κ; H2 compares the model's ranking with the practitioners' ranking using one-sided Spearman's ρ.
- [stage2_practitioner_analysis.py](analysis/stage2_practitioner_analysis.py) is ready for the responses.

Full details are in the [manuscript](manuscript/main.tex).

## The dashboard

[dashboard/index.html](dashboard/index.html) runs the final logistic regression model, trained on all 1,381 projects, in the browser. A private online copy is also published as an artifact and shared on request: https://claude.ai/artifact/LmzxdFXXGfXMYdNJPFDw51.

For any project it shows:
- **Predicted risk level and probabilities**, including the chance of High or Critical.
- **Address first**, an ordered action plan:
  - At each step, the tool applies the single realistic improvement that most lowers the chance of High or Critical. A category may move at most two levels better; a number moves to a typical good value (25th or 75th percentile).
  - It stops when the chance falls below 3% or no further change helps.
- **Action grid**, which places each risk by importance (among the first five plan steps) and control:
  - The quadrants are act first, escalate, fix if cheap, and accept and watch.
  - Control is provisional. It is taken from the published Keil–Wallace quadrants until Stage 2 ratings replace it.

The other tabs show the Stage 1 evidence and the Stage 2 plan. The predictions describe associations in simulated data, not causes.

### Reading a project from Jira

The **Import from Jira** tab takes a Jira CSV export (**Export → Export Excel CSV (all fields)**) and measures 17 of the 48 factors from it, in the browser; nothing is uploaded. It also draws the current sprint's burndown.

| Derived from | Factors |
|---|---|
| Sprint burndown against the ideal line | Schedule pressure |
| Sprint churn: carry-over plus issues created after their sprint started | Requirement stability |
| Assignee activity in the last 45 days | Team size, team turnover |
| Story points committed vs finished in closed sprints | Previous delivery success rate |
| Issue links to other Jira projects | External dependencies, cross-functional dependencies |
| Labels, issue types, priorities, comments, dates | Technical debt, incident history, communication frequency, priority, phase, timeline, methodology |

Each row on screen states its rule and the evidence behind it, and is badged **Jira** (counted directly) or **estimate** (a threshold was applied). [dashboard/sample-jira-export.csv](dashboard/sample-jira-export.csv), written by [make_sample_jira_export.py](analysis/make_sample_jira_export.py), lets the tab be demonstrated without a Jira account.

### Tracing a risk back to real work

With a project imported, a panel under the action plan — **Where these risks show up in your Jira** — lists each measured risk and opens to the issues that produced it: the issues that churned between sprints, the work held by people who have left, the open issues keeping the current sprint's burndown above the ideal line, the issues blocked by another team. Published risks are listed first, and a risk that is also a step in the action plan is tagged with its step number.

This answers a known weakness of risk-prediction models, namely that a project-level score is not actionable, without inventing per-issue risk the model cannot produce.

A critical-path view was considered and rejected: it needs a dependency network inside the project, and agile exports rarely have one (in the sample, 3 of 76 issues carry a blocking link and none points at another issue in the same project), while the model is project-level and cannot score an individual task.

**Three limits are stated on the page.** Jira supplies roughly 20 of the 48 factors; about 17 are typed once by the manager and about 11 still need judgement. The thresholds that turn, say, a 23% sprint-churn rate into "Volatile" are assumptions, not calibrated values, because the simulated training data never defined them: calibrating them against practitioner judgement is Stage 2 work. Values outside the training range are capped and flagged on screen.

## Repository layout

```
analysis/
  stage1_feasibility_analysis.py   data checks, associations, logistic regression, random forest,
                                   permutation importance, power simulation
  stage1_refinement_analysis.py    H1 significance tests, class weighting, 12-factor model,
                                   results by method, transfer to non-IT projects
  stage2_practitioner_analysis.py  survey screening, reliability, agreement, H2, action grid
  export_dashboard_model.py        trains the final model and writes dashboard/model.js
  make_sample_jira_export.py       writes the sample Jira export used by the import demo
  make_test_responses.py           fake survey export, to test the Stage 2 pipeline before real data
  build_database.py                turns the CSV into data/project_risk.sqlite for browsing
  queries.sql                      worked example queries against that database
  stage1_results.json              all Stage 1 results
  stage1_refinement_results.json   all refinement results
dashboard/
  index.html                       the interactive tool (runs in the browser)
  model.js                         generated model and results
  jira-import.js                   reads a Jira CSV export and derives the factors
  sample-jira-export.csv           generated sample export for the import demo
  serve.py                         local server for the dashboard (no caching)
data/
  project_risk_raw_dataset.csv     Kaggle "Project management Risk Raw" (CDLA-Permissive-1.0)
  project_risk.sqlite              the same data as a database; built on demand, not committed
.vscode/                           tasks, debug configurations and extension suggestions
survey/
  instrument.md                    the Stage 2 form to build: items, scales, attention check, headers
  recruitment.md                   how the raters are approached, and the checks before the link goes out
manuscript/main.tex                IEEE manuscript (Deliverable 2), compiled on Overleaf
```

## Seeing the data behind the readings

Two ways, because a tool that cannot be checked is only a demonstration.

**In the dashboard.** The *Browse the data* tab reads
`data/project_risk_raw_dataset.csv` and shows it as it is stored: the 1,381 IT
projects, searchable and filterable by risk level, one factor at a time compared
across the four levels, and every one of the 48 factors of any single project.
Any record can be loaded straight into the simulator, which puts the model's
prediction next to the label the dataset gives that project. Nothing on that tab
is a prediction.

**As a database.** `analysis/build_database.py` writes `data/project_risk.sqlite`:
table `projects` (all 4,000, typed), view `it_projects` (the 1,381 modelled),
view `risk_counts`, and table `factors` listing each factor and whether the study
treats it as a lever. The database is derived, so it is not committed; rebuild it
in a second. Nothing in the analysis reads it — the scripts read the CSV — so it
can be deleted at any time without affecting a result.

```bash
python3 analysis/build_database.py
```

```bash
sqlite3 data/project_risk.sqlite < analysis/queries.sql
```

`analysis/queries.sql` holds worked examples: the spread of risk levels, how the
numeric factors differ level by level, the range of every number the dashboard
accepts, and one project in full.

## Running it in VS Code

Open the project folder in VS Code (`File → Open Folder`). It suggests four
extensions the first time: Python, SQLite Viewer, Rainbow CSV and LaTeX Workshop.
None is required; the first two are what make the data readable.

`Terminal → Run Task...` lists the things worth running, each one a plain command
with no setup:

| Task | What it does |
| --- | --- |
| Dashboard: run locally | serves the project at <http://localhost:8766> and redirects to the dashboard |
| Database: build from the CSV | writes `data/project_risk.sqlite` |
| Analysis: Stage 1 feasibility | re-runs the five splits, rewrites `stage1_results.json` |
| Analysis: Stage 1 refinement | re-runs the refinement checks |
| Dashboard: rebuild the model | re-trains on all 1,381 IT projects, rewrites `model.js` |
| Jira: regenerate the sample export | rewrites `sample-jira-export.csv` |

The dashboard has to be served rather than opened as a file, because the browser
blocks a page loaded from disk from reading the data file next to it. Serve it
from the project folder, not from `dashboard/`, or the *Browse the data* tab
cannot reach `data/`.

`Run and Debug` (the play icon) has three configurations for stepping through the
Python with breakpoints: the Stage 1 analysis, the database build, and whichever
file is open.

## Reproduce

Python 3.9 or later, standard library only: nothing to install.

```bash
python3 analysis/stage1_feasibility_analysis.py data/project_risk_raw_dataset.csv
```

```bash
python3 analysis/stage1_refinement_analysis.py data/project_risk_raw_dataset.csv
```

```bash
python3 analysis/export_dashboard_model.py data/project_risk_raw_dataset.csv
```

```bash
python3 dashboard/serve.py 8766
```

Then open <http://localhost:8766>. All random steps use fixed seeds (11, 22, 33, 44, 55), so the numbers are reproduced exactly.

## Stage 2: the practitioner survey

Stage 2 asks practitioners to rate the 53 published risk items (Wallace and Keil,
2004) for importance and for how much control a team has over them (Keil et al.,
1998), on the 1–7 scale of the source. The instrument is **adopted, not newly
developed**, which is why the items may not be reworded.

- [survey/instrument.md](survey/instrument.md) — the form to build: consent text,
  profile questions, both rating grids, the attention check, and the exact column
  headers the analysis needs. The item wording itself must be copied from Table 1
  of the source paper.
- [survey/recruitment.md](survey/recruitment.md) — how the raters are approached,
  and the checks to complete before the link goes out.
- [survey/preregistration.md](survey/preregistration.md) — the OSF pre-registration,
  filled in from the decisions already fixed here. It must be registered before the
  survey link is sent to anyone, or the manuscript's pre-registration sentence has
  to be softened.
- `analysis/stage2_practitioner_analysis.py responses.csv` — screening, Cronbach's
  α, Kendall's W, Fleiss' κ, H2 (Spearman of model ranking against practitioner
  ranking over the 22 crosswalk factors) and the importance × control grid.

The pipeline has been run end to end on a generated file
(`analysis/make_test_responses.py`), so the headers, the screening rules and the
analysis are known to fit together. That file is made up and is ignored by git:
**no number from it belongs in the manuscript.** Target 30–40 valid responses,
floor 20.

Status: **no data collected yet.** Both H1-adjacent claims about practitioner
agreement and H2 itself wait on this.

## Important caveat

The Stage 1 records are **simulated** (the dataset page says they were generated with AI help for practice). The study therefore demonstrates and tests a **method**. Stage 2, with real practitioners, provides the external check. The dashboard's "control" column is provisional, taken from the published Keil–Wallace quadrants until the Stage 2 ratings replace it.

## Data and references

- Data: Adam (2025), *Project management Risk Raw*, Kaggle, CDLA-Permissive-1.0. See [data/README.md](data/README.md).
- Risk items: Wallace, L., & Keil, M. (2004). Software project risks and their effect on outcomes. *Communications of the ACM*, 47(4), 68–73.
- Rating dimensions: Keil, M., Cule, P. E., Lyytinen, K., & Schmidt, R. C. (1998). A framework for identifying software project risks. *Communications of the ACM*, 41(11), 76–83.
- Background questions: Garcia et al. (2024), the full reference is in the manuscript.
