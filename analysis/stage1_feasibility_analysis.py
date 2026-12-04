"""
Stage 1 feasibility run — Deliverable 1, Version 6 (Naima Zahur, 2530-6002)

Pure-Python (standard library only) so it runs on any machine without installs.
Dataset: Kaggle "Project management Risk Raw" (Adam, 2025) — simulated records.

Usage:  python3 stage1_feasibility_analysis.py /path/to/project_risk_raw_dataset.csv
Writes: stage1_results.json next to this script.
"""
import csv, json, math, random, sys, os, statistics
from collections import Counter, defaultdict

PATH = sys.argv[1]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stage1_results.json')
LEVELS = ['Low', 'Medium', 'High', 'Critical']
SEEDS = [11, 22, 33, 44, 55]
N_TREES, MAX_DEPTH, MIN_LEAF = 100, 10, 3
PERM_REPEATS = 3

rows = list(csv.DictReader(open(PATH, newline='', encoding='utf-8')))
header = list(rows[0].keys())
factors = [c for c in header if c not in ('Project_ID', 'Project_Type', 'Risk_Level')]
res = {'n_all': len(rows), 'n_cols': len(header), 'n_factors': len(factors)}
res['duplicate_ids'] = len(rows) - len({r['Project_ID'] for r in rows})
res['type_counts'] = Counter(r['Project_Type'] for r in rows)

it = [r for r in rows if r['Project_Type'] == 'IT']
res['n_it'] = len(it)
res['it_methodology'] = Counter(r['Methodology_Used'] for r in it)
res['it_risk'] = Counter(r['Risk_Level'] for r in it)
res['it_missing'] = {c: sum(1 for r in it if r[c].strip() in ('', 'NA', 'NaN', 'nan', 'None')) for c in factors}
res['it_missing'] = {k: v for k, v in res['it_missing'].items() if v}

def isnum(v):
    try:
        float(v); return True
    except ValueError:
        return False

numeric = [c for c in factors if all(isnum(r[c]) for r in it if r[c].strip() not in ('',))]
categorical = [c for c in factors if c not in numeric]
res['numeric_factors'], res['categorical_factors'] = numeric, categorical
y_all = [LEVELS.index(r['Risk_Level']) for r in it]

# ---------- RQ2: associations ----------
def ranks(xs):
    idx = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs); i = 0
    while i < len(idx):
        j = i
        while j + 1 < len(idx) and xs[idx[j + 1]] == xs[idx[i]]: j += 1
        for k in range(i, j + 1): r[idx[k]] = (i + j) / 2 + 1
        i = j + 1
    return r

def pearson(a, b):
    ma, mb = statistics.fmean(a), statistics.fmean(b)
    sa = math.sqrt(sum((x - ma) ** 2 for x in a)); sb = math.sqrt(sum((x - mb) ** 2 for x in b))
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (sa * sb) if sa and sb else 0.0

def spearman(a, b): return pearson(ranks(a), ranks(b))

def p_two_sided_from_r(r, n):
    # t approximation; normal tail for large df
    if abs(r) >= 1: return 0.0
    t = r * math.sqrt((n - 2) / (1 - r * r))
    return math.erfc(abs(t) / math.sqrt(2))

assoc = {}
for c in numeric:
    xs = [float(r[c]) for r in it]
    rho = spearman(xs, y_all)
    assoc[c] = {'type': 'numeric', 'spearman': round(rho, 3), 'p': p_two_sided_from_r(rho, len(xs))}
for c in categorical:
    groups = defaultdict(list)
    for r, yy in zip(it, y_all): groups[r[c].strip() or 'Missing'].append(1 if yy >= 2 else 0)
    shares = {k: round(sum(v) / len(v), 3) for k, v in groups.items()}
    # chi-square of category x (High/Critical vs not); Cramer's V as effect size
    n = len(it); tot_hi = sum(1 for yy in y_all if yy >= 2)
    chi = 0.0
    for v in groups.values():
        for obs, exp in ((sum(v), len(v) * tot_hi / n), (len(v) - sum(v), len(v) * (n - tot_hi) / n)):
            chi += (obs - exp) ** 2 / exp if exp else 0
    assoc[c] = {'type': 'categorical', 'share_high_critical': shares, 'cramers_v': round(math.sqrt(chi / n), 3)}
res['assoc'] = assoc

# ---------- encodings ----------
cat_levels = {c: sorted({r[c].strip() or 'Missing' for r in it}) for c in categorical}

def encode_lr(r, stats):
    x = []
    for c in numeric:
        m, s = stats[c]; x.append((float(r[c]) - m) / s if s else 0.0)
    for c in categorical:
        v = r[c].strip() or 'Missing'
        for lv in cat_levels[c][1:]: x.append(1.0 if v == lv else 0.0)
    return x

lr_cols = numeric + [f'{c}={lv}' for c in categorical for lv in cat_levels[c][1:]]
lr_owner = numeric + [c for c in categorical for _ in cat_levels[c][1:]]

def encode_tree(r):
    return [float(r[c]) if c in numeric else float(cat_levels[c].index(r[c].strip() or 'Missing')) for c in factors]

# ---------- metrics ----------
def metrics(y, p):
    acc = sum(a == b for a, b in zip(y, p)) / len(y)
    f1s = []
    for k in range(4):
        tp = sum(1 for a, b in zip(y, p) if a == k and b == k)
        fp = sum(1 for a, b in zip(y, p) if a != k and b == k)
        fn = sum(1 for a, b in zip(y, p) if a == k and b != k)
        pr = tp / (tp + fp) if tp + fp else 0; rc = tp / (tp + fn) if tp + fn else 0
        f1s.append(2 * pr * rc / (pr + rc) if pr + rc else 0)
    within1 = sum(abs(a - b) <= 1 for a, b in zip(y, p)) / len(y)
    cm = [[sum(1 for a, b in zip(y, p) if a == i and b == j) for j in range(4)] for i in range(4)]
    return {'accuracy': acc, 'macro_f1': sum(f1s) / 4, 'within_one': within1, 'f1_by_class': f1s, 'confusion': cm}

# ---------- logistic regression (multinomial, L2, full-batch gradient descent) ----------
def train_lr(X, y, iters=400, lr=0.5, l2=1e-3):
    d = len(X[0]); W = [[0.0] * (d + 1) for _ in range(4)]; n = len(X)
    for _ in range(iters):
        G = [[0.0] * (d + 1) for _ in range(4)]
        for xi, yi in zip(X, y):
            z = [w[d] + sum(wj * xj for wj, xj in zip(w, xi)) for w in W]
            m = max(z); e = [math.exp(v - m) for v in z]; s = sum(e)
            for k in range(4):
                g = e[k] / s - (1 if k == yi else 0)
                Gk = G[k]
                for j, xj in enumerate(xi):
                    if xj: Gk[j] += g * xj
                Gk[d] += g
        for k in range(4):
            for j in range(d + 1):
                W[k][j] -= lr * (G[k][j] / n + (l2 * W[k][j] if j < d else 0))
    return W

def pred_lr(W, X):
    d = len(X[0]); out = []
    for xi in X:
        z = [w[d] + sum(wj * xj for wj, xj in zip(w, xi)) for w in W]
        out.append(max(range(4), key=lambda k: z[k]))
    return out

# ---------- random forest (CART, Gini) ----------
def gini(cnt, n): return 1 - sum((c / n) ** 2 for c in cnt) if n else 0

def build(X, y, idx, depth, rng, mtry):
    cnt = [0] * 4
    for i in idx: cnt[y[i]] += 1
    if depth >= MAX_DEPTH or len(idx) < 2 * MIN_LEAF or max(cnt) == len(idx):
        return ('leaf', max(range(4), key=lambda k: cnt[k]))
    best = None; n = len(idx); parent = gini(cnt, n)
    for f in rng.sample(range(len(X[0])), mtry):
        order = sorted(idx, key=lambda i: X[i][f])
        left = [0] * 4; right = cnt[:]
        for pos in range(n - 1):
            k = y[order[pos]]; left[k] += 1; right[k] -= 1
            nl = pos + 1
            if nl < MIN_LEAF or n - nl < MIN_LEAF: continue
            a, b = X[order[pos]][f], X[order[pos + 1]][f]
            if a == b: continue
            gain = parent - (nl * gini(left, nl) + (n - nl) * gini(right, n - nl)) / n
            if best is None or gain > best[0]: best = (gain, f, (a + b) / 2)
    if best is None or best[0] <= 0: return ('leaf', max(range(4), key=lambda k: cnt[k]))
    _, f, thr = best
    L = [i for i in idx if X[i][f] <= thr]; R = [i for i in idx if X[i][f] > thr]
    return ('node', f, thr, build(X, y, L, depth + 1, rng, mtry), build(X, y, R, depth + 1, rng, mtry))

def tpred(t, x):
    while t[0] == 'node': t = t[3] if x[t[1]] <= t[2] else t[4]
    return t[1]

def train_rf(X, y, seed):
    rng = random.Random(seed); mtry = max(1, int(math.sqrt(len(X[0])))); trees = []
    for _ in range(N_TREES):
        boot = [rng.randrange(len(X)) for _ in range(len(X))]
        trees.append(build(X, y, boot, 0, rng, mtry))
    return trees

def pred_rf(trees, X):
    out = []
    for x in X:
        v = [0] * 4
        for t in trees: v[tpred(t, x)] += 1
        out.append(max(range(4), key=lambda k: v[k]))
    return out

# ---------- stratified split ----------
def split(seed):
    rng = random.Random(seed); tr, te = [], []
    for k in range(4):
        ids = [i for i, yy in enumerate(y_all) if yy == k]; rng.shuffle(ids)
        cut = round(len(ids) * 0.3); te += ids[:cut]; tr += ids[cut:]
    return sorted(tr), sorted(te)

def permutation_importance(predict, Xte, yte, owners, base, rng):
    imp = {}
    for c in sorted(set(owners)):
        cols = [j for j, o in enumerate(owners) if o == c]; drops = []
        for _ in range(PERM_REPEATS):
            perm = list(range(len(Xte))); rng.shuffle(perm)
            Xp = [row[:] for row in Xte]
            for i, pi in enumerate(perm):
                for j in cols: Xp[i][j] = Xte[pi][j]
            drops.append(base - metrics(yte, predict(Xp))['macro_f1'])
        imp[c] = statistics.fmean(drops)
    return imp

runs = []
for s in SEEDS:
    tr, te = split(s); ytr = [y_all[i] for i in tr]; yte = [y_all[i] for i in te]
    stats = {}
    for c in numeric:
        v = [float(it[i][c]) for i in tr]; stats[c] = (statistics.fmean(v), statistics.pstdev(v))
    Xtr_lr = [encode_lr(it[i], stats) for i in tr]; Xte_lr = [encode_lr(it[i], stats) for i in te]
    Xtr_t = [encode_tree(it[i]) for i in tr]; Xte_t = [encode_tree(it[i]) for i in te]
    maj = Counter(ytr).most_common(1)[0][0]
    m_base = metrics(yte, [maj] * len(yte))
    W = train_lr(Xtr_lr, ytr); m_lr = metrics(yte, pred_lr(W, Xte_lr))
    trees = train_rf(Xtr_t, ytr, s); m_rf = metrics(yte, pred_rf(trees, Xte_t))
    run = {'seed': s, 'n_train': len(tr), 'n_test': len(te), 'test_critical': yte.count(3),
           'baseline': m_base, 'logreg': m_lr, 'rf': m_rf}
    rng = random.Random(s * 7)
    run['perm_lr'] = permutation_importance(lambda X: pred_lr(W, X), Xte_lr, yte, lr_owner, m_lr['macro_f1'], rng)
    run['perm_rf'] = permutation_importance(lambda X: pred_rf(trees, X), Xte_t, yte, factors, m_rf['macro_f1'], rng)
    runs.append(run)
    print(f"seed {s}: base F1 {m_base['macro_f1']:.3f} | LR acc {m_lr['accuracy']:.3f} F1 {m_lr['macro_f1']:.3f} | "
          f"RF acc {m_rf['accuracy']:.3f} F1 {m_rf['macro_f1']:.3f}", flush=True)
res['runs'] = runs

def summ(key, met):
    v = [r[key][met] for r in runs]; return {'mean': statistics.fmean(v), 'min': min(v), 'max': max(v)}
res['summary'] = {m: {k: summ(m, k) for k in ('accuracy', 'macro_f1', 'within_one')} for m in ('baseline', 'logreg', 'rf')}
best = 'logreg' if res['summary']['logreg']['macro_f1']['mean'] >= res['summary']['rf']['macro_f1']['mean'] else 'rf'
res['best_model'] = best
key = 'perm_lr' if best == 'logreg' else 'perm_rf'
mean_imp = {c: statistics.fmean(r[key][c] for r in runs) for c in factors}
res['importance_best'] = dict(sorted(mean_imp.items(), key=lambda kv: -kv[1]))
other = 'perm_rf' if key == 'perm_lr' else 'perm_lr'
mean_other = {c: statistics.fmean(r[other][c] for r in runs) for c in factors}
res['importance_other'] = dict(sorted(mean_other.items(), key=lambda kv: -kv[1]))
res['rank_agreement_models'] = spearman([mean_imp[c] for c in factors], [mean_other[c] for c in factors])
# agreement of the model ranking with simple association strength
strength = {c: abs(assoc[c]['spearman']) if assoc[c]['type'] == 'numeric' else assoc[c]['cramers_v'] for c in factors}
res['rank_agreement_assoc'] = spearman([mean_imp[c] for c in factors], [strength[c] for c in factors])
# stability of top-12 across seeds
tops = [set(sorted(factors, key=lambda c: -r[key][c])[:12]) for r in runs]
res['top12_in_all_runs'] = sorted(set.intersection(*tops))

# ---------- H2 power simulation (48 factors, Spearman, one-sided alpha .05) ----------
def power(rho, n=48, sims=4000, seed=7):
    rng = random.Random(seed); crit = 1.6449; hits = 0
    for _ in range(sims):
        a = [rng.gauss(0, 1) for _ in range(n)]
        b = [rho * x + math.sqrt(1 - rho * rho) * rng.gauss(0, 1) for x in a]
        r = spearman(a, b); z = math.atanh(max(min(r, 0.999), -0.999)) * math.sqrt((n - 3) / 1.06)
        hits += z > crit
    return hits / sims
res['power_h2'] = {str(r): power(r) for r in (0.3, 0.35, 0.4, 0.5)}
json.dump(res, open(OUT, 'w'), indent=1, default=lambda o: dict(o))
print('best model:', best, '| model-rank agreement', round(res['rank_agreement_models'], 3),
      '| power', res['power_h2'])
