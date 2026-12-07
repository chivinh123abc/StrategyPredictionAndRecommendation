import ast
import sqlite3
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'src/06_machine_learning'),str(ROOT/'src/07_recommender')]
from champion_profiles import BASE_STATS, canonical_name, catalog_data, team_profile
from draft_model import normalize_champion_name
from recommender_engine import MetaPickRecommender, PunisherEngine, TargetBanEngine
from cluster_archetypes import DraftArchetypeClusteringSystem


class ChampionScopeTests(unittest.TestCase):
    def test_every_catalog_champion_can_appear_in_pro_and_rank_ban_statistics(self):
        names=list(catalog_data()[1])
        engine=TargetBanEngine.__new__(TargetBanEngine)
        engine.db_path=Path(__file__)
        counts=dict.fromkeys(names+['NoBan'],1)
        block=dict(p1_bans=counts,p2_bans={},total_matches=2*len(names))
        with patch.object(engine,'_get_region_ban_data',return_value=block):
            rows=engine.get_pro_tournament_meta_bans(top_k=len(counts))
        self.assertEqual({r['champion'] for r in rows},set(names))
        conn=sqlite3.connect(':memory:')
        conn.execute('CREATE TABLE matches_10min (blueBans TEXT,redBans TEXT)')
        conn.executemany('INSERT INTO matches_10min VALUES (?,?)',[(c,'NoBan') for c in names])
        with patch('recommender_engine.open_clean_connection',return_value=conn):
            rows=engine.get_solo_queue_meta_bans(top_k=len(counts))
        self.assertEqual({r['champion'] for r in rows},set(names))

    def test_active_rankers_do_not_branch_on_named_champions(self):
        champions={name.casefold() for name in catalog_data()[1]}
        # Inspect comparisons only. Documentation, input examples and ID aliases are legitimate.
        paths=[ROOT/'src/07_recommender'/name for name in (
            'draft_advisor.py','draft_meta.py','ban_planner.py','ban_pair_availability.py',
            'pair_reservation.py','historical_recommender.py','draft_safety.py',
            'draft_quality.py','content_based.py','draft_opportunities.py','recommender_engine.py','ban_history.py')]
        for path in paths:
            tree=ast.parse(path.read_text(encoding='utf-8-sig'))
            for condition in (node for node in ast.walk(tree) if isinstance(node,ast.Compare)):
                strings={node.value.casefold() for node in ast.walk(condition)
                         if isinstance(node,ast.Constant) and isinstance(node.value,str)}
                self.assertFalse(strings & champions,f'{path.name}:{condition.lineno}')

    def test_all_catalog_entries_keep_their_identity_and_statistics(self):
        _,entries=catalog_data()
        names=list(entries)
        for i,name in enumerate(names):
            with self.subTest(name=name):
                self.assertEqual(canonical_name(entries[name]['id']),name)
                self.assertEqual(normalize_champion_name(name,[]),name)
                lineup=[names[(i+j)%len(names)] for j in range(5)]
                card=team_profile(lineup)
                self.assertEqual(card['mean_base_stats'],team_profile(lineup[::-1])['mean_base_stats'])
                for k in BASE_STATS:
                    self.assertAlmostEqual(card['mean_base_stats'][k],sum(entries[c]['stats'][k] for c in lineup)/5)
                self.assertEqual(PunisherEngine().detect_flaws_and_punishers([name])['base_attack_ranges'][name],
                                 entries[name]['stats']['attackrange'])

    def test_missing_name_does_not_inherit_another_champions_profile(self):
        unknown='UnknownTestChampion'
        self.assertEqual(normalize_champion_name(unknown,['Test']),unknown)
        self.assertIn('error',team_profile(list(catalog_data()[1])[:4]+[unknown]))

    def test_only_observed_roles_receive_counts(self):
        engine=MetaPickRecommender.__new__(MetaPickRecommender)
        for name in catalog_data()[1]:
            engine.tournament_meta_picks={('sup',name):{'tour_picks':2}}
            self.assertEqual(engine.get_candidate_lanes_for_champion(name),[('support',2)])
            self.assertEqual(engine.get_candidate_lanes_for_champion(name,['mid']),[])
            self.assertEqual(engine._infer_enemy_lane_assignment([name],{},{}),{})

    def test_cluster_uses_the_catalog_and_rejects_old_feature_space(self):
        model=DraftArchetypeClusteringSystem.load_model()
        names=list(catalog_data()[1])[-5:]
        result=model.predict_archetype(*names)
        self.assertEqual(result['mean_base_stats'],team_profile(names)['mean_base_stats'])
        self.assertEqual(result['cluster_id'],model.predict_archetype(*reversed(names))['cluster_id'])
        with self.assertRaisesRegex(ValueError,'đặc trưng'):
            DraftArchetypeClusteringSystem.load_model(ROOT/'models/archetype_kmeans.pkl')
