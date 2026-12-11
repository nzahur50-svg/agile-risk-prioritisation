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

PROFILE = {
    'Your main role on agile projects': ['Project manager / delivery manager', 'Scrum master',
                                         'Product owner / business analyst', 'Developer', 'Tester / QA'],
    'Years of experience on IT projects': ['Under 2', '2-5', '6-10', 'More than 10'],
    'Agile method used most often': ['Scrum', 'Kanban', 'Scrumban', 'SAFe or another scaled framework'],
    'Typical team size': ['Under 5', '5-9', '10-20', 'Over 20'],
    'Industry': ['Software / IT services', 'Banking or finance', 'Telecom',
                 'Government or public sector', 'Healthcare'],
}

headers = ['Timestamp'] + list(PROFILE) + \
    [f'Importance [{i}. risk item {i}]' for i in ITEMS] + \
    ['Importance [Attention check: please choose 4 for this row.]'] + \
    [f'Control [{i}. risk item {i}]' for i in ITEMS]

rows = []
for r in range(N):
    row = {'Timestamp': f'2026/12/{11 + r % 10} 10:{r:02d}:00'}
    for q, opts in PROFILE.items():
        row[q] = rng.choice(opts)
    for i in ITEMS:
        row[f'Importance [{i}. risk item {i}]'] = rate(true_imp[i])
        row[f'Control [{i}. risk item {i}]'] = rate(true_ctl[i])
    row['Importance [Attention check: please choose 4 for this row.]'] = 4
    # A few responses that the screening rules must catch.
    if r == 3:                                            # fails the attention check
        row['Importance [Attention check: please choose 4 for this row.]'] = 6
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
