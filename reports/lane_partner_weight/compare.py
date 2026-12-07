from pathlib import Path
import sys
import argparse
import json
import pandas as pd

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'lane_sample_review'))
from evaluate import replay, pick_order_key

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--region', choices=['ALL','WLDS'])
    parser.add_argument('--weight',type=float,choices=[1.25,1.5],default=1.25)
    args=parser.parse_args()
    for region in ([args.region] if args.region else ('ALL','WLDS')):
        directory=HERE/region.lower()
        output=directory if args.weight==1.25 else directory/'plus50'
        output.mkdir(parents=True,exist_ok=True)
        replay(output,keys=[('old',pick_order_key),('new',pick_order_key)],
               region=region,partner_trial=args.weight)
        if args.weight==1.5:
            key=['game','turn']
            previous=pd.read_csv(directory/'replay.csv').set_index(key).sort_index()
            current=pd.read_csv(output/'replay.csv').set_index(key).sort_index()
            pd.testing.assert_frame_equal(previous.drop(columns='new'),current.drop(columns='new'))
            paired=current.rename(columns={'old':'baseline','new':'plus50'}).assign(plus25=previous.new)
            paired.to_csv(output/'three_weights.csv')
            changes={}
            for scope,df in [('all',paired),('partner',paired[paired.partner_pick])]:
                changes[scope]={}
                for k in (1,5):
                    before=df.plus25.between(1,k)
                    after=df.plus50.between(1,k)
                    changes[scope][f'top{k}']=dict(gained=int((after & ~before).sum()),lost=int((before & ~after).sum()))
            (output/'changes_vs_25.json').write_text(json.dumps(changes,indent=2),encoding='utf8')
