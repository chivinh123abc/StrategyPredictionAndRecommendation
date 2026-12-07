"""All-champion coverage, retrospective gates and same-patch ban replay."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

import pandas as pd

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'src/07_recommender')]
from analysis_data import load_clean_tables
from champion_profiles import catalog_data, canonical_name
from draft_quality import retrieval_metrics
from draft_states import build_states


def save(name,data):
    (OUT/name).write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf-8')


def evaluate_frozen():
    archive=OUT.parent/'ban_hybrid_trial_20261128'
    qs=[json.loads(line) for line in (archive/'predictions.jsonl').read_text(encoding='utf-8').splitlines()]
    original=json.loads((archive/'results.json').read_text(encoding='utf-8'))
    metrics={}
    for split in ('validation','test'):
        metrics[split]={m:retrieval_metrics([dict(target=q['target'],rank=q['methods'][m]['rank'])
            for q in qs if q['split']==split]) for m in ('v5','hybrid')}
    # Carry forward the original non-champion gates; only the historical named gate is retired.
    gates={k:v for k,v in original['adoption_gates'].items() if k in (
        'development_recall5_at_least_v5','confirmation_gain_over_best_original_at_least_2pp',
        'confirmation_recall1_and_3_at_least_v5','each_ban_number_recall5_at_least_v5',
        'paired_series_wins_at_least_losses')}
    assert len(gates)==5
    for split,methods in metrics.items():
        for metric in ('macro_champion_recall5','candidate_coverage'):
            gates[split+'_'+metric]=methods['hybrid'][metric]>=methods['v5'][metric]
    result=dict(metrics=metrics,gates=gates,eligible=all(gates.values()),protocol='retrospective_all_targets')
    save('frozen_gate.json',result)
    return result


def main():
    _,matches,players=load_clean_tables()
    _,catalog=catalog_data()
    bans=matches.melt(id_vars=['league','patch'],value_vars=[f'ban{i}' for i in range(1,6)],
                      var_name='slot',value_name='champion')
    bans=bans[bans.champion.notna() & bans.champion.ne('NoBan')]
    bans['champion']=bans.champion.map(canonical_name)
    counts=bans.groupby(['champion','slot']).size().unstack(fill_value=0)
    picks=players.assign(champion=players.champion.map(canonical_name)).groupby(['champion','position']).size().unstack(fill_value=0)
    universe=sorted(set(catalog)|set(picks.index)|set(counts.index))
    full=counts.join(picks.add_prefix('pick_'),how='outer').reindex(universe).fillna(0).astype(int)
    full['in_catalog']=full.index.isin(catalog)
    full.to_csv(OUT/'champions.csv',index_label='champion',encoding='utf-8-sig')
    bans.groupby(['league','patch','slot','champion']).size().rename('bans').to_csv(OUT/'ban_counts.csv')
    assert int(counts.sum().sum())==len(bans)
    diversity=Counter()
    by_role=Counter()
    for patch,group in matches.groupby('patch'):
        role_counts=players[players.gameid.isin(group.gameid)].groupby(['champion','position']).size().unstack(fill_value=0)
        n=role_counts.sum(axis=1)
        known=role_counts[n.ge(5) & role_counts.max(axis=1).ge(.6*n)].idxmax(axis=1)
        for champs in group[[f'ban{i}' for i in range(1,6)]].itertuples(index=False,name=None):
            labels=[known.get(c,'unknown') for c in champs]
            for i,(c,r) in enumerate(zip(champs,labels)):
                if c!='NoBan':by_role[1 if i<3 else 2,r]+=1
            if 'NoBan' not in champs:
                diversity['unknown' if 'unknown' in labels else str(len(set(labels)))]+=1

    ends=(pd.to_datetime(matches.date,utc=True)+pd.to_timedelta(matches.gamelength,unit='s')).groupby(matches.gameid).max()
    out=[]
    for league in sorted(matches.league.str.upper().unique()):
        states,_=build_states(matches,league)
        patches=defaultdict(lambda:defaultdict(list))
        for s in states:
            if s['action']=='ban':patches[s['patch']][s['series_id']].append(s)
        for patch,series in patches.items():
            games=defaultdict(list)
            for group in series.values():
                for s in group:games[s['gameid']].append(s)
            finished=sorted((ends[g],g) for g in games if pd.notna(ends[g]))
            i=0
            phases=defaultdict(Counter)
            after=defaultdict(Counter)
            for group in sorted(series.values(),key=lambda g:min(s['date'] for s in g)):
                cutoff=min(pd.Timestamp(s['date']) for s in group)
                while i<len(finished) and finished[i][0]<cutoff:
                    for old in games[finished[i][1]]:
                        phase=1 if old['turn']<=6 else 2
                        phases[phase][old['target_champion']]+=1
                        if old['own_bans']:after[phase,old['own_bans'][-1]][old['target_champion']]+=1
                    i+=1
                if i<10:continue
                for s in group:
                    phase=1 if s['turn']<=6 else 2
                    hist=phases[phase]
                    pool=set(hist)-set(s['unavailable'])
                    conditional=after[phase,s['own_bans'][-1]] if s['own_bans'] else {}
                    n=hist.total()
                    truth=s['target_champion']
                    row=dict(league=league,patch=patch,phase=phase,game=s['gameid'],series=s['series_id'],
                             turn=s['turn'],target=truth,prior_bans=len(s['own_bans']))
                    for mode in ('phase_only','previous_ban'):
                        scores={c:10*hist[c]/n+(conditional.get(c,0) if mode=='previous_ban' else 0) for c in pool}
                        order=sorted(pool,key=lambda c:(-scores[c],c))
                        row[mode]=order.index(truth)+1 if truth in pool else None
                    out.append(row)
    frame=pd.DataFrame(out)
    assert not frame.duplicated(['game','turn']).any()
    frame.to_csv(OUT/'replay.csv',index=False)
    def metrics(group):
        return {m:retrieval_metrics([dict(target=c,rank=int(r) if pd.notna(r) else None)
                for c,r in zip(group.target,group[m])]) for m in ('phase_only','previous_ban')}
    groups={field:{str(k):metrics(g) for k,g in frame.groupby(field)}
            for field in ('league','patch','phase','target','prior_bans')}
    summary=dict(pro_games=matches.gameid.nunique(),catalog=len(catalog),observed_picks=len(picks),
        observed_bans=len(counts),ban_slots=len(bans),observed_outside_catalog=sorted(set(universe)-set(catalog)),
        roles_per_team=dict(diversity),ban_roles_by_phase={p:{r:v for (phase,r),v in by_role.items() if phase==p}
        for p in (1,2)},replay_games=frame.game.nunique(),replay_series=frame.series.nunique(),overall=metrics(frame),groups=groups)
    save('overview.json',summary)
    evaluate_frozen()


if __name__=='__main__':
    main()
