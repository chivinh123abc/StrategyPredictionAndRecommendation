from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest
import pandas as pd

sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'src'),str(Path(__file__).resolve().parents[1]/'src/07_recommender')]
from ban_planner import BanPlanner,ContextualBanPolicy
from simulate_draft_match import DraftState
from draft_advisor import ROLES


class Snapshot:
    def metadata(self):return {'region':'WLDS','dataset_patch':'16.20','requested_as_of':'2026-11-13'}


class Advisor:
    def context(self,region):return Snapshot(),None,None

    def recommend_picks(self,role,own,enemy,player_name=None,**kwargs):
        occupied=set(own.values())|set(enemy.values())
        return [{'champion':f'{role}_{i}','score':(12-i)/20,'games':12,'evidence_status':'observed_candidate'}
                for i in range(12) if f'{role}_{i}' not in occupied]


def planner(**kwargs):
    return BanPlanner(Advisor(),{'blue':{r:'P'for r in ROLES},'red':{r:'Q'for r in ROLES}},
                      {'blue':'A','red':'B'},'WLDS',**kwargs)


class BanPlannerTests(unittest.TestCase):
    def test_own_bans_use_same_slot_and_pick_side_against_other_teams(self):
        p=planner()
        p.snapshot.matches=pd.DataFrame([
            ('direct','A',1,'Shared'),('direct','B',0,'Other'),
            ('other','A',1,'Independent'),('other','C',0,'Other'),
            ('second','A',0,'WrongSide'),('missing','A',1,'NoBan'),
        ],columns=['gameid','teamname','firstPick','ban1'])
        p.snapshot.game_weights={'direct':1.,'other':.5,'second':1.,'missing':1.}
        p.names.update(blue='a',red='b')
        self.assertEqual(p.own_bans(DraftState(),'blue'),({'Independent':.5},.5,{'Independent':1}))
        p.names['blue']='unobserved'
        self.assertEqual(p.own_bans(DraftState(),'blue'),({},0.,{}))

    def test_reply_uses_opponent_slot_and_removes_locked_or_hypothetically_banned_champions(self):
        p=planner()
        p.snapshot.slot_counts={('F1','mid_0'):9,('F1','jng_0'):6,('F1','sup_0'):3,('S1','top_0'):20}
        state=DraftState(first_side='red',used_champions=['mid_0'])
        state.apply('red','ban','other')
        rows=p.recommend(state,'blue',top_k=100)
        reply=next(r for r in rows if r['champion']=='jng_0')['opponent_pick_scenario']
        self.assertEqual(reply['slot'],'F1')
        self.assertEqual(reply['leading_remaining'],'sup_0')
        self.assertAlmostEqual(reply['blocked_share'],2/3)

    def test_flex_role_evidence_includes_rare_roles_and_small_samples(self):
        p=planner()
        p.snapshot.role_counts={('jng','A'):8,('mid','jng_0'):2,('jng','jng_0'):1,('bot','bot_0'):1}
        s=DraftState()
        for champ in ('A','other'):
            s.apply(*s.schedule[len(s.history)],champ)
        rows=p.recommend(s,'blue',top_k=100)
        reason=next(r['reason'] for r in rows if r['champion']=='jng_0')
        for fragment in ('đường giữa 2/3','rừng 1/3','bot_0'):
            self.assertIn(fragment,reason)
        self.assertNotIn('lượt cấm thứ',reason)

    def test_third_ban_same_observed_role_explains_context_and_alternative(self):
        p=planner()
        p.snapshot.role_counts={('jng','A'):7,('jng','B'):7,('jng','jng_0'):7,('mid','mid_0'):7}
        s=DraftState()
        for champ in ('A','other1','B','other2'):
            s.apply(*s.schedule[len(s.history)],champ)
        expected=[r['champion'] for r in p.contextual(s,'blue')]
        rows=p.recommend(s,'blue',top_k=len(expected))
        self.assertEqual([r['champion'] for r in rows],expected)
        reason=next(r['reason'] for r in rows if r['champion']=='jng_0')
        self.assertIn('thứ 3',reason)
        self.assertIn('mid_0',reason)

    def test_removing_a_backup_cannot_increase_short_pool_value(self):
        p=planner()
        rows=[{'score':.9},{'score':.6}]
        self.assertAlmostEqual(p.pool_value(rows),.5)
        self.assertAlmostEqual(p.pool_value(rows[:1]),.3)
        self.assertGreater(p.pool_value(rows),p.pool_value(rows[:1]))
        self.assertEqual(p.pool_value([]),0.)

    def test_fixed_capacity_monotone_for_every_removed_option(self):
        p=planner()
        for count in range(1,13):
            rows=[{'score':1-i/20} for i in range(count)]
            before=p.pool_value(rows)
            for index in range(count):
                self.assertLessEqual(p.pool_value(rows[:index]+rows[index+1:]),before+1e-12)
        self.assertAlmostEqual(p.pool_value([{'score':.9},{'score':.6},{'score':.3}]),.6)

    def test_side_selection_and_pool_cost_change_context_without_name_rules(self):
        p=planner();first=DraftState(first_side='blue')
        second=DraftState(first_side='red');second.apply('red','ban','OutsideCatalog')
        a=p.contextual(first,'blue')[0];b=p.contextual(second,'blue')[0]
        self.assertTrue(a['own_next_pick_before_enemy'])
        self.assertFalse(b['own_next_pick_before_enemy'])
        self.assertGreater(a['own_access_cost'],b['own_access_cost'])
        self.assertLess(a['contextual_score'],b['contextual_score'])

    def test_fearless_and_protected_champions_are_excluded_and_scarcity_changes(self):
        p=planner();s=DraftState(used_champions=['top_0','top_1','jng_0'])
        rows=p.contextual(s,'blue',protected=['mid_0'])
        self.assertFalse({r['champion']for r in rows}&{'top_0','top_1','jng_0','mid_0'})
        candidate=next(r for r in rows if r['champion']=='top_2')
        self.assertEqual(candidate['pool_impact']['enemy:top']['before_options'],10)
        self.assertEqual(candidate['fearless_locked_count'],3)

    def test_contextual_is_deterministic_serializable_and_not_live_state(self):
        p=planner();state=DraftState();before=deepcopy(state.as_dict())
        result=p.recommend(state,'blue');again=p.recommend(state,'blue')
        self.assertEqual(state.as_dict(),before)
        self.assertEqual([(r['champion'],r['ban_priority'])for r in result],[(r['champion'],r['ban_priority'])for r in again])
        json.dumps(result,allow_nan=False)
        state.apply('blue','ban','ChangedLater')
        self.assertEqual(result[0]['contextual_trace']['state']['history'],[])
        self.assertNotIn('search_trace',result[0])
        self.assertNotIn('branches',result[0])

    def test_unsupported_mode_and_wrong_turn_are_rejected(self):
        with self.assertRaises(ValueError):planner().recommend(DraftState(),'blue',mode='lookahead')
        with self.assertRaises(ValueError):planner().recommend(DraftState(),'red')
        with self.assertRaises(ValueError):ContextualBanPolicy(pool_top_k=0)
        with self.assertRaises(ValueError):ContextualBanPolicy(own_cost_weight=float('nan'))

    def test_filled_roles_are_not_ban_targets_and_target_role_is_respected(self):
        p=planner();s=DraftState();s.picks['red']['mid']='mid_0'
        rows=p.contextual(s,'blue',target_role='sup')
        self.assertTrue(rows)
        self.assertTrue(all(r['champion'].startswith('sup_')for r in rows))
        self.assertFalse(p.contextual(s,'blue',target_role='mid'))

    def test_score_matches_documented_one_step_pool_loss_and_trace_all_candidates(self):
        p=planner();rows=p.recommend(DraftState(),'blue')
        self.assertTrue(rows)
        for r in rows:
            self.assertAlmostEqual(r['ban_priority'],r['enemy_pool_loss']-r['own_access_cost'])
            self.assertIsNone(r['probability'])
            self.assertGreaterEqual(r['contextual_trace']['legal_candidates'],len(rows))
            self.assertEqual(r['contextual_trace']['mode'],'contextual')
