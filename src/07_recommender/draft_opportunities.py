"""Explain open historical priorities and pick blocks without changing scores.

Role bot is a position, not a marksman/damage classifier. Pair support is copied
from role-aware observed association, never a champion-specific combo rule.
"""
OPPORTUNITY_VERSION = 'observed_draft_opportunities_v1'


def opening_context(advisor, state, side, region):
    index = len(state.history)
    if state.complete or index >= 12 or state.schedule[index] != (side, 'pick'):
        return None
    snapshot = advisor.context(region)[0]
    own = state.picks[side]
    minimum = advisor.policy.min_games
    consecutive = 0
    for actor, action in state.schedule[index:]:
        if (actor, action) != (side, 'pick'):
            break
        consecutive += 1
    enemy_picks = enemy_bans = 0
    for actor, action in state.schedule[index+consecutive:]:
        if actor == side and action == 'pick':
            break
        if actor != side:
            enemy_picks += int(action == 'pick')
            enemy_bans += int(action == 'ban')
    eligible = {}
    for (role, champion), games in snapshot.role_counts.items():
        if role in own or champion in state.unavailable:
            continue
        if not snapshot.eligible(role, champion, advisor.policy.candidate_min_games):
            continue
        row = eligible.setdefault(champion, dict(champion=champion, roles=[], role_games=0,
                                                presence=float(snapshot.presence.get(champion, 0))))
        row['roles'].append(role)
        row['role_games'] += int(games)
    priorities = sorted(eligible.values(), key=lambda r: (r['role_games'] < minimum, -r['presence'],
                                                         -r['role_games'], r['champion']))[:5]
    for row in priorities:
        row['roles'].sort()

    def available(role, champion):
        if role in own:
            return own[role] == champion
        return champion not in state.unavailable and snapshot.eligible(role, champion, advisor.policy.candidate_min_games)

    pairs = []
    if not all(role in own for role in ['bot', 'sup']):
        for (role, bot, partner_role, support), games in snapshot.pair_counts.items():
            if role != 'bot' or partner_role != 'sup' or games < minimum:
                continue
            if not available('bot', bot) or not available('sup', support):
                continue
            ev = snapshot.pair_evidence('bot', bot, 'sup', support, minimum)
            if (ev.get('effective_lift') or 0) < 1:
                continue
            needed = int('bot' not in own) + int('sup' not in own)
            pairs.append(dict(bot=bot, support=support, games=games,
                effective_lift=ev['effective_lift'], picks_needed=needed,
                can_complete_this_block=needed <= consecutive))
    pairs.sort(key=lambda r: (-r['games'], r['bot'], r['support']))
    return dict(version=OPPORTUNITY_VERSION, first_pick_side=state.first_side,
        actor_has_first_pick=side == state.first_side,
        slot=('F' if side == state.first_side else 'S') + str(len(own)+1),
        consecutive_own_picks=consecutive, opponent_picks_before_next_block=enemy_picks,
        opponent_bans_before_next_block=enemy_bans, open_priorities=priorities,
        supported_bot_pairs=pairs[:3], supported_bot_pair_count=len(pairs),
        evidence_min_games=minimum, priority_basis='historical_presence_then_count_not_tier1_label',
        pair_basis='observed_role_pair_count_and_association_not_mechanical_synergy',
        affects_ranking=False, damage_balance_status='not_evaluated_no_pro_physical_magic_split',
        bot_role_notice='Bot là vị trí; có thể chọn AD, AP hoặc kiểu khác nếu có lịch sử hoặc được người dùng chỉ định.')
