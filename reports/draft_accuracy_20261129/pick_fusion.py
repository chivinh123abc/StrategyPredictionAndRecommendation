"""Combine archived pick suggestions on identical candidate-role pools and cutoff."""
import json
from collections import Counter, defaultdict
from pathlib import Path

from evaluate import summarize

OUT = Path(__file__).resolve().parent


def main():
    queries = defaultdict(dict)
    source = OUT.parent / 'pick_scoring_comparison/queries.json'
    for q in json.loads(source.read_text(encoding='utf-8')):
        queries[q['partition'], q['gameid'], q['turn']][q['formula']] = q
    outputs = defaultdict(list)
    for (partition, _, _), group in queries.items():
        assert len({q['candidate_role_pool_sha256'] for q in group.values()}) == 1
        target = group['current']['observed_pick']
        record = {'target': target}
        for name, q in group.items():
            assert q['observed_pick'] == target
            record[name] = q['rank'] or 0
        for other in ('simple', 'recent_presence'):
            votes = Counter()
            # Stable sort resolves ties by first appearance in the current suggestions.
            for name in ('current', other):
                for rank, champ in enumerate(group[name]['top5'], 1):
                    votes[champ] += 1 / rank
            top = sorted(votes, key=votes.get, reverse=True)[:5]
            record['fusion_' + other] = top.index(target) + 1 if target in top else 0
        outputs[partition].append(record)
    result = {split: {m: summarize(rows, m) for m in rows[0] if m != 'target'}
              for split, rows in outputs.items()}
    (OUT/'pick_fusion.json').write_text(json.dumps(result, indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
