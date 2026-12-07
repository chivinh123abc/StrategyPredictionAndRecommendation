"""Opening-ban simulation trial, compared on the prior Worlds replay's chronological test set."""
import itertools
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT/'src'), str(ROOT/'src/07_recommender')]
from analysis_data import load_clean_tables
from ban_planner import BanPlanner
from content_based import ContentBasedRecommender
from draft_advisor import AdvisorPolicy, DraftAdvisor
from draft_meta import MetaPolicy
from historical_recommender import HistoricalRecommender
from simulate_draft_match import DraftState


def options(planner, state, side, counts):
    rows = planner.contextual(state, side)
    if not rows or rows[0]['ban_evidence']['requires_review']:
        return [], []
    names = [r['champion'] for r in rows[:5] if not r['ban_evidence']['requires_review']]
    slot = (side == state.first_side, len(state.bans[side]) + 1)
    weights = [counts[slot][name] for name in names]
    if not sum(weights):
        weights[0] = 1
    return names, weights


def summarize(items):
    if not items:
        return {'n': 0}
    result = {'n': len(items), 'champions': len({r['target'] for r in items}),
              'top5_coverage': mean(r['covered'] for r in items)}
    for key in ('current', 'trial'):
        by_champ = defaultdict(list)
        for r in items:
            by_champ[r['target']].append(r[key])
        result[key] = {'micro': mean(r[key] for r in items),
                       'macro': mean(mean(v) for v in by_champ.values())}
    return result


TRIAL_RUNS = ['trial'] + [f'trial_{i}' for i in range(1, 8)]


def main():
    source = HERE.parent/'ban_phase_comparison_20261128'
    manifests = json.loads((source/'results.json').read_text('utf8'))['manifest']
    queries = defaultdict(lambda: defaultdict(list))
    for line in (source/'queries.jsonl').read_text('utf8').splitlines():
        q = json.loads(line)
        queries[q['series_id']][q['gameid']].append(q)
    _, matches, players = load_clean_tables()
    moves, games = [], []
    for m in manifests:
        if m['split'] != 'test':
            continue
        ids = set(m['training_gameids'])
        assert not ids.intersection(m['target_gameids'])
        past = matches[matches.gameid.isin(ids)]
        pp = players[players.gameid.isin(ids)]
        advisor = DraftAdvisor(historical=HistoricalRecommender.from_frames(past, pp, min_games=1),
                               content=ContentBasedRecommender(players=pp, min_games=5),
                               policy=AdvisorPolicy(candidate_min_games=1),
                               meta_policy=MetaPolicy(as_of=m['cutoff']), explain_matchups=False)
        snap = advisor.context('WLDS')[0]
        counts = defaultdict(Counter)
        for t in snap.matches[snap.matches.gameid.isin(snap.patch_games)].itertuples():
            if t.firstPick not in (0, 1):
                continue
            for j in (1, 2, 3):
                counts[(bool(t.firstPick), j)][getattr(t, f'ban{j}')] += 1
        for gid, opening in queries[m['series_id']].items():
            opening.sort(key=lambda q: q['turn'])
            assert len(opening) == 6
            first = opening[0]
            # Blue represents first-pick side in this replay; contextual v5 operates on F/S.
            teams = {'blue': first['actor_team'], 'red': first['opponent_team']}
            rosters = {s: (snap.roster(t) or {}).get('players', {}) for s,t in teams.items()}
            planner = BanPlanner(advisor, rosters, teams, 'WLDS')
            result = dict(series=m['series_id'], game=gid, first=teams['blue'], second=teams['red'])
            for method in ['actual','current',*TRIAL_RUNS]:
                state = DraftState(first_side='blue', used_champions=first['used_champions'])
                sequence = []
                rng = random.Random(f'opening-v1/{gid}/{method}')
                for q,(side, action) in zip(opening,state.schedule):
                    assert action == 'ban' and teams[side] == q['actor_team']
                    names, weights = options(planner,state,side,counts)
                    target = q['target']
                    if method == 'actual':
                        assert not names or names[0] == q['methods']['v5']['top5'][0]
                        moves.append(dict(turn=q['turn'],target=target,covered=target in names,
                                          support=counts[(side=='blue',len(state.bans[side])+1)][target],
                                          current=int(bool(names) and names[0]==target),
                                          trial=weights[names.index(target)]/sum(weights) if target in names else 0))
                        champ = target
                    elif not names:
                        break
                    elif method == 'current':
                        champ = names[0]
                    else:
                        champ = rng.choices(names, weights=weights, k=1)[0]
                    state.apply(side,action,champ)
                    sequence.append(champ)
                result[method] = sequence
            games.append(result)
        print(f"Replayed {len(games)} games",flush=True)
    complete = [g for g in games if all(len(g[m])==6 for m in ['current',*TRIAL_RUNS])]
    pairs = [(a,b) for a,b in itertools.combinations(complete,2)
             if (a['series'],a['first'])==(b['series'],b['first'])]
    def overlap(a,b):
        return len(set(a)&set(b))
    metrics = dict(games=len(games),complete=len(complete),pairs=len(pairs),turn=summarize(moves),
                   by_turn={i:summarize([r for r in moves if r['turn']==i]) for i in range(1,7)},
                   sparse=summarize([r for r in moves if r['support']<5]),
                   repeat={m:mean(overlap(a[m],b[m]) for a,b in pairs) for m in ('actual','current','trial')},
                   match_set={m:mean(overlap(g[m],g['actual']) for g in complete) for m in ('current','trial')})
    for metric,values in [('repeat',[mean(overlap(a[m],b[m]) for a,b in pairs) for m in TRIAL_RUNS]),
                          ('match_set',[mean(overlap(g[m],g['actual']) for g in complete) for m in TRIAL_RUNS])]:
        metrics[metric]['trial']=mean(values)
        metrics[metric]['seed_range']=[min(values),max(values)]
    metrics['series']=len({g['series'] for g in games})
    metrics['seeds']=len(TRIAL_RUNS)
    (HERE/'results.json').write_text(json.dumps(dict(metrics=metrics,games=games),indent=2),encoding='utf8')
    print(json.dumps(metrics),flush=True)


if __name__=='__main__':
    main()
