# Stage 2 survey instrument

This is the form to build and send out. Everything the analysis script needs is
fixed here: the items, the two rating scales, the attention check and, most
importantly, the exact shape of the column headers in the export.

**The instrument is adopted, not newly developed.** The items are the 53 software
project risk factors of Wallace and Keil (2004, *Communications of the ACM* 47(4),
68–73), numbered 1–53 in the order of their published table. The two rating
dimensions, importance and control, are from Keil, Cule, Lyytinen and Schmidt
(1998, *Communications of the ACM* 41(11), 76–83). The 1–7 scale is the one used
in the source. Say exactly this in the manuscript's method section: adopting a
published instrument is a strength, and it is why no pilot validation of the
items themselves is required.

> **Before you build the form:** the wording of each item must be copied from
> Table 1 of Wallace and Keil (2004), which you can reach through the library.
> The third column below gives the project's own short paraphrase of each item
> the crosswalk uses — those are labels for your own reference, **not** the
> published wording, and they must not go into the form in place of it. Items
> marked *(take the published wording)* are not in the crosswalk, so the project
> has no paraphrase for them; they still have to be in the form, because the
> instrument is used whole.

---

## Page 1 — Information and consent

> **Prioritising risks in agile IT projects**
>
> You are invited to take part in a short academic survey run by Naima Zahur, MS
> Project Management student (roll number 2530-6002), as part of a master's
> research project. It asks for your professional judgement about risks in agile
> IT projects.
>
> **Who it is for.** Anyone who has worked on at least one agile IT project — as
> a project manager, scrum master, product owner, developer, tester, analyst or
> in any other role on the team.
>
> **What it involves.** Rating 53 well-known project risks twice: once for how
> important you think each is, once for how much control a project team has over
> it. It takes about 12 to 15 minutes. There are no right answers; your
> experience is the point.
>
> **Your data.** Responses are anonymous. No name, employer or email address is
> collected or asked for. Results are reported only as group figures and
> summaries, never as an individual response. The anonymous responses are kept
> until the degree is awarded and are used only for this research.
>
> **Taking part is voluntary.** You may close the form at any point and nothing
> is recorded. Once you submit, the response cannot be withdrawn, because it is
> anonymous and cannot be traced back to you.
>
> **Questions?** Contact the researcher or the supervising faculty member at
> [INSTITUTION TO BE FILLED IN].
>
> ☐ I have read the above and agree to take part. *(required)*

---

## Page 2 — About you

These answers describe the sample in the paper and are reported as counts only.
The analysis script treats every column that is not a rating or the attention
check as a profile column, so keep this page short.

| Question | Type | Options |
| --- | --- | --- |
| Your main role on agile projects | multiple choice, one | Project manager / delivery manager · Scrum master · Product owner / business analyst · Developer · Tester / QA · Architect · Other |
| Years of experience on IT projects | multiple choice, one | Under 2 · 2–5 · 6–10 · More than 10 |
| Agile method used most often | multiple choice, one | Scrum · Kanban · Scrumban · SAFe or another scaled framework · Mixed / other |
| Typical team size | multiple choice, one | Under 5 · 5–9 · 10–20 · Over 20 |
| Industry | multiple choice, one | Software / IT services · Banking or finance · Telecom · Government or public sector · Healthcare · Other |

Do **not** ask for name, employer, email, or anything else that could identify a
person. The consent text above promises that, and an identifiable response would
also change what ethical approval the study needs.

---

## Page 3 — Importance

Instruction text to put at the top of the page:

> For each risk below, how **important** is it to the success of an agile IT
> project, in your experience? 1 = not important at all, 7 = extremely important.
> Choose "Don't know" if you have no basis to judge.

Build this as a **grid** question (Google Forms: "Multiple choice grid"):

- **Question title:** `Importance`
- **Columns:** `1`, `2`, `3`, `4`, `5`, `6`, `7`, `Don't know`
- **Rows:** the 53 items, each row beginning with its number and a full stop, for
  example `12. <published wording of item 12>`

Google Forms exports a grid as one column per row, headed `Importance [12. ...]`.
That is exactly what the analysis script looks for: the word *Importance* and a
number between 1 and 53. Keep both or the script will stop and tell you which
items it could not find.

## Page 4 — Control

> For each of the same risks, how much **control** does a project team usually
> have over it? 1 = no control at all, 7 = complete control. Choose "Don't know"
> if you have no basis to judge.

Same grid, with **question title `Control`** and the same 53 rows.

## The attention check

Add one extra row inside the Importance grid, placed roughly two-thirds of the
way down the list:

> `Attention check: please choose 4 for this row.`

The script finds it by the word *attention* in the header and treats any answer
other than 4 as a failed check, which excludes that response. One check is
enough; more of them annoy practitioners and cost responses.

---

## The 53 items

Quadrants are the published a-priori grouping used in the analysis: items 1–8
customer mandate, 9–18 scope and requirements, 19–46 execution, 47–53
environment. The crosswalk column shows which dataset factor an item is matched
to; it was fixed before any data collection and is what H2 is tested on.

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
Thirty-one of the 53 items are matched to a dataset factor; the other 22 are
asked but are not part of the H2 correlation, because the dataset has no
equivalent factor. Say that plainly rather than quietly dropping them: asking the
whole instrument is what makes the published reliability figures comparable.

---

## What the analysis needs from the export

| Requirement | Why |
| --- | --- |
| A column header containing `Importance` and the item number, for all 53 | the script maps headers to items; it stops if any is missing |
| The same for `Control` | both dimensions are needed for the grid |
| One header containing `attention` | screening |
| Ratings starting with a digit 1–7 | `Don't know` and blanks are read as missing, which is intended |
| Export as CSV | `File → Download → Comma-separated values` from the responses sheet |

Then:

```bash
python3 analysis/stage2_practitioner_analysis.py responses.csv
```

It prints how many responses were received, how many were valid and why any were
excluded, then the reliability figures, H2 and the action grid, and writes
`analysis/stage2_results.json`.

## Sample size

The power simulation in Stage 1 fixed the target: **30–40 valid responses, 20 as
the floor**. At 20 valid raters the H2 test has about 70% power to detect a
correlation of 0.5 and 86% for 0.6. Below 20, report the correlation with its
bootstrap interval and do not claim support or non-support.

## Screening rules (applied by the script, state them in the paper)

1. Attention check answered with anything other than 4 → excluded.
2. More than 20% of the 106 ratings left blank → excluded.
3. The same value for every rating (straight-lining) → excluded.

The script prints the count for each reason, which is what the paper's response
table reports.
