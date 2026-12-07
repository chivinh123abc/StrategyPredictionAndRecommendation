"""Replay opening bans with different history lengths on identical legal pools."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

import pandas as pd

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
sys.path.insert(0, str(ROOT))
from src.api import app as api
from simulate_draft_match import DraftState
from analysis_data import load_clean_tables


def main():
    _, matches, _ = load_clean_tables()
    manifests = json.loads((OUT.parent / 'ban_phase_comparison_20261128/results.json').read_text(
        encoding='utf8'))['manifest']
    queries = [json.loads(line) for line in (OUT.parent / 'ban_hybrid_trial_20261128/features.jsonl'
               ).read_text(encoding='utf8').splitlines()]
    games = {}
    for game, g in matches[matches.league.str.upper().eq('WLDS') & matches.patch.eq(16.2)].groupby('gameid'):
        start = pd.to_datetime(g.date, utc=True)
        games[game] = (max(start + pd.to_timedelta(g.gamelength, unit='s')),
                       set(g[['ban1','ban2','ban3']].values.ravel()))
    metrics = defaultdict(lambda: defaultdict(list))
    for series in manifests:
        prior = sorted((games[i] for i in series['training_gameids'] if i in games), key=lambda g:g[0])
        assert prior[-1][0] < pd.Timestamp(series['start'])
        for n in (5, 10, 20, None, 'decay21'):
            counts = Counter()
            history = prior[-n:] if isinstance(n, int) else prior
            for end, bans in history:
                age = (prior[-1][0] - end).total_seconds() / 86400
                weight = 2 ** (-age / 21) if n == 'decay21' else 1
                for champ in bans:
                    counts[champ] += weight
            for row in (q for q in queries if q['series_id'] == series['series_id']):
                pool = row['candidate_pool']
                if n is None:
                    assert all(counts[c] == row['features'][c]['phase1_bans'] for c in pool)
                ranked = sorted(pool, key=lambda c:(-counts[c], c))
                metrics[row['split']][str(n or 'patch')].append(
                    (row['target'], row['target'] in ranked[:5], row['target'] == ranked[0],
                     row['actor_team'] in ('T1', 'Gen.G') and row['opponent_team'] in ('T1', 'Gen.G')))
    result = {}
    for split, methods in metrics.items():
        result[split] = {}
        for method, obs in methods.items():
            totals = Counter(c for c, *_ in obs)
            hits = Counter(c for c,h,*_ in obs if h)
            result[split][method] = dict(n=len(obs), top5=sum(hits.values()), top1=sum(a for _,_,a,_ in obs),
                macro5=sum(hits[c]/v for c,v in totals.items())/len(totals),
                head_to_head_n=sum(p for *_,p in obs),head_to_head_hits=sum(h and p for _,h,_,p in obs))
    settings = api.Settings(region='WLDS', as_of='2026-11-29')
    _, snapshot, names, rosters = api.context(settings)
    state = DraftState(first_side='blue')
    for _ in range(6):
        side, action = state.schedule[len(state.history)]
        champ = api.recommend(state, settings, top_k=1)[0]['champion']
        state.apply(side,action,champ)
    result['runtime'] = dict(metadata=snapshot.metadata(), names=names, rosters=rosters,
        bans=state.bans, team_games={t:int(snapshot.matches.loc[snapshot.matches.teamname.eq(t),'gameid'].nunique())
                                    for t in names.values()})
    (OUT/'results.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n',encoding='utf8')
    print(json.dumps(result,ensure_ascii=True))


if __name__ == '__main__':
    main()
