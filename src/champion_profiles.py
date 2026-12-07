"""Published champion identifiers and base statistics from the project's pinned catalog."""
import json
from functools import lru_cache
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src/01_data_pipeline'))
from rank_data_contract import ChampionCatalog, token

CATALOG_PATH = ROOT/'data/raw/riot_matchups_study/champion_16.20.1.json'
BASE_STATS = ('hp', 'armor', 'spellblock', 'attackrange', 'movespeed')


@lru_cache(maxsize=1)
def catalog_data():
    payload = json.loads(CATALOG_PATH.read_text(encoding='utf-8'))
    return ChampionCatalog(payload), {row['name']:row for row in payload['data'].values()}


def canonical_name(value):
    raw = str(value or '').strip()
    return catalog_data()[0].aliases.get(token(raw), raw)


def team_profile(champions):
    names = [canonical_name(c) for c in champions]
    catalog, entries = catalog_data()
    unknown = [c for c in names if c not in entries]
    result = dict(team_champions=names, unknown_champions=unknown, catalog_version=catalog.version,
                  evidence_kind='catalog_base_stats', causal_uplift=None)
    if len(names)!=5 or len(set(names))!=5 or unknown:
        return dict(result,error='Cần năm tướng khác nhau có thông số trong danh mục.')
    means = {key:sum(entries[c]['stats'][key] for c in names)/len(names) for key in BASE_STATS}
    return dict(result, mean_base_stats=means)
