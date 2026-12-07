"""Observed per-team ban slots, separated by year/patch; read-only audit."""
import hashlib
import json
from pathlib import Path
import sqlite3
import sys

import pandas as pd

ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'src/07_recommender')]
from analysis_data import DB_PATH,load_clean_tables
from draft_meta import patch_code

OUT=Path(__file__).resolve().parent
BANS=[f'ban{i}' for i in range(1,6)]


def occurrences(matches):
    result=[]
    for _,row in matches.iterrows():
        for i,col in enumerate(BANS,1):
            if row[col]!='Akali':continue
            g=matches[matches.gameid.eq(row.gameid)]
            opponents=[str(t) for t in g.teamname if t!=row.teamname]
            result.append({'gameid':str(row.gameid),'date':str(row.date),'league':str(row.league),
                'patch':patch_code(row.patch),'team':str(row.teamname),'opponent':', '.join(opponents),
                'side':str(row.side),'team_ban_slot':i,'phase':1 if i<=3 else 2})
    return result


def summary(matches):
    occ=occurrences(matches)
    slots={str(i):sum(r['team_ban_slot']==i for r in occ) for i in range(1,6)}
    assert len({r['gameid'] for r in occ})==len(occ),'Repeated ban in one game'
    return {'games':int(matches.gameid.nunique()),'akali_ban_games':len(occ),'slots':slots,
        'phase1':sum(slots[str(i)] for i in [1,2,3]),'phase2':sum(slots[str(i)] for i in [4,5]),
        'date_min':str(matches.date.min()),'date_max':str(matches.date.max())}


if __name__=='__main__':
    before=hashlib.sha256(DB_PATH.read_bytes()).hexdigest()
    _,matches,_=load_clean_tables()
    worlds=matches[matches.league.str.upper().eq('WLDS')]
    w2026=worlds[worlds.date.str.startswith('2026')]
    target=w2026[w2026.patch.map(patch_code).eq('16.20')]
    scopes={'all_pro':matches,'worlds_all':worlds,'worlds_2025':worlds[worlds.date.str.startswith('2025')],
        'worlds_2026':w2026,'worlds_2026_patch16.20':target}
    totals={name:summary(g) for name,g in scopes.items()}
    occ=occurrences(worlds)
    ids=set(worlds.gameid)
    with sqlite3.connect(DB_PATH.resolve().as_uri()+'?mode=ro',uri=True) as conn:
        raw=pd.read_sql_query('SELECT * FROM tournament_matches',conn)
    raw_occ=occurrences(raw[raw.gameid.isin(ids)])
    key=lambda r:(r['gameid'],r['team'],r['team_ban_slot'])
    assert {key(r) for r in raw_occ}=={key(r) for r in occ}
    teams={}
    for name in ['Gen.G','T1']:
        played=w2026[w2026.teamname.eq(name)]
        bans=[r for r in occ if r['team']==name and r['date'].startswith('2026')]
        teams[name]={'games_played':int(played.gameid.nunique()),'akali_ban_games':len(bans),
            'slots':{str(i):sum(r['team_ban_slot']==i for r in bans) for i in range(1,6)},'cases':bans}
        against=[r for r in occ if r['opponent']==name and r['date'].startswith('2026')]
        teams[name]['opponent_bans_against_team']={'akali_ban_games':len(against),
            'slots':{str(i):sum(r['team_ban_slot']==i for r in against) for i in range(1,6)},'cases':against}
    result={'scope_summaries':totals,'teams_worlds_2026':teams,'worlds_occurrences':occ,
        'db_sha256':before,'raw_clean_occurrences_match':True,
        'slot_interpretation':'ban1..5 are each team\'s own slots; not global action numbers.',
        'limits':['No action-by-action VOD verification of historical global timing.',
            'Observed slot frequencies are descriptive, not proof of optimal bans.',
            'Year/patch/league scopes must stay separate. No production scoring change.']}
    (OUT/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    pd.DataFrame(occ).sort_values(['date','gameid','team_ban_slot']).to_csv(OUT/'worlds_akali_bans.csv',index=False,encoding='utf-8-sig')
    assert hashlib.sha256(DB_PATH.read_bytes()).hexdigest()==before
    print(json.dumps(totals,ensure_ascii=False))
    print(json.dumps(teams,ensure_ascii=False))
