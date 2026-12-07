"""Independent arithmetic, legality, temporal and evidence-tier verification."""
from collections import defaultdict
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent

if __name__=='__main__':
    result=json.loads((OUT/'results.json').read_text(encoding='utf-8'))
    queries=[json.loads(s) for s in (OUT/'queries.jsonl').read_text(encoding='utf-8').splitlines()]
    assert len({(q['gameid'],q['turn']) for q in queries})==len(queries)
    for m in result['manifest']:
        assert m['latest_training_end']<m['start']
        assert not set(m['training_gameids'])&set(m['target_gameids'])
    for method,report in result['methods'].items():
        ranks=[q['methods'][method]['rank'] for q in queries]
        metric=report['overall'];n=len(ranks)
        assert metric['queries']==n
        for k in [1,3,5]:assert abs(metric[f'recall_at_{k}']-sum(v is not None and v<=k for v in ranks)/n)<1e-12
        groups=defaultdict(list)
        for q in queries:
            pred=q['methods'][method];rank=pred['rank'];groups[q['target']].append(rank)
            assert not set(pred['top5'])&set(q['unavailable'])
            assert set(pred['top5'])<=set(q['union_pool'])
            if rank is not None and rank<=5:assert pred['top5'][rank-1]==q['target']
            tier=[q['context_tiers'].get(c,0) for c in pred['top5']]
            assert tier==sorted(tier)
        macro=sum(sum(v is not None and v<=5 for v in g)/len(g) for g in groups.values())/len(groups)
        assert abs(macro-metric['macro_champion_recall5'])<1e-12
        assert abs(sum(1/v if v is not None and v<=5 else 0 for v in ranks)/n-metric['mrr_at_5'])<1e-12
        assert sum(g['queries'] for g in report['region'].values())==n
        assert sum(g['queries'] for g in report['phase'].values())==n
    for p,h in result['protected_sha256'].items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h
    frozen=json.loads((ROOT/'reports/ban_phase_comparison_20261128/results.json').read_text(encoding='utf-8'))
    core={p:h for p,h in frozen['production_sha256'].items() if p.startswith('src/07_recommender/')}
    assert all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in core.items())
    assert result['ranking_eligible']==all(result['gates'].values())
    checks={'status':'PASS','queries':len(queries),'series':len(result['manifest']),
        'strict_pre_series_history':True,'legal_top5_and_tiers':True,'independent_micro_macro_mrr':True,
        'db_models_unchanged':True,'existing_pick_ban_scoring_sources_unchanged':True,
        'ranking_eligible':result['ranking_eligible']}
    (OUT/'checks.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
    print(json.dumps(checks))
