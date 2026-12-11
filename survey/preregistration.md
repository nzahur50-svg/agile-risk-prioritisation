# OSF pre-registration — Stage 2

Everything below is already decided and written down in the manuscript, the
instrument and the analysis script. Registering it changes nothing about the
study; it timestamps the plan so that nobody has to take on trust that it was
fixed before the data arrived.

**Register it before the survey link goes to a single person.** After the first
response lands, this document is no longer a pre-registration, and the sentence
in the manuscript's data-collection paragraph has to be softened or removed.

Use the **"OSF Preregistration"** template at osf.io. The headings below are that
template's fields, in order; most answers can be pasted straight in. Anything in
`[square brackets]` is yours to supply.

---

## Title

Prioritising risks in agile IT projects: practitioner ratings of model-derived
risk importance (Stage 2)

## Authors

Naima Zahur, MS Project Management (Roll No. 2530-6002), `[institution]`.
Supervisor: `[name]`.

## Description

Stage 1 of this study trained two classifiers — multinomial logistic regression
and a random forest — to predict a four-level risk label for 1,381 agile IT
project records from a public dataset of simulated projects, using 48 project
factors. Permutation importance of the logistic-regression model produced a
ranking of those factors. Stage 1 is complete and its results are fixed.

Stage 2 asks agile IT practitioners to rate the 53 software project risk items of
Wallace and Keil (2004) on two dimensions from Keil et al. (1998): perceived
importance and perceived level of control. It tests whether the model's ranking
of factor importance agrees with practitioners' ratings (H2), and places the
items in the importance × control action grid.

This registration covers Stage 2 only. No Stage 2 data have been collected at the
time of registration.

## Hypotheses

**H2 (confirmatory).** The model-based importance of the 22 dataset factors that
map to instrument items is positively associated with practitioners' mean
importance ratings of those items: Spearman ρ > 0, one-sided α = .05.

H1 was tested in Stage 1 on existing data and is not part of this registration.
Everything else in Stage 2 — the item means, the reliability and agreement
statistics, the action grid and its comparison with the published quadrants — is
**descriptive, not confirmatory**, and is reported without hypothesis tests.

The study makes no causal claims.

## Design plan

**Study type.** Observational — a cross-sectional survey of practitioners. No
manipulation, no intervention, no assignment to conditions.

**Blinding.** None, and none is applicable: respondents rate risk items and are
not told anything about the model or its ranking, so they cannot be influenced by
it. The analysis is scripted in advance, so the researcher makes no judgement
calls after seeing the data.

**Design.** Each respondent rates all 53 items twice, once for importance and
once for control, on the published 1–7 scale with a "don't know" option. Items
appear in the published order of the source table, in two matrix questions, not
randomised per respondent; order effects are therefore not controlled and this is
recorded as a limitation.

**Randomisation.** None.

## Sampling plan

**Existing data.** Registration prior to the creation of the Stage 2 data. (The
Stage 1 dataset is public and pre-existing, and Stage 1 is not part of this
registration.)

**Data collection procedures.** A Google Form, opening with an information and
consent page and two eligibility questions: having worked on an agile IT project
in the last two years, and at least two years of experience in agile teams. A
"no" to either ends the form. Participation is voluntary and anonymous; no names,
email addresses or employer names are collected, and email collection is turned
off in the form's settings.

Respondents are approached by (a) individual LinkedIn messages to practitioners
identified by role and agile-method keywords, (b) the researcher's MS Project
Management cohort, and (c) agile and professional community groups whose
organisers grant permission. One reminder is sent after seven days. Invitations
are logged by date and role so that a response rate can be reported. No
incentive is offered.

Before the link is distributed, three practitioners read the form as a
comprehension check of the agile framing text; their answers are excluded and
only the framing text may change as a result. The adopted items are not changed.

**Sample size.** Target 30–40 valid responses; 20 is the minimum for reporting
Stage 2 as a full analysis rather than a pilot.

**Sample size rationale.** For H2 the unit of analysis is the mapped factor
(n = 22 pairs), so the power of the correlation test depends on the number of
factors rather than the number of raters. A simulation of 4,000 replications
(Spearman, one-sided α = .05) gives power of 51% for ρ = 0.40, 70% for ρ = 0.50
and 86% for ρ = 0.60. H2 can therefore detect only a strong association
reliably, which is why the bootstrap interval of ρ is reported alongside the
test. The number of raters determines the precision of each factor's mean
rating, which is what the 30–40 target serves.

**Stopping rule.** Collection closes at the earlier of 40 valid responses or
`[date]`. The data are not analysed before collection closes, and the closing
date is not extended on the basis of an interim result.

## Variables

**Measured variables.**

1. *Perceived importance* of each of the 53 risk items, 1–7 (very low to very
   high), with "don't know".
2. *Perceived level of control* over each of the same 53 items, same scale.
3. Background variables adopted from Garcia et al. (2024), Questions 2–10: role,
   years in software development, organisation size, application domain, agile
   methods used, ceremonies in which risks are managed, whether risk management
   is used even informally, whether agile methods are considered sufficient for
   risk management, and which risk-management processes are carried out.
4. One attention check inside the importance matrix ("please select 4").
5. One optional free-text question on risks the list missed, reported
   qualitatively.

**Indices.**

- *Practitioner importance of a dataset factor* = the mean of the practitioner
  mean importance ratings of the items mapped to that factor by the crosswalk.
- *Model importance of a dataset factor* = the permutation importance of that
  factor in the Stage 1 logistic-regression model, averaged over the five
  splits. These values are already fixed and published in the Stage 1 results
  file.
- The crosswalk from 22 dataset factors to item numbers **was fixed before any
  Stage 2 data collection** and is reproduced in the manuscript (Table II) and in
  `analysis/stage2_practitioner_analysis.py`. It is not revised after seeing the
  responses.

## Analysis plan

**Statistical models.**

*Confirmatory (H2).* Spearman's ρ between model importance and practitioner mean
importance across the 22 mapped factors, one-sided (the direction is positive).
Significance by a permutation test (10,000 permutations of the practitioner
vector); the Fisher z approximation is reported alongside it. A 95% interval for
ρ is obtained by bootstrapping raters (2,000 resamples).

*Descriptive, pre-specified.*

- Cronbach's α of the importance ratings within each published quadrant.
- Kendall's W for agreement among raters on importance.
- Fleiss' κ and percentage agreement for control, with ratings grouped 1–3 low,
  4 neutral, 5–7 high.
- Item means with 95% bootstrap intervals (2,000 resamples of raters).
- The importance × control grid: each item placed by median splits of the two
  practitioner means, and Cohen's κ between that placement and the published
  Keil–Wallace quadrant.

*Sensitivity.* The same H2 correlation computed with the random forest's
importance ranking instead of the logistic regression's, reported as a
sensitivity check. **The logistic-regression ranking was fixed as the one for H2
after the Stage 1 feasibility run and before any Stage 2 data were seen**; the
random-forest figure does not replace it whatever the two show.

**Transformations.** None. Ratings are analysed on the 1–7 scale as collected.

**Inference criteria.** H2 is supported if ρ > 0 and the one-sided permutation
p < .05. Cronbach's α ≥ .70 is treated as acceptable reliability. No other test
is confirmatory, and no other p-value is used to decide a claim.

**Data exclusion.** A response is excluded if it (1) answers the attention check
with anything other than 4, (2) leaves more than 20% of the 106 ratings blank, or
(3) gives the same value to all 106 ratings. The counts for each reason are
reported. No other exclusion is applied, and no response is excluded on the basis
of the ratings it gives.

**Missing data.** A blank or "don't know" is treated as missing. Item means are
computed over the raters who answered that item. Where a complete matrix is
required — Cronbach's α and Kendall's W — a rater's missing values are replaced
by that rater's own mean rating. No imputation across raters is used.

**Exploratory analysis.** The free-text answers, the background-variable
breakdowns, and any pattern noticed in the data that is not listed above are
exploratory, and are labelled as such wherever they appear.

## Other

**Analysis code exists already.** `analysis/stage2_practitioner_analysis.py`
implements every analysis above and was written before collection. It has been
run end to end on a generated file to confirm that the export format, the
screening rules and the statistics fit together; those generated values are
random and are not reported. Attach the script and the instrument to the
registration so the plan is executable, not just described.

**Materials to attach.**

- `survey/instrument.md` — the form specification.
- `analysis/stage2_practitioner_analysis.py` — the analysis, written in advance.
- `analysis/stage1_results.json` — the Stage 1 model importance values H2 is
  tested against, so they cannot be said to have moved afterwards.

**Repository.** `[GitHub URL, if the repository is made public; otherwise omit]`

**Embargo.** `[choose]` — a registration can be embargoed for up to four years
and still carries its timestamp. Choose an embargo if the supervisor prefers the
plan not be public before submission; otherwise register openly.

---

## After registering

1. Copy the registration URL (it looks like `https://osf.io/abcde`).
2. Replace `\fillin{OSF link}` in `manuscript/main.tex` with it.
3. Keep the sentence in the data-collection paragraph in the past tense only
   once the registration exists and the survey has not yet opened.
