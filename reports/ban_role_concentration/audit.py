"""Count inferred ban roles, replay auto, and isolate a soft repeat adjustment."""
from collections import Counter
import json
from pathlib import Path
import sys

import pandas as pd

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
sys.path.insert(0,str(ROOT))
from src.api import app as api
from analysis_data import load_clean_tables
from ban_planner import BanPlanner
from ban_history import ban_history_for
from simulate_draft_match import DraftState, pick_candidates, needs_tactical_review

BANS = [f'ban{i}' for i in range(1,6)]


def role_map(players, threshold=.6):
    counts = players.groupby(['champion','position']).size().unstack(fill_value=0)
    reliable = counts.sum(axis=1).ge(5) & counts.max(axis=1).ge(threshold*counts.sum(axis=1))
    return counts[reliable].idxmax(axis=1).to_dict()


def patterns(matches, players):
    # Retrospective mapping, independently for every patch. Ambiguous roles remain unknown.
    output = []
    for patch, group in matches.groupby('patch'):
        pool = players[players.gameid.isin(group.gameid)]
        for threshold in (.6,.8):
            roles = role_map(pool,threshold)
            for row in group.itertuples():
                champs = [getattr(row,k) for k in BANS]
                if 'NoBan' in champs:continue
                labels = [roles.get(c) for c in champs]
                output.append(dict(game=row.gameid,team=row.teamname,league=row.league,threshold=threshold,
                    jungle=labels.count('jng'),unknown=labels.count(None),champs=champs))
    result = {}
    h2h_ids = set(matches.loc[matches.teamname.eq('T1'),'gameid']) & set(matches.loc[matches.teamname.eq('Gen.G'),'gameid'])
    for threshold in (.6,.8):
        for scope in ('all','worlds','h2h'):
            rows = [r for r in output if r['threshold']==threshold and (scope=='all' or
                scope=='worlds' and r['league'].upper()=='WLDS' or scope=='h2h' and r['game'] in h2h_ids)]
            known = [r for r in rows if not r['unknown']]
            result[f'{scope}_{threshold}'] = dict(total=len(rows),classified=len(known),
                histogram=dict(Counter(r['jungle'] for r in known)),possible_five_with_unknown=sum(
                r['unknown']>0 and r['jungle']+r['unknown']==5 for r in rows),
                confirmed=[r for r in known if r['jungle']==5])
    return result


class RepeatPolicy:
    def __init__(self,matches,players):
        self.roles = role_map(players)
        self.exposures = Counter()
        self.chosen = Counter()
        for bans in matches[BANS].itertuples(index=False,name=None):
            previous = Counter()
            for slot,champ in enumerate(bans):
                role = self.roles.get(champ)
                if role is None:break
                for r in ('top','jng','mid','bot','sup'):
                    self.exposures[slot,r,previous[r]] += 1
                    self.exposures[slot,r,None] += 1
                self.chosen[slot,role,previous[role]] += 1
                self.chosen[slot,role,None] += 1
                previous[role] += 1

    def factor(self,bans,champ):
        r = self.roles.get(champ)
        before = [self.roles.get(b) for b in bans]
        if not r or None in before or r not in before:return 1.
        slot = len(bans)
        key = slot,r,before.count(r)
        prior = self.chosen[slot,r,None]/max(1,self.exposures[slot,r,None])
        if not prior:return 1.
        conditional = (self.chosen[key]+10*prior)/(self.exposures[key]+10)
        return min(1.,conditional/prior)


def combine_when_repeated(order,role_lookup,bans,tiers,scores,frequency):
    if not order:return order
    r=role_lookup.get(order[0])
    if not r or sum(role_lookup.get(b)==r for b in bans)<2:return order
    def ranks(values):
        groups={}
        for c in order:groups.setdefault(values[c],[]).append(c)
        result={}
        start=1
        for val in sorted(groups,reverse=True):
            names=groups[val]
            result.update(dict.fromkeys(names,1/(start+(len(names)-1)/2)))
            start+=len(names)
        return result
    context=ranks(scores)
    phase=ranks(frequency)
    return sorted(order,key=lambda c:(tiers[c],-context[c]-phase[c]))


def replay(mode):
    settings=api.Settings(as_of='2026-11-29',allow_statistical_auto=True)
    advisor,snapshot,names,rosters=api.context(settings)
    policy=RepeatPolicy(snapshot.matches,snapshot.players)
    used=[]
    games=[]
    explanations=[]
    for first in ('blue','red','blue','red','blue'):
        planner=BanPlanner(advisor,rosters,names,settings.region)
        state=DraftState(first_side=first,used_champions=list(used))
        trace=[]
        for side,action in state.schedule:
            if action=='ban':
                rows=planner.contextual(state,side)
                if not rows:break
                def adjusted(row):
                    v=row['contextual_score']
                    return v-abs(v)*(1-policy.factor(state.bans[side],row['champion']))
                chosen=rows[0] if mode=='base' else min(rows,key=lambda r:(
                    r['ban_evidence']['priority_tier'],-adjusted(r),-r['enemy_role_scarcity'],r['champion']))
                if mode=='phase':
                    by_name={r['champion']:r for r in rows}
                    freq=ban_history_for(snapshot).counts['phase1' if len(state.bans[side])<3 else 'phase2']
                    order=combine_when_repeated(list(by_name),policy.roles,state.bans[side],
                        {c:r['ban_evidence']['priority_tier'] for c,r in by_name.items()},
                        {c:r['contextual_score'] for c,r in by_name.items()},{c:freq[c] for c in by_name})
                    chosen=by_name[order[0]]
                if chosen['ban_evidence']['requires_review']:break
                name=chosen['champion']
                if mode=='base' and not games and side=='red':
                    advised=planner.recommend(state,side,top_k=len(rows))
                    best=advised[0]
                    alt=next((r for r in advised if policy.roles.get(r['champion']) not in
                        (None,policy.roles.get(name)) and r['ban_evidence']['priority_tier']==best['ban_evidence']['priority_tier']),{})
                    explanations.append(dict(champion=name,reason=best['reason'],picks={k:dict(v) for k,v in state.picks.items()},
                        alternative=alt.get('champion'),alternative_points=alt.get('priority_pct')))
                trace.append(dict(turn=len(state.history)+1,side=side,champion=name,role=policy.roles.get(name),
                    enemy_picks=dict(state.picks[planner.other(side)]),score=chosen['contextual_score'],
                    factor=policy.factor(state.bans[side],name),breakdown=chosen['ban_value_breakdown'],
                    enemy_roles={k:v['loss'] for k,v in chosen['pool_impact'].items() if k.startswith('enemy:')}))
                state.apply(side,action,name)
            else:
                choices=pick_candidates(advisor,state,side,rosters[side],settings.region,pair_safety=True)
                if not choices or needs_tactical_review(choices[0],state.picks[planner.other(side)],True):break
                state.apply(side,action,choices[0]['champion'],choices[0]['role'])
        games.append(dict(first=first,complete=state.complete,bans=trace))
        (OUT/f'{mode}.json').write_text(json.dumps(games,indent=2),encoding='utf-8')
        print(mode,len(games),state.bans,flush=True)
        if not state.complete:break
        used.extend(c for picks in state.picks.values() for c in picks.values())
    if mode=='base':
        (OUT/'game1_explanations.json').write_text(json.dumps(explanations,ensure_ascii=False,indent=2),encoding='utf-8')


def archived(matches,players):
    path=OUT.parent/'ban_hybrid_trial_20261128/features.jsonl'
    queries=[json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]
    ends=pd.to_datetime(matches.date,utc=True)+pd.to_timedelta(matches.gamelength,unit='s')
    counts={}
    for _,group in pd.DataFrame(queries).groupby('series_id'):
        past=matches[ends.lt(pd.Timestamp(group.date.min())) & matches.league.str.upper().eq('WLDS') & matches.patch.eq(16.2)]
        policy=RepeatPolicy(past,players[players.gameid.isin(past.gameid)])
        for q in group.itertuples():
            pool={c:v for c,v in q.features.items() if v['origin']=='v5'}
            base=sorted(pool,key=lambda c:(pool[c]['tier'],-pool[c]['context_score'],c))
            # Preserve the archived baseline tie order within the visible top five.
            tie={c:i for i,c in enumerate(q.methods['v5']['top5'])}
            def key(c,trial):
                v=pool[c]['context_score']
                f=policy.factor(q.own_bans,c) if trial else 1.
                return pool[c]['tier'],-(v-abs(v)*(1-f)),tie.get(c,len(pool)),c
            for method in ('base','trial','phase'):
                order=sorted(base,key=lambda c:key(c,method=='trial'))
                if method=='phase':
                    order=combine_when_repeated(order,policy.roles,q.own_bans,{c:v['tier'] for c,v in pool.items()},
                        {c:v['context_score'] for c,v in pool.items()},{c:v['phase1_bans'] for c,v in pool.items()})
                if method=='base':assert order[:5]==q.methods['v5']['top5']
                count=counts.setdefault(q.split+'_'+method,Counter())
                count.update(n=1,top1=int(q.target==order[0]),top5=int(q.target in order[:5]))
    return counts


if __name__=='__main__':
    if len(sys.argv)>1:replay(sys.argv[1])
    else:
        _,m,p=load_clean_tables()
        for name,data in [('history',patterns(m,p)),('paired',archived(m,p))]:
            (OUT/f'{name}.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
