"""Read-only feasibility audit of the frozen runtime Rank snapshot for Pro transfer."""
import hashlib
import json
from pathlib import Path
import sys
import pandas as pd

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'src/07_recommender'),str(ROOT/'src/01_data_pipeline')]
from analysis_data import load_clean_tables
from matchup_evidence import read_rank_snapshot,RANK_DB
from draft_meta import patch_code

if __name__=='__main__':
    paths=[ROOT/'data/database/lol_live_data.db',RANK_DB]
    fingerprints=lambda:{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    before=fingerprints()
    _,pro,_=load_clean_tables();rank=read_rank_snapshot()
    dates=pd.to_datetime(pro.date,utc=True,format='ISO8601');cutoff=dates.max()
    latest_patch=patch_code(pro.loc[dates.idxmax(),'patch'])
    parse=lambda c:pd.to_datetime(rank[c],utc=True,format='ISO8601',errors='raise')
    played,ended,available=[parse(c) for c in ['played_at','ended_at','available_at']]
    strict=ended.le(cutoff)&available.le(cutoff)
    result={'review_date':'2026-11-29','pro_games':int(pro.gameid.nunique()),
        'pro_latest_start':cutoff.isoformat(),'pro_latest_patch':latest_patch,
        'rank_games':int(rank.match_id.nunique()),'rank_patches':sorted(rank.patch.unique()),
        'rank_platforms':sorted(rank.platform.unique()),
        'rank_played_from':played.min().isoformat(),'rank_played_through':played.max().isoformat(),
        'rank_available_from':available.min().isoformat(),'rank_available_through':available.max().isoformat(),
        'rank_finished_before_latest_pro_games':int(rank.loc[ended.le(cutoff),'match_id'].nunique()),
        'rank_strictly_usable_before_latest_pro_games':int(rank.loc[strict,'match_id'].nunique()),
        'rank_same_patch_and_available_games':int(rank.loc[strict&rank.patch.eq(latest_patch),'match_id'].nunique()),
        'checks':{'all_dates_parsed':True,'dbs_unchanged':before==fingerprints()},'sha256':before,
        'limits':['Frozen runtime snapshot only, not the old 83-game study or the mutable collector lake.',
            'No new transfer performance experiment was run; no inference of win uplift or domain equivalence.',
            'Latest Pro start is the loosest historical start cutoff: zero eligible here implies zero for earlier Pro starts.']}
    assert all(result['checks'].values())
    (OUT/'audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False,indent=2))
