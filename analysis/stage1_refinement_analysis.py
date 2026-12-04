"""
Deliverable 2 analyses: H1 significance tests, refinements and robustness checks.
(Naima Zahur, 2530-6002)

Reuses the data loading, encoders, models and metrics of stage1_feasibility_analysis.py
(it runs that file's set-up code, everything above its main loop), so both scripts
use the same data, splits and model code. Standard library only.

Usage:  python3 stage1_refinement_analysis.py /path/to/project_risk_raw_dataset.csv
Writes: stage1_refinement_results.json next to this script.
"""
import os, sys, json, math, random, statistics
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'stage1_feasibility_analysis.py'), encoding='utf-8').read()
setup = src.split('\nruns = []')[0]          # definitions + data loading only
g = {'__name__': 'stage1_setup', '__file__': os.path.join(HERE, 'stage1_feasibility_analysis.py')}
exec(compile(setup, 'stage1_setup', 'exec'), g)
G = lambda name: g[name]
it, numeric, categorical, factors = G('it'), G('numeric'), G('categorical'), G('factors')
y_all, SEEDS, LEVELS = G('y_all'), G('SEEDS'), G('LEVELS')
metrics, split, train_lr, pred_lr = G('metrics'), G('split'), G('train_lr'), G('pred_lr')
cat_levels, spearman = G('cat_levels'), G('spearman')
OUT = os.path.join(HERE, 'stage1_refinement_results.json')
out = {}

def stats_for(rows_idx):
    st = {}
    for c in numeric:
        v = [float(it[i][c]) for i in rows_idx]; st[c] = (statistics.fmean(v), statistics.pstdev(v))
    return st

def enc(r, st, keep):
    """encode_lr restricted to the factors in `keep`."""
    x = []
    for c in numeric:
        if c in keep:
            m, s = st[c]; x.append((float(r[c]) - m) / s if s else 0.0)
    for c in categorical:
        if c in keep:
            v = r[c].strip() or 'Missing'
            for lv in cat_levels[c][1:]: x.append(1.0 if v == lv else 0.0)
    return x

def train_lr_weighted(X, y, w_class, iters=400, lr=0.5, l2=1e-3):
    """Same as train_lr, but each training row's gradient is weighted by its class weight."""
    d = len(X[0]); W = [[0.0] * (d + 1) for _ in range(4)]; n = sum(w_class[yi] for yi in y)
    for _ in range(iters):
        Gr = [[0.0] * (d + 1) for _ in range(4)]
        for xi, yi in zip(X, y):
            wi = w_class[yi]
            z = [w[d] + sum(wj * xj for wj, xj in zip(w, xi)) for w in W]
            m = max(z); e = [math.exp(v - m) for v in z]; s = sum(e)
            for k in range(4):
                gk = wi * (e[k] / s - (1 if k == yi else 0)); row = Gr[k]
                for j, xj in enumerate(xi):
                    if xj: row[j] += gk * xj
                row[d] += gk
        for k in range(4):
            for j in range(d + 1):
                W[k][j] -= lr * (Gr[k][j] / n + (l2 * W[k][j] if j < d else 0))
    return W

def strength_on(idx):
    """Association strength of each factor with risk, computed on training rows only."""
    ys = [y_all[i] for i in idx]; out_s = {}
    for c in numeric:
        out_s[c] = abs(spearman([float(it[i][c]) for i in idx], ys))
    for c in categorical:
        tab = Counter(((it[i][c].strip() or 'Missing'), y_all[i]) for i in idx)
        rows_l = sorted({a for a, _ in tab}); n = len(idx)
        rt = {a: sum(tab[(a, k)] for k in range(4)) for a in rows_l}; ct = Counter(ys)
        chi = sum((tab[(a, k)] - rt[a] * ct[k] / n) ** 2 / (rt[a] * ct[k] / n)
                  for a in rows_l for k in range(4) if rt[a] and ct[k])
        out_s[c] = math.sqrt(chi / (n * (min(len(rows_l), 4) - 1))) if len(rows_l) > 1 else 0
    return out_s

def mcnemar_exact(y, p1, p2):
    """Exact two-sided McNemar test on correct/incorrect between two prediction lists."""
    b = sum(1 for a, u, v in zip(y, p1, p2) if u == a and v != a)
    c = sum(1 for a, u, v in zip(y, p1, p2) if u != a and v == a)
    n = b + c; k = min(b, c)
    p = min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n) if n else 1.0
    return {'model_only_right': b, 'other_only_right': c, 'p_value': p}

def boot_diff(y, p1, p2, B=1000, seed=1):
    rng = random.Random(seed); n = len(y); d = []
    for _ in range(B):
        ix = [rng.randrange(n) for _ in range(n)]
        yy = [y[i] for i in ix]
        d.append(metrics(yy, [p1[i] for i in ix])['macro_f1'] - metrics(yy, [p2[i] for i in ix])['macro_f1'])
    d.sort(); return {'mean': statistics.fmean(d), 'lo95': d[int(0.025 * B)], 'hi95': d[int(0.975 * B) - 1]}

ALL = set(factors)
runs = []
for s in SEEDS:
    tr, te = split(s); ytr = [y_all[i] for i in tr]; yte = [y_all[i] for i in te]
    st = stats_for(tr)
    Xtr = [enc(it[i], st, ALL) for i in tr]; Xte = [enc(it[i], st, ALL) for i in te]
    maj = Counter(ytr).most_common(1)[0][0]; p_base = [maj] * len(yte)
    W = train_lr(Xtr, ytr); p_lr = pred_lr(W, Xte)
    run = {'seed': s, 'lr_full': metrics(yte, p_lr)}
    # H1: LR vs always-Medium baseline
    run['h1_mcnemar'] = mcnemar_exact(yte, p_lr, p_base)
    run['h1_boot_f1_diff'] = boot_diff(yte, p_lr, p_base, seed=s)
    # Refinement A: class-weighted LR (inverse class frequency)
    cnt = Counter(ytr); wc = {k: len(ytr) / (4 * cnt[k]) for k in range(4)}
    Ww = train_lr_weighted(Xtr, ytr, wc); p_w = pred_lr(Ww, Xte)
    run['lr_weighted'] = metrics(yte, p_w)
    run['weighted_vs_full_boot'] = boot_diff(yte, p_w, p_lr, seed=s + 1)
    # Refinement B: parsimonious LR on the 12 factors most associated with risk in the TRAINING rows
    sto = strength_on(tr); top12 = sorted(factors, key=lambda c: -sto[c])[:12]
    Xtr12 = [enc(it[i], st, set(top12)) for i in tr]; Xte12 = [enc(it[i], st, set(top12)) for i in te]
    W12 = train_lr(Xtr12, ytr); p_12 = pred_lr(W12, Xte12)
    run['lr_top12'] = metrics(yte, p_12); run['top12_factors'] = top12
    # Robustness: performance by agile method within the test set
    by = {}
    for meth in ('Agile', 'Scrum', 'Kanban'):
        ix = [j for j, i in enumerate(te) if it[i]['Methodology_Used'] == meth]
        by[meth] = {'n': len(ix), **{k: v for k, v in metrics([yte[j] for j in ix], [p_lr[j] for j in ix]).items()
                                     if k in ('accuracy', 'macro_f1', 'within_one')}}
    run['lr_by_method'] = by
    # Transfer: IT-trained LR applied to all non-IT projects (other industries)
    other = [r for r in G('rows') if r['Project_Type'] != 'IT']
    Xo = [enc(r, st, ALL) for r in other]; yo = [LEVELS.index(r['Risk_Level']) for r in other]
    run['transfer_non_it'] = {k: v for k, v in metrics(yo, pred_lr(W, Xo)).items() if k != 'f1_by_class'}
    runs.append(run)
    print(f"seed {s}: LR F1 {run['lr_full']['macro_f1']:.3f} | weighted {run['lr_weighted']['macro_f1']:.3f} | "
          f"top12 {run['lr_top12']['macro_f1']:.3f} | McNemar p {run['h1_mcnemar']['p_value']:.2e} | "
          f"transfer F1 {run['transfer_non_it']['macro_f1']:.3f}", flush=True)

out['runs'] = runs
def sm(path):
    v = [path(r) for r in runs]; return {'mean': statistics.fmean(v), 'min': min(v), 'max': max(v)}
out['summary'] = {
    name: {m: sm(lambda r, n=name, m=m: r[n][m]) for m in ('accuracy', 'macro_f1', 'within_one')}
    for name in ('lr_full', 'lr_weighted', 'lr_top12')}
out['summary']['high_class_f1'] = {name: sm(lambda r, n=name: r[n]['f1_by_class'][2]) for name in ('lr_full', 'lr_weighted', 'lr_top12')}
out['summary']['high_class_recall'] = {name: sm(lambda r, n=name: r[n]['confusion'][2][2] / sum(r[n]['confusion'][2]))
                                       for name in ('lr_full', 'lr_weighted', 'lr_top12')}
out['summary']['critical_recall'] = {name: sm(lambda r, n=name: r[n]['confusion'][3][3] / sum(r[n]['confusion'][3]))
                                     for name in ('lr_full', 'lr_weighted', 'lr_top12')}
out['summary']['h1_max_p'] = max(r['h1_mcnemar']['p_value'] for r in runs)
out['summary']['h1_min_boot_lo'] = min(r['h1_boot_f1_diff']['lo95'] for r in runs)
out['summary']['by_method'] = {m: {k: sm(lambda r, m=m, k=k: r['lr_by_method'][m][k]) for k in ('accuracy', 'macro_f1', 'within_one')}
                               for m in ('Agile', 'Scrum', 'Kanban')}
out['summary']['transfer_non_it'] = {k: sm(lambda r, k=k: r['transfer_non_it'][k]) for k in ('accuracy', 'macro_f1', 'within_one')}
out['summary']['top12_selected_all_seeds'] = sorted(set.intersection(*[set(r['top12_factors']) for r in runs]))
out['n_non_it'] = len([r for r in G('rows') if r['Project_Type'] != 'IT'])
json.dump(out, open(OUT, 'w'), indent=1)
print(json.dumps(out['summary'], indent=1))
