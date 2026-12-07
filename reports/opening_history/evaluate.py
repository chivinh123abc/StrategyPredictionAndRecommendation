"""Paired opening-turn replay on 2026 series openers, using only prior dates."""
from collections import Counter, defaultdict
from pathlib import Path
import json
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
COLS = ['gameid','game','date','league','patch','position','side','firstPick','ban1','ban2','ban3','pick1']
LEAGUES = {'LCK','LPL','LCP','WLDS','MSI','EWC'}


def samples():
    tables = []
    for year in range(2017, 2027):
        path = ROOT / 'data/raw' / f'{year}_LoL_esports_match_data_from_OraclesElixir.csv'
        df = pd.read_csv(path, usecols=COLS, low_memory=False, dtype={'patch':str})
        df['league'] = df.league.str.upper()
        teams = df[df.position.eq('team') & df.game.eq(1) & df.league.isin(LEAGUES)].drop_duplicates()
        tables.append(teams)
    teams = pd.concat(tables).drop_duplicates()
    rows = []
    for gid, g in teams.groupby('gameid'):
        if len(g)!=2 or set(g.firstPick)!={0,1} or set(g.side)!={'Blue','Red'}:
            continue
        first = g[g.firstPick.eq(1)].iloc[0]
        bans = g[['ban1','ban2','ban3']].stack().dropna().astype(str).str.strip()
        bans = bans[~bans.str.lower().isin(['','none','null','noban','nan'])]
        common = dict(id=gid, day=str(first.date)[:10], league=first.league, patch=first.patch)
        if pd.notna(first.ban1) and first.ban1 in set(bans):
            rows.append(dict(**common, kind='ban', target=first.ban1, blocked=set()))
        if len(set(bans))==6 and pd.notna(first.pick1) and first.pick1 not in set(bans):
            rows.append(dict(**common, kind='pick', target=first.pick1, blocked=set(bans)))
    return pd.DataFrame(rows).sort_values('day')


def main():
    old, recent = defaultdict(Counter), defaultdict(Counter)
    records = []
    details = []
    data = samples()
    for day, games in data.groupby('day', sort=True):
        for row in games.itertuples(index=False):
            if day[:4]!='2026':
                continue
            key = (row.league,row.kind)
            a,b = recent[key],old[key]
            turn = dict(gameid=row.id, date=day, league=row.league, patch=row.patch,
                        action=row.kind, actual=row.target, recent_count=a[row.target], old_count=b[row.target])
            for method in ('recent','pooled','tiebreak'):
                counts = (a+b) if method=='pooled' else a
                pool = counts.keys()-row.blocked
                ranked = sorted(pool, key=lambda c:(-counts[c],-b[c] if method=='tiebreak' else 0,c))
                turn[method+'_top5'] = ' | '.join(ranked[:5])
                turn[method+'_rank'] = ranked.index(row.target)+1 if row.target in pool else None
                turn[method+'_hit'] = row.target in ranked[:5]
                records.append(dict(method=method,kind=row.kind,league=row.league,patch=row.patch,
                                    target=row.target,rare=a[row.target]<=5,covered=row.target in pool,
                                    hit=row.target in ranked[:5]))
            details.append(turn)
        for row in games.itertuples(index=False):
            store = old if day[:4]<'2025' else recent
            store[row.league,row.kind][row.target]+=1
    replay = pd.DataFrame(records)
    def summarize(group):
        return dict(turns=len(group), hits=int(group.hit.sum()), recall=group.hit.mean(),
                    macro=group.groupby('target').hit.mean().mean(), coverage=group.covered.mean())
    result = {}
    for fields in (['kind'],['kind','league'],['kind','patch'],['kind','rare']):
        result['/'.join(fields)]={'/'.join(map(str,key)):summarize(g)
            for key,g in replay.groupby(['method',*fields])}
    result['samples_by_year_kind']={f'{year}/{kind}':len(g)
        for (year,kind),g in data.groupby([data.day.str[:4],'kind'])}
    (OUT/'results.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    turns = pd.DataFrame(details)
    path = ROOT / 'data/raw/2026_LoL_esports_match_data_from_OraclesElixir.csv'
    slots = [f'{action}{i}' for action in ('ban','pick') for i in range(1,6)]
    raw = pd.read_csv(path, usecols=['gameid','position','side','teamname','firstPick','result',*slots],
                      low_memory=False)
    teams = raw[raw.position.eq('team') & raw.gameid.isin(turns.gameid)].drop_duplicates()
    games = turns[['gameid','date','league','patch']].drop_duplicates().set_index('gameid')
    for side in ('Blue','Red'):
        fields = teams[teams.side.eq(side)].set_index('gameid')[['teamname','result','firstPick',*slots]]
        games = games.join(fields.add_prefix(side.lower()+'_'),validate='one_to_one')
    games['first_team'] = games.blue_teamname.where(games.blue_firstPick.eq(1),games.red_teamname)
    games['winner'] = games.blue_teamname.where(games.blue_result.eq(1),games.red_teamname)
    games.sort_values(['date','league','gameid']).to_csv(OUT/'games.csv',encoding='utf-8-sig')
    turns = turns.merge(games[['blue_teamname','red_teamname','first_team']],on='gameid',validate='many_to_one')
    turns.sort_values(['date','league','gameid','action']).to_csv(OUT/'opening_turns.csv',index=False,encoding='utf-8-sig')
    print(json.dumps(result['kind'],indent=2))


if __name__=='__main__':
    main()
