"""Test a slot-weighted ban heuristic against frozen V5 on identical opening states."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

import pandas as pd

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parents[1]/'src'))
from analysis_data import load_clean_tables


def main():
    _, matches, _ = load_clean_tables()
    archive = OUT.parent/'ban_hybrid_trial_20261128/features.jsonl'
    rows = [json.loads(line) for line in archive.read_text(encoding='utf8').splitlines()]
    manifests = json.loads((OUT.parent/'ban_phase_comparison_20261128/results.json').read_text(
        encoding='utf8'))['manifest']
    metrics = defaultdict(lambda: defaultdict(list))
    replies = defaultdict(list)
    for series in manifests:
        meta = series['snapshot']
        history = matches[matches.gameid.isin(series['training_gameids'])].copy()
        dates = pd.to_datetime(history.date, utc=True)
        anchor = pd.Timestamp(meta['data_through'])
        history = history[dates.between(anchor-pd.Timedelta(days=meta['lookback_days']),anchor)
                          & history.patch.astype(int).eq(int(meta['dataset_patch'].split('.')[0]))]
        assert history.gameid.nunique() == meta['history_games']
        counts = defaultdict(Counter)
        for g in history.itertuples():
            age = (anchor-pd.to_datetime(g.date,utc=True)).total_seconds()/86400
            counts[int(g.firstPick)][g.pick1] += 2**(-age/meta['half_life_days'])
        for row in (r for r in rows if r['series_id']==series['series_id']):
            split = row['split']
            pool = row['candidate_pool']
            enemy_first = int(row['slot'].startswith('S'))
            freq = counts[enemy_first]
            f = row['features']
            # Discount positive denial when the enemy seldom takes that option at its next slot.
            # A negative net value already indicates an own-side cost.
            def value(c):
                base = f[c]['context_score']
                return base * freq[c] / max(freq.values()) if base > 0 else base
            order = sorted(pool,key=lambda c:(f[c]['tier'],-value(c),c))
            game = matches[matches.gameid.eq(row['gameid'])].set_index('teamname')
            win = bool(game.loc[row['actor_team'],'result'])
            for method, top in [('v5',row['methods']['v5']['top5']),('trial',order[:5])]:
                metrics[split][method].append((row['gameid'],row['target'],row['target'] in top,win))
            # Only the last ban before the immediate enemy first pick has no intervening move.
            if row['turn']==6 and enemy_first:
                remaining = sorted((c for c in pool if c!=row['target'] and freq[c]>0),key=lambda c:(-freq[c],c))
                actual = game.loc[row['opponent_team'],'pick1']
                replies[split].append((actual in remaining, remaining[:1]==[actual], actual in remaining[:5]))
    result = {}
    for split,methods in metrics.items():
        result[split] = {}
        for method, obs in methods.items():
            by_game = defaultdict(int)
            totals = Counter()
            hits = Counter()
            for game,champ,hit,won in obs:
                by_game[game] += int(hit)*(1 if won else -1)
                totals[champ] += 1
                hits[champ] += hit
            result[split][method] = dict(n=len(obs), hits5=sum(hits.values()),
                macro5=sum(hits[c]/n for c,n in totals.items())/len(totals),
                winner_more=sum(v>0 for v in by_game.values()), loser_more=sum(v<0 for v in by_game.values()),
                tied=sum(v==0 for v in by_game.values()))
        result[split]['immediate_reply'] = dict(n=len(replies[split]),
            **{k:sum(r[i] for r in replies[split]) for i,k in enumerate(('covered','top1','top5'))})
    (OUT/'response_results.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    print(result)


if __name__ == '__main__':
    main()
