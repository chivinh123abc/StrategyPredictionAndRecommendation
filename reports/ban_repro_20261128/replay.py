"""Replay the supplied game's pre-action states without trusting exported scores."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from src.api import app as api
from ban_planner import BanPlanner,CONTEXTUAL_BAN_VERSION

OUT=Path(__file__).resolve().parent
PROTECTED=['data/database/lol_live_data.db','data/database/ranked_evidence_report.db',
           'models/draft_model.pkl','models/snowball_model.pkl']


def hashes():return {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in PROTECTED}


def replay():
    original=json.loads((OUT/'input.json').read_text(encoding='utf-8'))
    session=api.Session.model_validate(original['session'])
    original_id=session.snapshot_id;session.snapshot_id=None
    advisor,snapshot,names,rosters=api.context(session.settings)
    planner=BanPlanner(advisor,rosters,names,session.settings.region)
    rows=[]
    for length in [0,2,4]:
        prefix=session.model_copy(deep=True)
        prefix.current.history=prefix.current.history[:length]
        prefix.current.swaps=[]
        state=api.states_for(prefix)[-1]
        side,action=state.schedule[length]
        assert (side,action)==('blue','ban')
        candidates=planner.recommend(state,side,top_k=10000)
        fields=['champion','ban_priority','ban_value_breakdown','ban_partner_availability','ban_evidence']
        rows.append({'turn':length+1,'unavailable':sorted(state.unavailable),
            'recommendations':[{k:r[k] for k in fields if k in r} for r in candidates]})
    counts={str(k):int(v) for k,v in snapshot.role_counts.items() if k[1] in ['Ashe','Seraphine']}
    pairs=[{'role':r,'champion':c,'partner_role':ar,'partner':ac,'games':n}
        for (r,c,ar,ac),n in snapshot.pair_counts.items() if c in ['Ashe','Seraphine'] and (r,ar) in [('bot','sup'),('sup','bot')]]
    return {'version':CONTEXTUAL_BAN_VERSION,'original_snapshot_id':original_id,
        'scope':snapshot.metadata(),'role_counts':counts,'all_observed_bot_pairs':pairs,
        'states':rows,'sha256':hashes(),
        'limits':'Recomputed from saved settings/history; source identity is not assumed to match the exported session.'}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['before','after']);p.add_argument('--input')
    args=p.parse_args();dest=OUT/(args.stage+'.json')
    if args.stage=='before':
        if dest.exists():raise ValueError('Do not overwrite baseline')
        if args.input:(OUT/'input.json').write_text(Path(args.input).read_text(encoding='utf-8'),encoding='utf-8')
        for name in ['ban_planner.py','ban_pair_availability.py']:
            (OUT/('v4_'+name+'.txt')).write_text((ROOT/'src/07_recommender'/name).read_text(encoding='utf-8'),encoding='utf-8')
    before=hashes();result=replay();assert before==hashes()
    dest.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print('version',result['version'],'counts',result['role_counts'])
    for state in result['states']:
        print('turn',state['turn'],'top5',[(r['champion'],r['ban_priority']) for r in state['recommendations'][:5]])
        print('Ashe',next((r for r in state['recommendations'] if r['champion']=='Ashe'),None))
