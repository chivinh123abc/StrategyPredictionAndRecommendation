"""Compact, fixed-state comparison; no claim of strategic or causal uplift."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import types
from time import perf_counter

ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'src/07_recommender')]
from ban_planner import BanPlanner,CONTEXTUAL_BAN_VERSION
from draft_advisor import DraftAdvisor,AdvisorPolicy
from draft_meta import MetaPolicy
from simulate_draft_match import DraftState

OUT=Path(__file__).resolve().parent
PROTECTED=['data/database/lol_live_data.db','data/database/ranked_evidence_report.db',
           'models/draft_model.pkl','models/snowball_model.pkl']


def fingerprints():return {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in PROTECTED}


def frozen_v3():
    helper=types.ModuleType('_frozen_pair_v3');sys.modules[helper.__name__]=helper
    exec(compile((OUT/'v3_ban_pair_availability.py.txt').read_text(encoding='utf-8'),'<frozen v3 pair>','exec'),helper.__dict__)
    module=types.ModuleType('_frozen_planner_v3');sys.modules[module.__name__]=module
    source=(OUT/'v3_ban_planner.py.txt').read_text(encoding='utf-8').replace(
        'from ban_pair_availability import partner_adjustment','from _frozen_pair_v3 import partner_adjustment')
    exec(compile(source,'<frozen v3 planner>','exec'),module.__dict__)
    return module.BanPlanner,module.CONTEXTUAL_BAN_VERSION


def collect(planner_class=BanPlanner,version=CONTEXTUAL_BAN_VERSION):
    result={'version':version,'sha256':fingerprints(),'fresh_planner_per_case':True,'cases':{}}
    for region,date in [('WLDS','2026-11-04'),('WLDS','2026-11-24'),('LCK','2026-11-24'),('ALL','2026-11-24')]:
        advisor=DraftAdvisor(policy=AdvisorPolicy(candidate_min_games=1),meta_policy=MetaPolicy(as_of=date),explain_matchups=False)
        snap=advisor.context(region)[0]
        rosters={s:(snap.roster(t) or {}).get('players',{}) for s,t in [('blue','T1'),('red','Gen.G')]}
        for first in ['blue','red']:
            for label,blocked,locked in [('open',None,[]),('partner_banned','Seraphine',[]),
                                         ('partner_locked',None,['Seraphine']),('other_banned','Ezreal',[])]:
                state=DraftState(first_side=first,used_champions=locked)
                if blocked:state.bans['red']=[blocked]
                start=perf_counter()
                planner=planner_class(advisor,rosters,{'blue':'T1','red':'Gen.G'},region)
                rows=planner.contextual(state,'blue');elapsed=perf_counter()-start
                pools=planner.pools(state,'red')
                ashe=next((r for r in pools.get('bot',[]) if r['champion']=='Ashe'),None)
                summary=[{k:r[k] for k in ['champion','contextual_score','enemy_pool_loss','own_access_cost',
                    'enemy_base_loss','enemy_pair_loss','own_base_loss','own_pair_loss'] if k in r} for r in rows]
                result['cases'][f'{region}:{date}:{first}:{label}']={'scope':snap.metadata(),'controlled_exclusion':True,
                    'ranking':summary,'elapsed_seconds':elapsed,'ashe_pool_score':ashe['score'] if ashe else None,
                    'ashe_base_score':ashe.get('ban_pool_base_score',ashe['score']) if ashe else None,
                    'ashe_pair_evidence':ashe.get('ban_partner_availability') if ashe else None}
    assert result['sha256']==fingerprints()
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['before','after','v3_replayed'])
    stage=parser.parse_args().stage;dest=OUT/(stage+'.json')
    if stage=='before' and dest.exists():raise ValueError('Preserve baseline')
    if stage=='before':
        # Preserve the exact v3 source alongside its output, before modifying it.
        for name in ['ban_planner.py','ban_pair_availability.py']:
            (OUT/('v3_'+name+'.txt')).write_text((ROOT/'src/07_recommender'/name).read_text(encoding='utf-8'),encoding='utf-8')
    result=collect(*frozen_v3()) if stage=='v3_replayed' else collect()
    dest.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(stage,result['version'],len(result['cases']),'controlled states; hashes unchanged')
