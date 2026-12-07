"""Explain one current recommendation against observed Pro bans; no scoring edit."""
import hashlib
import json
from pathlib import Path
import sqlite3
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from src.api import app as api
from ban_planner import BanPlanner,CONTEXTUAL_BAN_VERSION
from analysis_data import load_clean_tables

OUT=Path(__file__).resolve().parent
BANS=[f'ban{i}' for i in range(1,6)]


def describe(matches,players):
    ids=set(matches.gameid)
    banned=set(matches.loc[matches[BANS].eq('Akali').any(axis=1),'gameid'])
    picked=set(players.loc[players.gameid.isin(ids)&players.champion.eq('Akali'),'gameid'])
    return {'games':len(ids),'ban_games':len(banned),'pick_games':len(picked),
        'raw_ban_rate':len(banned)/len(ids) if ids else None,
        'raw_presence':len(banned|picked)/len(ids) if ids else None,
        'date_min':str(matches.date.min()),'date_max':str(matches.date.max()),'ban_gameids':sorted(banned)}


if __name__=='__main__':
    protected=['data/database/lol_live_data.db','data/database/ranked_evidence_report.db',
        'models/draft_model.pkl','models/snowball_model.pkl']
    before={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in protected}
    raw=json.loads((ROOT/'tests/fixtures/ban_pair_session.json').read_text(encoding='utf-8'))
    raw['snapshot_id']=None;raw['current']['history']=raw['current']['history'][:4]
    session=api.Session.model_validate(raw)
    advisor,snapshot,names,rosters=api.context(session.settings)
    state=api.states_for(session)[-1]
    planner=BanPlanner(advisor,rosters,names,session.settings.region)
    row=next(r for r in planner.recommend(state,'blue',top_k=10000) if r['champion']=='Akali')
    pick=next(r for r in planner.rank_role(state,'red','mid') if r['champion']=='Akali')
    assert not state.picks['blue'] and not state.picks['red']
    component_loss={}
    for side in ['red','blue']:
        before_pool=planner.pools(state,side)['mid'][:planner.policy.pool_top_k]
        after_pool=planner.pools(state,side,['Akali'])['mid'][:planner.policy.pool_top_k]
        def components(rows):
            total={}
            for row in rows:
                assert row.get('composition_lift',1)==1
                parts=row['score_components'];den=sum(v['weight'] for k,v in parts.items() if k!='composition')
                for key,v in parts.items():
                    if key!='composition':total[key]=total.get(key,0)+v['value']*v['weight']/den/planner.policy.pool_top_k/5
            return total
        b=components(before_pool);a=components(after_pool)
        component_loss[side]={k:b.get(k,0)-a.get(k,0) for k in b.keys()|a.keys()}
    multiplier=planner.policy.own_cost_weight*(1 if planner.access_before_enemy(state,'blue') else .5)
    net_components={k:component_loss['red'].get(k,0)-multiplier*component_loss['blue'].get(k,0)
                    for k in component_loss['red'].keys()|component_loss['blue'].keys()}
    assert abs(sum(net_components.values())-row['ban_priority'])<1e-12
    order=snapshot.matches.groupby('gameid').date.first().sort_values()
    scopes={'snapshot':snapshot.matches,'target_patch':snapshot.matches[snapshot.matches.gameid.isin(snapshot.patch_games)],
        'last20_games':snapshot.matches[snapshot.matches.gameid.isin(order.tail(20).index)],
        'last10_games':snapshot.matches[snapshot.matches.gameid.isin(order.tail(10).index)]}
    _,all_matches,all_players=load_clean_tables()
    scopes_summary={name:describe(g,snapshot.players) for name,g in scopes.items()}
    scopes_summary['full_corpus']=describe(all_matches,all_players)
    for region in ['LCK','WLDs']:
        g=snapshot.matches[snapshot.matches.league.str.upper().eq(region.upper())]
        scopes_summary[region]=describe(g,snapshot.players)
    ids=sorted(set(snapshot.matches.gameid))
    with sqlite3.connect((ROOT/'data/database/lol_live_data.db').resolve().as_uri()+'?mode=ro',uri=True) as conn:
        import pandas as pd
        raw_matches=pd.read_sql_query('SELECT * FROM tournament_matches WHERE gameid IN ('+','.join('?' for _ in ids)+')',conn,params=ids)
    raw_bans=set(raw_matches.loc[raw_matches[BANS].eq('Akali').any(axis=1),'gameid'])
    assert raw_bans==set(scopes_summary['snapshot']['ban_gameids'])
    samples=raw_matches[raw_matches[BANS].eq('Akali').any(axis=1)].sort_values('date').tail(6)
    fields=['champion','score','base_priority','games','historical','score_components','draft_slot','evidence_status']
    result={'version':CONTEXTUAL_BAN_VERSION,'scope':snapshot.metadata(),'scopes':scopes_summary,
        'weighted_meta':{'ban_rate':snapshot.ban_rate.get('Akali',0),'presence':snapshot.presence.get('Akali',0)},
        'enemy_player':rosters['red'].get('mid'),'own_player':rosters['blue'].get('mid'),
        'enemy_pick_priority':{k:pick[k] for k in fields if k in pick},
        'net_ban_component_contributions':net_components,
        'ban':{k:row[k] for k in ['champion','ban_priority','ban_value_breakdown','pool_impact','ban_evidence']},
        'top5':[{'champion':r['champion'],'score':r['contextual_score']} for r in planner.contextual(state,'blue')[:5]],
        'raw_cross_check':{'raw_ban_ids_match':True,'raw_scope_games':int(raw_matches.gameid.nunique()),
            'raw_ban_games':len(raw_bans),'examples':samples[['gameid','date','league','teamname',*BANS]].to_dict('records')},
        'sha256':before,'limits':['Observed ban frequency is not contextual pool-loss priority.',
            'Slot/mastery/content are selection signals, not validated opponent threat or ban worth.',
            'No holdout evidence here that Akali is the optimal ban; source stops before requested date.']}
    after={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in protected}
    assert before==after
    (OUT/'results.json').write_text(json.dumps(api.clean(result),ensure_ascii=False,indent=2),encoding='utf-8')
    snapshot.matches[snapshot.matches.gameid.isin(order.tail(20).index)][['gameid','date','league','teamname',*BANS]].to_csv(OUT/'last20_bans.csv',index=False,encoding='utf-8-sig')
    print(json.dumps({k:{a:b for a,b in v.items() if a!='ban_gameids'} for k,v in scopes_summary.items()},ensure_ascii=False))
    print('Raw/clean ban game IDs match; hashes unchanged')
