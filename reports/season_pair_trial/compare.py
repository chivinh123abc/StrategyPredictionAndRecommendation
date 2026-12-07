"""Compare on the same legal pick states, using only pre-window archive data."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'lane_sample_review'))
from evaluate import replay, pick_order_key

if __name__=='__main__':
    for region in ('WLDS','ALL'):
        directory=HERE if region=='WLDS' else HERE/'all'
        directory.mkdir(exist_ok=True)
        replay(directory,keys=[('old',pick_order_key),('new',pick_order_key)],
               weight_overrides={name:{'composition':1.5} for name in ('old','new')},
               season_trial=True,region=region)
