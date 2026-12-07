"""Once-per-team pair option value, separate from contextual base utility.

The bounded option-value formula is a policy, not measured causal synergy.
"""
from math import isfinite
from pair_reservation import PAIR_DEPENDENCY_THRESHOLD


def standalone_ban_evidence(snapshot,champion,roles,pools,picks,unavailable,evidence,minimum):
    """Do not treat pair-dominated marginal history as supported standalone use.

    This is an evidence-priority policy, not a claim the champion becomes weak.
    Only roles contributing actual enemy base loss can establish a separate use.
    """
    details=[]
    for role in roles:
        total=getattr(snapshot,'role_counts',{}).get((role,champion),0)
        row={'role':role,'role_games':int(total),'requires_review':False}
        if role not in ['bot','sup']:
            row.update(status='supported_other_role' if total>=minimum else 'sparse_other_role',requires_review=total<minimum)
            details.append(row);continue
        other='sup' if role=='bot' else 'bot'
        legal={picks[other]} if other in picks else {r['champion'] for r in pools.get(other,[])}
        blocked=[]
        for pair in evidence:
            if pair['bot' if role=='bot' else 'support']!=champion:continue
            partner=pair['support' if role=='bot' else 'bot']
            if partner not in legal:
                blocked.append({'champion':partner,'games':pair['games'],
                    'reason':'unavailable' if partner in unavailable else 'out_of_pool'})
        blocked_games=sum(r['games'] for r in blocked)
        usable=sum(n for (r,c,ar,partner),n in getattr(snapshot,'pair_counts',{}).items()
                   if (r,c,ar)==(role,champion,other) and partner in legal)
        share=blocked_games/total if total else 0.
        review=total>=minimum and share>=PAIR_DEPENDENCY_THRESHOLD and usable<minimum
        row.update(status='depleted_partner_sparse_standalone' if review else 'usable_partner_history_supported' if usable>=minimum else 'no_depleted_dominant_pair',
            blocked_partners=blocked,blocked_pair_games=int(blocked_games),blocked_share=float(share),
            usable_partner_games=int(usable),min_games=minimum,requires_review=review)
        details.append(row)
    depleted=any(r['status']=='depleted_partner_sparse_standalone' for r in details)
    review=depleted and all(r['requires_review'] for r in details)
    reason=''
    if review:
        reason='; '.join((f"{champion}/{r['role']}: {r['blocked_pair_games']}/{r['role_games']} trận đi cùng đối tác đã mất, "
            f"chỉ {r['usable_partner_games']} mẫu với pool đối tác hợp lệ (<{minimum}).") if 'blocked_pair_games' in r
            else f"{champion}/{r['role']}: chỉ {r['role_games']} mẫu (<{minimum})." for r in details)
        reason+=' Hạ ưu tiên ban do thiếu bằng chứng ngoài cặp; không kết luận tướng yếu.'
    return {'status':'depleted_partner_sparse_standalone' if review else 'no_depleted_standalone_gap',
        'requires_review':review,'priority_tier':1 if review else 0,'roles':details,'reason':reason,
        'dependency_threshold':PAIR_DEPENDENCY_THRESHOLD,'min_games':minimum,
        'interpretation':'evidence_priority_not_causal_strength'}


def supported_pairs(snapshot,minimum):
    """Read each pair once, requiring support in both directions."""
    result=[]
    for (role,bot,ally_role,support),games in getattr(snapshot,'pair_counts',{}).items():
        if role!='bot' or ally_role!='sup' or bot==support or games<minimum:continue
        forward=snapshot.pair_evidence('bot',bot,'sup',support,minimum)
        reverse=snapshot.pair_evidence('sup',support,'bot',bot,minimum)
        lifts=[forward.get('effective_lift'),reverse.get('effective_lift')]
        if any(v is None or not isfinite(v) or v<=1 for v in lifts):continue
        count=min(games,forward['games'],reverse['games'])
        if count<minimum:continue
        lift=min(lifts)
        result.append({'bot':bot,'support':support,'games':int(count),
            'effective_lift':lift,'association_factor':1-1/lift})
    return sorted(result,key=lambda r:(r['bot'],r['support']))


def pair_pool_value(pools,picks,evidence,capacity):
    if 'bot' in picks or 'sup' in picks:
        return {'status':'fixed_partner_already_scored','value':0.,'options':[]}
    bots={r['champion']:max(0.,r['score']) for r in pools.get('bot',[])}
    supports={r['champion']:max(0.,r['score']) for r in pools.get('sup',[])}
    options=[]
    for pair in evidence:
        if pair['bot'] not in bots or pair['support'] not in supports:continue
        value=min(bots[pair['bot']],supports[pair['support']])*pair['association_factor']
        options.append({**pair,'option_value':value})
    options.sort(key=lambda r:(-r['option_value'],-r['games'],r['bot'],r['support']))
    # Top-k are alternative options, not simultaneous bot lanes.
    value=sum(r['option_value'] for r in options[:capacity])/capacity
    return {'status':'available_options' if options else 'no_supported_available_pair',
            'value':float(value),'options':options}


def candidate_partners(role,champion,base_score,pools,picks,unavailable,evidence):
    """Describe available/lost partners without changing the candidate score."""
    if role not in ['bot','sup'] or 'bot' in picks or 'sup' in picks:return None
    other='sup' if role=='bot' else 'bot'
    partner_names={r['champion'] for r in pools.get(other,[])}
    rows=[]
    for pair in evidence:
        if pair['bot' if role=='bot' else 'support']!=champion:continue
        partner=pair['support' if role=='bot' else 'bot']
        rows.append({'champion':partner,'games':pair['games'],'effective_lift':pair['effective_lift'],
            'available':partner in partner_names,
            'blocked_reason':'unavailable' if partner in unavailable else 'out_of_pool' if partner not in partner_names else None})
    if not rows:return None
    return {'role':role,'base_score':base_score,'base_preserved':True,
        'available_partner_count':sum(r['available'] for r in rows),
        'historical_partners':sorted(rows,key=lambda r:(-r['games'],r['champion']))}
