"""Role-independent bot pairing and actual pick-block opportunity checks."""
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'src'),str(Path(__file__).resolve().parents[1]/'src/07_recommender')]
from draft_opportunities import opening_context
from simulate_draft_match import DraftState
from historical_recommender import HistoricalRecommender
import pandas as pd


class Snapshot:
    role_counts={('bot','BotMage'):12,('sup','Support'):15,('top','Tank'):20}
    presence={'BotMage':.8,'Support':.7,'Tank':.5}
    pair_counts={('bot','BotMage','sup','Support'):8}

    def eligible(self,role,champion,minimum):
        return self.role_counts.get((role,champion),0)>=minimum

    def pair_evidence(self,*args):
        return dict(games=8,effective_lift=1.3)


class DraftOpportunitiesTests(unittest.TestCase):
    def advisor(self):
        return SimpleNamespace(policy=SimpleNamespace(min_games=5,candidate_min_games=1),context=lambda region:(Snapshot(),None,None))

    def test_first_pick_has_one_pick_then_two_enemy_picks(self):
        state=DraftState(first_side='blue');state.history=[{}]*6
        result=opening_context(self.advisor(),state,'blue','ALL')
        self.assertTrue(result['actor_has_first_pick'])
        self.assertEqual(result['consecutive_own_picks'],1)
        self.assertEqual(result['opponent_picks_before_next_block'],2)
        self.assertFalse(result['supported_bot_pairs'][0]['can_complete_this_block'])
        self.assertFalse(result['affects_ranking'])

    def test_blue_may_be_second_pick_and_complete_a_pair_in_two_picks(self):
        state=DraftState(first_side='red');state.history=[{}]*7
        result=opening_context(self.advisor(),state,'blue','ALL')
        self.assertFalse(result['actor_has_first_pick'])
        self.assertEqual(result['slot'],'S1')
        self.assertEqual(result['consecutive_own_picks'],2)
        pair=result['supported_bot_pairs'][0]
        self.assertEqual(pair['bot'],'BotMage')
        self.assertTrue(pair['can_complete_this_block'])
        self.assertEqual(pair['picks_needed'],2)

    def test_bans_and_fearless_locks_remove_pairs_without_name_exceptions(self):
        for kind in ['ban','lock']:
            state=DraftState();state.history=[{}]*6
            if kind=='ban':state.bans['red']=['Support']
            else:state.used_champions=['BotMage']
            result=opening_context(self.advisor(),state,'blue','ALL')
            self.assertEqual(result['supported_bot_pairs'],[])

    def test_owned_anchor_is_available_but_other_occupied_role_is_not(self):
        state=DraftState();state.history=[{}]*9;state.picks['blue']={'sup':'Support'}
        pair=opening_context(self.advisor(),state,'blue','ALL')['supported_bot_pairs'][0]
        self.assertEqual(pair['picks_needed'],1)
        self.assertTrue(pair['can_complete_this_block'])
        state.picks['blue']['sup']='OtherSupport'
        self.assertEqual(opening_context(self.advisor(),state,'blue','ALL')['supported_bot_pairs'],[])

    def test_no_opening_context_for_bans_or_second_pick_phase(self):
        state=DraftState()
        self.assertIsNone(opening_context(self.advisor(),state,'blue','ALL'))
        state.history=[{}]*16
        self.assertIsNone(opening_context(self.advisor(),state,'red','ALL'))

    def test_unlisted_mage_can_be_a_bot_candidate_from_observed_role(self):
        players=pd.DataFrame([dict(gameid=f'g{i}',position=role,champion=champ,side=side,
            result=int(side=='Blue'),playername=role+side,league='WLDs')
            for i in range(8) for side in ['Blue','Red']
            for role,champ in zip(['top','jng','mid','bot','sup'],
                ['T','J','M','BotMage','Support'] if side=='Blue' else ['OT','OJ','OM','OtherBot','OS'])])
        engine=HistoricalRecommender.from_frames(pd.DataFrame(),players,min_games=5)
        result=engine.recommend('bot',{}, {},region='ALL',top_k=100)
        mage=next(r for r in result if r['champion']=='BotMage')
        self.assertEqual(mage['games'],8)
        self.assertEqual(mage['dmg_type'],'not_used')
        self.assertIsNone(mage['probability'])


if __name__=='__main__':unittest.main()
