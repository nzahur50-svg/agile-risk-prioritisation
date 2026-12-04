"""
Stage 2 analysis: practitioner ratings of the adopted Wallace & Keil (2004) risk items
-> agreement, practitioner ranking, H2 test, Keil et al. (1998) importance x control grid.
(Naima Zahur, 2530-6002). Standard library only.

Instrument (adopted, not newly developed):
  * Items: the 53 software project risk factors of Wallace & Keil (2004, Commun. ACM 47(4), 68-73),
    the item pool used by Wallace, Keil & Rai (2004, Decision Sciences 35(2), 289-321), numbered
    1-53 in the order of their published table (quadrant 1 items first).
  * Rating dimensions: perceived importance and perceived level of control, the two dimensions of
    the risk categorisation framework of Keil, Cule, Lyytinen & Schmidt (1998, Commun. ACM 41(11), 76-83).
  * Scale: 1-7 (as in Wallace & Keil, 2004), plus "Don't know".

Usage:  python3 stage2_practitioner_analysis.py responses.csv
Input:  the Google Forms export. A rating column is recognised when its header contains
        "Importance" or "Control" and an item number 1-53 (e.g. "Importance [12. ...]" or "control_12").
        Ratings must start with a digit 1-7; anything else is treated as missing.
        An attention-check column is recognised by "attention" in its header; correct answer = 4.
Needs:  stage1_results.json in the same folder (model importance of the dataset factors).
Writes: stage2_results.json next to this script.
"""
import csv, json, math, os, random, re, statistics, sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
S1 = json.load(open(os.path.join(HERE, 'stage1_results.json')))
ITEMS = list(range(1, 54))
SCALE_MAX, MID, ATTN = 7, 4, 4

# Published a-priori quadrant of each item (Wallace & Keil, 2004, table): 1 customer mandate,
# 2 scope and requirements, 3 execution, 4 environment.
PUB_QUADRANT = {i: 1 for i in range(1, 9)} | {i: 2 for i in range(9, 19)} | \
               {i: 3 for i in range(19, 47)} | {i: 4 for i in range(47, 54)}
QNAME = {1: 'customer mandate', 2: 'scope and requirements', 3: 'execution', 4: 'environment'}

# Crosswalk fixed BEFORE data collection: dataset factor -> instrument item numbers (paraphrased topic).
CROSSWALK = {
    'Stakeholder_Engagement_Level': [1, 5, 6],      # user participation, commitment, cooperation
    'Executive_Sponsorship': [7, 8],                # top-management / organisational commitment
    'Requirement_Stability': [11, 14],              # changing / unclear requirements
    'Change_Request_Frequency': [12],               # changing scope / objectives
    'Team_Experience_Level': [19, 21],              # training and experience of team
    'Team_Turnover_Rate': [23],                     # team turnover
    'Technology_Familiarity': [24, 35],             # unfamiliar tools / technology new to the team
    'Complexity_Score': [29, 30],                   # technical and task complexity
    'Stakeholder_Count': [31],                      # many user departments affected
    'Project_Budget_USD': [32],                     # one of the largest projects
    'Integration_Complexity': [33],                 # many links to other systems
    'Tech_Environment_Stability': [34],             # immature technology
    'Org_Process_Maturity': [36],                   # no effective PM methodology
    'Schedule_Pressure': [37],                      # inadequate schedule estimation
    'Resource_Availability': [40],                  # inadequate resource estimation
    'Budget_Utilization_Rate': [43],                # inadequate budget estimation
    'Project_Manager_Experience': [44, 45],         # ineffective / inexperienced PM
    'Communication_Frequency': [46],                # ineffective communication
    'Resource_Contention_Level': [47],              # resources shifted to other priorities
    'Organizational_Change_Frequency': [48, 51],    # management change / restructuring
    'Vendor_Reliability_Score': [52],               # dependency on outside suppliers
    'External_Dependencies_Count': [53],            # many external suppliers
}

def item_of(header):
    m = re.search(r'(?:\[|_|\b)(\d{1,2})(?:[.\]):\s]|$)', header)
    if m and 1 <= int(m.group(1)) <= 53: return int(m.group(1))
    return None

def rating(v):
    m = re.match(r'\s*([1-7])', v or '')
    return int(m.group(1)) if m else None

# ---------- stats helpers ----------
def ranks(a):
    o = sorted(range(len(a)), key=lambda i: a[i]); r = [0.0] * len(a); i = 0
    while i < len(a):
        j = i
        while j + 1 < len(a) and a[o[j + 1]] == a[o[i]]: j += 1
        for k in range(i, j + 1): r[o[k]] = (i + j) / 2 + 1
        i = j + 1
    return r
def pearson(a, b):
    ma, mb = statistics.fmean(a), statistics.fmean(b)
    sa = math.sqrt(sum((x - ma) ** 2 for x in a)); sb = math.sqrt(sum((y - mb) ** 2 for y in b))
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (sa * sb) if sa and sb else 0.0
def spearman(a, b): return pearson(ranks(a), ranks(b))
def chi2_sf(x, k):
    z = ((x / k) ** (1 / 3) - (1 - 2 / (9 * k))) / math.sqrt(2 / (9 * k))
    return 0.5 * math.erfc(z / math.sqrt(2))
def kendalls_w(mat):
    m, n = len(mat), len(mat[0]); R = [ranks(row) for row in mat]
    Rj = [sum(R[i][j] for i in range(m)) for j in range(n)]; mean = m * (n + 1) / 2
    S = sum((r - mean) ** 2 for r in Rj); T = sum(t ** 3 - t for row in mat for t in Counter(row).values())
    W = 12 * S / (m * m * (n ** 3 - n) - m * T); chi = m * (n - 1) * W
    return {'W': W, 'chi2': chi, 'df': n - 1, 'p': chi2_sf(chi, n - 1), 'raters': m}
def fleiss_kappa(counts):
    items = [c for c in counts if sum(c) >= 2]
    P = [(sum(x * x for x in c) - sum(c)) / (sum(c) * (sum(c) - 1)) for c in items]
    tot = sum(sum(c) for c in items); p = [sum(c[k] for c in items) / tot for k in range(len(counts[0]))]
    Pe = sum(x * x for x in p); Pbar = statistics.fmean(P)
    return {'kappa': (Pbar - Pe) / (1 - Pe) if Pe < 1 else float('nan'), 'mean_pct_agreement': Pbar}
def cohen_kappa(a, b, cats):
    n = len(a); po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in cats)
    return (po - pe) / (1 - pe) if pe < 1 else float('nan')
def cronbach_alpha(mat):
    k = len(mat[0])
    if k < 2: return None
    var_items = [statistics.pvariance([r[j] for r in mat]) for j in range(k)]
    var_tot = statistics.pvariance([sum(r) for r in mat])
    return k / (k - 1) * (1 - sum(var_items) / var_tot) if var_tot else None
nanmean = lambda v: statistics.fmean([x for x in v if x is not None]) if any(x is not None for x in v) else float('nan')
nanmed = lambda v: statistics.median([x for x in v if x is not None]) if any(x is not None for x in v) else float('nan')

# ---------- load and screen ----------
rows = list(csv.DictReader(open(sys.argv[1], newline='', encoding='utf-8-sig')))
hdr = list(rows[0].keys())
imp_cols, ctl_cols, att_col = {}, {}, None
for h in hdr:
    hl = h.lower()
    if 'attention' in hl: att_col = h; continue
    it = item_of(h)
    if it is None: continue
    if 'importance' in hl or hl.startswith('imp'): imp_cols[it] = h
    elif 'control' in hl or hl.startswith('ctl'): ctl_cols[it] = h
missing = [i for i in ITEMS if i not in imp_cols or i not in ctl_cols]
if missing: sys.exit(f'Rating columns not found for items {missing}; check the headers.')

out = {'received': len(rows), 'excluded': Counter()}
valid = []
for r in rows:
    imp = {i: rating(r[imp_cols[i]]) for i in ITEMS}; ctl = {i: rating(r[ctl_cols[i]]) for i in ITEMS}
    vals = list(imp.values()) + list(ctl.values())
    if att_col and rating(r[att_col]) != ATTN: out['excluded']['attention'] += 1; continue
    if sum(v is None for v in vals) > 0.2 * len(vals): out['excluded']['>20% blank'] += 1; continue
    if len({v for v in vals if v is not None}) == 1: out['excluded']['straight-lining'] += 1; continue
    valid.append((imp, ctl, r))
out['excluded'] = dict(out['excluded']); out['valid'] = len(valid)
print(f"received {out['received']}, valid {out['valid']}, excluded {out['excluded']}")
if len(valid) < 3: sys.exit('Too few valid responses to analyse.')

# ---------- item-level results with bootstrap intervals ----------
imp_mean = {i: nanmean([v[0][i] for v in valid]) for i in ITEMS}
ctl_mean = {i: nanmean([v[1][i] for v in valid]) for i in ITEMS}
ctl_med = {i: nanmed([v[1][i] for v in valid]) for i in ITEMS}
rng = random.Random(2026); B = 2000; boot = {i: [] for i in ITEMS}
F = list(CROSSWALK); model_vec = [S1['importance_best'][f] for f in F]; boot_rho = []
for _ in range(B):
    s = [valid[rng.randrange(len(valid))] for _ in valid]
    m = {i: nanmean([v[0][i] for v in s]) for i in ITEMS}
    for i in ITEMS: boot[i].append(m[i])
    fv = [statistics.fmean([m[i] for i in CROSSWALK[f]]) for f in F]
    if not any(math.isnan(x) for x in fv): boot_rho.append(spearman(model_vec, fv))
ci = lambda xs: (sorted(xs)[int(.025 * len(xs))], sorted(xs)[int(.975 * len(xs)) - 1]) if xs else (None, None)
out['items'] = {i: {'published_quadrant': QNAME[PUB_QUADRANT[i]], 'importance_mean': imp_mean[i],
                    'importance_ci95': ci([x for x in boot[i] if not math.isnan(x)]),
                    'control_mean': ctl_mean[i], 'control_median': ctl_med[i]} for i in ITEMS}

# ---------- reliability and agreement ----------
def impute(d):
    mu = statistics.fmean([x for x in d.values() if x is not None]); return [d[i] if d[i] is not None else mu for i in ITEMS]
imp_mat = [impute(v[0]) for v in valid]
out['cronbach_alpha_importance_by_published_quadrant'] = {
    QNAME[q]: cronbach_alpha([[row[i - 1] for i in ITEMS if PUB_QUADRANT[i] == q] for row in imp_mat]) for q in QNAME}
out['kendalls_w_importance'] = kendalls_w(imp_mat)
cat = lambda x: None if x is None else (0 if x <= MID - 1 else (1 if x == MID else 2))
out['fleiss_kappa_control'] = fleiss_kappa([[sum(1 for v in valid if cat(v[1][i]) == k) for k in range(3)] for i in ITEMS])

# ---------- H2: model importance vs practitioner importance on the crosswalk factors ----------
prac = [statistics.fmean([imp_mean[i] for i in CROSSWALK[f]]) for f in F]
rho = spearman(model_vec, prac); n = len(F)
z = math.atanh(max(min(rho, .999), -.999)) * math.sqrt((n - 3) / 1.06)
perm = random.Random(7); P = 10000
hits = sum(spearman(model_vec, perm.sample(prac, len(prac))) >= rho for _ in range(P))
out['H2'] = {'n_factors': n, 'spearman_rho': rho, 'p_one_sided_fisher': 0.5 * math.erfc(z / math.sqrt(2)),
             'p_one_sided_permutation': (hits + 1) / (P + 1), 'rho_ci95_bootstrap_raters': ci(boot_rho)}
out['H2']['supported'] = out['H2']['p_one_sided_permutation'] < .05 and rho > 0
out['H2_sensitivity_random_forest_rho'] = spearman([S1['importance_other'][f] for f in F], prac)
out['crosswalk_factor_scores'] = {f: {'model_importance': S1['importance_best'][f], 'practitioner_importance': p,
                                      'practitioner_control': statistics.fmean([ctl_mean[i] for i in CROSSWALK[f]])}
                                  for f, p in zip(F, prac)}

# ---------- RQ5: Keil et al. (1998) grid from practitioner ratings, vs published quadrants ----------
imp_cut = statistics.median([imp_mean[i] for i in ITEMS]); ctl_cut = statistics.median([ctl_mean[i] for i in ITEMS])
def quad(i):
    hi_imp, hi_ctl = imp_mean[i] >= imp_cut, ctl_mean[i] >= ctl_cut
    return {(True, False): 1, (True, True): 2, (False, True): 3, (False, False): 4}[(hi_imp, hi_ctl)]
prac_q = {i: quad(i) for i in ITEMS}
ACTION = {1: 'escalate (customer mandate)', 2: 'act first (scope and requirements)',
          3: 'fix if cheap (execution)', 4: 'accept and watch (environment)'}
out['grid'] = {ACTION[q]: [i for i in ITEMS if prac_q[i] == q] for q in ACTION}
out['top12_importance_items'] = sorted(ITEMS, key=lambda i: -imp_mean[i])[:12]
out['agreement_with_published_quadrants'] = {
    'cohen_kappa': cohen_kappa([PUB_QUADRANT[i] for i in ITEMS], [prac_q[i] for i in ITEMS], [1, 2, 3, 4]),
    'pct_same': sum(PUB_QUADRANT[i] == prac_q[i] for i in ITEMS) / 53,
    'control_dimension_kappa': cohen_kappa([PUB_QUADRANT[i] in (2, 3) for i in ITEMS],
                                           [prac_q[i] in (2, 3) for i in ITEMS], [True, False])}
prof = [h for h in hdr if h not in imp_cols.values() and h not in ctl_cols.values() and h != att_col and 'timestamp' not in h.lower()]
out['profile'] = {h: dict(Counter(v[2][h] for v in valid).most_common(12)) for h in prof}

json.dump(out, open(os.path.join(HERE, 'stage2_results.json'), 'w'), indent=1)
for k in ('valid', 'cronbach_alpha_importance_by_published_quadrant', 'kendalls_w_importance', 'fleiss_kappa_control',
          'H2', 'H2_sensitivity_random_forest_rho', 'agreement_with_published_quadrants'):
    print(k, json.dumps(out[k], indent=1))
for q, its in out['grid'].items(): print(f'{q}: items {its}')
