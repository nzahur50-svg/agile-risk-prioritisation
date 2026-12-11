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
  stage1_results.json              all Stage 1 results
  stage1_refinement_results.json   all refinement results
dashboard/
  index.html                       the interactive tool (runs in the browser)
  model.js                         generated model and results
  jira-import.js                   reads a Jira CSV export and derives the factors
  sample-jira-export.csv           generated sample export for the import demo
data/
  project_risk_raw_dataset.csv     Kaggle "Project management Risk Raw" (CDLA-Permissive-1.0)
manuscript/main.tex                IEEE manuscript (Deliverable 2), compiled on Overleaf
```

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
python3 -m http.server 8000 --directory dashboard
```

Then open <http://localhost:8000>. All random steps use fixed seeds (11, 22, 33, 44, 55), so the numbers are reproduced exactly.

## Important caveat

The Stage 1 records are **simulated** (the dataset page says they were generated with AI help for practice). The study therefore demonstrates and tests a **method**. Stage 2, with real practitioners, provides the external check. The dashboard's "control" column is provisional, taken from the published Keil–Wallace quadrants until the Stage 2 ratings replace it.

## Data and references

- Data: Adam (2025), *Project management Risk Raw*, Kaggle, CDLA-Permissive-1.0. See [data/README.md](data/README.md).
- Risk items: Wallace, L., & Keil, M. (2004). Software project risks and their effect on outcomes. *Communications of the ACM*, 47(4), 68–73.
- Rating dimensions: Keil, M., Cule, P. E., Lyytinen, K., & Schmidt, R. C. (1998). A framework for identifying software project risks. *Communications of the ACM*, 41(11), 76–83.
- Background questions: Garcia et al. (2024), the full reference is in the manuscript.
