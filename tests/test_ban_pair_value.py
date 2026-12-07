"""Behavioral checks for additive, once-per-team pair option value."""
from copy import deepcopy
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'src'),str(Path(__file__).resolve().parents[1]/'src/07_recommender')]
from ban_planner import BanPlanner
from simulate_draft_match import DraftState


class Snapshot:
    pair_counts={('bot','Mage','sup','Primary'):20,('sup','Primary','bot','Mage'):20,
        ('bot','Mage','sup','Alternative'):10,('sup','Alternative','bot','Mage'):10}
    def pair_evidence(self,role,champ,other,partner,minimum):
        return {'games':self.pair_counts[role,champ,other,partner],
                'effective_lift':4. if 'Primary' in [champ,partner] else 2.}
    def metadata(self):return {}


class Advisor:
    policy=SimpleNamespace(min_games=5,candidate_min_games=1)
    def __init__(self,snapshot=None):self.snapshot=snapshot or Snapshot()
    def context(self,region):return self.snapshot,None,None
    def recommend_picks(self,role,own,enemy,**kwargs):
        names={'bot':['Mage','Backup'],'sup':['Primary','Alternative','Other']}.get(role,[])
        return [{'champion':champ,'score':.9-i*.1,'games':30,'evidence_status':'observed_candidate'}
                for i,champ in enumerate(names) if champ not in set(own.values())|set(enemy.values())]


def planner(snapshot=None):return BanPlanner(Advisor(snapshot),{'blue':{},'red':{}},{'blue':'A','red':'B'},'ALL')


class BanPairValueTests(unittest.TestCase):
    def test_base_is_preserved_when_partner_is_banned_locked_or_picked(self):
        p=planner();open_state=DraftState()
        base=next(r for r in p.pools(open_state,'red')['bot'] if r['champion']=='Mage')['score']
        for kind in ['ban','lock','pick']:
            s=DraftState()
            if kind=='ban':s.bans['blue']=['Primary']
            elif kind=='lock':s.used_champions=['Primary']
            else:s.picks['blue']={'sup':'Primary'}
            row=next(r for r in p.pools(s,'red')['bot'] if r['champion']=='Mage')
            self.assertEqual(row['score'],base)
            self.assertLess(p.pair_pool(s,'red')['value'],p.pair_pool(open_state,'red')['value'])

    def test_alternative_is_retained_and_no_new_bonus_after_all_pairs_are_broken(self):
        p=planner();s=DraftState();initial=p.pair_pool(s,'red')['value']
        s.bans['blue']=['Primary'];remaining=p.pair_pool(s,'red')
        self.assertTrue(0<remaining['value']<initial)
        self.assertEqual([r['support'] for r in remaining['options']],['Alternative'])
        s.bans['blue'].append('Alternative')
        self.assertEqual(p.pair_pool(s,'red')['value'],0)
        row=next(r for r in p.contextual(s,'blue') if r['champion']=='Mage')
        self.assertEqual(row['enemy_pair_loss'],0)
        self.assertGreater(row['enemy_base_loss'],0)

    def test_pair_is_counted_once_and_order_does_not_change_total_loss(self):
        p=planner();initial=DraftState()
        a=p.pair_pool(initial,'red')['value']
        # Over any sequence of exclusions, marginal loss telescopes; both
        # endpoints cannot claim the full pair value twice.
        for order in [('Mage','Primary'),('Primary','Mage')]:
            state=DraftState();loss=0
            for champ in order:
                before=p.pair_pool(state,'red')['value'];state.bans['blue'].append(champ)
                loss+=before-p.pair_pool(state,'red')['value']
            self.assertAlmostEqual(loss,a)

    def test_fixed_partner_does_not_get_another_future_pair_bonus(self):
        p=planner();s=DraftState();s.picks['red']={'sup':'Primary'}
        info=p.pair_pool(s,'red')
        self.assertEqual(info['value'],0)
        self.assertEqual(info['status'],'fixed_partner_already_scored')

    def test_sparse_neutral_asymmetric_or_missing_evidence_has_no_bonus(self):
        for kind in ['sparse','neutral','asymmetric','missing']:
            snapshot=Snapshot()
            if kind=='sparse':snapshot.pair_counts={key:4 for key in snapshot.pair_counts}
            elif kind=='neutral':snapshot.pair_evidence=lambda *args:{'games':20,'effective_lift':1.}
            elif kind=='asymmetric':snapshot.pair_evidence=lambda role,*args:{'games':20,'effective_lift':4. if role=='bot' else .9}
            else:snapshot.pair_counts={}
            self.assertEqual(planner(snapshot).pair_pool(DraftState(),'red')['value'],0)

    def test_no_sparse_fallback_promotion_or_champion_name_rules(self):
        snapshot=Snapshot();snapshot.pair_counts={('bot','Backup','sup','Primary'):20,('sup','Primary','bot','Backup'):20}
        p=planner(snapshot)
        original=p.advisor.recommend_picks
        def recommend(role,*args,**kwargs):
            rows=original(role,*args,**kwargs)
            for row in rows:
                if row['champion']=='Backup':row['evidence_status']='sparse_candidate'
            return rows
        p.advisor.recommend_picks=recommend
        self.assertEqual(p.pair_pool(DraftState(),'red')['value'],0)
        self.assertEqual(p.pair_pool(DraftState(),'red',['Mage'])['value'],0)

    def test_breakdown_reconciles_with_net_priority_and_state_is_not_mutated(self):
        p=planner();s=DraftState();original=deepcopy(s.as_dict())
        row=next(r for r in p.contextual(s,'blue') if r['champion']=='Primary')
        b=row['ban_value_breakdown']
        self.assertAlmostEqual(row['contextual_score'],b['enemy_base_loss']+b['enemy_pair_loss']-b['own_base_cost']-b['own_pair_cost'])
        self.assertGreater(row['enemy_pair_loss'],0)
        self.assertEqual(s.as_dict(),original)

    def test_supported_pair_with_stronger_replacement_has_smaller_marginal_loss(self):
        p=planner();s=DraftState()
        value=p.pair_pool(s,'red')['value']
        self.assertGreater(value,0)
        row=next(r for r in p.contextual(s,'blue') if r['champion']=='Primary')
        after=p.pair_pool(s,'red',['Primary'])['value']
        self.assertGreater(after,0)
        self.assertAlmostEqual(row['enemy_pair_loss'],(value-after)/5)

    def test_context_cache_keeps_first_pick_ownership_separate(self):
        p=planner()
        first=p.contextual(DraftState(first_side='blue'),'blue')
        second=p.contextual(DraftState(first_side='red'),'blue')
        self.assertTrue(all(r['first_pick_side']=='blue' for r in first))
        self.assertTrue(all(r['first_pick_side']=='red' for r in second))
        self.assertTrue(first[0]['own_next_pick_before_enemy'])
        self.assertFalse(second[0]['own_next_pick_before_enemy'])


if __name__=='__main__':unittest.main()
