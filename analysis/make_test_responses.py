"""
Make a fake Google Forms export, to test the Stage 2 pipeline before real data exists
(Naima Zahur, 2530-6002).

WHAT THIS IS NOT: data. Every rating here is made up by a random number generator.
Nothing it produces may appear in the manuscript, and the file it writes is ignored
by git for that reason. Its only job is to prove that the survey's column headers,
the screening rules and stage2_practitioner_analysis.py fit together, so that the
first real export is not the first time the pipeline is run.

Usage:  python3 analysis/make_test_responses.py [out.csv] [n_raters]
Default: dashboard/../responses_pipeline_test.csv with 25 raters.
Standard library only.
"""
import csv, os, random, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'responses_pipeline_test.csv')
N = int(sys.argv[2]) if len(sys.argv) > 2 else 25
rng = random.Random(11)

src = open(os.path.join(HERE, 'stage2_practitioner_analysis.py'), encoding='utf-8').read()
CROSSWALK = eval(src.split('CROSSWALK = ')[1].split('\n}')[0] + '\n}')
ITEMS = list(range(1, 54))

# Give each item a "true" importance so the test data is not pure noise: items that the
# crosswalk links to a factor the model leans on are rated a little higher. This is only
# so the H2 correlation has something to find; it says nothing about real practitioners.
import json
S1 = json.load(open(os.path.join(HERE, 'stage1_results.json')))
model_imp = S1['importance_best']
hi = {i for f, items in CROSSWALK.items() if model_imp.get(f, 0) > 0 for i in items}
true_imp = {i: (5.2 if i in hi else 4.2) + rng.uniform(-0.6, 0.6) for i in ITEMS}
true_ctl = {i: (5.0 if 9 <= i <= 46 else 3.2) + rng.uniform(-0.6, 0.6) for i in ITEMS}

def rate(mu):
    return max(1, min(7, round(rng.gauss(mu, 1.1))))

# The background questions of Part B, adopted from Garcia et al. (2024), Questions 2-10.
# The option lists here are stand-ins so the test export has the right shape; the real form
# takes both wording and options from that paper.
PROFILE = {
    'Your role on agile projects': ['Project or delivery manager', 'Scrum master',
                                    'Product owner', 'Developer', 'Tester'],
    'Years in software development': ['Under 2', '2-5', '6-10', 'More than 10'],
    'Organisation size': ['Under 50', '50-249', '250-999', '1000 or more'],
    'Application domain': ['Software / IT services', 'Banking or finance', 'Telecom',
                           'Government', 'Healthcare'],
    'Agile methods used': ['Scrum', 'Kanban', 'Scrumban', 'SAFe or another scaled framework'],
    'Ceremonies in which risks are managed': ['Planning', 'Daily stand-up', 'Review',
                                              'Retrospective', 'None of these'],
    'Is risk management used, even informally': ['Yes', 'No'],
    'Are agile methods sufficient for risk management': ['Yes', 'No', 'Partly'],
    'Risk management processes carried out': ['Identification', 'Analysis', 'Response planning',
                                              'Monitoring', 'None of these'],
}
COMMENT = 'Is there a risk that matters on your agile projects that the list above missed?'

headers = ['Timestamp'] + list(PROFILE) + \
    [f'Importance [{i}. risk item {i}]' for i in ITEMS] + \
    ['Importance [Attention check: please select 4 for this row.]'] + \
    [f'Control [{i}. risk item {i}]' for i in ITEMS] + [COMMENT]

rows = []
for r in range(N):
    row = {'Timestamp': f'2026/12/{11 + r % 10} 10:{r:02d}:00'}
    for q, opts in PROFILE.items():
        row[q] = rng.choice(opts)
    for i in ITEMS:
        row[f'Importance [{i}. risk item {i}]'] = rate(true_imp[i])
        row[f'Control [{i}. risk item {i}]'] = rate(true_ctl[i])
    row['Importance [Attention check: please select 4 for this row.]'] = 4
    row[COMMENT] = '' if r % 4 else 'free-text answer, not analysed statistically'
    # A few responses that the screening rules must catch.
    if r == 3:                                            # fails the attention check
        row['Importance [Attention check: please select 4 for this row.]'] = 6
    if r == 7:                                            # straight-lines everything
        for i in ITEMS:
            row[f'Importance [{i}. risk item {i}]'] = 5
            row[f'Control [{i}. risk item {i}]'] = 5
    if r == 11:                                           # leaves most of it blank
        for i in ITEMS[:40]:
            row[f'Importance [{i}. risk item {i}]'] = ''
            row[f'Control [{i}. risk item {i}]'] = ''
    if r % 5 == 2:                                        # a scattering of "Don't know"
        i = rng.choice(ITEMS)
        row[f'Control [{i}. risk item {i}]'] = "Don't know"
    rows.append(row)

with open(OUT, 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=headers)
    w.writeheader()
    w.writerows(rows)

print(f'wrote {OUT}')
print(f'  {len(rows)} fake responses, of which 3 are deliberately bad '
      '(one failed attention check, one straight-liner, one mostly blank)')
print('  THIS IS NOT DATA. It exists only to test the analysis pipeline.')
