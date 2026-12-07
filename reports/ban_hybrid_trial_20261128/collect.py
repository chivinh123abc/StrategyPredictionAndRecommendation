"""Instrument exact v5 replay in this process only; never edit product source."""
from collections import Counter
import importlib.util
import json
from pathlib import Path
import sys
from weakref import WeakKeyDictionary

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
BASE=ROOT/'reports/ban_phase_comparison_20261128'
spec=importlib.util.spec_from_file_location('frozen_eval',BASE/'evaluate.py')
baseline=importlib.util.module_from_spec(spec);sys.modules[spec.name]=baseline;spec.loader.exec_module(baseline)


if __name__=='__main__':
    assert baseline.CONTEXTUAL_BAN_VERSION=='fixed_capacity_standalone_evidence_v5'
    dest=OUT/'replay';dest.mkdir(exist_ok=True)
    baseline.OUT=dest
    captures=[];cache=WeakKeyDictionary();original=baseline.BanPlanner.contextual
    def instrument(self,state,side,*args,**kwargs):
        rows=original(self,state,side,*args,**kwargs)
        snap=self.snapshot
        if snap not in cache:
            patch=snap.matches[snap.matches.gameid.isin(snap.patch_games)]
            total=Counter();phase=Counter()
            for _,g in patch.groupby('gameid'):
                for counter,cols in [(total,[f'ban{i}' for i in range(1,6)]),(phase,['ban1','ban2','ban3'])]:
                    counter.update({v for v in g[cols].values.ravel() if isinstance(v,str) and v.lower() not in ['none','noban','null','']})
            cache[snap]=(total,phase,int(patch.gameid.nunique()))
        total,phase,n=cache[snap]
        features={r['champion']:{'context_score':r['contextual_score'],'tier':r['ban_evidence']['priority_tier'],
            'total_bans':total[r['champion']],'phase1_bans':phase[r['champion']],'origin':'v5'} for r in rows}
        for champ,count in total.items():
            if count>=5 and champ not in state.unavailable and champ not in features:
                features[champ]={'context_score':None,'tier':0,'total_bans':count,'phase1_bans':phase[champ],'origin':'ban_history'}
        captures.append({'turn':len(state.history)+1,'unavailable':sorted(state.unavailable),'patch_games':n,'features':features})
        return rows
    frozen=OUT/'baseline_sources';frozen.mkdir(exist_ok=True)
    for path in baseline.CODE:
        (frozen/(Path(path).name+'.txt')).write_text((ROOT/path).read_text(encoding='utf-8'),encoding='utf-8')
    baseline.BanPlanner.contextual=instrument
    try:baseline.main()
    finally:baseline.BanPlanner.contextual=original
    old=json.loads((BASE/'results.json').read_text(encoding='utf-8'))
    new=json.loads((dest/'results.json').read_text(encoding='utf-8'))
    assert old['summary']==new['summary'],'Instrumentation changed original rankings/metrics'
    queries=[json.loads(s) for s in (dest/'queries.jsonl').read_text(encoding='utf-8').splitlines()]
    assert len(queries)==len(captures)==522
    combined=[]
    for query,capture in zip(queries,captures):
        assert query['turn']==capture['turn']
        assert set(capture['unavailable'])==set(query['used_champions']+query['own_bans']+query['enemy_bans'])
        assert set(query['candidate_pool'])=={c for c,v in capture['features'].items() if v['origin']=='v5'}
        combined.append({**query,**capture})
    (OUT/'features.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in combined),encoding='utf-8')
    print('Captured 522 queries; original v5 and baseline metrics identical',flush=True)
