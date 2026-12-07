"""Learn opening-ban ranking weights from earlier series on frozen legal pools."""
import json
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.special import logsumexp
from scipy.stats import rankdata


OUT = Path(__file__).resolve().parent
SOURCE = OUT.parent / 'ban_hybrid_trial_20261128' / 'features.jsonl'


def prepare(row):
    names = row['candidate_pool']
    assert set(names) == {k for k, v in row['features'].items() if v['origin'] == 'v5'}
    features = [row['features'][c] for c in names]
    matrix = np.array([[f['context_score'], f['phase1_bans'], f['total_bans']] for f in features])
    matrix = rankdata(matrix, axis=0) / len(names)
    return names, matrix


def run():
    rows = [json.loads(line) for line in SOURCE.read_text(encoding='utf-8').splitlines()]
    dev = [r for r in rows if r['split'] == 'validation']
    test = [r for r in rows if r['split'] == 'test']
    assert max(r['date'] for r in dev) < min(r['date'] for r in test)
    assert {r['series_id'] for r in dev}.isdisjoint(r['series_id'] for r in test)
    examples = []
    for r in dev:
        names, x = prepare(r)
        if r['target'] in names:
            examples.append((x, names.index(r['target'])))

    def objective(weights):
        loss, gradient = 0., np.zeros_like(weights)
        for x, target in examples:
            scores = x @ weights
            norm = logsumexp(scores)
            loss += norm - scores[target]
            gradient += np.exp(scores - norm) @ x - x[target]
        return loss / len(examples), gradient / len(examples)

    fit = minimize(objective, np.zeros(3), jac=True, method='BFGS')
    if not fit.success:
        raise RuntimeError(fit.message)
    results = {'feature_order': ['context', 'opening_bans', 'all_bans'],
               'weights': fit.x.tolist(), 'training_covered': len(examples)}
    for split, group in [('development', dev), ('test', test)]:
        ranks = {'v5': [], 'opening_frequency': [], 'learned': []}
        for r in group:
            names, x = prepare(r)
            ranks['v5'].append(r['methods']['v5']['rank'])
            for method, scores in [('opening_frequency', x[:, 1]), ('learned', x @ fit.x)]:
                order = sorted(range(len(names)), key=lambda i: (-scores[i], names[i]))
                ranked = [names[i] for i in order]
                ranks[method].append(ranked.index(r['target']) + 1 if r['target'] in ranked else None)
        results[split] = {'queries': len(group), 'series': len({r['series_id'] for r in group}),
                          'covered': sum(r['target'] in r['candidate_pool'] for r in group),
                          'hits': {m: {k: sum(v is not None and 1 <= v <= k for v in vs)
                                       for k in (1, 3, 5)} for m, vs in ranks.items()}}
        for key in ('target', 'slot'):
            slices = {}
            for label in sorted({r[key] for r in group}):
                indices = [i for i, r in enumerate(group) if r[key] == label]
                slices[label] = {'n': len(indices), 'hits5': {
                    method: sum(vs[i] is not None and 1 <= vs[i] <= 5 for i in indices)
                    for method, vs in ranks.items()}}
            results[split][key] = slices
            if key == 'target':
                results[split]['macro_recall5'] = {
                    method: np.mean([s['hits5'][method] / s['n'] for s in slices.values()])
                    for method in ranks}
    (OUT / 'results.json').write_text(json.dumps(results, indent=2) + '\n', encoding='utf-8')
    print({k: results['test'][k] for k in ('queries', 'covered', 'hits', 'macro_recall5')})


if __name__ == '__main__':
    run()
