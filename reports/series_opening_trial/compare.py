"""Chronological opening-ban experiment. Select once on validation, then replay test."""
import itertools
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'auto_opening_trial'))
from evaluate import (AdvisorPolicy, BanPlanner, ContentBasedRecommender, DraftAdvisor,
                      DraftState, HistoricalRecommender, MetaPolicy, load_clean_tables)

METHODS = ['current','slot','team_slot','series','series_slot']

def ranked(pool, method, team, slot, counts, previous):
    if method=='current':
        return pool
    pooled, by_team = counts
    def key(c):
        # Stable sorting keeps contextual ranking for ties.
        repeated = sum(c in bans for prior_team, prior_slot, bans in previous
                       if prior_team==team and (method!='series_slot' or slot==prior_slot))
        return (repeated if method.startswith('series') else 0,
                by_team[team,slot][c] if method=='team_slot' else 0, pooled[slot][c])
    return sorted(pool,key=key,reverse=True)

def metrics(rows, method):
    if not rows:return {}
    groups=defaultdict(list)
    for r in rows:groups[r['target']].append(r[method]==1)
    return dict(n=len(rows),champions=len(groups),micro=mean(r[method]==1 for r in rows),
                macro=mean(mean(v) for v in groups.values()),top5=mean(0<r[method]<=5 for r in rows),
                coverage=mean(r[method]>0 for r in rows))

def summarize(rows, methods):
    return {m:{'all':metrics(rows,m),'sparse':metrics([r for r in rows if r['support']<5],m),
               'turns':[metrics([r for r in rows if r['turn']==t],m) for t in range(1,7)]} for m in methods}

def main():
    src=HERE.parent/'ban_phase_comparison_20261128'
    queries=defaultdict(lambda:defaultdict(list))
    for line in (src/'queries.jsonl').read_text('utf8').splitlines():
        q=json.loads(line)
        queries[q['series_id']][q['gameid']].append(q)
    manifests=json.loads((src/'results.json').read_text('utf8'))['manifest']
    _,matches,players=load_clean_tables()
    result={}
    winner=None
    for split in ['validation','test']:
        observations=[];games=[]
        methods=METHODS if split=='validation' else ['current',winner]
        for m in [x for x in manifests if x['split']==split]:
            ids=set(m['training_gameids'])
            assert not ids.intersection(m['target_gameids']) and m['training_latest_end']<m['start']
            past=matches[matches.gameid.isin(ids)]
            pp=players[players.gameid.isin(ids)]
            advisor=DraftAdvisor(historical=HistoricalRecommender.from_frames(past,pp,min_games=1),
                content=ContentBasedRecommender(players=pp,min_games=5),policy=AdvisorPolicy(candidate_min_games=1),
                meta_policy=MetaPolicy(as_of=m['cutoff']),explain_matchups=False)
            snap=advisor.context('WLDS')[0]
            pooled,by_team=defaultdict(Counter),defaultdict(Counter)
            for t in snap.matches[snap.matches.gameid.isin(snap.patch_games)].itertuples():
                if t.firstPick not in (1,0):continue
                for i in range(1,4):
                    slot=(bool(t.firstPick),i)
                    name=getattr(t,f'ban{i}')
                    pooled[slot][name]+=1
                    by_team[t.teamname,slot][name]+=1
            previous=[]
            for gid,opening in sorted(queries[m['series_id']].items(),key=lambda x:x[1][0]['date']):
                opening=sorted(opening,key=lambda q:q['turn'])
                first=opening[0];teams={'blue':first['actor_team'],'red':first['opponent_team']}
                rosters={s:(snap.roster(t) or {}).get('players',{}) for s,t in teams.items()}
                planner=BanPlanner(advisor,rosters,teams,'WLDS')
                game=dict(series_id=m['series_id'],game=gid,first=teams['blue'],second=teams['red'])
                for mode in (['actual'] if split=='validation' else ['actual',*methods]):
                    state=DraftState(first_side='blue',used_champions=first['used_champions'])
                    seq=[]
                    for q,(side,action) in zip(opening,state.schedule):
                        team=teams[side];slot=(side=='blue',len(state.bans[side])+1)
                        rows=planner.contextual(state,side)
                        pool=[r['champion'] for r in rows if not r['ban_evidence']['requires_review']]
                        if mode=='actual':
                            target=q['target']
                            obs=dict(game=gid,series_id=m['series_id'],target=target,turn=q['turn'],support=pooled[slot][target])
                            for method in methods:
                                order=ranked(pool,method,team,slot,(pooled,by_team),previous)
                                obs[method]=order.index(target)+1 if target in order else 0
                            observations.append(obs)
                            champ=target
                        else:
                            order=ranked(pool,mode,team,slot,(pooled,by_team),previous)
                            if not order:break
                            champ=order[0]
                        state.apply(side,action,champ)
                        seq.append(champ)
                    game[mode]=seq
                games.append(game)
                # Public history of already played games only, never later actions in this game.
                for q in opening:
                    previous.append((q['actor_team'],(q['slot'][0]=='F',int(q['slot'][-1])),{q['target']}))
            print(split,len(games),'games',flush=True)
        result[split+'_queries']=observations
        stats=summarize(observations,methods)
        result[split]=stats
        if split=='validation':
            # Maximise worst gain across micro and equal-champion accuracy.
            def improvement(method):
                return min(stats[method]['all'][k]-stats['current']['all'][k] for k in ['micro','macro'])
            winner=max(METHODS[1:],key=improvement)
            result['selected']=winner
            print('validation',winner,{m:stats[m]['all'] for m in methods},flush=True)
        else:
            complete=[g for g in games if all(len(g[m])==6 for m in methods)]
            pairs=[(a,b) for a,b in itertools.combinations(complete,2) if (a['series_id'],a['first'])==(b['series_id'],b['first'])]
            result['rollout']=dict(games=len(games),complete=len(complete),pairs=len(pairs),series=len({g['series_id'] for g in games}),
                repeat={m:mean(len(set(a[m])&set(b[m])) for a,b in pairs) for m in ['actual',*methods]},
                match_set={m:mean(len(set(g[m])&set(g['actual'])) for g in complete) for m in methods})
            result['games']=games
            print('test',{m:stats[m]['all'] for m in methods},result['rollout'],flush=True)
    (HERE/'results.json').write_text(json.dumps(result,indent=2),encoding='utf8')

if __name__=='__main__':main()
