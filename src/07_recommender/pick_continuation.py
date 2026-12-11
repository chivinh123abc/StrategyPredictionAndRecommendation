"""Compare a legal pick and its next teammate using observed role pairs."""

from season_pairs import snapshot_counts

CROSS_LANE_LIFT_EXPONENT = 0.35
CURRENT_TURN_WEIGHT = 0.70
EXHAUSTED_PARTNER_FACTOR = 0.50
PICK_CONTINUATION_VERSION = 'role_pairs_v2'


def assess_continuations(rows, state, side, snapshot):
    schedule = state.schedule[len(state.history) + 1:]
    budget = 0
    for actor, action in schedule:
        if actor == side and action == 'pick':
            break
        budget += 1
    else:
        return

    singles, season_pairs, teams = snapshot_counts(snapshot)
    prior = snapshot.policy.prior_games
    for row in rows:
        best_by_champion = {}
        for partner in rows:
            champion = partner['champion']
            if partner['role'] == row['role'] or champion == row['champion']:
                continue
            key = (row['role'], row['champion'], partner['role'], champion)
            recent = snapshot.pair_counts.get(key, 0)
            older = season_pairs.get(key, 0)
            if not (recent or older):
                continue
            roles = (row['role'], partner['role'])
            total = snapshot.pair_totals.get(roles, 0)
            expected = (snapshot.pair_candidate_weights.get(key[:3], 0)
                        * snapshot.pair_anchor_weights.get((key[0], key[2], key[3]), 0)
                        / total if total else 0)
            recent_lift = (snapshot.pair_weights.get(key, 0) + prior) / (expected + prior)
            season_expected = singles.get(key[:2], 0) * singles.get(key[2:], 0) / teams if teams else 0
            season_lift = (older + prior) / (season_expected + prior)
            row_anchor_weight = snapshot.pair_anchor_weights.get((key[2], key[0], key[1]), 0)
            historical_share = prior / (prior + row_anchor_weight)
            lift = recent_lift ** (1 - historical_share) * season_lift ** historical_share
            if {row['role'], partner['role']} != {'bot', 'sup'}:
                lift = lift ** CROSS_LANE_LIFT_EXPONENT
            score = partner['score']
            adjusted = score * lift / (1 - score + score * lift)
            option = (adjusted, champion, partner['role'], recent, older)
            if champion not in best_by_champion or option > best_by_champion[champion]:
                best_by_champion[champion] = option
        options = sorted(best_by_champion.values(), reverse=True)
        if not options:
            continue
        # Each intervening ban or enemy pick can remove one distinct option.
        best, champion, role, recent, older = options[0]
        survival = options[budget][0] if budget < len(options) else 0
        # Use the observed next option for consecutive turns. Across a gap,
        # use the conservative surviving partner or a smooth floor when options
        # are shallower than the gap, avoiding a cliff to 0.00 below zero-partner rows.
        if not budget:
            next_score = best
        elif survival > 0:
            next_score = survival
        else:
            next_score = EXHAUSTED_PARTNER_FACTOR * options[-1][0]
        combined = (row['score'] ** CURRENT_TURN_WEIGHT) * (next_score ** (1.0 - CURRENT_TURN_WEIGHT)) if next_score > 0 else 0.0
        row['continuation'] = dict(champion=champion, role=role, recent=recent, season=older,
                                   options=len(options), intervening=budget,
                                   fallback=options[budget][1] if survival else None,
                                   score=float(combined))
