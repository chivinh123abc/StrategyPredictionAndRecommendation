"""Select on development only, freeze selection, then apply declared adoption gates."""
from collections import defaultdict
import csv
import hashlib
from itertools import product
import json
from pathlib import Path
from policy import rank

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]

def write(name,value):
    (OUT/name).write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')

def metrics(rows,method):
    ranks=[r['methods'][method]['rank'] for r in rows];n=len(ranks)
    return {'queries':n,**{f'recall_at_{k}':sum(v is not None and v<=k for v in ranks)/n for k in [1,3,5]},
            'mrr_at_5':sum(1/v if v is not None and v<=5 else 0 for v in ranks)/n,
            'candidate_coverage':sum(v is not None for v in ranks)/n}

def predict(rows,config):
    result=[]
    for r in rows:
        order,_=rank(r['features'],r['patch_games'],config)
        assert not set(order)&set(r['unavailable'])
        assert all(r['features'][c]['total_bans']>=5 for c in order if r['features'][c]['origin']!='v5')
        v=order.index(r['target'])+1 if r['target'] in order else None
        result.append({**r,'methods':{**r['methods'],'hybrid':{'rank':v,'top5':order[:5]}}})
    return result

def reproduce_archived_protocol():
    protocol=json.loads((OUT/'protocol.json').read_text(encoding='utf-8'))
    rows=[json.loads(s) for s in (OUT/'features.jsonl').read_text(encoding='utf-8').splitlines()]
    assert len(rows)==522
    dev=[r for r in rows if r['split']=='validation'];test=[r for r in rows if r['split']=='test']
    assert len(dev)==174 and len(test)==348
    grid=protocol['grid'];trials=[]
    for a,b,e in product(grid['phase_weight'],grid['context_weight'],grid['expand_pool']):
        config={'phase_weight':a,'context_weight':b,'expand_pool':e}
        trials.append({'config':config,'development':metrics(predict(dev,config),'hybrid')})
    def key(t):
        m=t['development'];c=t['config']
        return (m['recall_at_5'],m['mrr_at_5'],m['recall_at_1'],-c['context_weight'],-int(c['expand_pool']),-c['phase_weight'])
    selected=max(trials,key=key)
    selection={'selected':selected,'development_grid':trials,
               'protocol_sha256':hashlib.sha256((OUT/'protocol.json').read_bytes()).hexdigest(),
               'features_sha256':hashlib.sha256((OUT/'features.jsonl').read_bytes()).hexdigest()}
    frozen=OUT/'selection.json'
    if frozen.exists():assert json.loads(frozen.read_text(encoding='utf-8'))==selection
    else:write('selection.json',selection)
    # Confirmation is deliberately computed only AFTER the development selection is persisted.
    predicted=predict(rows,selected['config'])
    dev=[r for r in predicted if r['split']=='validation'];test=[r for r in predicted if r['split']=='test']
    methods=['v5','total_ban_frequency','phase1_ban_frequency','hybrid']
    summary={s:{m:metrics(g,m) for m in methods} for s,g in [('validation',dev),('test',test)]}
    slots={s:{m:metrics([r for r in test if r['slot'].endswith(str(s))],m) for m in methods} for s in [1,2,3]}
    groups=defaultdict(list)
    for r in test:groups[r['series_id']].append(r)
    deltas=[metrics(g,'hybrid')['recall_at_5']-metrics(g,'phase1_ban_frequency')['recall_at_5'] for g in groups.values()]
    paired={'wins':sum(d>1e-12 for d in deltas),'ties':sum(abs(d)<=1e-12 for d in deltas),'losses':sum(d< -1e-12 for d in deltas)}
    akali=[r for r in test if r['target']=='Akali']
    akali_hits={m:sum(r['methods'][m]['rank'] is not None and r['methods'][m]['rank']<=5 for r in akali) for m in methods}
    t=summary['test'];v=t['v5'];h=t['hybrid']
    gates={'development_recall5_at_least_v5':selected['development']['recall_at_5']>=summary['validation']['v5']['recall_at_5'],
           'confirmation_gain_over_best_original_at_least_2pp':h['recall_at_5']-max(t[m]['recall_at_5'] for m in methods[:3])>=.02,
           'confirmation_recall1_and_3_at_least_v5':all(h[f'recall_at_{k}']>=v[f'recall_at_{k}'] for k in [1,3]),
           'each_ban_number_recall5_at_least_v5':all(s['hybrid']['recall_at_5']>=s['v5']['recall_at_5'] for s in slots.values()),
           'akali_hits_at_least_v5':akali_hits['hybrid']>=akali_hits['v5'],
           'paired_series_wins_at_least_losses':paired['wins']>=paired['losses']}
    parity=True
    for a,method in [(0,'total_ban_frequency'),(1,'phase1_ban_frequency')]:
        for new,old in zip(predict(rows,{'phase_weight':a,'context_weight':0,'expand_pool':False}),rows):
            assert new['methods']['hybrid']==old['methods'][method]
    replay=json.loads((OUT/'replay/results.json').read_text(encoding='utf-8'))
    hashes={**replay['protected_sha256'],**replay['production_sha256']}
    assert all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in hashes.items())
    eligible=all(gates.values())
    result={'selected_config':selected['config'],'summary':summary,'test_by_ban_number':slots,
            'paired_vs_phase_baseline':paired,'test_akali_queries':len(akali),'test_akali_hits':akali_hits,
            'adoption_gates':gates,'eligible_for_production_regression':eligible,
            'production_adopted':False,'production_regression':'pending if gates pass; otherwise not required, prototype rejected',
            'checks':{'baseline_rank_and_top5_parity':parity,'legal_expansion':True,'production_db_models_unchanged':True},
            'fingerprints':hashes}
    write('results.json',result)
    (OUT/'predictions.jsonl').write_text(''.join(json.dumps({k:v for k,v in r.items() if k!='features'},ensure_ascii=False)+'\n' for r in predicted),encoding='utf-8')
    with (OUT/'ranks.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=['gameid','turn','split','slot','target']+methods);w.writeheader()
        for r in predicted:w.writerow({**{k:r[k] for k in ['gameid','turn','split','slot','target']},**{m:r['methods'][m]['rank'] for m in methods}})
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--reproduce-archived-protocol',action='store_true',
                        help='Tái lập đúng giao thức lịch sử ngày 28/11, gồm gate theo tướng cũ.')
    if parser.parse_args().reproduce_archived_protocol:
        reproduce_archived_protocol()
    else:
        sys_path = str(ROOT/'reports/champion_scope')
        import sys
        sys.path.insert(0,sys_path)
        from audit import evaluate_frozen
        print(json.dumps(evaluate_frozen(),indent=2))
