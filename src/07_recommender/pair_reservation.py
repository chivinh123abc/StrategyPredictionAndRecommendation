"""Preserve observed bot partnerships across ban windows and wiped partner pools; no search tree.

Association is not mechanical synergy. A ban budget is a worst-case capacity,
not a prediction that the opponent will spend those bans on these champions.
"""
PAIR_SAFETY_VERSION='bot_reservation_v2'
BOT_PARTNER={'bot':'sup','sup':'bot'}
PAIR_DEPENDENCY_THRESHOLD=0.60


def partner_window(options, historical, windows):
    """Replay each observed two-ban window on today's open partner list."""
    best=max((p['games'] for p in historical),default=0)
    if not best or not windows:
        return None
    survivors=[max((p['games'] for p in options if p['champion'] not in bans),default=0)
               for bans in windows]
    return {'windows':len(windows),'wiped':survivors.count(0),
            'best_historical_games':best,
            'expected_best_remaining_games':sum(survivors)/len(windows)}


def concentrated_ban_score(row):
    pair=row.get('pair_reservation',{})
    budget=pair.get('enemy_bans_before_next_own_pick',0)
    games=pair.get('role_games')
    if not budget or not games:
        return row['score']
    open_counts=sorted((p['games'] for p in pair['supported_partners']),reverse=True)
    blocked_counts=[p['games'] for p in pair['blocked_partners']]
    best=max(open_counts+blocked_counts,default=0)
    remaining=open_counts[budget] if budget<len(open_counts) else 0
    return row['score']*(1-(best-remaining)/games)


def enemy_bans_before_next_pick(state,side):
    enemy='red' if side=='blue' else 'blue'
    count=0
    for actor,action in state.schedule[len(state.history)+1:]:
        if actor==side and action=='pick':break
        if actor==enemy and action=='ban':count+=1
    return count


def reserve_pairs(rows,advisor,state,side,region,dependency_threshold=PAIR_DEPENDENCY_THRESHOLD):
    """Preserve raw scores; attach an explicit scheduling-priority tier.

    Partners are drawn from complete, legal role candidate lists and snapshot
    history. User role filters are applied after this check so they do not
    falsify pool counts. Works regardless of whether the enemy has revealed
    their bot lane yet.
    """
    enemy='red' if side=='blue' else 'blue'
    enemy_bot_revealed=all(role in state.picks[enemy] for role in BOT_PARTNER)
    snapshot=advisor.context(region)[0]
    minimum=advisor.policy.min_games
    budget=enemy_bans_before_next_pick(state,side)
    own=state.picks[side]
    pools={role:[r for r in rows if r['role']==role] for role in BOT_PARTNER}
    legal_names={role:{r['champion'] for r in pools[role]} for role in BOT_PARTNER}
    role_counts=getattr(snapshot,'role_counts',None)
    hist_cache={};legal_cache={}

    def historical_partners(anchor_role,anchor):
        missing=BOT_PARTNER[anchor_role]
        key=(anchor_role,anchor)
        if key not in hist_cache:
            options=[]
            if role_counts is not None:
                candidates=[c for (r,c),g in role_counts.items() if r==missing and g>=1 and c!=anchor]
            else:
                candidates=[row['champion'] for row in pools[missing] if row['champion']!=anchor]
            for champ in candidates:
                ev=snapshot.pair_evidence(missing,champ,anchor_role,anchor,minimum)
                if ev['games']>=minimum and (ev.get('effective_lift') or 0)>=1:
                    options.append({'champion':champ,'games':ev['games'],
                        'winrate':ev['winrate'],'ci95_wilson':ev['ci95_wilson'],
                        'effective_lift':ev['effective_lift']})
            hist_cache[key]=options
        return hist_cache[key]

    def legal_partners(anchor_role,anchor,excluded=None):
        missing=BOT_PARTNER[anchor_role]
        key=(anchor_role,anchor)
        if key not in legal_cache:
            legal_cache[key]=[p for p in historical_partners(anchor_role,anchor)
                              if p['champion'] in legal_names[missing] and p['champion'] not in state.unavailable]
        return [p for p in legal_cache[key] if p['champion']!=excluded]

    def pair_dependency(anchor_role,anchor,hist_opts):
        if role_counts is None or not hist_opts:return 1.0 if hist_opts else 0.0
        total=role_counts.get((anchor_role,anchor),0)
        return float(sum(p['games'] for p in hist_opts)/total) if total>0 else 0.0

    partial=[r for r in BOT_PARTNER if r in own]
    initial_options=legal_partners(partial[0],own[partial[0]]) if len(partial)==1 else []
    endangered=budget>0 and 0<len(initial_options)<=budget
    result=[]
    for original in rows:
        row=dict(original);after={**own,row['role']:row['champion']}
        present=[r for r in BOT_PARTNER if r in after]
        info={'version':PAIR_SAFETY_VERSION,'enemy_bans_before_next_own_pick':budget,
              'opponent_bot_revealed':enemy_bot_revealed,'priority_tier':1,'requires_review':False,
              'interpretation':'observed_co_pick_support_not_mechanical_synergy'}
        if len(present)==2:
            ev=snapshot.pair_evidence('bot',after['bot'],'sup',after['sup'],minimum)
            supported=ev['games']>=minimum and (ev.get('effective_lift') or 0)>=1
            mismatched=False
            if not supported and row['role'] in BOT_PARTNER and ev['games']==0:
                cand_hist=historical_partners(row['role'],row['champion'])
                cand_dep=pair_dependency(row['role'],row['champion'],cand_hist)
                mismatched=len(cand_hist)>0 and cand_dep>=dependency_threshold
            info.update(status='completed_supported' if supported else ('mismatched_dependent_pair' if mismatched else 'completed_insufficient_support'),
                        pair_evidence=ev,requires_review=(not supported) and row['role'] in BOT_PARTNER)
            if endangered and supported:
                info.update(status='secure_now',priority_tier=0)
                info['reason']=(f"Giữ cặp bot ngay: chỉ còn {len(initial_options)} đối tác có n≥{minimum} "
                    f"và association≥1; địch có {budget} lượt ban trước lượt pick kế tiếp. "
                    'Đây là phòng ngừa theo lịch, không dự đoán chắc địch sẽ ban.')
            elif mismatched:
                ally_name=after[BOT_PARTNER[row['role']]]
                info['priority_tier']=2
                info['partner_dependency_share']=round(cand_dep,3)
                info['reason']=(f"Cảnh báo ghép lệch cặp: {row['champion']} có {cand_dep*100:.0f}% trận lịch sử "
                    f"đi cùng đối tác chuyên biệt khác và có 0 trận đi cùng {ally_name}.")
            elif not supported:
                info['reason']=(f"Cặp bot có {ev['games']} mẫu; chưa đạt cả ngưỡng n≥{minimum} và association≥1. "
                    'Không xác nhận cặp yếu hay tối ưu.')
        elif len(present)==1:
            anchor_role=present[0];anchor=after[anchor_role]
            hist_opts=historical_partners(anchor_role,anchor)
            dep=pair_dependency(anchor_role,anchor,hist_opts)
            options=legal_partners(anchor_role,anchor,row['champion'] if row['role']!=anchor_role else None)
            if not partial and row['role']==anchor_role:
                if budget==2:
                    windows=getattr(snapshot,'second_ban_windows',{}).get(int(enemy==state.first_side),[])
                    info['ban_window']=partner_window(options,hist_opts,windows)
                open_names={p['champion'] for p in options}
                info['role_games']=role_counts.get((anchor_role,anchor)) if role_counts is not None else None
                info['blocked_partners']=[{'champion':p['champion'],'games':p['games'],
                    'reason':'unavailable' if p['champion'] in state.unavailable else 'out_of_pool'}
                    for p in hist_opts if p['champion'] not in open_names]
            dependent=dep>=dependency_threshold
            wiped=(not partial) and len(hist_opts)>0 and len(options)==0 and dependent
            fragile=budget>0 and 0<len(options)<=budget and (bool(partial) or dependent)
            status=('partner_pool_wiped' if wiped else 'at_risk' if fragile
                    else 'insufficient_history' if not options else 'partners_available')
            info.update(status=status,anchor_role=anchor_role,anchor=anchor,missing_role=BOT_PARTNER[anchor_role],
                historical_partner_count=len(hist_opts),partner_dependency_share=round(dep,3),
                supported_partners=options,supported_partner_count=len(options),
                worst_case_partners_remaining=max(0,len(options)-budget),
                requires_review=(budget>0 and not options and enemy_bot_revealed))
            if wiped:
                info['priority_tier']=2
                info['reason']=(f"Cảnh báo cặp bot của {anchor}: {dep*100:.0f}% trận lịch sử đi cùng "
                    f"{len(hist_opts)} đối tác đủ mẫu (n≥{minimum}, association≥1), nhưng hiện còn 0 đối tác "
                    'trong pool hợp lệ (đã bị cấm/chọn).')
            elif fragile:
                info['reason']=(f"Để {anchor} chờ ghép qua pha ban: còn {len(options)} đối tác đủ mẫu; "
                    f"địch có {budget} lượt ban trước lượt pick tiếp. Có thể mất toàn bộ nhóm này.")
                if not partial or row['champion'] in {p['champion'] for p in initial_options}:
                    info['priority_tier']=2
            elif not options:
                info['reason']='Chưa có đối tác đạt ngưỡng lịch sử trong pool hợp lệ; thiếu mẫu không chứng minh không phối hợp được.'
        else:
            result.append(row);continue
        row['pair_reservation']=info
        if info.get('reason'):row['reasons']=[info['reason'],*row.get('reasons',[])]
        result.append(row)
    return result
