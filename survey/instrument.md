# Stage 2 survey instrument

The form to build, written so that what Google Forms exports is exactly what
`analysis/stage2_practitioner_analysis.py` expects. It follows the manuscript's
method section and appendix; where the two ever disagree, **the manuscript is
right and this file is the one to correct.**

**The instrument is adopted, not newly developed.** Items: the 53 software
project risk factors of Wallace and Keil (2004, *Communications of the ACM*
47(4), 68–73), used verbatim and numbered 1–53 in the order of their published
table. Rating dimensions: perceived importance and perceived level of control,
from Keil, Cule, Lyytinen and Schmidt (1998, *Communications of the ACM* 41(11),
76–83). Background questions: adopted from Garcia et al. (2024), Questions 2–10,
so the sample can be compared with their 273 Brazilian respondents. Adopting
published instruments is why no separate expert validation of the items is
needed — and why **no item may be reworded**.

> **Two things must be copied from the source papers, not written here.** The
> wording of the 53 items (Wallace and Keil, Table 1) and the wording and answer
> options of the background questions (Garcia et al., Questions 2–10). Both are
> reachable through the library. The short labels in the item table below are
> this project's own paraphrases, used in the crosswalk — they are reference
> labels, **not** the published wording, and must not go into the form.

---

## Part A — Consent and eligibility

> **Prioritising risks in agile IT projects**
>
> You are invited to take part in a short academic survey run by Naima Zahur, MS
> Project Management student (roll number 2530-6002), as part of a master's
> research project at [INSTITUTION TO BE FILLED IN].
>
> **What it involves.** Rating 53 well-known software project risks twice: once
> for how important each is, once for how much control a project team has over
> it. It takes about 12 to 15 minutes. There are no right answers; your
> professional judgement is the point.
>
> **Your data.** Responses are anonymous. No name, employer or email address is
> collected. Results are reported only as group figures, never as an individual
> response, and are kept until the degree is awarded.
>
> **Taking part is voluntary.** You may close the form at any point and nothing
> is recorded. Once submitted, a response cannot be withdrawn, because it is
> anonymous and cannot be traced back to you.
>
> **Questions?** Contact the researcher or the supervising faculty member at
> [CONTACT TO BE FILLED IN].
>
> ☐ I have read the above and agree to take part. *(required)*

Then the two eligibility questions from the manuscript, both required:

1. In the last two years, have you worked on an IT project that used Agile,
   Scrum or Kanban? *(Yes / No)*
2. Do you have at least two years of experience in agile teams? *(Yes / No)*

In Google Forms, use **Go to section based on answer** so that a "No" to either
goes to a closing page thanking the person and ending the form. Screening at the
start is what lets the paper say the sample meets the stated criteria.

## Part B — Background (Garcia et al. 2024, Questions 2–10)

Nine questions, with the wording and answer options taken from that paper: role;
years in software development; organisation size; application domain; agile
methods used; ceremonies in which risks are managed; whether risk management is
used, even informally; whether agile methods are considered sufficient for risk
management; which risk management processes are carried out.

Keep every one of them, even though the page is long: comparability with Garcia
et al. is a stated contribution of the study, and it is lost if the questions are
trimmed or reworded. The analysis script treats every column that is not a rating
and not the attention check as a profile column and reports counts for each.

## Part C — The 53 risk items, rated twice

Instructions at the top of the importance page:

> Answer with reference to the agile IT projects you have worked on in the last
> two years. Where an item says "project manager", read it as "the agile team,
> including the Scrum Master and product owner".
>
> For each risk, how **important** is it? Importance combines how likely the risk
> is to occur and how serious it would be if it did. 1 = very low, 7 = very high.
> Choose "Don't know" if you have no basis to judge.

And on the control page:

> For each of the same risks, how much **control** does the team have over it —
> that is, how far could the team's own actions prevent the risk from occurring?
> 1 = very low, 7 = very high. Choose "Don't know" if you have no basis to judge.

Build each as a **multiple choice grid**:

| | Importance grid | Control grid |
| --- | --- | --- |
| Question title | `Importance` | `Control` |
| Columns | `1` … `7`, `Don't know` | `1` … `7`, `Don't know` |
| Rows | the 53 items, each beginning `12. ` and then the published wording | the same 53 rows |

Google Forms exports a grid as one column per row, headed `Importance [12. …]`.
The script matches on the word *Importance* or *Control* plus a number 1–53, so
**the number and full stop at the start of every row are not optional**. If one
is missing the script stops and names the items it could not find.

### The attention check

One extra row inside the importance grid, about two-thirds of the way down:

> `Attention check: please select 4 for this row.`

Any answer other than 4 excludes that response. One check is enough.

### A note on item order

The manuscript says item order is randomised per respondent. **Google Forms
cannot do that inside a grid** — "shuffle question order" shuffles questions
within a section, and a grid is a single question. There are two honest ways out,
and the manuscript must match whichever you pick:

- **Keep the grids** (recommended): items stay in the published order, which is
  also the order the source paper reports them in. Amend the method to say so and
  note order effects in the limitations. This is what the current manuscript text
  now says.
- **Randomise properly**: make each item its own question (106 of them) in
  several sections with shuffle turned on. Each question title must still carry
  the dimension and the number, e.g. `Importance — 12. <wording>`. It works, but
  it makes the form much longer to build and noticeably slower to answer, which
  costs responses.

## Part D — Closing

One optional open question: *"Is there a risk that matters on your agile projects
that the list above missed?"* Free text, not analysed statistically; useful for
the discussion section. It will appear in the script's `profile` output as a
count of each distinct answer, which is harmless — read the answers themselves in
the responses sheet.

---

## The 53 items

Published quadrants: items 1–8 customer mandate, 9–18 scope and requirements,
19–46 execution, 47–53 environment. The crosswalk column shows which dataset
factor an item is matched to; it was fixed before any data collection and is what
H2 is tested on (manuscript Table II).

| Item | Published quadrant | Project's short label (not the item wording) | Crosswalk factor |
| --- | --- | --- | --- |
| 1 | Customer mandate | Users not committed or not taking part | `Stakeholder_Engagement_Level` |
| 2 | Customer mandate | *(take the published wording for item 2)* | — |
| 3 | Customer mandate | *(take the published wording for item 3)* | — |
| 4 | Customer mandate | *(take the published wording for item 4)* | — |
| 5 | Customer mandate | Users not committed or not taking part | `Stakeholder_Engagement_Level` |
| 6 | Customer mandate | Users not committed or not taking part | `Stakeholder_Engagement_Level` |
| 7 | Customer mandate | Lack of top-management commitment | `Executive_Sponsorship` |
| 8 | Customer mandate | Lack of top-management commitment | `Executive_Sponsorship` |
| 9 | Scope and requirements | *(take the published wording for item 9)* | — |
| 10 | Scope and requirements | *(take the published wording for item 10)* | — |
| 11 | Scope and requirements | Unclear or changing requirements | `Requirement_Stability` |
| 12 | Scope and requirements | Changing scope or objectives | `Change_Request_Frequency` |
| 13 | Scope and requirements | *(take the published wording for item 13)* | — |
| 14 | Scope and requirements | Unclear or changing requirements | `Requirement_Stability` |
| 15 | Scope and requirements | *(take the published wording for item 15)* | — |
| 16 | Scope and requirements | *(take the published wording for item 16)* | — |
| 17 | Scope and requirements | *(take the published wording for item 17)* | — |
| 18 | Scope and requirements | *(take the published wording for item 18)* | — |
| 19 | Execution | Team lacks training or experience | `Team_Experience_Level` |
| 20 | Execution | *(take the published wording for item 20)* | — |
| 21 | Execution | Team lacks training or experience | `Team_Experience_Level` |
| 22 | Execution | *(take the published wording for item 22)* | — |
| 23 | Execution | High team turnover | `Team_Turnover_Rate` |
| 24 | Execution | Technology or tools new to the team | `Technology_Familiarity` |
| 25 | Execution | *(take the published wording for item 25)* | — |
| 26 | Execution | *(take the published wording for item 26)* | — |
| 27 | Execution | *(take the published wording for item 27)* | — |
| 28 | Execution | *(take the published wording for item 28)* | — |
| 29 | Execution | High technical and task complexity | `Complexity_Score` |
| 30 | Execution | High technical and task complexity | `Complexity_Score` |
| 31 | Execution | Many user groups affected | `Stakeholder_Count` |
| 32 | Execution | Very large project | `Project_Budget_USD` |
| 33 | Execution | Many links to other systems | `Integration_Complexity` |
| 34 | Execution | Immature or unstable technology | `Tech_Environment_Stability` |
| 35 | Execution | Technology or tools new to the team | `Technology_Familiarity` |
| 36 | Execution | No effective project-management method | `Org_Process_Maturity` |
| 37 | Execution | Unrealistic schedule | `Schedule_Pressure` |
| 38 | Execution | *(take the published wording for item 38)* | — |
| 39 | Execution | *(take the published wording for item 39)* | — |
| 40 | Execution | Too few resources planned | `Resource_Availability` |
| 41 | Execution | *(take the published wording for item 41)* | — |
| 42 | Execution | *(take the published wording for item 42)* | — |
| 43 | Execution | Budget badly estimated | `Budget_Utilization_Rate` |
| 44 | Execution | Inexperienced project manager | `Project_Manager_Experience` |
| 45 | Execution | Inexperienced project manager | `Project_Manager_Experience` |
| 46 | Execution | Poor communication | `Communication_Frequency` |
| 47 | Environment | Resources pulled to other work | `Resource_Contention_Level` |
| 48 | Environment | Management change or restructuring | `Organizational_Change_Frequency` |
| 49 | Environment | *(take the published wording for item 49)* | — |
| 50 | Environment | *(take the published wording for item 50)* | — |
| 51 | Environment | Management change or restructuring | `Organizational_Change_Frequency` |
| 52 | Environment | Dependence on outside suppliers | `Vendor_Reliability_Score` |
| 53 | Environment | Many external dependencies | `External_Dependencies_Count` |

Thirty-one of the 53 items are matched to one of the 22 crosswalk factors; the
other 22 items are asked but are not part of the H2 correlation, because the
dataset has no equivalent factor. They stay in the form: asking the whole
instrument is what makes the published reliability figures comparable.

---

## What the analysis needs from the export

| Requirement | Why |
| --- | --- |
| A header containing `Importance` and the item number, for all 53 | the script maps headers to items and stops if any is missing |
| The same for `Control` | both dimensions are needed for the grid |
| One header containing `attention` | screening |
| Ratings starting with a digit 1–7 | `Don't know` and blanks are read as missing, which is intended |
| CSV export | `File → Download → Comma-separated values` from the responses sheet |

```bash
python3 analysis/stage2_practitioner_analysis.py responses.csv
```

It prints how many responses arrived, how many were valid and why the rest were
excluded, then Cronbach's α per published quadrant, Kendall's W, Fleiss' κ, H2
with its permutation p-value and bootstrap interval, and the action grid, and
writes `analysis/stage2_results.json`.

The pipeline has already been run end to end on a generated file
(`python3 analysis/make_test_responses.py`), so the headers, the screening rules
and the analysis are known to fit together. Those numbers are invented and must
never be reported.

## Sample size

Target **30–40 valid responses, floor 20** (manuscript, sampling strategy). At 20
valid raters H2 has about 70% power for ρ = 0.5 and 86% for 0.6. Below 20, report
ρ with its bootstrap interval and call Stage 2 a pilot rather than claiming
support or non-support.

## Screening (applied by the script; the paper reports the counts)

1. Attention check answered with anything other than 4 → excluded.
2. More than 20% of the 106 ratings blank → excluded.
3. The same value given to all 106 ratings → excluded.

## Before the link goes out

- [ ] Item wording copied from Wallace and Keil (2004), Table 1.
- [ ] Background questions copied from Garcia et al. (2024), Questions 2–10.
- [ ] Institution and contact filled into Part A.
- [ ] Three practitioners have read the form (the comprehension check). Only the
      agile framing text may change as a result; the adopted items may not.
- [ ] A test submission exported and run through the script without the
      "rating columns not found" error.
- [ ] Settings → Responses → "Collect email addresses" is **off**, so the form
      matches what the consent page promises.
- [ ] OSF pre-registration posted, or the sentence claiming it removed from the
      manuscript.
