from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace
import sys
import unittest

sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'src'),str(Path(__file__).resolve().parents[1]/'src/07_recommender')]
from pair_reservation import reserve_pairs,enemy_bans_before_next_pick,partner_window,concentrated_ban_score
from simulate_draft_match import DraftState,needs_tactical_review
from simulate_fearless_series import first_selection_order


class Snapshot:
    def pair_evidence(self,role,champ,ally_role,ally,minimum):
        n=8 if champ in ['PartnerA','PartnerB'] or ally in ['PartnerA','PartnerB'] else 1
        return {'games':n,'winrate':.5,'ci95_wilson':[.2,.8],'effective_lift':1.2 if n==8 else .7}


class Advisor:
    policy=SimpleNamespace(min_games=5)
    def context(self,region):return Snapshot(),None,None


def setup(first='blue',own_role='sup',turn=11):
    s=DraftState(first_side=first);side=first;enemy='red' if side=='blue' else 'blue'
    s.history=[{} for _ in range(turn-1)]
    s.picks[side]={'mid':'AllyMid',own_role:'Anchor'}
    s.picks[enemy]={'bot':'EnemyBot','sup':'EnemySupport'}
    missing='bot' if own_role=='sup' else 'sup'
    rows=[{'champion':'Solo','role':'top','score':.9,'reasons':['original']},
          {'champion':'PartnerA','role':missing,'score':.7,'reasons':['original']},
          {'champion':'PartnerB','role':missing,'score':.6,'reasons':['original']},
          {'champion':'Sparse','role':missing,'score':.95,'reasons':['original']}]
    return s,side,rows


class PairReservationTests(unittest.TestCase):
    def test_two_bans_leave_third_partner_and_unrelated_bans_preserve_best(self):
        options=[{'champion':name,'games':games} for name,games in zip('ABC',[9,7,5])]
        windows=[{'A','B'},{'X','Y'}]
        window=partner_window(options,options,windows)
        self.assertEqual((window['wiped'],window['expected_best_remaining_games']),(0,7))
        pair=dict(supported_partners=options,blocked_partners=[],role_games=30,enemy_bans_before_next_own_pick=2)
        row=dict(score=.5,pair_reservation=pair)
        self.assertAlmostEqual(concentrated_ban_score(row),.5*(1-4/30))
        pair['enemy_bans_before_next_own_pick']=0
        self.assertEqual(concentrated_ban_score(row),.5)

    def test_two_bans_two_partners_secure_pair_without_changing_scores(self):
        s,side,rows=setup();before=deepcopy(rows)
        result=reserve_pairs(rows,Advisor(),s,side,'WLDS')
        chosen=next(r for r in result if r['champion']=='PartnerA')
        solo=next(r for r in result if r['champion']=='Solo')
        self.assertEqual(chosen['pair_reservation']['priority_tier'],0)
        self.assertEqual(solo['pair_reservation']['supported_partner_count'],2)
        self.assertEqual(solo['pair_reservation']['worst_case_partners_remaining'],0)
        self.assertEqual(chosen['score'],.7);self.assertEqual(rows,before)

    def test_consecutive_pick_means_no_urgent_promotion(self):
        s,side,rows=setup(turn=10)
        self.assertEqual(enemy_bans_before_next_pick(s,side),0)
        result=reserve_pairs(rows,Advisor(),s,side,'WLDS')
        self.assertFalse(any(r['pair_reservation']['priority_tier']==0 for r in result))

    def test_red_first_and_blue_first_have_same_risk_and_priority(self):
        outputs=[]
        for first in ['blue','red']:
            s,side,rows=setup(first)
            outputs.append([(r['champion'],r['pair_reservation']) for r in reserve_pairs(rows,Advisor(),s,side,'WLDS')])
        self.assertEqual(outputs[0],outputs[1])

    def test_symmetric_partner_role_and_locked_partner_excluded(self):
        s,side,rows=setup(own_role='bot');s.used_champions=['PartnerA']
        result=reserve_pairs(rows,Advisor(),s,side,'WLDS')
        info=next(r for r in result if r['champion']=='Solo')['pair_reservation']
        self.assertEqual(info['missing_role'],'sup')
        self.assertEqual([p['champion'] for p in info['supported_partners']],['PartnerB'])

    def test_enemy_bot_not_revealed_still_protects_pair_across_ban_window(self):
        s,side,rows=setup();enemy='red' if side=='blue' else 'blue';s.picks[enemy].pop('sup')
        result=reserve_pairs(rows,Advisor(),s,side,'WLDS')
        chosen=next(r for r in result if r['champion']=='PartnerA')
        self.assertEqual(chosen['pair_reservation']['priority_tier'],0)
        self.assertEqual(chosen['pair_reservation']['status'],'secure_now')
        self.assertFalse(chosen['pair_reservation']['opponent_bot_revealed'])

    def test_wiped_partner_pool_demotes_dependent_bot_even_before_ban_window(self):
        class DependentSnapshot:
            role_counts={('bot','DepBot'):17,('bot','FreeBot'):20,('sup','BannedSup'):16,('sup','OpenSup'):17}
            def pair_evidence(self,role,champ,ally_role,ally,minimum):
                if {champ,ally}=={'DepBot','BannedSup'}:
                    return {'games':16,'winrate':.6,'ci95_wilson':[.36,.8],'effective_lift':2.3}
                if {champ,ally}=={'FreeBot','OpenSup'}:
                    return {'games':17,'winrate':.55,'ci95_wilson':[.33,.75],'effective_lift':2.3}
                return {'games':0,'winrate':.5,'ci95_wilson':[0,1],'effective_lift':1.0}
        class DepAdvisor:
            policy=SimpleNamespace(min_games=5)
            def context(self,region):return DependentSnapshot(),None,None
        s=DraftState(first_side='blue');s.history=[{} for _ in range(7)]
        s.bans['blue']=['BannedSup'];s.picks['blue']={'jng':'EnemyJng'}
        rows=[{'champion':'DepBot','role':'bot','score':.9,'reasons':['orig']},
              {'champion':'FreeBot','role':'bot','score':.8,'reasons':['orig']},
              {'champion':'OpenSup','role':'sup','score':.7,'reasons':['orig']}]
        result=reserve_pairs(rows,DepAdvisor(),s,'red','WLDS')
        dep=next(r for r in result if r['champion']=='DepBot')
        free=next(r for r in result if r['champion']=='FreeBot')
        self.assertEqual(dep['pair_reservation']['status'],'partner_pool_wiped')
        self.assertEqual(dep['pair_reservation']['priority_tier'],2)
        self.assertEqual(dep['pair_reservation']['role_games'],17)
        self.assertEqual(dep['pair_reservation']['blocked_partners'],
                         [{'champion':'BannedSup','games':16,'reason':'unavailable'}])
        s.bans['blue']=[]
        outside=next(r for r in reserve_pairs(rows,DepAdvisor(),s,'red','WLDS') if r['champion']=='DepBot')
        self.assertEqual(outside['pair_reservation']['blocked_partners'][0]['reason'],'out_of_pool')
        self.assertEqual(free['pair_reservation']['status'],'partners_available')
        self.assertEqual(free['pair_reservation']['priority_tier'],1)
        self.assertEqual(dep['score'],.9)

    def test_phase_split_demotes_dependent_bot_but_keeps_flexible_bot_at_tier1(self):
        class SplitSnapshot:
            role_counts={('bot','TightBot'):20,('bot','FlexBot'):30,('sup','TightSup'):17,('sup','FlexSup1'):10,('sup','FlexSup2'):6}
            def pair_evidence(self,role,champ,ally_role,ally,minimum):
                if {champ,ally}=={'TightBot','TightSup'}:
                    return {'games':17,'winrate':.55,'ci95_wilson':[.33,.75],'effective_lift':2.3}
                if {champ,ally}=={'FlexBot','FlexSup1'}:
                    return {'games':10,'winrate':.5,'ci95_wilson':[.24,.76],'effective_lift':1.3}
                if {champ,ally}=={'FlexBot','FlexSup2'}:
                    return {'games':6,'winrate':.5,'ci95_wilson':[.19,.81],'effective_lift':1.1}
                return {'games':0,'winrate':.5,'ci95_wilson':[0,1],'effective_lift':1.0}
        class SplitAdvisor:
            policy=SimpleNamespace(min_games=5)
            def context(self,region):return SplitSnapshot(),None,None
        # Turn 12 (Red R3): budget=2 before Phase 2 bans; Red has no bot/sup yet.
        s=DraftState(first_side='blue');s.history=[{} for _ in range(11)]
        s.picks['red']={'top':'RedTop','mid':'RedMid'}
        rows=[{'champion':'TightBot','role':'bot','score':.9,'reasons':['orig']},
              {'champion':'FlexBot','role':'bot','score':.85,'reasons':['orig']},
              {'champion':'TightSup','role':'sup','score':.8,'reasons':['orig']},
              {'champion':'FlexSup1','role':'sup','score':.7,'reasons':['orig']},
              {'champion':'FlexSup2','role':'sup','score':.6,'reasons':['orig']}]
        result=reserve_pairs(rows,SplitAdvisor(),s,'red','WLDS')
        tight=next(r for r in result if r['champion']=='TightBot')
        flex=next(r for r in result if r['champion']=='FlexBot')
        self.assertEqual(tight['pair_reservation']['status'],'at_risk')
        self.assertEqual(tight['pair_reservation']['priority_tier'],2)
        self.assertEqual(flex['pair_reservation']['status'],'partners_available')
        self.assertEqual(flex['pair_reservation']['priority_tier'],1)

    def test_mismatched_dependent_partner_is_demoted_when_zero_games_with_ally(self):
        class MismatchSnapshot:
            role_counts={('bot','FlexAdc'):10,('bot','SpecAdc'):17,('sup','SpecSup'):20,('sup','FlexSup'):6}
            def pair_evidence(self,role,champ,ally_role,ally,minimum):
                if {champ,ally}=={'SpecAdc','SpecSup'}:
                    return {'games':16,'winrate':.6,'ci95_wilson':[.36,.8],'effective_lift':2.3}
                if {champ,ally}=={'FlexAdc','FlexSup'}:
                    return {'games':2,'winrate':.5,'ci95_wilson':[.09,.91],'effective_lift':1.1}
                return {'games':0,'winrate':.5,'ci95_wilson':[0,1],'effective_lift':.83}
        class MismatchAdvisor:
            policy=SimpleNamespace(min_games=5)
            def context(self,region):return MismatchSnapshot(),None,None
        s=DraftState(first_side='blue');s.history=[{} for _ in range(16)]
        s.picks['red']={'top':'T','mid':'M','bot':'FlexAdc'}
        rows=[{'champion':'SpecSup','role':'sup','score':.9,'reasons':['orig']},
              {'champion':'FlexSup','role':'sup','score':.5,'reasons':['orig']}]
        result=reserve_pairs(rows,MismatchAdvisor(),s,'red','WLDS')
        spec=next(r for r in result if r['champion']=='SpecSup')
        flex=next(r for r in result if r['champion']=='FlexSup')
        self.assertEqual(spec['pair_reservation']['status'],'mismatched_dependent_pair')
        self.assertEqual(spec['pair_reservation']['priority_tier'],2)
        self.assertEqual(flex['pair_reservation']['status'],'completed_insufficient_support')
        self.assertEqual(flex['pair_reservation']['priority_tier'],1)

    def test_sparse_completed_pair_requires_review_even_before_enemy_five(self):
        s,side,rows=setup();result=reserve_pairs(rows,Advisor(),s,side,'WLDS')
        chosen=next(r for r in result if r['champion']=='Sparse')
        self.assertTrue(needs_tactical_review(chosen,{'bot':'A','sup':'B'}))
        self.assertFalse(needs_tactical_review(chosen,{'bot':'A','sup':'B'},True))
        self.assertEqual(chosen['pair_reservation']['status'],'completed_insufficient_support')

    def test_first_selection_can_repeat_and_is_validated(self):
        order=['red','red','blue','blue','red']
        self.assertEqual(first_selection_order(5,order),order)
        for invalid in [['green'],['blue','red']]:
            with self.assertRaises(ValueError):first_selection_order(1,invalid)


if __name__=='__main__':unittest.main()
