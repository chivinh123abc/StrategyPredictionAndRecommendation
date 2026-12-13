"""Small stateless local adapter: validate draft inputs, call the existing engine."""
from collections import Counter
from functools import lru_cache
from copy import deepcopy
from datetime import datetime, timezone
import json
import hashlib
import math
from pathlib import Path
import sys
from threading import RLock
from typing import Annotated, Literal

import numpy as np
from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field, field_validator

ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'src/07_recommender'),str(ROOT/'src/01_data_pipeline')]
from analysis_data import load_clean_tables
from draft_advisor import DraftAdvisor,AdvisorPolicy,ROLES,CONTENT_MODEL_VERSION
from historical_recommender import evidence
from draft_meta import MetaPolicy,region_leagues
from season_pairs import archive_scope, archive_files, snapshot_counts, multi_season_counts
from simulate_draft_match import DraftState,draft_schedule as draft_schedule,pick_candidates,needs_tactical_review
from ban_planner import BanPlanner,CONTEXTUAL_BAN_VERSION
from pair_reservation import PAIR_SAFETY_VERSION
from pick_continuation import PICK_CONTINUATION_VERSION
from draft_safety import role_preferences,infer_free_role,LANE_REVIEW_VERSION,MANUAL_ROLE_VERSION
from rank_data_contract import ChampionCatalog
from matchup_evidence import CATALOG,MatchupExplanations
from rank_workspace import RankWorkspace
from draft_opportunities import opening_context,OPPORTUNITY_VERSION
from ban_history import ban_history_for,BAN_HISTORY_VERSION
from post_draft_analysis import analyze_completed_draft
from .explorer import archive, explore, history_archive, team_archive
from .schedule import fixture_feed, find_leagues
from fastapi import Query
from fastapi.responses import FileResponse

Side=Literal['blue','red']
Role=Literal['top','jng','mid','bot','sup']
Region=Literal['ALL','LCK','LPL','LCP','WLDS','MSI','EWC','INTERNATIONAL']
CUSTOM_TEAM='My Team'
LOCK=RLock()


class Input(BaseModel):
    model_config=ConfigDict(extra='forbid',str_strip_whitespace=True)


class PickGoal(Input):
    champion:str=Field(min_length=1,max_length=80)
    role:Role


class Settings(Input):
    plan_side:Side='blue'
    pick_goals:list[PickGoal]=Field(default_factory=list,max_length=5)
    region:Region='ALL'
    blue_team:str=Field(default='T1',min_length=1,max_length=80)
    red_team:str=Field(default='Gen.G',min_length=1,max_length=80)
    ban_strategy:Literal['legacy','contextual','series']='contextual'
    as_of:str|None=Field(default=None,pattern=r'^\d{4}-\d{2}-\d{2}(?:T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?(?:Z|[+-]\d{2}:\d{2}))?$')
    lookback_days:Literal[60,120,180]=60
    protect_options:bool=False
    plan_next:bool=True
    prioritize_team:bool=False
    light_personalization:bool=False
    weighted_seasons:bool=False
    pick_meta:Literal['presence','role_presence','common_pick']='presence'
    allow_statistical_auto:bool=False

    @field_validator('as_of')
    @classmethod
    def valid_cutoff(cls,value):
        if value is not None:
            datetime.fromisoformat(value)
        return value


class Move(Input):
    side:Side
    action:Literal['ban','pick']
    champion:str=Field(min_length=1,max_length=80)
    role:Role|None=None


class Swap(Input):
    side:Side
    champion:str=Field(min_length=1,max_length=80)
    to:Role
    after_turn:int=Field(ge=1,le=20)


class Game(Input):
    first_side:Side='blue'
    history:list[Move]=Field(default_factory=list,max_length=20)
    swaps:list[Swap]=Field(default_factory=list,max_length=80)


class Session(Input):
    settings:Settings=Field(default_factory=Settings)
    completed:list[Game]=Field(default_factory=list,max_length=4)
    current:Game=Field(default_factory=Game)
    snapshot_id:str|None=Field(default=None,pattern=r'^[0-9a-f]{64}$')


class ViewRequest(Input):
    session:Session
    only_role:Role|None=None


class ActionRequest(ViewRequest):
    champion:str|None=Field(default=None,max_length=80)
    role:Role|None=None
    auto:bool=False


class SwapRequest(ViewRequest):
    side:Side
    champion:str=Field(min_length=1,max_length=80)
    target_role:Role


class ExplainRequest(ViewRequest):
    game_index:int=Field(ge=0,le=4)
    turn:int=Field(ge=1,le=20)


class RankRequest(Input):
    role:Role='top'
    platform:str=Field(default='ALL',min_length=1,max_length=16)
    patch:str=Field(default='ALL',min_length=1,max_length=16)
    queue:str|None=Field(default=None,min_length=1,max_length=40)
    tier_floor:str|None=Field(default=None,min_length=1,max_length=20)
    champion:str|None=Field(default=None,min_length=1,max_length=80)
    opponent:str|None=Field(default=None,min_length=1,max_length=80)
    min_games:int=Field(default=5,ge=1,le=10000)
    sort:Literal['games','winrate','win_ci95_low','gold_diff_15_mean']='games'
    limit:int=Field(default=30,ge=1,le=100)
    snapshot_id:str|None=Field(default=None,pattern=r'^[0-9a-f]{64}$')


def clean(value):
    if isinstance(value,np.generic):return clean(value.item())
    if isinstance(value,float):return value if math.isfinite(value) else None
    if isinstance(value,dict):return {k:clean(v) for k,v in value.items()}
    if isinstance(value,(list,tuple,set)):return [clean(v) for v in value]
    return value


def public_advice(row):
    fields={'series_opening','plan_matchup','user_preference','champion','role','priority_pct','ranking_score','games','historical','reason','reasons','opponent_pick_scenario',
        'review_required','evidence_status','cosine_similarity','enemy_context_coverage',
        'pick_order_score','continuation','base_priority','composition_lift','score_components','score_kind','mechanical_counter_status','selection_basis','matchup_source_comparison','pair_reservation','lane_review','ban_partner_availability','ban_value_breakdown','ban_evidence','ban_history'}
    output={key:value for key,value in row.items() if key in fields}
    for pair in row.get('composition_evidence',[]):
        if {row.get('role'),pair.get('ally_role')}=={'bot','sup'}:
            output['lane_partner_sample']={k:pair[k] for k in ('ally','games','anchor_games','wins')}
            break
    season=[{k:e[k] for k in ('ally','ally_role','games','season_pair_games','season_anchor_games')}
            for e in row.get('composition_evidence',[]) if 'season_pair_games' in e
            and e['status']!='insufficient_anchor_history']
    if season:
        output['season_partners']=season
    return output


@lru_cache(maxsize=1)
def registry():
    _,matches,players=load_clean_tables()
    official=ChampionCatalog.read(CATALOG)
    payload=json.loads(CATALOG.read_text(encoding='utf-8'))
    raw_names={official.name(name):name for name in sorted(players.champion.unique())}
    roles=players.groupby('champion').position.agg(lambda x:sorted(set(x))).to_dict()
    champions=[]
    for entry in payload['data'].values():
        name=raw_names.get(entry['name'],entry['name'])
        champions.append({'name':name,'label':entry['name'],'roles':roles.get(name,[]),
            'image':official.images[entry['name']]})
    champions.sort(key=lambda row:row['label'].casefold())
    regions=[]
    for code in ['WLDS','LCK','LPL','LCP','MSI','EWC','INTERNATIONAL','ALL']:
        leagues=region_leagues(code)
        selected=matches if leagues is None else matches[matches.league.str.upper().isin(leagues)]
        if len(selected):regions.append({'code':code,'teams':[CUSTOM_TEAM,*sorted(selected.teamname.unique())],
            'games':int(selected.gameid.nunique())})
    return {'champions':champions,'regions':regions,'catalog_version':official.version,
        'rank_mode':'descriptive_workspace_and_supplementary_pro_evidence','pick_scoring':'current'}


@lru_cache(maxsize=8)
def advisor_for(region,as_of,weighted_seasons=False,pick_meta='presence',light_personalization=False,lookback_days=60):
    source_fingerprint()
    advisor=DraftAdvisor(policy=AdvisorPolicy(candidate_min_games=1,season_pairs=True,lane_partner_weight=1.25,
                         archive_decay=.75 if weighted_seasons else None,pick_meta=pick_meta,light_personalization=light_personalization),
                         meta_policy=MetaPolicy(as_of=as_of,lookback_days=lookback_days),
                         matchup_explanations=explanations_for_server())
    snapshot,_,_=advisor.context(region)
    advisor.history.stats(region)
    advisor._cf_for(region)
    if advisor.policy.season_pairs:
        if advisor.policy.archive_decay is not None:
            multi_season_counts(snapshot,advisor.policy.archive_decay)
        else:
            snapshot_counts(snapshot)
    return advisor


@lru_cache(maxsize=1)
def explanations_for_server():
    return MatchupExplanations()


@lru_cache(maxsize=1)
def rank_workspace_for_server():
    return RankWorkspace(explanations_for_server())


@lru_cache(maxsize=1)
def source_fingerprint():
    """Bind in-memory snapshots to the database from this server lifetime."""
    return hashlib.sha256((ROOT/'data/database/lol_live_data.db').read_bytes()).hexdigest()


def known(champion):
    if champion not in {c['name'] for c in registry()['champions']}:
        raise ValueError('Tướng không có trong danh mục đã xác nhận')


def restore(game,used):
    state=DraftState(first_side=game.first_side,used_champions=list(used))
    swaps={}
    for swap in game.swaps:
        if swap.after_turn>len(game.history):raise ValueError('Đổi vị trí nằm sau lượt draft hiện tại')
        swaps.setdefault(swap.after_turn,[]).append(swap)
    for index,move in enumerate(game.history,1):
        known(move.champion)
        if move.action=='ban' and move.role is not None:raise ValueError('Lượt ban không có vị trí')
        state.apply(move.side,move.action,move.champion,move.role)
        for swap in swaps.get(index,[]):state.swap(swap.side,swap.champion,swap.to)
    return state


def states_for(session):
    blue, red = session.settings.blue_team, session.settings.red_team
    if blue.strip() == red.strip() and (blue, red) != (CUSTOM_TEAM, CUSTOM_TEAM):
        raise ValueError('Hai đội tuyển có hồ sơ cần khác tên')
    used=[];states=[]
    for game in session.completed:
        state=restore(game,used)
        if not state.complete:raise ValueError('Ván trước chưa hoàn tất 20 lượt')
        used.extend(champion for side in ['blue','red'] for champion in state.picks[side].values())
        states.append(state)
    states.append(restore(session.current,used))
    return states


def context(settings):
    advisor=advisor_for(settings.region,settings.as_of,light_personalization=settings.light_personalization,lookback_days=settings.lookback_days)
    if settings.weighted_seasons or settings.pick_meta!='presence':
        advisor_for(settings.region,settings.as_of,settings.weighted_seasons,settings.pick_meta,settings.light_personalization,settings.lookback_days)
    snapshot=advisor.context(settings.region)[0]
    names={'blue':settings.blue_team,'red':settings.red_team};rosters={}
    for side,name in names.items():
        observed=None if name==CUSTOM_TEAM else snapshot.roster(name)
        rosters[side]=observed['players'] if observed else {}
    return advisor,snapshot,names,rosters


_last_advice = None


def recommend(state,settings,only_role=None,top_k=5,completed=()):
    global _last_advice
    if state.complete:return []
    side,_=state.schedule[len(state.history)]
    if only_role in state.picks[side]:only_role=None
    advisor=advisor_for(settings.region,settings.as_of,light_personalization=settings.light_personalization,lookback_days=settings.lookback_days)
    series_opening=settings.ban_strategy=='series' and len(state.history)<6
    prior=Counter(move.champion for game in completed for move in game.history[:6]
                  if move.side==side and move.action=='ban') if series_opening else Counter()
    # Auto accepts the same state the preceding view just scored. Keep one turn
    # per process; larger explanation queries need their own candidate pool.
    if top_k==5:
        key=(advisor,settings.model_dump_json(),json.dumps(state.as_dict()),only_role,tuple(sorted(prior.items())))
        if settings.prioritize_team and state.schedule[len(state.history)][1]=='pick':
            key+=(archive_scope(advisor.context(settings.region)[0])[2],)
        if settings.weighted_seasons and state.schedule[len(state.history)][1]=='pick':
            key+=(archive_files(advisor.context(settings.region)[0].anchor.year),)
        cached=_last_advice
        if cached is not None and cached[0]==key:
            return deepcopy(cached[1])
    rows=score_turn(state,settings,only_role,10000 if series_opening else top_k)
    if series_opening:
        snapshot=advisor.context(settings.region)[0]
        patch=snapshot.matches[snapshot.matches.gameid.isin(snapshot.patch_games)]
        number=len(state.bans[side])+1
        counts=patch.loc[patch.firstPick.eq(int(side==state.first_side)),f'ban{number}'].value_counts()
        for row in rows:
            name=row['champion']
            row['series_opening']={'previous':prior[name],'slot':int(counts.get(name,0))}
        rows.sort(key=lambda r:(r['ban_evidence']['priority_tier'],
                                -r.get('plan_matchup',{}).get('lower',0),
                                -r['series_opening']['previous'],-r['series_opening']['slot']))
        rows=rows[:top_k]
    if top_k==5:
        _last_advice=(key,deepcopy(rows))
    return rows


def missing_plan_roles(state,settings):
    """Alternatives in one role are interchangeable. Locked own picks still count."""
    side=settings.plan_side
    requested={g.role for g in settings.pick_goals}
    feasible={g.role for g in settings.pick_goals
              if state.picks[side].get(g.role)==g.champion
              or (g.role not in state.picks[side] and g.champion not in state.unavailable)}
    return sorted(requested-feasible)


def score_turn(state,settings,only_role,top_k):
    advisor,snapshot,names,rosters=context(settings)
    side,action=state.schedule[len(state.history)]
    if action=='pick' and (settings.weighted_seasons or settings.pick_meta!='presence'):
        advisor=advisor_for(settings.region,settings.as_of,settings.weighted_seasons,settings.pick_meta,settings.light_personalization,settings.lookback_days)
    goals={g.champion:g.role for g in settings.pick_goals if side==settings.plan_side
           and g.role not in state.picks[side] and g.champion not in state.unavailable}
    if missing_plan_roles(state,settings):
        goals={}
    if action=='pick':return pick_candidates(advisor,state,side,rosters[side],settings.region,only_role=only_role,
        role_goals=goals, protect_options=settings.protect_options, prioritize_team=settings.prioritize_team,
        pair_safety=settings.ban_strategy in ('contextual','series'),
        plan_next=settings.plan_next and settings.ban_strategy!='legacy')[:top_k]
    if settings.ban_strategy in ('contextual','series'):
        anchors=dict(goals)
        if side==settings.plan_side:
            for goal in settings.pick_goals:
                if state.picks[side].get(goal.role)==goal.champion:
                    anchors[goal.champion]=goal.role
        rows=BanPlanner(advisor,rosters,names,settings.region).recommend(state,side,protected=goals,top_k=10000 if anchors else top_k)
        if anchors:
            enemy='red' if side=='blue' else 'blue'
            _,_,matchups,_=advisor.context(settings.region)[1].stats(settings.region)
            for row in rows:
                threats=[]
                for champion,role in anchors.items():
                    if role in state.picks[enemy] or role not in row['target_roles']:continue
                    wins,n=matchups.get((role,row['champion'],champion),(0,0))
                    if n<advisor.policy.min_games:continue
                    lower=evidence(wins,n)['ci95_wilson'][0]
                    if lower>0.5:
                        threats.append(dict(target=champion,role=role,games=n,wins=int(wins),lower=lower))
                if threats:row['plan_matchup']=max(threats,key=lambda t:t['lower'])
            rows.sort(key=lambda r:(r['ban_evidence']['priority_tier'],-r.get('plan_matchup',{}).get('lower',0)))
            rows=rows[:top_k]
        for row in rows:row['ban_history']=ban_history_for(snapshot).evidence(row['champion'])
        return rows
    enemy='red' if side=='blue' else 'blue'
    slot=('F' if enemy==state.first_side else 'S')+str(len(state.picks[enemy])+1)
    return advisor.recommend_bans(rosters[enemy],state.picks[enemy],state.picks[side],state.unavailable,
        region=settings.region,top_k=top_k,protected=goals,enemy_next_slot=slot)


def numbered(state):
    counts={side:{'ban':0,'pick':0} for side in ['blue','red']};schedule=[]
    for turn,(side,action) in enumerate(state.schedule,1):
        counts[side][action]+=1
        schedule.append({'turn':turn,'side':side,'action':action,'number':counts[side][action]})
    return schedule


def validated_session(session):
    """Pin and validate the same source/configuration before every computation."""
    session=session.model_copy(deep=True)
    if session.settings.as_of is None:
        session.settings.as_of=datetime.now(timezone.utc).isoformat(timespec='seconds')
    goals=session.settings.pick_goals
    if len({goal.champion for goal in goals}) != len(goals):
        raise ValueError('Mỗi tướng chỉ xuất hiện một lần trong kế hoạch')
    for goal in goals:
        known(goal.champion)
    states=states_for(session)
    advisor,snapshot,names,rosters=context(session.settings)
    source_sha256=hashlib.sha256((ROOT/'data/database/lol_live_data.db').read_bytes()).hexdigest()
    if source_sha256!=source_fingerprint():
        raise HTTPException(409,'Dữ liệu Pro đã đổi. Hãy xuất phiên cũ và khởi động lại API để nạp dữ liệu mới.')
    identity={'source_sha256':source_sha256,
              'scope':snapshot.metadata(),'pick_scoring':advisor.policy.scoring,
              'content_model':CONTENT_MODEL_VERSION if advisor.policy.hybrid_cf_weight>0 else 'content_based_only',
              'candidate_min_games':advisor.policy.candidate_min_games,'evidence_min_games':advisor.policy.min_games,
              'ban_strategy':session.settings.ban_strategy,'contextual_version':CONTEXTUAL_BAN_VERSION,
              'pair_safety':PAIR_SAFETY_VERSION if session.settings.ban_strategy in ('contextual','series') else None,
              'lane_review_policy':LANE_REVIEW_VERSION if session.settings.ban_strategy in ('contextual','series') else None,
              'manual_role_policy':MANUAL_ROLE_VERSION,
              'opportunity_context_version':OPPORTUNITY_VERSION,
              'rosters':rosters,'teams':names,
              'explanation_sources':advisor.matchup_explanations.source_identity}
    if session.settings.protect_options and session.settings.ban_strategy!='legacy':
        identity['protect_options']='concentrated_bans_v1'
    if session.settings.plan_next and session.settings.ban_strategy!='legacy':
        path,stop,version=archive_scope(snapshot)
        identity['pick_continuation']=[PICK_CONTINUATION_VERSION,path.name,stop.isoformat(),version]
    if session.settings.prioritize_team:
        archive_path,archive_stop,archive_version=archive_scope(snapshot)
        identity['pick_composition']=['season_prior_v1',advisor.policy.lane_partner_weight,archive_path.name,archive_stop.isoformat(),archive_version]
    if session.settings.weighted_seasons:
        identity['weighted_seasons']=[.75,[(p.name,v) for p,v in archive_files(snapshot.anchor.year)]]
    if session.settings.light_personalization:
        identity['personalization']='reduced_player_own_team_slot_v1'
    if session.settings.pick_meta!='presence':
        identity['pick_meta']=session.settings.pick_meta
    if goals:
        identity['pick_plan']=[session.settings.plan_side,[goal.model_dump() for goal in goals]]
    snapshot_id=hashlib.sha256(json.dumps(identity,sort_keys=True,default=str).encode()).hexdigest()
    if session.snapshot_id and session.snapshot_id!=snapshot_id:
        raise HTTPException(409,'Dữ liệu hoặc cấu hình phiên đã thay đổi. Hãy xuất phiên cũ và tạo phiên mới để tránh trộn kết quả.')
    session.snapshot_id=snapshot_id
    return session,states,(advisor,snapshot,names,rosters)


def make_view(session,only_role=None):
    session,states,(advisor,snapshot,names,rosters)=validated_session(session)
    state=states[-1];snapshot_id=session.snapshot_id
    current=None if state.complete else numbered(state)[len(state.history)]
    if current and only_role in state.picks[current['side']]:only_role=None
    advice=recommend(state,session.settings,only_role,completed=session.completed)
    ban_pool=None
    if current and current['action']=='ban':
        history=ban_history_for(snapshot)
        for row in advice:row['ban_history']=history.evidence(row['champion'])
        if session.settings.ban_strategy in ('contextual','series'):
            summary=(advice[0].get('contextual_trace') or {}).get('candidate_summary') if advice else []
            contextual_names={r['champion'] for r in summary} if summary is not None else None
            catalog_names={c['name'] for c in registry()['champions']}
            pool=history.pool(state.unavailable,min_games=advisor.policy.min_games)
            ban_pool={'version':BAN_HISTORY_VERSION,'patch':history.patch,'games':history.games,
                'minimum_ban_games':advisor.policy.min_games,'affects_ranking':False,
                'candidates':[{**r,'outside_contextual_pool':r['champion'] not in contextual_names if contextual_names is not None else None}
                              for r in pool if r['champion'] in catalog_names]}
    return clean({'session':session.model_dump(),'games':[s.as_dict() for s in states],
        'game_number':len(states),'turn':current,'schedule':numbered(state),
        'recommendations':[public_advice(row) for row in advice],
        'ban_pool_evidence':ban_pool,
        'scope':snapshot.metadata(),'rosters':rosters,'only_role':only_role,
        'missing_plan_roles':missing_plan_roles(state,session.settings),
        'goal_eligibility':{g.champion:snapshot.eligible(g.role,g.champion,advisor.policy.candidate_min_games) for g in session.settings.pick_goals},
        'role_preferences':role_preferences(snapshot),
        'opening_context':opening_context(advisor,state,current['side'],session.settings.region) if current else None,
        'configuration':{'pick_scoring':advisor.policy.scoring,'ban_strategy':session.settings.ban_strategy,
                         'contextual_version':CONTEXTUAL_BAN_VERSION,'snapshot_id':snapshot_id,
                         'pair_safety':PAIR_SAFETY_VERSION if session.settings.ban_strategy in ('contextual','series') else None,
                         'lane_review_policy':LANE_REVIEW_VERSION if session.settings.ban_strategy in ('contextual','series') else None,
                         'manual_role_policy':MANUAL_ROLE_VERSION},
        'explanation_sources':advisor.matchup_explanations.source_identity,
        'candidate_min_games':advisor.policy.candidate_min_games,'evidence_min_games':advisor.policy.min_games,
        'series_complete':len(states)==5 and state.complete,
        'post_draft_analysis':[analyze_completed_draft(s,advisor,snapshot,names,session.settings.region) if s.complete else None for s in states],
        'score_notice':'Điểm ưu tiên thống kê, không phải xác suất thắng hoặc counter đã xác nhận.'})


app=FastAPI(title='Draft Lab local API',version='0.1.0')


@app.exception_handler(ValueError)
async def bad_input(request,exc):
    from fastapi.responses import JSONResponse
    return JSONResponse(status_code=400,content={'detail':str(exc)})


@app.get('/api/health')
def health():return {'status':'ok','mode':'local_pro_draft','pick_scoring':'current'}


@app.get('/api/schedule')
def schedule_view(period: Literal['upcoming', 'running', 'past'] = 'upcoming',
                  page: Annotated[int, Query(ge=1)] = 1,
                  league_id: Annotated[list[int] | None, Query()] = None,
                  year: Annotated[int | None, Query(ge=1900, le=9998)] = None):
    return fixture_feed(period, page, league_id or (), year)


@app.get('/api/schedule/leagues')
def schedule_leagues(name: Annotated[str, Query(min_length=1, max_length=100)]):
    query = name.strip()
    return find_leagues('Worlds' if query.casefold() in ('cktg', 'chung kết thế giới') else query)


def club_records(games):
    from collections import Counter
    teams = {}
    for game in games:  # archive() returns newest games first.
        for color, side in game['sides'].items():
            team = teams.setdefault(side['team'], dict(games=0, wins=0, leagues=set(), picks=Counter(), recent=[]))
            team['games'] += 1
            team['wins'] += int(side['won'])
            team['leagues'].add(game['league'])
            team['picks'].update({name for name in side.get('played', side['picks']) if name})
            if len(team['recent']) < 5:
                opponent = game['sides'].get('red' if color == 'blue' else 'blue', {})
                team['recent'].append(dict(id=game['id'], date=game['date'], league=game['league'],
                                           opponent=opponent.get('team'), won=side['won']))
    clubs = [dict(name=name, games=t['games'], wins=t['wins'], leagues=sorted(t['leagues']), recent=t['recent'],
                  picks=sorted(t['picks'].items(), key=lambda pair: (-pair[1], pair[0]))[:5])
             for name, t in teams.items()]
    return sorted(clubs, key=lambda t: (-t['games'], t['name']))


@app.get('/api/teams')
def teams_in_period(year: str = '', league: str = ''):
    return club_records(g for g in team_archive()[0] if (not year or g['date'][:4] == year)
                        and (not league or g['league'] == league))


@app.get('/api/teams/directory')
def team_directory(year: str = '', league: str = ''):
    periods = {}
    for game in team_archive()[0]:
        periods.setdefault(game['date'][:4], set()).add(game['league'])
    return dict(periods={y:sorted(ls) for y,ls in periods.items()}, clubs=teams_in_period(year, league))


@lru_cache(maxsize=1)
def roster_rows():
    _, _, players = load_clean_tables()
    columns = ['gameid', 'teamname', 'playername', 'position', 'champion', 'result']
    return players.loc[:, columns].drop_duplicates()


@app.get('/api/teams/{team}/players')
def team_players(team: str, year: str = '', league: str = ''):
    games, historical = team_archive()
    ids = {g['id'] for g in games if (not year or g['date'][:4] == year)
           and (not league or g['league'] == league)}
    rows = roster_rows()
    import pandas as pd
    selected = pd.concat([frame[frame.teamname.eq(team) & frame.gameid.isin(ids)]
                          for frame in (rows,historical)], ignore_index=True)
    players = []
    for (role, name), group in selected.groupby(['position', 'playername']):
        if name == 'Unknown':
            continue
        counts = group.groupby('champion').gameid.nunique().sort_values(ascending=False, kind='stable')
        players.append(dict(role=role, name=name, games=group.gameid.nunique(),
                            wins=group.loc[group.result.eq(1), 'gameid'].nunique(),
                            champions=[(c, int(n)) for c, n in counts.head(3).items()]))
    return sorted(players, key=lambda p: (ROLES.index(p['role']) if p['role'] in ROLES else len(ROLES),
                                         -p['games'], p['name']))


@app.get('/api/site')
@lru_cache(maxsize=8)
def site_overview(region: Region = 'ALL'):
    from collections import Counter
    games = archive()
    leagues = region_leagues(region)
    if leagues is not None:
        games = [g for g in games if g['league'] in leagues]
    picks, bans, wins = Counter(), Counter(), Counter()
    years = {}
    patches = {}
    for game in games:
        year = game['date'][:4]
        annual = years.setdefault(year, dict(games=0, picks=Counter(), wins=Counter(), bans=Counter()))
        patch = (game['patch'] or 'Chưa rõ patch')
        patch_stats = patches.setdefault(year, {}).setdefault(patch, dict(games=0, picks=Counter(), wins=Counter(), bans=Counter()))
        for group in (annual, patch_stats):
            group['games'] += 1
        for side in game['sides'].values():
            picked = {name for name in side['picks'] if name}
            picks.update(picked)
            for group in (annual, patch_stats):
                group['picks'].update(picked)
                if side['won']:
                    group['wins'].update(picked)
            if side['won']:
                wins.update(picked)
        banned = {name for side in game['sides'].values() for name in side['bans'] if name}
        bans.update(banned)
        annual['bans'].update(banned)
        patch_stats['bans'].update(banned)
    champions = [{**c,'picks':picks[c['name']],'bans':bans[c['name']],'wins':wins[c['name']]}
                 for c in registry()['champions']]
    return dict(games=len(games),years=years,patches=patches,leagues=len({g['league'] for g in games}),champions=champions,
                regions=[dict(code=r['code'],games=r['games']) for r in registry()['regions'] if r['code']!='ALL'],
                teams=club_records(games),
                latest=games[0] if games else None)


@app.get('/api/champions/{name}/history')
def champion_history(name: str, year: str = '', patch: str = '', region: Region = 'ALL'):
    teams = {}
    recent = []
    leagues = region_leagues(region)
    for game in archive():
        if leagues is not None and game['league'] not in leagues:
            continue
        if year and game['date'][:4] != year:
            continue
        if patch and (game['patch'] or 'Chưa rõ patch') != patch:
            continue
        for color, side in game['sides'].items():
            if name not in side['picks']:
                continue
            team = teams.setdefault(side['team'], dict(name=side['team'], picks=0, wins=0))
            team['picks'] += 1
            team['wins'] += int(side['won'])
            if len(recent) < 5:
                opponent = game['sides'].get('red' if color == 'blue' else 'blue', {})
                recent.append(dict(id=game['id'], date=game['date'], league=game['league'],
                                   patch=game['patch'], team=side['team'], opponent=opponent.get('team'),
                                   won=side['won']))
    leaders = sorted(teams.values(), key=lambda t: (-t['picks'], t['name']))
    return dict(teams=leaders[:5], recent=recent)


@app.get('/api/library/{item}')
def library_item(item:Literal['gold','lanes','roc','report']):
    path = {
        'gold':ROOT/'reports/figures/fig2_gold_diff_distribution_kde.png',
        'lanes':ROOT/'reports/figures/fig3_lane_economy_boxplot.png',
        'roc':ROOT/'reports/figures/fig6_roc_auc_comparison.png',
        'report':ROOT/'docs/BAO_CAO_DO_AN_CUOI_KY.docx',
    }[item]
    if not path.is_file():
        raise HTTPException(404,'Tệp minh chứng chưa có trong bản dữ liệu này.')
    return FileResponse(path,filename=path.name if item=='report' else None)


@app.get('/api/explore')
def explore_games(league:str='ALL', season:int|None=None, page:int=Query(1,ge=1), team:str=''):
    return explore(history_archive(),league.upper(),season,page,team)


@app.get('/api/catalog')
def catalog():
    with LOCK:return registry()


@app.post('/api/draft/view')
def view(payload:ViewRequest):
    with LOCK:return make_view(payload.session,payload.only_role)


@app.get('/api/rank/catalog')
def rank_catalog():
    with LOCK:return clean(rank_workspace_for_server().metadata())


@app.post('/api/rank/matchups')
def rank_matchups(payload:RankRequest):
    with LOCK:
        workspace=rank_workspace_for_server()
        if payload.snapshot_id and payload.snapshot_id!=workspace.snapshot_id:
            raise HTTPException(409,'Snapshot Rank đã thay đổi. Hãy tải lại chế độ Rank để dùng nguồn mới.')
        return clean(workspace.query(**payload.model_dump(exclude={'snapshot_id'})))


@app.post('/api/draft/action')
def action(payload:ActionRequest):
    with LOCK:
        session,states,_=validated_session(payload.session);state=states[-1]
        if state.complete:raise ValueError('Ván đã hoàn tất')
        side,kind=state.schedule[len(state.history)]
        champion,role=payload.champion,payload.role
        if payload.auto:
            rows=recommend(state,session.settings,payload.only_role,completed=session.completed)
            if not rows:raise ValueError('Chưa có gợi ý đủ điều kiện; hãy chọn tay')
            selected=rows[0];champion=selected['champion'];role=selected.get('role')
            enemy='red' if side=='blue' else 'blue'
            if kind=='ban' and selected.get('ban_evidence',{}).get('requires_review'):
                raise HTTPException(409,selected['ban_evidence']['reason']+' Hãy chọn tay sau khi xem bằng chứng.')
            if kind=='pick' and needs_tactical_review(selected,state.picks[enemy],session.settings.allow_statistical_auto):
                reason=selected.get('lane_review',{}).get('reason') or selected.get('pair_reservation',{}).get('reason')
                raise HTTPException(409,(reason+' ' if reason else '')+'Gợi ý cần xem lại bằng chứng; hãy chọn tay hoặc bật chế độ test.')
        if not champion:raise ValueError('Hãy chọn một tướng')
        known(champion)
        if kind=='pick' and role is None:
            role=infer_free_role(context(session.settings)[1],champion,state.picks[side])
        state.apply(side,kind,champion,role)
        session.current.history.append(Move(side=side,action=kind,champion=champion,role=role))
        return make_view(session,payload.only_role)


@app.post('/api/draft/swap')
def swap(payload:SwapRequest):
    with LOCK:
        session,states,_=validated_session(payload.session);state=states[-1]
        state.swap(payload.side,payload.champion,payload.target_role)
        session.current.swaps.append(Swap(side=payload.side,champion=payload.champion,to=payload.target_role,after_turn=len(state.history)))
        return make_view(session,payload.only_role)


@app.post('/api/draft/explain')
def explain(payload:ExplainRequest):
    """Recompute a past choice from its pre-action state; never trust client scores."""
    with LOCK:
        session,states,(advisor,_,names,rosters)=validated_session(payload.session)
        if payload.game_index>=len(states):raise ValueError('Ván không tồn tại')
        original=states[payload.game_index]
        if payload.turn>len(original.history):raise ValueError('Lượt chưa diễn ra')
        games=[*session.completed,session.current];game=games[payload.game_index]
        previous=game.model_copy(deep=True)
        previous.history=previous.history[:payload.turn-1]
        previous.swaps=[s for s in previous.swaps if s.after_turn<payload.turn]
        before=restore(previous,original.used_champions)
        move=original.history[payload.turn-1]
        if move['action']=='pick':
            if session.settings.weighted_seasons or session.settings.pick_meta!='presence':
                advisor=advisor_for(session.settings.region,session.settings.as_of,session.settings.weighted_seasons,session.settings.pick_meta,session.settings.light_personalization,session.settings.lookback_days)
            enemy='red' if move['side']=='blue' else 'blue'
            slot=('F' if move['side']==before.first_side else 'S')+str(len(before.picks[move['side']])+1)
            rows=advisor.recommend_picks(move['role'],before.picks[move['side']],before.picks[enemy],before.unavailable,
                rosters[move['side']].get(move['role']),region=session.settings.region,top_k=10000,draft_slot=slot,
                prioritize_team=session.settings.prioritize_team)
        else:rows=recommend(before,session.settings,top_k=10000,completed=session.completed[:payload.game_index])
        selected=next((r for r in rows if r['champion']==move['champion']),None)
        if selected and move['action']=='pick' and session.settings.ban_strategy in ('contextual','series'):
            guarded=pick_candidates(advisor,before,move['side'],rosters[move['side']],
                session.settings.region,only_role=move['role'],pair_safety=True,protect_options=session.settings.protect_options,
                prioritize_team=session.settings.prioritize_team,plan_next=session.settings.plan_next)
            selected=next((r for r in guarded if r['champion']==move['champion']),selected)
        return clean({'move':move,'advice':public_advice(selected) if selected else None,'notice':None if selected else 'Lựa chọn tay ngoài pool gợi ý có dữ liệu; không tạo điểm giả.'})


dist=ROOT/'web/dist'
if dist.exists():app.mount('/',StaticFiles(directory=dist,html=True),name='ui')
