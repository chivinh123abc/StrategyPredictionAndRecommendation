"""Read-only inventory of co-bans; no causal evaluation or model change."""
import hashlib
import json
from pathlib import Path
import sqlite3
import sys

import pandas as pd

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'src'))
from analysis_data import DB_PATH,load_clean_tables

OUT=Path(__file__).resolve().parent
BANS=[f'ban{i}' for i in range(1,6)]
PICKS=[f'pick{i}' for i in range(1,6)]


def cases(matches):
    result=[]
    for gameid,g in matches.groupby('gameid'):
        occurrences=[{'champion':str(row[col]),'team':str(row['teamname']),
            'side':str(row['side']),'ban_number':int(col[-1]),'phase':1 if int(col[-1])<=3 else 2}
            for _,row in g.iterrows() for col in BANS if row[col] in {'Ashe','Seraphine'}]
        if {o['champion'] for o in occurrences}!={'Ashe','Seraphine'}:continue
        teams={o['team'] for o in occurrences}
        result.append({'gameid':str(gameid),'date':str(g.date.iloc[0]),'league':str(g.league.iloc[0]),
            'patch':str(g.patch.iloc[0]),'same_team':len(teams)==1,'bans':occurrences,
            'teams':[{k:(None if pd.isna(v) else v) for k,v in row.items()}
                     for row in g[['teamname','side','firstPick','result',*BANS,*PICKS]].to_dict('records')]})
    return sorted(result,key=lambda r:(r['date'],r['gameid']))


if __name__=='__main__':
    before=hashlib.sha256(DB_PATH.read_bytes()).hexdigest()
    _,matches,players=load_clean_tables()
    found=cases(matches)
    with sqlite3.connect(DB_PATH.resolve().as_uri()+'?mode=ro',uri=True) as conn:
        raw=pd.read_sql_query('SELECT * FROM tournament_matches',conn)
    raw_found=cases(raw)
    assert {r['gameid'] for r in raw_found}=={r['gameid'] for r in found}
    assert {r['gameid'] for r in raw_found if r['same_team']}=={r['gameid'] for r in found if r['same_team']}
    ids={r['gameid'] for r in found}
    for case in found:
        g=matches[matches.gameid.eq(case['gameid'])]
        assert len(g)==2 and set(g.side)=={'Blue','Red'}
        assert len(case['bans'])==2
    all_game_names=matches.groupby('gameid')[BANS].agg(lambda x:list(x))
    totals={champ:sum(any(champ in row[col] for col in BANS) for _,row in all_game_names.iterrows())
            for champ in ['Ashe','Seraphine']}
    scope=[]
    for key,g in matches.groupby(['league','patch']):
        selected=[r for r in found if (r['league'],r['patch'])==(str(key[0]),str(key[1]))]
        scope.append({'league':str(key[0]),'patch':str(key[1]),'games':int(g.gameid.nunique()),
            'both_banned_games':len(selected),'same_team_games':sum(r['same_team'] for r in selected)})
    result={'db_sha256':before,'pro_games':int(matches.gameid.nunique()),'raw_pro_games':int(raw.gameid.nunique()),
        'date_min':str(matches.date.min()),'date_max':str(matches.date.max()),
        'champion_ban_game_counts':totals,'both_banned_games':len(found),
        'same_team_games':sum(r['same_team'] for r in found),
        'different_teams_games':sum(not r['same_team'] for r in found),'raw_clean_case_ids_match':True,
        'scope_counts':scope,'cases':found,
        'limits':['Inventory of bans, not a causal test of advantage.',
            'ban1..3 and ban4..5 identify phase, not verified VOD action times.',
            'Team picks retain dataset order; do not infer the exact revealed lineup at ban5.',
            'Selected corpus is not all professional play; patch, role and matchup context differ.']}
    (OUT/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
    matches[matches.gameid.isin(ids)][['gameid','date','league','patch','teamname','side','firstPick','result',*BANS,*PICKS]].to_csv(OUT/'matches.csv',index=False,encoding='utf-8-sig')
    players[players.gameid.isin(ids)][['gameid','side','teamname','position','champion','result']].to_csv(OUT/'roles.csv',index=False,encoding='utf-8-sig')
    assert hashlib.sha256(DB_PATH.read_bytes()).hexdigest()==before
    print(json.dumps({k:result[k] for k in ['pro_games','date_min','date_max','champion_ban_game_counts',
        'both_banned_games','same_team_games','different_teams_games','raw_clean_case_ids_match']},ensure_ascii=False))
    print(matches[matches.gameid.eq('13259-13259_game_2')][['teamname','side',*BANS,*PICKS]].to_string(index=False))
