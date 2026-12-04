"""
Export the final risk model for the dashboard (Naima Zahur, 2530-6002).

What it does, in plain words:
  1. Re-uses the data loading, encoding and logistic-regression code of
     stage1_feasibility_analysis.py, so the dashboard model is built exactly the same way
     as the model that was tested in the paper.
  2. Trains ONE final logistic regression on ALL 1,381 agile IT projects. (The five
     train/test splits were only for judging how good the method is; once it has been
     judged, the final model is trained on all the data, which is standard practice.)
  3. Writes dashboard/model.js: the model weights, how each factor is encoded, typical
     values of each factor, the risk-item crosswalk and the Stage 1 test results,
     so the dashboard can make predictions inside the browser with no server.

Usage:  python3 analysis/export_dashboard_model.py data/project_risk_raw_dataset.csv
Standard library only. Takes a few minutes (pure-Python training).
"""
import os, sys, json, statistics
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
src = open(os.path.join(HERE, 'stage1_feasibility_analysis.py'), encoding='utf-8').read()
setup = src.split('\nruns = []')[0]                  # definitions + data loading only
g = {'__name__': 'stage1_setup', '__file__': os.path.join(HERE, 'stage1_feasibility_analysis.py')}
exec(compile(setup, 'stage1_setup', 'exec'), g)
it, numeric, categorical, factors = g['it'], g['numeric'], g['categorical'], g['factors']
y_all, LEVELS, cat_levels, assoc = g['y_all'], g['LEVELS'], g['cat_levels'], g['assoc']
encode_lr, train_lr, pred_lr, metrics = g['encode_lr'], g['train_lr'], g['pred_lr'], g['metrics']

S1 = json.load(open(os.path.join(HERE, 'stage1_results.json')))
S1R = json.load(open(os.path.join(HERE, 'stage1_refinement_results.json')))
sys.path.insert(0, HERE)
src2 = open(os.path.join(HERE, 'stage2_practitioner_analysis.py'), encoding='utf-8').read()
CROSSWALK = eval(src2.split('CROSSWALK = ')[1].split('\n}')[0] + '\n}')
PUB_Q = lambda item: 1 if item <= 8 else 2 if item <= 18 else 3 if item <= 46 else 4
QNAME = {1: 'Customer mandate', 2: 'Scope and requirements', 3: 'Execution', 4: 'Environment'}
# Keil et al. (1998): quadrants 2 and 3 are risks the project manager can control; 1 and 4 are not.
Q_CONTROL = {1: 'low', 2: 'high', 3: 'high', 4: 'low'}
ITEM_TOPIC = {   # paraphrased topic of the mapped Wallace & Keil (2004) items (not the item wording)
    'Stakeholder_Engagement_Level': 'Users not committed or not taking part',
    'Executive_Sponsorship': 'Lack of top-management commitment',
    'Requirement_Stability': 'Unclear or changing requirements',
    'Change_Request_Frequency': 'Changing scope or objectives',
    'Team_Experience_Level': 'Team lacks training or experience',
    'Team_Turnover_Rate': 'High team turnover',
    'Technology_Familiarity': 'Technology or tools new to the team',
    'Complexity_Score': 'High technical and task complexity',
    'Stakeholder_Count': 'Many user groups affected',
    'Project_Budget_USD': 'Very large project',
    'Integration_Complexity': 'Many links to other systems',
    'Tech_Environment_Stability': 'Immature or unstable technology',
    'Org_Process_Maturity': 'No effective project-management method',
    'Schedule_Pressure': 'Unrealistic schedule',
    'Resource_Availability': 'Too few resources planned',
    'Budget_Utilization_Rate': 'Budget badly estimated',
    'Project_Manager_Experience': 'Inexperienced project manager',
    'Communication_Frequency': 'Poor communication',
    'Resource_Contention_Level': 'Resources pulled to other work',
    'Organizational_Change_Frequency': 'Management change or restructuring',
    'Vendor_Reliability_Score': 'Dependence on outside suppliers',
    'External_Dependencies_Count': 'Many external dependencies',
}

# ---- final model on all agile IT projects ----
stats = {}
for c in numeric:
    v = [float(r[c]) for r in it]; stats[c] = (statistics.fmean(v), statistics.pstdev(v))
X = [encode_lr(r, stats) for r in it]
print('training final logistic regression on', len(X), 'projects ...', flush=True)
W = train_lr(X, y_all)
fit = metrics(y_all, pred_lr(W, X))
print(f"fit on its own training data: accuracy {fit['accuracy']:.3f}, macro F1 {fit['macro_f1']:.3f}")

def q(v, p): return v[min(len(v) - 1, int(p * len(v)))]
num_meta = {}
for c in numeric:
    v = sorted(float(r[c]) for r in it)
    decimals = max((len(r[c].split('.')[1]) if '.' in r[c] else 0) for r in it[:200])
    num_meta[c] = {'mean': stats[c][0], 'sd': stats[c][1], 'min': v[0], 'p25': q(v, .25), 'median': q(v, .5),
                   'p75': q(v, .75), 'max': v[-1], 'decimals': min(decimals, 2),
                   'spearman': assoc[c]['spearman']}
cat_meta = {c: {'levels': cat_levels[c], 'share_high_critical': assoc[c]['share_high_critical'],
                'mode': Counter(r[c].strip() or 'Missing' for r in it).most_common(1)[0][0]} for c in categorical}

imp = S1['importance_best']; rank = {c: i + 1 for i, c in enumerate(imp)}
fmeta = {}
for c in factors:
    m = {'label': c.replace('_', ' ').replace('USD', '(USD)'), 'type': 'numeric' if c in numeric else 'categorical',
         'importance': imp[c], 'importance_rank': rank[c]}
    if c in CROSSWALK:
        quad = PUB_Q(CROSSWALK[c][0])
        m.update({'risk_items': CROSSWALK[c], 'risk_topic': ITEM_TOPIC[c], 'quadrant': quad,
                  'quadrant_name': QNAME[quad], 'control': Q_CONTROL[quad]})
    fmeta[c] = m

def record(r):
    return {c: (float(r[c]) if c in numeric else (r[c].strip() or 'Missing')) for c in factors}
# two real records from the dataset, as worked examples (actual label shown next to the prediction)
def pick(level, want):
    for r, yy in zip(it, y_all):
        if LEVELS[yy] == level and LEVELS[pred_lr(W, [encode_lr(r, stats)])[0]] == want: return r
ex_crit, ex_low = pick('Critical', 'Critical'), pick('Low', 'Low')
typical = {c: (num_meta[c]['median'] if c in numeric else cat_meta[c]['mode']) for c in factors}
demo = dict(typical)
demo.update({   # a made-up project for the supervisor demo (typical project with several known problems)
    'Methodology_Used': 'Scrum', 'Complexity_Score': 7.2, 'Team_Turnover_Rate': 0.35,
    'Team_Experience_Level': 'Junior', 'Technology_Familiarity': 'New', 'Tech_Environment_Stability': 'Mixed',
    'Org_Process_Maturity': 'Ad-hoc', 'Stakeholder_Engagement_Level': 'Low', 'Requirement_Stability': 'Volatile'})
presets = [
    {'id': 'demo', 'name': 'Demo: bank app re-platform (made up)',
     'note': 'An invented Scrum project: a typical project, except for a junior team with high turnover, technology new to the team, '
             'an ad-hoc process, low stakeholder engagement, volatile requirements and high complexity.',
     'values': demo},
    {'id': 'typical', 'name': 'Typical agile IT project',
     'note': 'Every factor at its most common value (median or most frequent level) in the 1,381 projects.',
     'values': typical},
    {'id': 'real_critical', 'name': f"Dataset project {ex_crit['Project_ID']} (labelled Critical)",
     'note': 'A real record from the simulated dataset. Its label in the data is Critical.', 'values': record(ex_crit),
     'actual': 'Critical'},
    {'id': 'real_low', 'name': f"Dataset project {ex_low['Project_ID']} (labelled Low)",
     'note': 'A real record from the simulated dataset. Its label in the data is Low.', 'values': record(ex_low),
     'actual': 'Low'},
]

runs = S1['runs']
def mean_cls(model, k, kind):
    v = []
    for r in runs:
        cm = r[model]['confusion']
        tp = cm[k][k]; col = sum(cm[i][k] for i in range(4)); row = sum(cm[k])
        v.append(tp / col if kind == 'precision' and col else tp / row if kind == 'recall' and row else 0)
    return statistics.fmean(v)
evidence = {
    'n_projects': len(it), 'n_test': runs[0]['n_test'], 'n_train': runs[0]['n_train'], 'seeds': [r['seed'] for r in runs],
    'class_counts': {LEVELS[k]: y_all.count(k) for k in range(4)},
    'summary': S1['summary'], 'refinement': {k: S1R['summary'][k] for k in ('lr_weighted', 'lr_top12', 'transfer_non_it', 'by_method', 'h1_max_p')},
    'per_class': {m: {LEVELS[k]: {'precision': mean_cls(m, k, 'precision'), 'recall': mean_cls(m, k, 'recall'),
                                  'f1': statistics.fmean(r[m]['f1_by_class'][k] for r in runs)} for k in range(4)}
                  for m in ('logreg', 'rf')},
    'confusion_seed11': runs[0]['logreg']['confusion'],
    'per_seed': [{'seed': r['seed'], 'baseline': r['baseline']['macro_f1'], 'logreg': r['logreg']['macro_f1'], 'rf': r['rf']['macro_f1']} for r in runs],
    'importance': [{'factor': c, 'value': v} for c, v in imp.items()],
    'top12_all_splits': S1['top12_in_all_runs'],
    'rank_agreement_models': S1['rank_agreement_models'], 'rank_agreement_assoc': S1['rank_agreement_assoc'],
}
model = {'levels': LEVELS, 'numeric': numeric, 'categorical': categorical, 'factors': factors,
         'weights': W, 'num_meta': num_meta, 'cat_meta': cat_meta, 'factor_meta': fmeta,
         'presets': presets, 'evidence': evidence, 'fit_on_all': {'accuracy': fit['accuracy'], 'macro_f1': fit['macro_f1']}}
out = os.path.join(ROOT, 'dashboard', 'model.js')
with open(out, 'w', encoding='utf-8') as f:
    f.write('// Generated by analysis/export_dashboard_model.py - do not edit by hand.\n')
    f.write('window.RISK_MODEL = ' + json.dumps(model, separators=(',', ':')) + ';\n')
print('wrote', out, os.path.getsize(out), 'bytes')
