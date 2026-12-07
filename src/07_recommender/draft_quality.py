"""Shared retrieval diagnostics: every missed/uncovered label stays in denominator."""
from collections import defaultdict


def retrieval_metrics(rows):
    n=len(rows)
    if not n:return {'queries':0,'recall_at_1':None,'recall_at_3':None,'recall_at_5':None,
                     'mrr_at_5':None,'candidate_coverage':None,'macro_champion_recall5':None,'champions':0}
    groups=defaultdict(list)
    for r in rows:
        rank=r['rank']
        if rank is not None and (not isinstance(rank,int) or isinstance(rank,bool) or rank<1):
            raise ValueError('Rank must be a positive integer or None')
        groups[r['target']].append(rank)
    hit=lambda rank,k:rank is not None and rank<=k
    return {'queries':n,**{f'recall_at_{k}':sum(hit(r['rank'],k) for r in rows)/n for k in [1,3,5]},
            'mrr_at_5':sum(1/r['rank'] if hit(r['rank'],5) else 0 for r in rows)/n,
            'candidate_coverage':sum(r['rank'] is not None for r in rows)/n,
            'macro_champion_recall5':sum(sum(hit(v,5) for v in g)/len(g) for g in groups.values())/len(groups),
            'champions':len(groups)}


def quality_report(rows):
    output={'overall':retrieval_metrics(rows)}
    for field in ['target','region','patch','phase','time_block','history_support']:
        groups=defaultdict(list)
        for r in rows:groups[str(r.get(field,'unknown'))].append(r)
        output[field]={key:retrieval_metrics(g) for key,g in sorted(groups.items())}
    return output
