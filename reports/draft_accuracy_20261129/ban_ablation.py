"""Isolate the opening-ban pool and ranking effects on archived Worlds snapshots."""
import json
from pathlib import Path

from evaluate import summarize

OUT = Path(__file__).resolve().parent


def reciprocal(values):
    groups = {}
    for name, value in values.items():
        groups.setdefault(value, []).append(name)
    position = 1
    result = {}
    for value in sorted(groups, reverse=True):
        names = groups[value]
        rank = position + (len(names) - 1) / 2
        result.update(dict.fromkeys(names, 1 / rank))
        position += len(names)
    return result


def main():
    source = OUT.parent / 'ban_hybrid_trial_20261128/features.jsonl'
    rows = []
    for line in source.read_text(encoding='utf-8').splitlines():
        q = json.loads(line)
        observed = q['target']
        row = dict(target=observed, split=q['split'], series=q['series_id'],
                   v5=q['methods']['v5']['rank'] or 0)
        for expanded in (False, True):
            pool = {c: v for c, v in q['features'].items() if expanded or v['origin'] == 'v5'}
            assert set(pool).isdisjoint(q['unavailable'])
            freq = reciprocal({c: v['phase1_bans'] for c, v in pool.items()})
            context = reciprocal({c: v['context_score'] for c, v in pool.items() if v['context_score'] is not None})
            for fusion in (False, True):
                scores = {c: freq[c] + (context.get(c, 0) if fusion else 0) for c in pool}
                order = sorted(pool, key=lambda c: (pool[c]['tier'], -scores[c], c))
                if not expanded and not fusion:
                    assert order[:5] == q['methods']['phase1_ban_frequency']['top5']
                key = ('fusion' if fusion else 'frequency') + ('_expanded' if expanded else '_original')
                row[key] = order.index(observed) + 1 if observed in pool else 0
        rows.append(row)
    result = {}
    for split in ('validation', 'test'):
        group = [r for r in rows if r['split'] == split]
        result[split] = {}
        for method in ('v5', 'frequency_original', 'frequency_expanded', 'fusion_original', 'fusion_expanded'):
            stats = summarize(group, method)
            pairs = [(0 < r[method] <= 5, 0 < r['v5'] <= 5) for r in group]
            stats['gained'] = sum(a and not b for a,b in pairs)
            stats['lost'] = sum(b and not a for a,b in pairs)
            result[split][method] = stats
        if split == 'test':
            champions = {}
            for r in group:
                counts = champions.setdefault(r['target'], {'n': 0, 'v5_hits': 0, 'fusion_hits': 0})
                counts['n'] += 1
                counts['v5_hits'] += int(0 < r['v5'] <= 5)
                counts['fusion_hits'] += int(0 < r['fusion_original'] <= 5)
            (OUT/'opening_champions.json').write_text(json.dumps(champions, indent=2), encoding='utf-8')
    (OUT/'opening_bans.json').write_text(json.dumps(result, indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
