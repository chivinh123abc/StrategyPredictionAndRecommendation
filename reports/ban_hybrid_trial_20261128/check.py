"""Independent artifact checks, including the persisted development-only selection."""
import hashlib
import json
from pathlib import Path

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]

if __name__=='__main__':
    result=json.loads((OUT/'results.json').read_text(encoding='utf-8'))
    selection=json.loads((OUT/'selection.json').read_text(encoding='utf-8'))
    protocol=json.loads((OUT/'protocol.json').read_text(encoding='utf-8'))
    features=[json.loads(s) for s in (OUT/'features.jsonl').read_text(encoding='utf-8').splitlines()]
    predictions=[json.loads(s) for s in (OUT/'predictions.jsonl').read_text(encoding='utf-8').splitlines()]
    assert len(features)==len(predictions)==522
    assert len(selection['development_grid'])==12
    for filename,key in [('features.jsonl','features_sha256'),('protocol.json','protocol_sha256')]:
        assert hashlib.sha256((OUT/filename).read_bytes()).hexdigest()==selection[key]
    for original,r in zip(features,predictions):
        assert (original['gameid'],original['turn'])==(r['gameid'],r['turn'])
        allowed={c for c,v in original['features'].items() if v['origin']=='v5' or result['selected_config']['expand_pool']}
        assert not allowed&set(r['unavailable'])
        h=r['methods']['hybrid'];v=h['rank']
        assert set(h['top5'])<=allowed
        assert (v is not None)==(r['target'] in allowed)
        if v is not None and v<=5:assert h['top5'][v-1]==r['target']
    for split in ['validation','test']:
        group=[r for r in predictions if r['split']==split]
        for method,metric in result['summary'][split].items():
            ranks=[r['methods'][method]['rank'] for r in group]
            for k in [1,3,5]:
                expected=sum(v is not None and v<=k for v in ranks)/len(ranks)
                assert abs(metric[f'recall_at_{k}']-expected)<1e-12
            assert abs(metric['mrr_at_5']-sum(1/v if v is not None and v<=5 else 0 for v in ranks)/len(ranks))<1e-12
    replay=json.loads((OUT/'replay/results.json').read_text(encoding='utf-8'))
    for m in replay['manifest']:
        assert m['training_latest_end']<m['start']
        assert not set(m['training_gameids'])&set(m['target_gameids'])
    for p,h in result['fingerprints'].items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h
    assert result['eligible_for_production_regression']==all(result['adoption_gates'].values())
    checks={'status':'PASS','queries':522,'configurations':12,'metric_recomputation':True,
            'temporal_separation':True,'legal_rankings':True,'selection_input_fingerprints':True,
            'product_db_models_unchanged':True,'adoption_gates_passed':result['eligible_for_production_regression']}
    (OUT/'checks.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
    print(json.dumps(checks))
