"""Pure opening-ban rank fusion prototype; no champion-name rules."""


def percentiles(values):
    groups={}
    for key,value in values.items():groups.setdefault(value,[]).append(key)
    n=len(values)
    if n<=1:return {k:.5 for k in values}
    result={};index=0
    for value in sorted(groups):
        keys=groups[value];average=(index+(index+len(keys)-1))/2/(n-1)
        for key in keys:result[key]=average
        index+=len(keys)
    return result


def rank(features,patch_games,config):
    pool={c:v for c,v in features.items() if v['origin']=='v5' or config['expand_pool']}
    a=config['phase_weight'];b=config['context_weight']
    prior={c:((1-a)*v['total_bans']+a*v['phase1_bans'])/patch_games for c,v in pool.items()}
    p=percentiles(prior)
    q=percentiles({c:v['context_score'] for c,v in pool.items() if v['context_score'] is not None})
    scores={c:(1-b)*p[c]+b*q.get(c,.5) for c in pool}
    return sorted(pool,key=lambda c:(pool[c]['tier'],-scores[c],c)),scores
