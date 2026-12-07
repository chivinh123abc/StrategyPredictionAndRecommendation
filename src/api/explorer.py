"""Descriptive tournament archive built from the same clean games as the draft UI."""
from collections import Counter
from functools import lru_cache
from pathlib import Path

import pandas as pd

from analysis_data import load_clean_tables
from draft_meta import patch_code
from config.settings import RAW_DATA_DIR


GAME_COLUMNS = ['gameid','date','league','year','patch','side','teamname','result']
GAME_COLUMNS += [f'{kind}{i}' for kind in ('pick','ban') for i in range(1,6)]


@lru_cache(maxsize=1)
def archive():
    _, matches, _ = load_clean_tables()
    return build_games(matches)


def team_archive():
    paths = [Path(RAW_DATA_DIR) / f'{year}_LoL_esports_match_data_from_OraclesElixir.csv'
             for year in range(2014, 2017)]
    return _team_archive(tuple((p, p.stat().st_mtime_ns) for p in paths if p.is_file()))


@lru_cache(maxsize=1)
def _team_archive(files):
    games = {g['id']: g for g in archive()}
    groups = []
    columns = ['gameid', 'side', 'teamname', 'position', 'playername', 'champion', 'result']
    for path, _ in files:
        raw = pd.read_csv(path, usecols=list(dict.fromkeys(GAME_COLUMNS + columns)), low_memory=False,
                          dtype={'gameid': str})
        teams = raw.loc[raw.position.eq('team'), GAME_COLUMNS].drop_duplicates()
        teams = teams.dropna(subset=['gameid', 'date', 'year', 'league', 'teamname'])
        teams = teams[teams.side.isin(['Blue','Red']) & teams.result.isin([0,1])]
        quality = teams.groupby('gameid').agg(rows=('side','size'), sides=('side','nunique'), wins=('result','sum'))
        valid = quality.index[(quality.rows == 2) & (quality.sides == 2) & (quality.wins == 1)]
        teams = teams[teams.gameid.isin(valid) & ~teams.gameid.isin(games)]
        players = raw.loc[raw.position.isin(['top','jng','mid','bot','sup']), columns].drop_duplicates()
        players = players.merge(teams[['gameid','side','teamname','result']], on=['gameid','side','teamname','result'])
        players = players[~players.duplicated(['gameid','side','position'], keep=False)]
        observed = players.dropna(subset=['champion']).groupby(['gameid','side']).champion.agg(list)
        for game in build_games(teams):
            for color, side in game['sides'].items():
                side['played'] = observed.get((game['id'], color.title()), [])
            games[game['id']] = game
        groups.append(players)
    return (sorted(games.values(), key=lambda g:(g['start'],g['id']), reverse=True),
            pd.concat(groups, ignore_index=True) if groups else pd.DataFrame(columns=columns))


def history_archive():
    files = sorted(Path(RAW_DATA_DIR).glob('*_LoL_esports_match_data_from_OraclesElixir.csv'))
    return full_history(tuple((path, path.stat().st_mtime_ns) for path in files))


@lru_cache(maxsize=1)
def full_history(files):
    games = {g['id']: g for g in archive()}
    for path, _ in files:
        teams = []
        players = []
        for chunk in pd.read_csv(path, usecols=['position', 'champion', *GAME_COLUMNS], chunksize=24000,
                                 dtype={'gameid': str}, low_memory=False):
            teams.append(chunk.loc[chunk.position.eq('team'), GAME_COLUMNS])
            players.append(chunk.loc[chunk.position.isin(['top','jng','mid','bot','sup']),
                                     ['gameid','side','teamname','position','champion']])
        if not teams:
            continue
        rows = pd.concat(teams).drop_duplicates()
        rows = rows.dropna(subset=['gameid','year','league','teamname','date'])
        rows = rows[rows.side.isin(['Blue','Red']) & rows.result.isin([0,1])]
        summary = rows.groupby('gameid').agg(rows=('side','size'), sides=('side','nunique'), wins=('result','sum'))
        valid = summary.index[(summary.rows==2) & (summary.sides==2) & (summary.wins==1)]
        batch = {g['id']: g for g in build_games(rows[rows.gameid.isin(valid)])}
        for game in batch.values():
            game['source_file'] = path.name
        roster = pd.concat(players).dropna().drop_duplicates()
        roster = roster[~roster.duplicated(['gameid','side','position'], keep=False)]
        for p in roster[roster.gameid.isin(valid)].itertuples(index=False):
            side = batch[p.gameid]['sides'].get(p.side.lower())
            if side and side['team'] == p.teamname:
                side.setdefault('lineup', {})[p.position] = p.champion
        games.update(batch)
    return sorted(games.values(), key=lambda g:(g['start'],g['id']), reverse=True)


def build_games(matches):
    games = {}
    for row in matches[GAME_COLUMNS].itertuples(index=False):
        if row.gameid not in games:
            games[row.gameid] = dict(id=row.gameid, date=str(row.date)[:10], start=str(row.date),
                                     league=row.league.upper(), season=int(row.year), patch=patch_code(row.patch),
                                     sides={})
        side = dict(team=row.teamname, won=bool(row.result))
        for kind in ('pick','ban'):
            values = [getattr(row,f'{kind}{i}') for i in range(1,6)]
            side[kind+'s'] = [str(v) if pd.notna(v) and str(v).strip().lower() not in
                              ('','none','null','noban','nan') else None for v in values]
        games[row.gameid]['sides'][row.side.lower()] = side
    return sorted(games.values(), key=lambda g:(g['start'],g['id']), reverse=True)


def explore(games, league, season, page, team=''):
    team = team.strip().casefold()
    selected = [g for g in games if (league == 'ALL' or g['league'] == league)
                and (season is None or g['season'] == season)
                and (not team or any(team in s['team'].casefold() for s in g['sides'].values()))]
    counts = {kind:Counter() for kind in ('picks','bans')}
    for game in selected:
        for kind, counter in counts.items():
            observed = {c for side in game['sides'].values() for c in side[kind] if c}
            if kind == 'picks':
                observed.update(c for side in game['sides'].values() for c in side.get('lineup', {}).values())
            counter.update(observed)
    size = 10
    pages = (len(selected)+size-1)//size
    current = min(page,max(1,pages))
    return dict(leagues=sorted({g['league'] for g in games}), seasons=sorted({g['season'] for g in games},reverse=True),
                source_counts=dict(sorted(Counter(g.get('source_file','SQLite') for g in selected).items())),
                games=len(selected), teams=len({s['team'] for g in selected for s in g['sides'].values()}),
                patches=len({g['patch'] for g in selected}), through=selected[0]['date'] if selected else None,
                leaders={k:sorted(c.items(),key=lambda item:(-item[1],item[0]))[:8] for k,c in counts.items()},
                page=current,pages=pages, matches=selected[(current-1)*size:current*size])
