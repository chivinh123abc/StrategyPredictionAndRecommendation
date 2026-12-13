"""Same-season teammate observations strictly before the recent draft window."""
from functools import lru_cache
from itertools import combinations
from collections import Counter
from pathlib import Path
import pickle

import numpy as np
import pandas as pd

RAW = Path(__file__).resolve().parents[2] / 'data/raw'
CACHE_FILE = Path(__file__).resolve().parents[2] / 'data/processed/.season_pairs_cache.pkl'
ROLES = ['top','jng','mid','bot','sup']
_DISK_CACHE = None


def _load_disk_cache():
    global _DISK_CACHE
    if _DISK_CACHE is not None:
        return _DISK_CACHE
    if CACHE_FILE.is_file():
        try:
            with CACHE_FILE.open('rb') as f:
                data = pickle.load(f)
            if isinstance(data, dict):
                _DISK_CACHE = data
                return _DISK_CACHE
        except Exception:
            pass
    _DISK_CACHE = {}
    return _DISK_CACHE


def _save_disk_cache(cache):
    try:
        CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
        tmp = CACHE_FILE.with_suffix('.pkl.tmp')
        with tmp.open('wb') as f:
            pickle.dump(cache, f, protocol=pickle.HIGHEST_PROTOCOL)
        tmp.replace(CACHE_FILE)
    except Exception:
        pass


def archive_scope(snapshot):
    year = snapshot.anchor.year
    path = RAW / f'{year}_LoL_esports_match_data_from_OraclesElixir.csv'
    stop = snapshot.anchor - pd.Timedelta(days=snapshot.policy.lookback_days)
    return path, stop, (path.stat().st_mtime_ns if path.is_file() else None)


@lru_cache(maxsize=24)
def season_counts(path, stop, version, major):
    if version is None:
        return {}, {}, 0
    use_disk = Path(path).resolve().parent == RAW.resolve()
    disk_key = (Path(path).name, str(stop), int(version), major)
    if use_disk:
        cache = _load_disk_cache()
        if disk_key in cache:
            return cache[disk_key]
    cols = ['date','gameid','side','position','champion','patch','gamelength','result']
    data = pd.read_csv(path,usecols=cols,dtype={'patch':str})
    dates = pd.to_datetime(data.date,utc=True,errors='coerce')
    data = data.loc[(dates < stop) & dates.dt.year.eq(int(path.name[:4])) &
                    (data.patch.str.split('.').str[0].eq(major) if major else True) & data.side.isin(['Blue','Red']) &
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
    result = (singles,pairs,len(teams))
    if use_disk:
        cache = _load_disk_cache()
        cache[disk_key] = result
        _save_disk_cache(cache)
    return result


def snapshot_counts(snapshot):
    path,stop,version = archive_scope(snapshot)
    return season_counts(path,stop,version,snapshot.target_patch.split('.')[0])


@lru_cache(maxsize=8)
def weighted_archive(stop, year, decay, files):
    """Pool early seasons before normalizing, so their combined mass is capped."""
    buckets=[(Counter(),Counter(),0) for _ in range(4)]
    for path,version in files:
        season=int(path.name[:4])
        index=min(year-season,3)
        end=min(stop,pd.Timestamp(year=season+1,month=1,day=1,tz='UTC'))
        singles,pairs,total=season_counts(path,end,version,None)
        a,b,n=buckets[index]
        a.update(singles)
        b.update(pairs)
        buckets[index]=(a,b,n+total)
    observed=[(decay**i,a,b,n) for i,(a,b,n) in enumerate(buckets) if n]
    if not observed:
        return {},{},0
    # Express pooled rates in team appearances on the newest available scale.
    scale=observed[0][3]/sum(w for w,_,_,_ in observed)
    singles,pairs=Counter(),Counter()
    for weight,a,b,n in observed:
        factor=scale*weight/n
        singles.update({k:v*factor for k,v in a.items()})
        pairs.update({k:v*factor for k,v in b.items()})
    return singles,pairs,observed[0][3]


def archive_files(year):
    return tuple((p,p.stat().st_mtime_ns) for p in sorted(RAW.glob('*_LoL_esports_match_data_from_OraclesElixir.csv'))
                if p.name[:4].isdigit() and int(p.name[:4])<=year)


def multi_season_counts(snapshot,decay):
    _,stop,_=archive_scope(snapshot)
    year=snapshot.anchor.year
    return weighted_archive(stop,year,decay,archive_files(year))


def seasonal_evidence(counts, prior, ev, weighted=False):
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
    prefix='weighted_archive' if weighted else 'season'
    return {**ev,f'{prefix}_pair_games':n,f'{prefix}_anchor_games':anchor,
            f'{prefix}_expected_games':expected,'recent_lift':recent,'effective_lift':combined}
