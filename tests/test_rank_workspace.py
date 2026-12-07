"""Rank UI query correctness, provenance, missing data and privacy regressions."""
import importlib
import json
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import pandas as pd
from fastapi.testclient import TestClient

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'src'),str(ROOT/'src/07_recommender'),str(ROOT/'src/01_data_pipeline')]
from rank_workspace import RankWorkspace
from rank_data_contract import ChampionCatalog
from ranked_matchups import METRICS

api=importlib.import_module('src.api.app')


def fixture():
    catalog=ChampionCatalog({'version':'fixture','data':{
        name:dict(name=name,id=name,key=str(i)) for i,name in enumerate(['Alpha','Beta','Gamma'],1)}})
    rows=[]
    for i in range(6):
        enemy='Beta' if i<5 else 'Gamma'
        for side,champ,opponent,win,sign in [(100,'Alpha',enemy,int(i<2),1),
                                          (200,enemy,'Alpha',int(i>=2),-1)]:
            row=dict(match_id=f'g{i}',team_id=side,role='top',platform='KR' if i<4 else 'EUW1',
                queue=420,patch='16.23' if i<5 else '16.24',tier_floor='MASTER',
                champion=champ,opponent=opponent,champion_id={'Alpha':1,'Beta':2,'Gamma':3}[champ],
                opponent_id={'Alpha':1,'Beta':2,'Gamma':3}[opponent],win=win,
                _puuid='SECRET_PLAYER',_enemy_puuid='SECRET_ENEMY',played_at=f'2026-11-{20+i:02}T00:00:00Z')
            row.update({metric:sign*(10+i) if i<5 else None for metric in METRICS})
            rows.append(row)
    provider=SimpleNamespace(rank_rows=pd.DataFrame(rows),catalog=catalog,
        source_identity={'rank_sha256':'a'*64,'catalog_sha256':'b'*64,'rank_games':6,
                         'rank_observations':12,'rank_source':'fixture.db',
                         'historical_rank_verified':False,'affects_main_score':False})
    return RankWorkspace(provider)


class RankWorkspaceTests(unittest.TestCase):
    def setUp(self):
        self.workspace=fixture()

    def test_overview_pools_original_observations_instead_of_pair_winrates(self):
        result=self.workspace.query(min_games=1)
        alpha=next(r for r in result['rows'] if r['champion']=='Alpha')
        self.assertEqual((alpha['games'],alpha['wins']),(6,2))
        self.assertAlmostEqual(alpha['winrate'],2/6)
        self.assertIsNone(alpha['opponent'])
        self.assertEqual(result['scope'],{'games':6,'observations':12})
        self.assertEqual(result['kind'],'role_overview')
        self.assertEqual(alpha['gold_diff_15_n'],5)
        self.assertEqual(alpha['gold_diff_15_mean'],12)

    def test_named_matchups_are_directional_and_do_not_mix_opponents(self):
        result=self.workspace.query(opponent='Beta',min_games=1)
        row=result['rows'][0]
        self.assertEqual((row['champion'],row['opponent'],row['games'],row['wins']),('Alpha','Beta',5,2))
        reverse=self.workspace.query(champion='Beta',opponent='Alpha',min_games=1)['rows'][0]
        self.assertAlmostEqual(reverse['winrate'],1-row['winrate'])
        self.assertEqual(reverse['gold_diff_15_mean'],-row['gold_diff_15_mean'])
        self.assertEqual(result['kind'],'directed_matchups')

    def test_platform_patch_and_queue_filters_are_applied_before_aggregation(self):
        result=self.workspace.query(champion='Alpha',platform='KR',patch='16.23',queue='420',tier_floor='MASTER',min_games=1)
        self.assertEqual(result['scope']['games'],4)
        self.assertEqual(result['rows'][0]['games'],4)
        self.assertEqual(result['rows'][0]['platforms'],['KR'])
        self.assertEqual(result['rows'][0]['patches'],['16.23'])
        self.assertEqual(self.workspace.query(champion='Alpha',platform='KR',patch='16.24',min_games=1)['rows'],[])

    def test_display_threshold_does_not_mark_sparse_data_supported(self):
        result=self.workspace.query(opponent='Gamma',min_games=1)
        row=result['rows'][0]
        self.assertEqual(row['games'],1)
        self.assertEqual(row['evidence_status'],'insufficient_samples')
        self.assertEqual(result['evidence_min_games'],5)
        self.assertEqual(self.workspace.query(opponent='Gamma',min_games=5)['rows'],[])
        self.assertEqual(self.workspace.query(opponent='Gamma',min_games=1,sort='gold_diff_15_mean')['rows'],[])
        self.assertIsNone(row['gold_diff_15_mean'])

    def test_sorting_and_limit_are_deterministic(self):
        first=self.workspace.query(min_games=1,sort='winrate',limit=2)
        second=self.workspace.query(min_games=1,sort='winrate',limit=2)
        self.assertEqual(first,second)
        self.assertEqual(first['returned_rows'],2)
        self.assertEqual(first['eligible_rows'],3)
        self.assertGreaterEqual(first['rows'][0]['winrate'],first['rows'][1]['winrate'])

    def test_api_can_order_directed_matchups_by_wilson_lower_bound(self):
        with patch.object(api,'rank_workspace_for_server',return_value=self.workspace),TestClient(api.app) as client:
            query={'opponent':'Alpha','min_games':1}
            raw=client.post('/api/rank/matchups',json={**query,'sort':'winrate'}).json()['rows']
            bounded=client.post('/api/rank/matchups',json={**query,'sort':'win_ci95_low'}).json()['rows']
        self.assertEqual([r['champion'] for r in raw],['Gamma','Beta'])
        self.assertEqual(bounded,list(reversed(raw)))
        self.assertGreater(bounded[0]['ci95_wilson'][0],bounded[1]['ci95_wilson'][0])

    def test_unknown_filters_and_champions_are_rejected(self):
        for kwargs in [dict(platform='invented'),dict(queue='450'),dict(tier_floor='DIAMOND'),
                       dict(champion='fake'),dict(role='invalid'),dict(sort='predicted_win')]:
            with self.assertRaises(ValueError):self.workspace.query(**kwargs)

    def test_public_payload_does_not_expose_account_ids(self):
        text=json.dumps({'catalog':self.workspace.metadata(),'result':self.workspace.query(min_games=1)})
        for secret in ['SECRET_PLAYER','SECRET_ENEMY','_puuid']:
            self.assertNotIn(secret,text)

    def test_api_snapshot_guard_and_validation(self):
        with patch.object(api,'rank_workspace_for_server',return_value=self.workspace),TestClient(api.app) as client:
            catalog=client.get('/api/rank/catalog')
            self.assertEqual(catalog.status_code,200)
            identity=catalog.json()['snapshot_id']
            response=client.post('/api/rank/matchups',json={'snapshot_id':identity,'min_games':1,'opponent':'Gamma'})
            self.assertEqual(response.status_code,200,response.text)
            self.assertEqual(response.json()['rows'][0]['games'],1)
            self.assertIsNone(response.json()['rows'][0]['gold_diff_15_mean'])
            self.assertEqual(client.post('/api/rank/matchups',json={'snapshot_id':'0'*64}).status_code,409)
            self.assertEqual(client.post('/api/rank/matchups',json={'platform':'invented'}).status_code,400)
            self.assertEqual(client.post('/api/rank/matchups',json={'min_games':0}).status_code,422)
            self.assertEqual(client.post('/api/rank/matchups',json={'extra':'forged'}).status_code,422)

    def test_empty_source_is_reported_without_fabricated_choices(self):
        provider=SimpleNamespace(rank_rows=pd.DataFrame(),catalog=self.workspace.catalog,
                                 source_identity={**self.workspace.sources,'rank_games':0,'rank_observations':0})
        empty=RankWorkspace(provider)
        self.assertEqual(empty.metadata()['status'],'no_data')
        self.assertEqual(empty.metadata()['champions'],[])
        self.assertEqual(empty.query()['rows'],[])


if __name__=='__main__':
    unittest.main()
