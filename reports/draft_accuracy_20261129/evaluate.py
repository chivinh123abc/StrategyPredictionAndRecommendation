"""Rolling same-patch recommendations for both actions, with paired ablations."""
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

import pandas as pd

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 'src/07_recommender')]
from analysis_data import load_clean_tables
from draft_states import build_states


def phase(row):
    return 1 if row['turn'] <= 12 else 2


def keys(row):
    action = row['action']
    return [action, (action, phase(row)), (action, row['slot']),
            (action, row['actor_team'], phase(row))]


def summarize(rows, method):
    ranks = [row[method] for row in rows]
    hits = [int(0 < rank <= 5) for rank in ranks]
    champions = defaultdict(list)
    for row, hit in zip(rows, hits):
        champions[row['target']].append(hit)
    return dict(n=len(rows), hits=sum(hits), recall5=mean(hits),
                macro5=mean(mean(values) for values in champions.values()),
                recall1=mean(rank == 1 for rank in ranks),
                mrr5=mean(1/r if 0 < r <= 5 else 0 for r in ranks))


def main():
    _, matches, _ = load_clean_tables()
    starts = pd.to_datetime(matches.date, utc=True)
    seconds = pd.to_numeric(matches.gamelength, errors='coerce')
    ends = (starts + pd.to_timedelta(seconds.where(seconds.gt(0)), unit='s')).groupby(matches.gameid).max()
    methods = ['frequency', 'phase', 'slot', 'team_phase']
    rows = []
    skipped = Counter()
    for region in ['LCK', 'LPL', 'WLDS']:
        states, _ = build_states(matches, region)
        by_patch = defaultdict(lambda: defaultdict(list))
        for s in states:
            if s['date'].startswith('2026'):
                by_patch[s['patch']][s['series_id']].append(s)
        for patch, series in by_patch.items():
            games = defaultdict(list)
            for group in series.values():
                for s in group:
                    games[s['gameid']].append(s)
            finished = sorted((ends[g], g) for g in games if pd.notna(ends[g]))
            counts = defaultdict(Counter)
            index = 0
            for sid, group in sorted(series.items(), key=lambda item: min(s['date'] for s in item[1])):
                cutoff = min(pd.Timestamp(s['date']) for s in group)
                while index < len(finished) and finished[index][0] < cutoff:
                    for old in games[finished[index][1]]:
                        for key in keys(old):
                            counts[key][old['target_champion']] += 1
                    index += 1
                if index < 10:
                    skipped[region] += 1
                    continue
                for s in group:
                    base, phase_hist, slot_hist, team_hist = [counts[k] for k in keys(s)]
                    pool = set(base).difference(s['unavailable'])
                    # Ten pseudo-observations distributed as the broader history.
                    prior = {c: base[c]/base.total() for c in pool}
                    phase_p = {c: (phase_hist[c]+10*prior[c])/(phase_hist.total()+10) for c in pool}
                    scores = [prior, phase_p, {c: slot_hist[c]+10*phase_p[c] for c in pool},
                              {c: team_hist[c]+10*phase_p[c] for c in pool}]
                    record = dict(region=region, series=sid, game=s['gameid'], turn=s['turn'], patch=patch,
                                  game_number=s['game_number'], phase_id=phase(s), action=s['action'],
                                  target=s['target_champion'], history_games=index)
                    for method, score in zip(methods, scores):
                        order = sorted(pool, key=lambda c: (-score[c], c))
                        record[method] = order.index(record['target'])+1 if record['target'] in pool else 0
                    rows.append(record)
        print(region, len(rows), flush=True)
    with (OUT/'ranks.csv').open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    original = {}
    for q in map(json.loads, (ROOT/'reports/general_draft_20261128/queries.jsonl').read_text(encoding='utf-8').splitlines()):
        original[q['gameid'], q['turn']] = q['target'], q['methods']['v5']['rank'] or 0
    for q in json.loads((ROOT/'reports/pick_scoring_comparison/queries.json').read_text(encoding='utf-8')):
        if q['formula']=='current' and q['partition']=='test':
            original[q['gameid'], q['turn']] = q['observed_pick'], q['rank'] or 0
    report = {'warmup_series': dict(skipped), 'games':len({r['game'] for r in rows}),
              'series':len({r['series'] for r in rows}), 'groups':{}}
    for action in ['ban','pick']:
        subset = [r for r in rows if r['action']==action]
        scopes = {'all':subset, 'later_games':[r for r in subset if r['game_number']>1],
                  'phase2':[r for r in subset if r['phase_id']==2]}
        assert len(scopes['phase2']) * 5 == len(subset) * 2
        scopes.update({region:[r for r in subset if r['region']==region] for region in ['LCK','LPL','WLDS']})
        common = []
        for r in subset:
            key = r['game'],r['turn']
            if key in original:
                target,rank = original[key]
                assert target == r['target']
                common.append(dict(r, production_reference=rank))
        scopes['matched_reference'] = common
        for label,group in scopes.items():
            report['groups'][action+'_'+label] = {m:summarize(group,m) for m in
                (methods+['production_reference'] if label=='matched_reference' else methods)}
    (OUT/'results.json').write_text(json.dumps(report,indent=2),encoding='utf-8')


if __name__=='__main__':
    main()
