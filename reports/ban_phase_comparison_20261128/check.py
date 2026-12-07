"""Independently check replay outputs and explain misses; no reranking/tuning."""
from collections import Counter
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent


if __name__=='__main__':
    result=json.loads((OUT/'results.json').read_text(encoding='utf-8'))
    rows=[json.loads(s) for s in (OUT/'queries.jsonl').read_text(encoding='utf-8').splitlines()]
    methods=result['protocol']['methods']
    for entry in result['manifest']:
        assert entry['training_latest_end']<entry['start']
        assert not set(entry['training_gameids'])&set(entry['target_gameids'])
    for r in rows:
        forbidden=set(r['used_champions']+r['own_bans']+r['enemy_bans'])
        assert not forbidden&set(r['candidate_pool'])
        assert r['candidate_count']==len(r['candidate_pool'])
        for method in methods:
            pred=r['methods'][method]
            assert set(pred['top5'])<=set(r['candidate_pool'])
            assert (pred['rank'] is not None)==(r['target'] in r['candidate_pool'])
            if pred['rank'] is not None and pred['rank']<=5:
                assert pred['top5'][pred['rank']-1]==r['target']
    for split in ['validation','test','all']:
        group=[r for r in rows if split=='all' or r['split']==split]
        for method in methods:
            metric=result['summary'][split]['methods'][method]
            assert metric['queries']==len(group)
            for k in [1,3,5]:
                hits=sum(r['methods'][method]['rank'] is not None and r['methods'][method]['rank']<=k for r in group)
                assert abs(metric[f'recall_at_{k}']-hits/len(group))<1e-12
            reciprocal=sum(1/r['methods'][method]['rank'] for r in group
                if r['methods'][method]['rank'] is not None and r['methods'][method]['rank']<=5)/len(group)
            coverage=sum(r['target'] in r['candidate_pool'] for r in group)/len(group)
            assert abs(metric['mrr_at_5']-reciprocal)<1e-12
            assert abs(metric['candidate_coverage']-coverage)<1e-12
    for name in ['protected_sha256','production_sha256']:
        assert all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in result[name].items())
    test=[r for r in rows if r['split']=='test']
    uncovered=Counter(r['target'] for r in test if r['target'] not in r['candidate_pool'])
    by_number={}
    for n in [1,2,3]:
        g=[r for r in test if r['slot'].endswith(str(n))]
        by_number[str(n)]={'queries':len(g),**{m:sum(r['methods'][m]['rank'] is not None and r['methods'][m]['rank']<=5 for r in g)/len(g) for m in methods}}
    examples=[]
    for r in test:
        v=r['methods']['v5']['rank'];p=r['methods']['phase1_ban_frequency']['rank']
        if p is not None and p<=5 and (v is None or v>5):
            examples.append({k:r[k] for k in ['gameid','date','actor_team','opponent_team','slot','target','methods']})
    diagnostics={'test_uncovered_champions':uncovered.most_common(),'test_recall5_by_team_ban_number':by_number,
        'test_akali':[{k:r[k] for k in ['gameid','slot','target','methods']} for r in test if r['target']=='Akali'],
        'phase_baseline_correct_v5_miss_examples':examples[:10]}
    (OUT/'diagnostics.json').write_text(json.dumps(diagnostics,ensure_ascii=False,indent=2),encoding='utf-8')
    (OUT/'checks.json').write_text(json.dumps({'validation':'PASS','queries':len(rows),
        'recomputed_metrics':True,'legal_top5':True,'temporal_series_separation':True,
        'production_db_models_unchanged':True,'no_product_deployment':True},indent=2),encoding='utf-8')
    print('PASS',len(rows),'queries; temporal/legal/metrics/hash checks')
    print(json.dumps(diagnostics['test_recall5_by_team_ban_number']))
    print('Uncovered',diagnostics['test_uncovered_champions'])
