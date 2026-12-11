"""Contextual one-step ban scoring; no response-tree search.

Pool loss and self-denial are draft-priority heuristics, not win probabilities.
"""
from copy import deepcopy
from dataclasses import dataclass,asdict
from time import perf_counter
import numpy as np
from draft_advisor import ROLES
from draft_meta import team_key
from ban_pair_availability import supported_pairs,pair_pool_value,candidate_partners,standalone_ban_evidence

CONTEXTUAL_BAN_VERSION='fixed_capacity_standalone_evidence_v5'


@dataclass(frozen=True)
class ContextualBanPolicy:
    pool_top_k:int=3
    own_cost_weight:float=1.

    def __post_init__(self):
        if not isinstance(self.pool_top_k,int) or self.pool_top_k<1:
            raise ValueError('Pool top-k must be a positive integer')
        if not np.isfinite(self.own_cost_weight) or self.own_cost_weight<0:
            raise ValueError('Invalid own-cost weight')


class BanPlanner:
    def __init__(self,advisor,rosters,names,region,policy=None):
        self.advisor=advisor;self.rosters=deepcopy(rosters);self.names=dict(names);self.region=region
        self.policy=policy or ContextualBanPolicy()
        self.snapshot=advisor.context(region)[0]
        self._rank_cache={};self._context_cache={};self._pool_cache={};self._pair_cache={}
        self._pair_evidence=supported_pairs(self.snapshot,getattr(getattr(advisor,'policy',None),'min_games',5))

    @staticmethod
    def other(side):return 'red' if side=='blue' else 'blue'

    def own_bans(self,state,side):
        """Observed bans by the actor at this slot against other opponents."""
        matches=self.snapshot.matches
        team=self.names[side]
        opponent=self.names[self.other(side)]
        teams=matches.teamname.map(team_key)
        against_opponent=matches.loc[teams.eq(team_key(opponent)),'gameid']
        slot=len(state.bans[side])+1
        selected=matches[teams.eq(team_key(team)) & ~matches.gameid.isin(against_opponent)
                         & matches.firstPick.eq(int(side==state.first_side))]
        column=f'ban{slot}'
        selected=selected.dropna(subset=[column]).drop_duplicates('gameid')
        selected=selected[~selected[column].astype(str).str.strip().str.lower().isin(['','none','null','noban'])]
        weights=selected.gameid.map(self.snapshot.game_weights)
        return weights.groupby(selected[column]).sum().to_dict(),float(weights.sum()),selected[column].value_counts().to_dict()

    def slot(self,state,side):
        return ('F' if side==state.first_side else 'S')+str(len(state.picks[side])+1)

    def rank_role(self,state,side,role,extra_banned=()):
        """Score once without exclusions, then filter; never cache a mutable state."""
        enemy=self.other(side);own=state.picks[side];opp=state.picks[enemy]
        key=(side,role,tuple(sorted(own.items())),tuple(sorted(opp.items())),self.slot(state,side))
        if key not in self._rank_cache:
            self._rank_cache[key]=self.advisor.recommend_picks(role,own,opp,player_name=self.rosters[side].get(role),
                                    region=self.region,draft_slot=self.slot(state,side),top_k=10000)
        unavailable=set(state.unavailable)|set(extra_banned)
        return [{**r,'ban_pool_base_score':r['score']} for r in self._rank_cache[key] if r['champion'] not in unavailable]

    def pools(self,state,side,extra_banned=()):
        key=(side,tuple(sorted(state.picks['blue'].items())),tuple(sorted(state.picks['red'].items())),
             tuple(sorted(set(state.unavailable)|set(extra_banned))),self.slot(state,side))
        if key in self._pool_cache:return self._pool_cache[key]
        if extra_banned:
            before=self.pools(state,side)
            result={role:[r for r in rows if r['champion'] not in extra_banned] for role,rows in before.items()}
            self._pool_cache[key]=result
            return result
        result={}
        for role in ROLES:
            if role in state.picks[side]:continue
            ranked=self.rank_role(state,side,role,extra_banned)
            # Sparse choices remain explicitly a backoff, never silently replace
            # well-supported candidates just because an isolated score is large.
            supported=[r for r in ranked if r.get('evidence_status')!='sparse_candidate']
            effective=supported or ranked
            result[role]=effective
        self._pool_cache[key]=result
        return result

    def pair_pool(self,state,side,extra_banned=()):
        key=(side,tuple(sorted(state.picks['blue'].items())),tuple(sorted(state.picks['red'].items())),
             tuple(sorted(set(state.unavailable)|set(extra_banned))),self.slot(state,side))
        if key not in self._pair_cache:
            self._pair_cache[key]=pair_pool_value(self.pools(state,side,extra_banned),state.picks[side],
                self._pair_evidence,self.policy.pool_top_k)
        return self._pair_cache[key]

    def pool_value(self,rows):
        # A missing backup is zero *utility*, not a missing observed statistic.
        # Keep the denominator fixed: removing an option must never improve a
        # pool merely because its remaining scores have a higher mean.
        selected=rows[:self.policy.pool_top_k]
        return float(sum(max(0.,r['score']) for r in selected)/self.policy.pool_top_k)

    def access_before_enemy(self,state,side):
        # Derive acquisition order from actual schedule, including phase2 and
        # first-pick independent of map color; no Blue-first assumption.
        for actor,action in state.schedule[len(state.history)+1:]:
            if action=='pick':return actor==side
        return False

    def contextual(self,state,side,protected=None,target_role=None):
        key=(side,state.first_side,tuple(sorted(state.picks['blue'].items())),tuple(sorted(state.picks['red'].items())),
             tuple(sorted(state.unavailable)),len(state.history),tuple(sorted(protected or [])),target_role)
        if key in self._context_cache:return self._context_cache[key]
        enemy=self.other(side);own=self.pools(state,side);opp=self.pools(state,enemy)
        pair_before={tag:self.pair_pool(state,actor) for tag,actor in [('enemy',enemy),('own',side)]}
        legal={r['champion'] for values in opp.values() for r in values}
        legal-=set(protected or [])
        if target_role:legal&={r['champion'] for r in opp.get(target_role,[])}
        first_access=self.access_before_enemy(state,side)
        rows=[]
        for champ in sorted(legal):
            components={};enemy_loss=0.;own_loss=0.;scarcity=0.
            # Base and joint pair losses are separate. Count each pair once
            # per team, never once per endpoint/role.
            after_pools={tag:self.pools(state,actor,[champ]) for tag,actor in [('enemy',enemy),('own',side)]}
            for tag,pool in [('enemy',opp),('own',own)]:
                for role,values in pool.items():
                    before_names={r['champion'] for r in values}
                    # Do not promote sparse fallback options solely because this
                    # hypothetical ban removed the last supported candidate.
                    after=[r for r in after_pools[tag][role] if r['champion'] in before_names]
                    loss=max(0.,self.pool_value(values)-self.pool_value(after))
                    # Fixed-capacity utility accounts for losing backups even
                    # when fewer than k supported options remain.
                    if tag=='enemy':
                        enemy_loss+=loss
                        if len(after)<len(values):scarcity+=1/max(1,len(values))
                    else:own_loss+=loss
                    if len(after)<len(values) or loss>0:
                        components[f'{tag}:{role}']={'before_options':len(values),'after_options':len(after),
                            'before_top':[r['champion'] for r in values[:3]],'after_top':[r['champion'] for r in after[:3]],
                            'before_value':self.pool_value(values),'after_value':self.pool_value(after),'loss':loss,
                            'before_slots':min(len(values),self.policy.pool_top_k),
                            'after_slots':min(len(after),self.policy.pool_top_k)}
            pair_impact={}
            for tag,actor in [('enemy',enemy),('own',side)]:
                before=pair_before[tag];after=self.pair_pool(state,actor,[champ])
                pair_impact[tag]={'before_value':before['value'],'after_value':after['value'],
                    'loss':max(0.,before['value']-after['value']),
                    'before_options':before['options'][:self.policy.pool_top_k],
                    'after_options':after['options'][:self.policy.pool_top_k],
                    'before_option_count':len(before['options']),'after_option_count':len(after['options']),
                    'status':before['status']}
            enemy_base_loss=enemy_loss;own_base_loss=own_loss
            enemy_pair_loss=pair_impact['enemy']['loss'];own_pair_loss=pair_impact['own']['loss']
            enemy_loss+=enemy_pair_loss;own_loss+=own_pair_loss
            # Being first to acquire a shared high-priority champion makes its
            # self-denial more expensive. If second, enemy acquisition is likelier.
            own_access_cost=own_loss*(1. if first_access else .5)
            score=(enemy_loss-self.policy.own_cost_weight*own_access_cost)/5
            own_multiplier=self.policy.own_cost_weight*(1. if first_access else .5)/5
            partner_context=[]
            for tag,actor,pool in [('enemy',enemy,opp),('own',side,own)]:
                for role,values in pool.items():
                    for r in values:
                        if r['champion']!=champ:continue
                        info=candidate_partners(role,champ,r['score'],pool,state.picks[actor],state.unavailable,self._pair_evidence)
                        if info:partner_context.append({'side':tag,**info})
            contributing=[role for role in opp if components.get(f'enemy:{role}',{}).get('loss',0)>0]
            ban_evidence=standalone_ban_evidence(self.snapshot,champ,contributing,opp,state.picks[enemy],
                state.unavailable,self._pair_evidence,getattr(getattr(self.advisor,'policy',None),'min_games',5))
            rows.append({'champion':champ,'contextual_score':float(score),'enemy_pool_loss':enemy_loss/5,
                         'own_pool_loss':own_loss/5,'own_access_cost':own_access_cost/5,
                         'own_next_pick_before_enemy':first_access,'enemy_role_scarcity':scarcity,
                         'pool_impact':components,'pair_pool_impact':pair_impact,'first_pick_side':state.first_side,
                         'enemy_base_loss':enemy_base_loss/5,'enemy_pair_loss':enemy_pair_loss/5,
                         'own_base_loss':own_base_loss/5,'own_pair_loss':own_pair_loss/5,
                         'ban_value_breakdown':{'enemy_base_loss':enemy_base_loss/5,'enemy_pair_loss':enemy_pair_loss/5,
                             'own_base_cost':own_base_loss*own_multiplier,'own_pair_cost':own_pair_loss*own_multiplier,
                             'net_priority':float(score)},
                         'ban_partner_availability':partner_context,
                         'ban_evidence':ban_evidence,'review_required':ban_evidence['requires_review'],
                         'fearless_locked_count':len(state.used_champions)})
        if getattr(getattr(self.advisor,'policy',None),'light_personalization',False) and rows:
            counts,total,raw_counts=self.own_bans(state,side)
            games=sum(raw_counts.values())
            scale=(max(r['contextual_score'] for r in rows)-min(r['contextual_score'] for r in rows))*.1
            for row in rows:
                bonus=scale*counts.get(row['champion'],0)/(total+self.snapshot.policy.prior_games)
                row['contextual_score']+=bonus
                row['ban_value_breakdown'].update(team_bonus=bonus,team_slot_games=games,
                    team_slot_bans=raw_counts.get(row['champion'],0),net_priority=row['contextual_score'])
        result=sorted(rows,key=lambda r:(r['ban_evidence']['priority_tier'],-r['contextual_score'],-r['enemy_role_scarcity'],r['champion']))
        self._context_cache[key]=result
        return result

    def actions(self,state,side):
        if state.schedule[len(state.history)][1]=='pick':return self.picks(state,side)
        return [{**r,'role':None} for r in self.contextual(state,side)]

    def recommend(self,state,side,mode='contextual',protected=None,target_role=None,top_k=5):
        if mode!='contextual':raise ValueError('Only contextual ban scoring is supported')
        if state.complete or state.schedule[len(state.history)]!=(side,'ban'):
            raise ValueError('Contextual ban scoring called on wrong turn')
        start=perf_counter()
        rows=self.contextual(state,side,protected,target_role)
        enemy=self.other(side)
        slot=self.slot(state,enemy)
        slot_counts=getattr(self.snapshot,'slot_counts',{})
        enemy_pool={r['champion'] for options in self.pools(state,enemy).values() for r in options}
        observed=sorted(((name,slot_counts.get((slot,name),0.)) for name in enemy_pool),
                        key=lambda entry:(-entry[1],entry[0]))
        observed=[entry for entry in observed if entry[1]>0]
        mass=sum(weight for _,weight in observed)
        counts=getattr(self.snapshot,'role_counts',{})
        role_names={'top':'đường trên','jng':'rừng','mid':'đường giữa','bot':'đường dưới','sup':'hỗ trợ'}
        profiles={champ:{role:counts[role,champ] for role in role_names if counts.get((role,champ),0)>0}
                  for champ in {*state.bans[side], *(row['champion'] for row in rows)}}
        previous=[profiles[champ] for champ in state.bans[side]]
        ranked=[]
        for candidate in rows:
            item=deepcopy(candidate);score=item['contextual_score']
            reason=(f"Mất pool địch {item['enemy_pool_loss']:.4f}; chi phí tự cấm {item['own_access_cost']:.4f}; "
                    f"đội mình lấy lượt pick tới trước địch={item['own_next_pick_before_enemy']}; "
                    f"Fearless khóa {item['fearless_locked_count']}; giữ nguyên điểm nền, giá trị cặp tính một lần; "
                    'association không phải sức mạnh phối hợp đã chứng minh')
            if item['ban_evidence']['reason']:reason=item['ban_evidence']['reason']+' '+reason
            if mass:
                name=item['champion']
                replacement=next((other for other,_ in observed if other!=name),None)
                item['opponent_pick_scenario']={
                    'slot':slot,'blocked_share':slot_counts.get((slot,name),0.)/mass,
                    'leading_remaining':replacement,'observed_candidates':len(observed)}
                if replacement:
                    share=item['opponent_pick_scenario']['blocked_share']
                    reason+=(f" Ở lượt chọn {slot} của đối thủ, {name} chiếm {share:.1%} số lượt chọn "
                             f"có trọng số trong nhóm còn mở. Nếu cấm, lựa chọn còn lại phổ biến nhất "
                             f"ở lượt đó là {replacement} (giả sử các lượt xen giữa chưa lấy tướng này).")
            profile=profiles[item['champion']]
            if profile:
                total=sum(profile.values())
                detail=', '.join(f"{role_names[role]} {count}/{total}" for role,count in profile.items())
                reason=f"Vị trí đã quan sát của {item['champion']}: {detail}. "+reason
                if len(profile)==1:
                    role=next(iter(profile))
                    repeats=sum(set(p)=={role} for p in previous)
                    if repeats:
                        reason+=f" Đây là lượt cấm thứ {repeats+1} của đội với tướng chỉ xuất hiện ở {role_names[role]} trong mẫu."
                if any(profile.keys() & p.keys() for p in previous):
                    alternative=next((r for r in rows if profiles[r['champion']]
                                      and profile.keys().isdisjoint(profiles[r['champion']])
                                      and r['ban_evidence']['priority_tier']==item['ban_evidence']['priority_tier']),None)
                    if alternative:
                        name=alternative['champion']
                        reason+=f" Phương án có vị trí quan sát khác: {name}, {100*alternative['contextual_score']:.3f} điểm."
            else:
                reason+=" Chưa có mẫu vị trí cho tướng này."
            item.update(score_kind='contextual_ban_priority_not_probability',ban_priority=float(score),
                        priority_pct=round(score*100,3),probability=None,denial_loss=item['enemy_pool_loss'],
                        contextual_policy={**asdict(self.policy),'version':CONTEXTUAL_BAN_VERSION},meta_scope=self.snapshot.metadata(),
                        target_roles=[k.split(':')[1]for k in item['pool_impact']if k.startswith('enemy:')],
                        reason=reason,reasons=[reason],badge='CẤM THEO NGỮ CẢNH')
            ranked.append(item)
        summary=[{k:r[k]for k in ['champion','ban_priority','contextual_score','enemy_pool_loss','own_access_cost']}for r in ranked]
        public_state={'first_pick_side':state.first_side,'picks':deepcopy(state.picks),'bans':deepcopy(state.bans),
                      'used_champions':list(state.used_champions),'history':[
                          {k:h.get(k)for k in ['turn','side','action','champion','role']}for h in state.history]}
        trace={'mode':'contextual','state':public_state,'root_side':side,'legal_candidates':len(rows),
               'candidate_summary':summary,'elapsed_seconds':perf_counter()-start,'policy':asdict(self.policy),
               'limitations':['One-step pool heuristic; no opponent-response search or full BO5 planning.',
                              'Priority is not mechanical-counter evidence or game win probability.']}
        for item in ranked:item['contextual_trace']=trace
        return ranked[:top_k]
