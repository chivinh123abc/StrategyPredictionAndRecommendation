"""Frozen-state sensitivity check, not a win-rate or causal evaluation."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'src/07_recommender')]
from ban_planner import BanPlanner,CONTEXTUAL_BAN_VERSION
from draft_advisor import DraftAdvisor,AdvisorPolicy
from draft_meta import MetaPolicy
from simulate_draft_match import DraftState


def collect():
    advisor=DraftAdvisor(policy=AdvisorPolicy(candidate_min_games=1),
        meta_policy=MetaPolicy(as_of='2026-11-04'),explain_matchups=False)
    snapshot=advisor.context('WLDS')[0]
    rosters={s:(snapshot.roster(t) or {}).get('players',{}) for s,t in [('blue','T1'),('red','Gen.G')]}
    planner=BanPlanner(advisor,rosters,{'blue':'T1','red':'Gen.G'},'WLDS')
    cases={}
    for first in ['blue','red']:
        for label,blocked,locked in [('open',None,[]),('partner_banned','Seraphine',[]),
                                      ('partner_locked',None,['Seraphine']),('other_banned','Ezreal',[])]:
            state=DraftState(first_side=first,used_champions=locked)
            # Controlled exclusions with unchanged slot/picks isolate sensitivity;
            # they are not a replay of the screenshot or a completed pro game.
            if blocked:state.bans['red']=[blocked]
            rows=planner.contextual(state,'blue')
            cases[f'{first}:{label}']={'controlled_exclusion':True,'first_side':first,
                'blocked':blocked,'locked':locked,'ranking':rows}
    protected=['data/database/lol_live_data.db','data/database/ranked_evidence_report.db',
               'models/draft_model.pkl','models/snowball_model.pkl']
    return {'scope':snapshot.metadata(),'cases':cases,
        'sha256':{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in protected}}


if __name__=='__main__':
    if CONTEXTUAL_BAN_VERSION!='fixed_capacity_pair_availability_v3':
        raise RuntimeError('Historical v3 artifact: use reports/ban_pair_marginal_20261127/review.py and its frozen v3 source replay; do not overwrite this report with another policy.')
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['before','after'])
    stage=parser.parse_args().stage
    dest=Path(__file__).with_name(stage+'.json')
    if stage=='before' and dest.exists():raise ValueError('Do not overwrite baseline')
    result=collect()
    dest.write_text(json.dumps(result,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
    print('Saved',stage,len(result['cases']),'controlled states')
