from pathlib import Path
import sys
import unittest

sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'src'),str(Path(__file__).resolve().parents[1]/'src/07_recommender')]
from draft_safety import role_preferences,infer_free_role,annotate_lane_support,pick_order_key
from simulate_draft_match import needs_tactical_review


class Snapshot:
    role_counts={('mid','Flex'):100,('top','Flex'):40,('sup','Flex'):10,('jng','Flex'):0}
    def enemy_evidence(self,role,champ,enemy_role,opponent):
        n=7 if champ=='Observed' else 0
        return {'games':n,'wins':4 if n else 0,'winrate':4/7 if n else None,
                'ci95_wilson':[.25,.85] if n else [None,None]}


class DraftSafetyTests(unittest.TestCase):
    def test_sample_count_only_breaks_a_score_tie_in_each_role(self):
        for role in ('top','jng','mid','bot','sup'):
            base={'games':10,'role':role,'champion':'A','score':.8}
            sparse={**base,'lane_review':{'opponent':'Enemy','requires_review':True}}
            observed={**base,'score':.2,'lane_review':{'opponent':'Enemy','requires_review':False}}
            self.assertLess(pick_order_key(sparse,True),pick_order_key(observed,True))
            observed['score']=.8
            self.assertLess(pick_order_key(observed,True),pick_order_key(sparse,True))
            self.assertEqual(pick_order_key(observed,False),pick_order_key(sparse,False))
            self.assertTrue(needs_tactical_review(sparse,{'top':'Enemy'}))

    def test_manual_placement_uses_highest_observed_free_role(self):
        snapshot=Snapshot()
        self.assertEqual(infer_free_role(snapshot,'Flex',{}),'mid')
        self.assertEqual(infer_free_role(snapshot,'Flex',{'mid':'Taken'}),'top')
        self.assertEqual(infer_free_role(snapshot,'Flex',{'mid':'Taken','top':'Other'}),'sup')
        self.assertEqual([r['games'] for r in role_preferences(snapshot)['Flex']],[100,40,10])

    def test_no_observed_free_position_does_not_invent_an_assignment(self):
        for champ,occupied in [('Unknown',{}),('Flex',{'mid':'A','top':'B','sup':'C'})]:
            with self.assertRaises(ValueError):infer_free_role(Snapshot(),champ,occupied)

    def test_exposed_lane_blocks_auto_without_waiting_for_five_opponents(self):
        rows=annotate_lane_support([{'champion':'Unknown','role':'top','score':.9}],Snapshot(),{'top':'Enemy'},5)
        self.assertTrue(needs_tactical_review(rows[0],{'top':'Enemy'}))
        self.assertEqual(rows[0]['lane_review']['games'],0)
        self.assertEqual(rows[0]['score'],.9)
        self.assertFalse(needs_tactical_review(rows[0],{'top':'Enemy'},True))

    def test_observed_and_blind_lane_do_not_claim_a_counter(self):
        rows=[{'champion':'Observed','role':'top','score':.6}]
        supported=annotate_lane_support(rows,Snapshot(),{'top':'Enemy'},5)[0]
        blind=annotate_lane_support(rows,Snapshot(),{'mid':'Other'},5)[0]
        self.assertFalse(needs_tactical_review(supported,{'top':'Enemy'}))
        self.assertFalse(needs_tactical_review(blind,{'mid':'Other'}))
        self.assertIsNone(blind['lane_review']['games'])
        self.assertNotIn('lane_review',rows[0])

    def test_both_sides_can_have_first_selection_every_game_without_alternation(self):
        from simulate_fearless_series import first_selection_order
        for side in ['blue','red']:
            self.assertEqual(first_selection_order(5,[side]*5),[side]*5)
        with self.assertRaises(ValueError):first_selection_order(5)

    def test_archive_supported_sparse_candidate_ranks_by_score_while_truly_rare_stays_demoted(self):
        observed={'games':8,'role':'bot','champion':'A','score':.11,'evidence_status':'observed_candidate','archive_supported':True}
        arch_sparse={'games':4,'role':'bot','champion':'B','score':.14,'evidence_status':'sparse_candidate','archive_supported':True}
        truly_rare={'games':1,'role':'bot','champion':'C','score':.20,'evidence_status':'sparse_candidate','archive_supported':False}
        self.assertLess(pick_order_key(arch_sparse,False),pick_order_key(observed,False))
        self.assertLess(pick_order_key(observed,False),pick_order_key(truly_rare,False))


if __name__=='__main__':unittest.main()
