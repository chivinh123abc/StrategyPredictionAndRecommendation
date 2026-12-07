"""Same-season teammate observations strictly before the recent draft window."""
from functools import lru_cache
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path(__file__).resolve().parents[2] / 'data/raw'
ROLES = ['top','jng','mid','bot','sup']


def archive_scope(snapshot):
    year = snapshot.anchor.year
    path = RAW / f'{year}_LoL_esports_match_data_from_OraclesElixir.csv'
    stop = snapshot.anchor - pd.Timedelta(days=snapshot.policy.lookback_days)
    return path, stop, (path.stat().st_mtime_ns if path.is_file() else None)


@lru_cache(maxsize=6)
def season_counts(path, stop, version, major):
    if version is None:
        return {}, {}, 0
    cols = ['date','gameid','side','position','champion','patch','gamelength','result']
    data = pd.read_csv(path,usecols=cols,dtype={'patch':str})
    dates = pd.to_datetime(data.date,utc=True,errors='coerce')
    data = data.loc[(dates < stop) & dates.dt.year.eq(int(path.name[:4])) &
                    data.patch.str.split('.').str[0].eq(major) & data.side.isin(['Blue','Red']) &
                    data.position.isin(ROLES) & data.result.isin([0,1]) & data.gamelength.ge(600),
                    ['gameid','side','position','champion']].dropna().drop_duplicates()
    # Reject ambiguous lineups before pivoting into one row per team and game.
    keys = ['gameid','side']
    data = data[data.groupby(keys)['position'].transform('size').eq(5)]
    data = data[data.groupby(keys)['position'].transform('nunique').eq(5)]
    teams = data.pivot(index=keys,columns='position',values='champion').reindex(columns=ROLES)
    singles = {(r,c):n for r in ROLES for c,n in teams[r].value_counts().items()}
    pairs = {}
    for r,a in combinations(ROLES,2):
        for (c,b),n in teams.groupby([r,a]).size().items():
            pairs[r,c,a,b] = pairs[a,b,r,c] = int(n)
    return singles,pairs,len(teams)


def snapshot_counts(snapshot):
    path,stop,version = archive_scope(snapshot)
    return season_counts(path,stop,version,snapshot.target_patch.split('.')[0])


def seasonal_evidence(counts, prior, ev):
    singles,pairs,total = counts
    role,champ,ally_role,ally = (ev[k] for k in ('role','champion','ally_role','ally'))
    n = pairs.get((role,champ,ally_role,ally),0)
    anchor = singles.get((ally_role,ally),0)
    count = singles.get((role,champ),0)
    recent = ev['effective_lift']
    if not (anchor and count and recent):
        return ev
    expected = anchor * count / total
    # Shrink sparse departures from independence, then let recent anchor games
    # determine how much the older log association can affect the estimate.
    season_lift = (n + prior) / (expected + prior)
    share = prior / (prior + ev['weighted_anchor_games'])
    combined = float(np.exp((1-share)*np.log(recent) + share*np.log(season_lift)))
    return {**ev,'season_pair_games':n,'season_anchor_games':anchor,
            'season_expected_games':expected,'recent_lift':recent,'effective_lift':combined}
