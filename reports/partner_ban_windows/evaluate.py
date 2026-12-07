"""Compare the deployed ranking with a discount for lost co-pick evidence."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'lane_sample_review'))
from evaluate import pick_order_key, replay
from pair_reservation import concentrated_ban_score


def adjusted_key(row, compare_lanes):
    pair = row.get('pair_reservation', {})
    window = pair.get('ban_window')
    games = pair.get('role_games')
    if window and games:
        lost = window['best_historical_games'] - window['expected_best_remaining_games']
        row = {**row, 'score': row['score'] * (1 - lost / games)}
    return pick_order_key(row, compare_lanes)


if __name__ == '__main__':
    replay(HERE, [('old', pick_order_key), ('new', adjusted_key)], {11, 12})
    concentrated = HERE/'concentrated'
    concentrated.mkdir(exist_ok=True)
    def protected_key(row, compare_lanes):
        return pick_order_key({**row,'score':concentrated_ban_score(row)},compare_lanes)
    replay(concentrated, [('old',pick_order_key), ('new',protected_key)], {11,12})
