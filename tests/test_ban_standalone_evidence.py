from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'src'),str(Path(__file__).resolve().parents[1]/'src/07_recommender')]
from ban_pair_availability import standalone_ban_evidence


class StandaloneBanEvidenceTests(unittest.TestCase):
    def check(self,total=21,blocked=20,alternative=1,roles=None,picks=None,mid_games=10,available=None):
        snap=SimpleNamespace(role_counts={('bot','Mage'):total,('mid','Mage'):mid_games},
            pair_counts={('bot','Mage','sup','Anchor'):blocked,('bot','Mage','sup','Alternative'):alternative})
        pools={'sup':[{'champion':c} for c in (['Alternative'] if available is None else available)]}
        ev=[{'bot':'Mage','support':'Anchor','games':blocked}]
        return standalone_ban_evidence(snap,'Mage',roles or ['bot'],pools,picks or {},{'Anchor'},ev,5)

    def test_dominant_lost_partner_and_insufficient_remaining_samples_is_demoted(self):
        info=self.check()
        self.assertTrue(info['requires_review'])
        self.assertEqual(info['roles'][0]['usable_partner_games'],1)
        self.assertEqual(info['priority_tier'],1)

    def test_available_main_partner_or_supported_alternatives_keep_priority(self):
        self.assertFalse(self.check(available=['Anchor','Alternative'])['requires_review'])
        self.assertFalse(self.check(total=30,blocked=20,alternative=10)['requires_review'])
        self.assertFalse(self.check(total=25,blocked=20,alternative=5)['requires_review'])

    def test_flex_role_only_rescues_when_its_contributing_history_is_supported(self):
        self.assertFalse(self.check(roles=['bot','mid'],mid_games=10)['requires_review'])
        self.assertTrue(self.check(roles=['bot','mid'],mid_games=2)['requires_review'])

    def test_unpaired_or_unknown_rows_do_not_count_as_standalone_evidence(self):
        # N - blocked = 5, but only one observed pairing is actually usable.
        self.assertTrue(self.check(total=25,blocked=20,alternative=1)['requires_review'])
        self.assertEqual(self.check(total=25,blocked=20,alternative=1)['roles'][0]['usable_partner_games'],1)

    def test_low_dependency_does_not_trigger_this_specific_gate(self):
        self.assertFalse(self.check(total=100,blocked=20,alternative=1)['requires_review'])
        self.assertFalse(self.check(total=4,blocked=3,alternative=1)['requires_review'])

    def test_fixed_ally_uses_only_the_observed_pair_with_that_ally(self):
        self.assertFalse(self.check(available=[],picks={'sup':'Anchor'})['requires_review'])
        self.assertTrue(self.check(available=['Alternative'],picks={'sup':'UnseenSupport'})['requires_review'])

    def test_reverse_support_and_no_contributing_roles(self):
        snap=SimpleNamespace(role_counts={('sup','MageSupport'):21},pair_counts={('sup','MageSupport','bot','BotMage'):20})
        ev=[{'bot':'BotMage','support':'MageSupport','games':20}]
        info=standalone_ban_evidence(snap,'MageSupport',['sup'],{'bot':[]},{},{'BotMage'},ev,5)
        self.assertTrue(info['requires_review'])
        self.assertFalse(standalone_ban_evidence(snap,'MageSupport',[],{}, {},{'BotMage'},ev,5)['requires_review'])


if __name__=='__main__':unittest.main()
