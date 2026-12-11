from copy import deepcopy
import hashlib
import importlib
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import numpy as np
from fastapi.testclient import TestClient

api=importlib.import_module('src.api.app')
ROOT=Path(__file__).resolve().parents[1]


class DraftApiTests(unittest.TestCase):
    def test_session_accepts_precise_cutoff_and_preserves_old_dates(self):
        day='2026-09-17'
        instant=day+'T10:14:40+00:00'
        self.assertEqual(api.Settings(as_of=instant).as_of,instant)
        self.assertEqual(api.Settings(as_of=day).as_of,day)
        with self.assertRaises(ValueError):
            api.Settings(as_of=day+'T10:14:40')
        with self.assertRaises(ValueError):
            api.Settings(as_of='2026-02-31')

    def test_ban_history_is_separate_descriptive_pool_and_filters_unavailable(self):
        response=TestClient(api.app).post('/api/draft/view',json={'session':{'settings':{'as_of':'2026-11-28'}}})
        self.assertEqual(response.status_code,200,response.text)
        view=response.json();pool=view['ban_pool_evidence']
        self.assertFalse(pool['affects_ranking'])
        self.assertEqual(pool['games'],view['scope']['patch_games'])
        self.assertTrue(pool['candidates'])
        self.assertTrue(all(c['ban_games']>=pool['minimum_ban_games'] for c in pool['candidates']))
        for row in view['recommendations']:
            self.assertEqual(row['ban_history']['games'],pool['games'])
            self.assertFalse(row['ban_history']['affects_ranking'])
        chosen=pool['candidates'][0]['champion']
        after=TestClient(api.app).post('/api/draft/action',json={'session':view['session'],'champion':chosen}).json()
        self.assertNotIn(chosen,{c['champion'] for c in after['ban_pool_evidence']['candidates']})

    @classmethod
    def setUpClass(cls):
        cls.client=TestClient(api.app)
        cls.names=[row['name'] for row in api.registry()['champions']]
        cls.db=ROOT/'data/database/lol_live_data.db'
        cls.before=hashlib.sha256(cls.db.read_bytes()).hexdigest()

    @classmethod
    def tearDownClass(cls):
        cls.client.close()
        assert hashlib.sha256(cls.db.read_bytes()).hexdigest()==cls.before

    def session(self):return api.Session().model_dump()

    def test_auto_reuses_only_matching_advice_and_isolates_returned_rows(self):
        state=api.DraftState()
        settings=api.Settings()
        with patch.object(api,'_last_advice',None), patch.object(api,'score_turn',return_value=[{'champion':'fixture','ban_evidence':{'priority_tier':1}}]) as score:
            api.recommend(state,settings)[0]['champion']='changed'
            self.assertEqual(api.recommend(state,settings)[0]['champion'],'fixture')
            self.assertEqual(score.call_count,1)
            api.recommend(state,settings,only_role='mid')
            state.used_champions.append('previous game')
            api.recommend(state,settings,only_role='mid')
            api.recommend(state,settings,only_role='mid',top_k=10000)
            self.assertEqual(score.call_count,4)

    def test_supplied_second_game_no_longer_auto_bans_both_halves(self):
        session=json.loads((ROOT/'tests/fixtures/ban_pair_session.json').read_text(encoding='utf-8'))
        session['snapshot_id']=None;session['current']['history']=[]
        view=self.client.post('/api/draft/view',json={'session':session}).json()
        self.assertEqual(len(view['games'][-1]['used_champions']),10)
        for _ in range(6):
            response=self.client.post('/api/draft/action',json={'session':view['session'],'auto':True})
            self.assertEqual(response.status_code,200,response.text)
            view=response.json()
        bans=view['games'][-1]['bans']['blue']
        self.assertIn('Seraphine',bans)
        self.assertNotIn('Ashe',bans)
        original=json.loads((ROOT/'tests/fixtures/ban_pair_session.json').read_text(encoding='utf-8'))
        original['snapshot_id']=None;original['current']['history']=original['current']['history'][:5]
        advice=self.client.post('/api/draft/explain',json={'session':original,'game_index':1,'turn':5}).json()['advice']
        self.assertTrue(advice['ban_evidence']['requires_review'])
        role=advice['ban_evidence']['roles'][0]
        self.assertEqual((role['role_games'],role['blocked_pair_games'],role['usable_partner_games']),(21,20,0))
        self.assertGreater(advice['ban_value_breakdown']['enemy_base_loss'],0)
        self.assertEqual(advice['ban_value_breakdown']['enemy_pair_loss'],0)

    def test_review_only_auto_ban_is_blocked_even_with_pick_test_flag_and_manual_is_allowed(self):
        session=self.session();session['settings']['allow_statistical_auto']=True
        row={'champion':'Ashe','role':None,'ban_evidence':{'requires_review':True,'reason':'Insufficient standalone history'}}
        with patch.object(api,'recommend',return_value=[row]):
            auto=self.client.post('/api/draft/action',json={'session':session,'auto':True})
            self.assertEqual(auto.status_code,409)
            manual=self.client.post('/api/draft/action',json={'session':session,'champion':'Ashe'})
            self.assertEqual(manual.status_code,200,manual.text)
            self.assertEqual(manual.json()['games'][-1]['bans']['blue'],['Ashe'])

    def test_contextual_ban_public_advice_exposes_blocked_partner_and_retains_base(self):
        session=self.session()
        session['settings'].update(region='WLDS',as_of='2026-11-04')
        session['current']['history']=[{'side':'blue','action':'ban','champion':'Rumble','role':None},
                                      {'side':'red','action':'ban','champion':'Seraphine','role':None}]
        session['current']['history'].append({'side':'blue','action':'ban','champion':'Ashe','role':None})
        result=self.client.post('/api/draft/explain',json={'session':session,'game_index':0,'turn':3})
        self.assertEqual(result.status_code,200)
        ashe=result.json()['advice']
        enemy=next(r for r in ashe['ban_partner_availability'] if r['side']=='enemy')
        self.assertGreater(enemy['base_score'],0)
        self.assertTrue(enemy['base_preserved'])
        self.assertTrue(any(p['champion']=='Seraphine' and not p['available'] for p in enemy['historical_partners']))
        breakdown=ashe['ban_value_breakdown']
        self.assertGreater(breakdown['enemy_base_loss'],0)
        self.assertEqual(breakdown['enemy_pair_loss'],0)
        self.assertAlmostEqual(breakdown['net_priority'],breakdown['enemy_base_loss']+breakdown['enemy_pair_loss']-breakdown['own_base_cost']-breakdown['own_pair_cost'])
        self.assertNotIn('contextual_trace',ashe)

    def game(self,start=0,first='blue',turns=20):
        moves=[];picks={'blue':0,'red':0}
        for i,(side,kind) in enumerate(api.draft_schedule(first)[:turns]):
            role=api.ROLES[picks[side]] if kind=='pick' else None
            if kind=='pick':picks[side]+=1
            moves.append({'side':side,'action':kind,'champion':self.names[start+i],'role':role})
        return {'first_side':first,'history':moves,'swaps':[]}

    def test_catalog_health_and_static_ui_do_not_expose_project_files(self):
        self.assertEqual(self.client.get('/api/health').json()['pick_scoring'],'current')
        result=self.client.get('/api/catalog');self.assertEqual(result.status_code,200)
        self.assertGreater(len(result.json()['champions']),100)
        self.assertNotIn('RIOT_API_KEY',result.text)
        self.assertEqual(self.client.get('/.env').status_code,404)
        self.assertEqual(self.client.get('/data/database/lol_live_data.db').status_code,404)

    def test_view_uses_real_engine_and_only_public_advice(self):
        result=self.client.post('/api/draft/view',json={'session':self.session()})
        self.assertEqual(result.status_code,200,result.text)
        data=result.json()
        self.assertEqual((data['turn']['side'],data['turn']['action'],data['turn']['number']),('blue','ban',1))
        self.assertEqual(len(data['recommendations']),5)
        self.assertGreater(data['scope']['history_games'],0)
        self.assertNotIn('_puuid',result.text)
        self.assertNotIn('contextual_trace',result.text)
        self.assertTrue(all(row.get('reason') or row.get('reasons') for row in data['recommendations']))

    def test_snapshot_is_pinned_and_replays_identically(self):
        first=self.client.post('/api/draft/view',json={'session':self.session()}).json()
        self.assertIsNotNone(first['session']['settings']['as_of'])
        self.assertEqual(first['configuration']['contextual_version'],'fixed_capacity_standalone_evidence_v5')
        second=self.client.post('/api/draft/view',json={'session':first['session']}).json()
        self.assertEqual(first['recommendations'],second['recommendations'])
        self.assertEqual(first['session']['snapshot_id'],second['session']['snapshot_id'])
        first['session']['settings']['allow_statistical_auto']=True
        self.assertEqual(self.client.post('/api/draft/view',json={'session':first['session']}).status_code,200)

    def test_changed_snapshot_or_configuration_requires_new_session(self):
        first=self.client.post('/api/draft/view',json={'session':self.session()}).json()
        invalid=deepcopy(first['session']);invalid['snapshot_id']='0'*64
        self.assertEqual(self.client.post('/api/draft/view',json={'session':invalid}).status_code,409)
        first['session']['settings']['ban_strategy']='legacy'
        self.assertEqual(self.client.post('/api/draft/view',json={'session':first['session']}).status_code,409)

    def test_all_computation_endpoints_reject_mismatched_snapshot_before_recommending(self):
        session=self.session();session['current']=self.game(turns=6);session['snapshot_id']='0'*64
        requests=[('/api/draft/explain',{'game_index':0,'turn':1}),
                  ('/api/draft/action',{'auto':True}),
                  ('/api/draft/swap',{'side':'blue','champion':self.names[0],'target_role':'mid'})]
        with patch.object(api,'recommend') as recommend:
            for route,extra in requests:
                self.assertEqual(self.client.post(route,json={'session':session,**extra}).status_code,409)
            recommend.assert_not_called()

    def test_explanation_rejects_changed_source_and_explanation_identity(self):
        session=self.session();session['current']=self.game(turns=6)
        first=self.client.post('/api/draft/view',json={'session':session}).json()
        request={'session':first['session'],'game_index':0,'turn':1}
        with patch.object(api,'source_fingerprint',return_value='0'*64):
            self.assertEqual(self.client.post('/api/draft/explain',json=request).status_code,409)
        evidence=api.explanations_for_server()
        changed={**evidence.source_identity,'rank_sha256':'0'*64}
        with patch.object(evidence,'source_identity',changed):
            self.assertEqual(self.client.post('/api/draft/explain',json=request).status_code,409)
        self.assertIn('rank_sha256',first['explanation_sources'])
        self.assertIn('catalog_sha256',first['explanation_sources'])

    def test_changed_source_cannot_reuse_stale_advisor_cache(self):
        with patch.object(api,'source_fingerprint',return_value='0'*64):
            result=self.client.post('/api/draft/view',json={'session':self.session()})
        self.assertEqual(result.status_code,409)
        self.assertIn('khởi động lại API',result.json()['detail'])

    def test_duplicate_wrong_turn_and_forged_board_are_rejected(self):
        session=self.session();session['current']=self.game(turns=1)
        result=self.client.post('/api/draft/action',json={'session':session,'champion':self.names[0]})
        self.assertEqual(result.status_code,400)
        invalid=deepcopy(session);invalid['current']['history'].append({'side':'blue','action':'ban','champion':self.names[1],'role':None})
        self.assertEqual(self.client.post('/api/draft/view',json={'session':invalid}).status_code,400)
        invalid=deepcopy(session);invalid['current']['picks']={'blue':{'top':'invented'}}
        self.assertEqual(self.client.post('/api/draft/view',json={'session':invalid}).status_code,422)
        session['settings']['pick_scoring']='simple'
        self.assertEqual(self.client.post('/api/draft/view',json={'session':session}).status_code,422)

    def test_manual_pick_swap_and_replay_keep_flex_role(self):
        session=self.session();session['current']=self.game(turns=6)
        result=self.client.post('/api/draft/action',json={'session':session,'champion':self.names[15],'role':'mid'})
        self.assertEqual(result.status_code,200,result.text)
        session=result.json()['session']
        result=self.client.post('/api/draft/swap',json={'session':session,'side':'blue','champion':self.names[15],'target_role':'top'})
        self.assertEqual(result.status_code,200,result.text)
        data=result.json();self.assertEqual(data['games'][-1]['picks']['blue'],{'top':self.names[15]})
        replay=self.client.post('/api/draft/view',json={'session':data['session']})
        self.assertEqual(replay.json()['games'][-1]['picks']['blue'],{'top':self.names[15]})

    def test_auto_missing_evidence_requires_explicit_test_flag(self):
        session=self.session();session['current']=self.game(turns=19)
        row={'champion':self.names[30],'role':'sup','review_required':True}
        with patch.object(api,'recommend',side_effect=lambda state,*a,**kw:[] if state.complete else [row]):
            result=self.client.post('/api/draft/action',json={'session':session,'auto':True})
            self.assertEqual(result.status_code,409)
            self.assertEqual(len(session['current']['history']),19)
            session['settings']['allow_statistical_auto']=True
            result=self.client.post('/api/draft/action',json={'session':session,'auto':True})
            self.assertEqual(result.status_code,200,result.text)
            self.assertTrue(result.json()['games'][-1]['complete'])

    def test_five_game_replay_derives_fearless_locks_and_rejects_reuse(self):
        session=self.session();games=[self.game(start=i*20,first='blue' if i%2==0 else 'red') for i in range(5)]
        session['completed']=games[:4];session['current']=games[4]
        result=self.client.post('/api/draft/view',json={'session':session})
        self.assertEqual(result.status_code,200,result.text)
        data=result.json();self.assertTrue(data['series_complete'])
        self.assertEqual([len(g['used_champions']) for g in data['games']],[0,10,20,30,40])
        session['current']['history'][0]['champion']=games[0]['history'][6]['champion']
        self.assertEqual(self.client.post('/api/draft/view',json={'session':session}).status_code,400)
        session=self.session();session['completed']=[self.game(turns=2)]
        self.assertEqual(self.client.post('/api/draft/view',json={'session':session}).status_code,400)

    def test_history_explanation_does_not_invent_score_for_manual_unknown_role(self):
        selected=next(c['name'] for c in api.registry()['champions'] if c['roles'] and 'jng' not in c['roles'])
        bans=[name for name in self.names if name!=selected][:6]
        session=self.session();session['current']=self.game(turns=6)
        for move,name in zip(session['current']['history'],bans):move['champion']=name
        session['current']['history'].append({'side':'blue','action':'pick','champion':selected,'role':'jng'})
        result=self.client.post('/api/draft/explain',json={'session':session,'game_index':0,'turn':7})
        self.assertEqual(result.status_code,200,result.text)
        self.assertIsNone(result.json()['advice']);self.assertTrue(result.json()['notice'])

    def test_nonfinite_measurements_are_null_in_json(self):
        data=api.clean({'games':np.int64(3),'missing':np.nan,'value':np.float64(-120)})
        json.dumps(data,allow_nan=False)
        self.assertIsNone(data['missing']);self.assertEqual(data['value'],-120)

    def bot_window_session(self,mirror=False):
        session=self.session();session['settings']['region']='WLDS';session['settings']['as_of']='2026-11-24'
        turns=[('blue','ban','Qiyana',None),('red','ban','Nocturne',None),
            ('blue','ban','Olaf',None),('red','ban','Vi',None),('blue','ban','Ezreal',None),
            ('red','ban','Lee Sin',None),('blue','pick','Cassiopeia','mid'),
            ('red','pick','Renata Glasc','sup'),('red','pick','Kalista','bot'),
            ('blue','pick','Nautilus','sup')]
        if mirror:
            session['settings'].update(blue_team='Gen.G',red_team='T1')
            session['current']['first_side']='red'
        session['current']['history']=[{'side':('red' if side=='blue' else 'blue') if mirror else side,
            'action':kind,'champion':champ,'role':role} for side,kind,champ,role in turns]
        return session

    def test_real_pair_window_secures_supported_adc_before_bans(self):
        session=self.bot_window_session()
        result=self.client.post('/api/draft/view',json={'session':session})
        self.assertEqual(result.status_code,200,result.text)
        row=result.json()['recommendations'][0]
        self.assertEqual(row['role'],'bot')
        self.assertEqual(row['pair_reservation']['status'],'secure_now')
        self.assertEqual(row['pair_reservation']['enemy_bans_before_next_own_pick'],2)
        self.assertGreaterEqual(row['pair_reservation']['pair_evidence']['games'],5)
        self.assertEqual(row['lane_partner_sample']['ally'],'Nautilus')
        self.assertEqual(row['lane_partner_sample']['games'],row['pair_reservation']['pair_evidence']['games'])
        self.assertGreaterEqual(row['lane_partner_sample']['anchor_games'],row['lane_partner_sample']['games'])

    def test_real_pair_window_mirrors_with_red_first_selection(self):
        output=[]
        for mirror in [False,True]:
            result=self.client.post('/api/draft/view',json={'session':self.bot_window_session(mirror)})
            self.assertEqual(result.status_code,200,result.text)
            output.append([(r['champion'],r.get('role'),r.get('pair_reservation')) for r in result.json()['recommendations']])
        self.assertEqual(output[0],output[1])

    def test_role_filter_warns_instead_of_returning_adc_for_top(self):
        result=self.client.post('/api/draft/view',json={'session':self.bot_window_session(),'only_role':'top'})
        self.assertEqual(result.status_code,200,result.text)
        self.assertTrue(all(r['role']=='top' for r in result.json()['recommendations']))
        self.assertEqual(result.json()['recommendations'][0]['pair_reservation']['status'],'at_risk')

    def test_same_team_can_have_first_selection_two_games_in_a_row(self):
        session=self.session();session['completed']=[self.game(first='red')]
        session['current']['first_side']='red'
        result=self.client.post('/api/draft/view',json={'session':session})
        self.assertEqual(result.status_code,200,result.text)
        self.assertEqual(result.json()['turn']['side'],'red')
        self.assertEqual(len(result.json()['games'][-1]['used_champions']),10)

    def late_top_session(self):
        session=self.bot_window_session()
        tail=[('blue','pick','Jhin','bot'),('red','pick','Orianna','mid'),
            ('red','ban','Jayce',None),('blue','ban','Jarvan IV',None),
            ('red','ban','Rumble',None),('blue','ban','Pantheon',None),
            ('red','pick','Ambessa','top'),('blue','pick','Wukong','jng')]
        session['current']['history'] += [{'side':s,'action':a,'champion':c,'role':r} for s,a,c,r in tail]
        return session

    def test_manual_pick_without_role_uses_next_popular_free_position(self):
        session=self.bot_window_session();session['current']['history']=session['current']['history'][:9]
        view=self.client.post('/api/draft/view',json={'session':session}).json()
        occupied=view['games'][-1]['picks']['blue']
        expected=next(p['role'] for p in view['role_preferences']['Galio'] if p['role'] not in occupied)
        self.assertEqual(view['role_preferences']['Galio'][0]['role'],'mid')
        result=self.client.post('/api/draft/action',json={'session':view['session'],'champion':'Galio'})
        self.assertEqual(result.status_code,200,result.text)
        self.assertEqual(result.json()['session']['current']['history'][-1]['role'],expected)
        self.assertEqual(result.json()['games'][-1]['picks']['blue']['mid'],'Cassiopeia')

    def test_known_top_opponent_does_not_wait_for_all_five_enemy_picks(self):
        session=self.late_top_session()
        view=self.client.post('/api/draft/view',json={'session':session}).json()
        self.assertEqual(len(view['games'][-1]['picks']['red']),4)
        gnar=next(r for r in view['recommendations'] if r['champion']=='Gnar')
        self.assertEqual(gnar['lane_review']['games'],6)
        self.assertEqual(gnar['lane_review']['opponent'],'Ambessa')
        self.assertFalse(gnar['lane_review']['requires_review'])
        galio=next(r for r in view['recommendations'] if r['champion']=='Galio')
        self.assertEqual(galio['lane_review']['games'],0)
        self.assertTrue(api.needs_tactical_review(galio,view['games'][-1]['picks']['red']))
        # Force the candidate only to exercise the HTTP auto-finalization guard.
        with patch.object(api,'recommend',return_value=[galio]):
            result=self.client.post('/api/draft/action',json={'session':view['session'],'auto':True})
        self.assertEqual(result.status_code,409)

    def test_high_raw_matchup_winrate_does_not_hide_two_game_sample(self):
        view=self.client.post('/api/draft/view',json={'session':self.late_top_session()}).json()
        renekton=next(r for r in view['recommendations'] if r['champion']=='Renekton')
        self.assertEqual(renekton['lane_review']['games'],2)
        self.assertEqual(renekton['lane_review']['winrate'],1.)
        self.assertTrue(renekton['lane_review']['requires_review'])
        order=[r['champion'] for r in view['recommendations']]
        self.assertLess(order.index('Gnar'),order.index('Renekton'))
        insufficient=[r for r in view['recommendations'] if r['lane_review']['requires_review']]
        self.assertEqual([r['ranking_score'] for r in insufficient],sorted([r['ranking_score'] for r in insufficient],reverse=True))

    def test_banned_primary_partner_demotes_dependent_adc_before_enemy_bot_revealed(self):
        self.assertEqual(self.session()['settings']['region'],'ALL')
        session=self.session();session['settings']['region']='WLDS';session['settings']['as_of']='2026-11-24'
        turns=[('blue','ban','Seraphine',None),('red','ban','Nocturne',None),
            ('blue','ban','Qiyana',None),('red','ban','Vi',None),
            ('blue','ban','Olaf',None),('red','ban','Renata Glasc',None),
            ('blue','pick','Jarvan IV','jng')]
        session['current']['history']=[{'side':s,'action':a,'champion':c,'role':r} for s,a,c,r in turns]
        view=self.client.post('/api/draft/view',json={'session':session,'only_role':'bot'}).json()
        self.assertEqual(view['configuration']['pair_safety'],'bot_reservation_v2')
        names=[r['champion'] for r in view['recommendations']]
        self.assertIn('Lucian',names)
        self.assertNotIn('Ashe',names)

    def test_my_team_option_is_available_everywhere_and_uses_neutral_roster(self):
        catalog=self.client.get('/api/catalog').json()
        self.assertTrue(all(region['teams'][0]=='My Team' for region in catalog['regions']))
        session=self.session()
        session['settings']['blue_team']='My Team'
        session['settings']['red_team']='Gen.G'
        view=self.client.post('/api/draft/view',json={'session':session}).json()
        self.assertEqual(view['rosters']['blue'],{})
        self.assertTrue(view['rosters']['red'])
        self.assertEqual(len(view['recommendations']),5)
        session=view['session'];session['current']=self.game(turns=6)
        pick_view=self.client.post('/api/draft/view',json={'session':session}).json()
        self.assertEqual(pick_view['turn']['side'],'blue')
        self.assertEqual(pick_view['turn']['action'],'pick')
        self.assertTrue(pick_view['recommendations'])
        self.assertTrue(all('mastery' not in (row.get('score_components') or {}) for row in pick_view['recommendations']))

    def test_series_opening_uses_prior_own_bans_with_same_current_board(self):
        settings=api.Settings(region='WLDS',as_of='2026-11-13',ban_strategy='series')
        state=api.DraftState(first_side='red')
        first=api.recommend(state,settings)
        target=first[1]['champion']
        previous=api.Game(history=[api.Move(side='red',action='ban',champion=target)])
        result=api.recommend(state,settings,completed=[previous])
        self.assertEqual(result[0]['champion'],target)
        self.assertEqual(result[0]['series_opening']['previous'],1)
        self.assertEqual(api.recommend(state,settings)[0]['champion'],first[0]['champion'])

    def test_pick_plan_applies_only_to_own_side_and_role(self):
        session=self.session()
        session['settings']['as_of']='2026-11-13'
        def view():
            response=self.client.post('/api/draft/view',json={'session':session})
            self.assertEqual(response.status_code,200,response.text)
            return response.json()['recommendations']
        ban=view()[0]['champion']
        session['current']=self.game(turns=6)
        target=view()[-1]
        goals=[{'champion':target['champion'],'role':target['role']}]
        session['settings']['pick_goals']=goals
        first=view()[0]
        self.assertEqual((first['champion'],first['role']),(target['champion'],target['role']))
        self.assertTrue(first['user_preference'])
        session['current']=self.game(turns=0)
        session['settings']['pick_goals']=[{'champion':ban,'role':'top'}]
        self.assertNotIn(ban,{r['champion'] for r in view()})
        session['settings']['plan_side']='red'
        self.assertEqual(view()[0]['champion'],ban)

    def test_broken_plan_uses_normal_ranking_in_both_directions(self):
        settings=api.Settings(as_of='2026-11-13',pick_goals=[
            api.PickGoal(role='bot',champion='Lucian'),api.PickGoal(role='sup',champion='Milio')])
        baseline=settings.model_copy(update={'pick_goals':[]})
        for blocked,role in [('Lucian','bot'),('Milio','sup')]:
            state=api.DraftState(used_champions=[blocked])
            self.assertEqual(api.missing_plan_roles(state,settings),[role])
            for (actor,action),name in zip(state.schedule,self.names):
                if action=='pick':break
                state.apply(actor,action,blocked if len(state.history)==1 else name)
                if len(state.history)==1:state.used_champions.clear()
            self.assertEqual(api.missing_plan_roles(state,settings),[role])
            def ranked(config):
                return [(r['champion'],r['role'],r['ranking_score']) for r in api.score_turn(state,config,None,5)]
            self.assertEqual(ranked(settings),ranked(baseline))

    def test_plan_alternatives_and_secured_picks_across_roles(self):
        for role in api.ROLES:
            other=next(r for r in api.ROLES if r!=role)
            first,backup,partner=self.names[:3]
            goals=[api.PickGoal(role=r,champion=c) for r,c in [(role,first),(role,backup),(other,partner)]]
            settings=api.Settings(plan_side='red',pick_goals=goals)
            state=api.DraftState()
            state.bans['blue']=[first]
            self.assertFalse(api.missing_plan_roles(state,settings))
            state.picks['blue'][role]=backup
            self.assertEqual(api.missing_plan_roles(state,settings),[role])
            state.picks['blue'].clear()
            state.picks['red'][role]=backup
            self.assertFalse(api.missing_plan_roles(state,settings))

    def test_both_anonymous_teams_have_independent_draft_sides(self):
        session = self.session()
        session['settings'].update(blue_team='My Team', red_team='My Team')
        for turns in (0, 1, 6, 7):
            session['current'] = self.game(turns=turns)
            response = self.client.post('/api/draft/view', json={'session': session})
            self.assertEqual(response.status_code, 200, response.text)
            view = response.json()
            self.assertEqual(view['rosters'], {'blue': {}, 'red': {}})
            self.assertTrue(view['recommendations'])
            self.assertEqual(view['turn']['side'], 'red' if turns in (1, 7) else 'blue')

    def test_explicit_bot_mage_does_not_require_filling_mid_first(self):
        session=self.session();session['current']=self.game(turns=6)
        result=self.client.post('/api/draft/action',json={'session':session,'champion':'Mel','role':'bot'})
        self.assertEqual(result.status_code,200,result.text)
        board=result.json()['games'][-1]['picks']['blue']
        self.assertEqual(board,{'bot':'Mel'})
        self.assertNotIn('mid',board)
        self.assertTrue(any(r['role']=='bot' for r in result.json()['role_preferences']['Mel']))

    def test_opening_context_distinguishes_color_from_first_pick(self):
        session=self.session();session['current']=self.game(first='red',turns=7)
        result=self.client.post('/api/draft/view',json={'session':session})
        self.assertEqual(result.status_code,200,result.text)
        context=result.json()['opening_context']
        self.assertFalse(context['actor_has_first_pick'])
        self.assertEqual(context['slot'],'S1')
        self.assertEqual(context['consecutive_own_picks'],2)
        self.assertFalse(context['affects_ranking'])


if __name__=='__main__':unittest.main()
