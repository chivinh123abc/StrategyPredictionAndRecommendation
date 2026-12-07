"""Post-hoc diagnosis of ALL observed target champions; never select/tune policy."""
from collections import defaultdict
import csv
import json
from pathlib import Path

OUT=Path(__file__).resolve().parent
METHODS=['v5','total_ban_frequency','phase1_ban_frequency','hybrid']

def hits(rows,method):
    return sum(r['methods'][method]['rank'] is not None and r['methods'][method]['rank']<=5 for r in rows)

if __name__=='__main__':
    all_rows=[json.loads(s) for s in (OUT/'predictions.jsonl').read_text(encoding='utf-8').splitlines()]
    output={};flat=[]
    for split in ['validation','test']:
        groups=defaultdict(list)
        for r in all_rows:
            if r['split']==split:groups[r['target']].append(r)
        per=[]
        for champ,rows in sorted(groups.items()):
            n=len(rows);entry={'split':split,'champion':champ,'queries':n}
            for m in METHODS:
                entry[m+'_hits']=hits(rows,m);entry[m+'_recall5']=hits(rows,m)/n
            per.append(entry);flat.append(entry)
        comparisons={}
        for baseline in METHODS[:3]:
            delta=[r['hybrid_recall5']-r[baseline+'_recall5'] for r in per]
            comparisons[baseline]={'champions_better':sum(d>0 for d in delta),'champions_equal':sum(d==0 for d in delta),
                'champions_worse':sum(d<0 for d in delta)}
        output[split]={'observed_target_champions':len(per),'champions_with_fewer_than_5_queries':sum(r['queries']<5 for r in per),
            'macro_champion_recall5':{m:sum(r[m+'_recall5'] for r in per)/len(per) for m in METHODS},
            'hybrid_vs':comparisons,'per_champion':per}
    with (OUT/'champion_diagnostics.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(flat[0]));writer.writeheader();writer.writerows(flat)
    (OUT/'champion_diagnostics.json').write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding='utf-8')
    for split,v in output.items():print(split,json.dumps({k:x for k,x in v.items() if k!='per_champion'}))
