"""Compare both legacy ban-frequency tables to all nonzero counts by phase."""
import json
from pathlib import Path
import sys

import pandas as pd

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'src/07_recommender'),str(ROOT/'src/06_machine_learning')]
from champion_profiles import canonical_name
from draft_model import normalize_champion_name
from recommender_engine import RecommenderEngine


if __name__=='__main__':
    engine=RecommenderEngine.load()
    reference=pd.read_csv(OUT/'champions.csv').set_index('champion')
    checks={'engine_schema':engine.schema_version}
    for phase,cols in [(1,['ban1','ban2','ban3']),(2,['ban4','ban5'])]:
        rows=engine.target_ban_engine.get_pro_tournament_meta_bans(top_k=1000,ban_phase=phase)
        actual={canonical_name(r['champion']):r['ban_count'] for r in rows}
        counts=reference[cols].sum(axis=1)
        assert actual==counts[counts.gt(0)].to_dict()
        checks[f'phase{phase}']=dict(champions=len(actual),bans=sum(actual.values()),database_parity=True)
    assert all(normalize_champion_name(c,[])==c for c in reference.index)
    checks['catalog_identity_outside_model_vocab']=len(reference)
    (OUT/'runtime_checks.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
    print(checks)
