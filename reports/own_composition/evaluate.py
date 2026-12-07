"""Paired comparison for a stronger ally association at unchanged matchup weight."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'lane_sample_review'))
from evaluate import pick_order_key, replay

if __name__ == '__main__':
    replay(HERE, keys=[('old', pick_order_key), ('new', pick_order_key)],
           weight_overrides={'old': {'composition': 1.0}, 'new': {'composition': 1.5}})
