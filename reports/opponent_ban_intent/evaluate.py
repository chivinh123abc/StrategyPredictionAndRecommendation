"""Evaluate next enemy pick from bans visible before our decision, on an existing Worlds split."""
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
import json

ROOT = Path(__file__).resolve().parents[2]
states = [json.loads(line) for line in (ROOT/'data/processed/wlds_draft_states.jsonl').read_text('utf8').splitlines()]
parts = json.loads((ROOT/'reports/opponent_model_evaluation.json').read_text('utf8'))['partitions']
train = set(parts['train']['gameids'] + parts['validation']['gameids'])
test = set(parts['test']['gameids'])
assert not train & test
assert max(s['date'] for s in states if s['gameid'] in train) < min(s['date'] for s in states if s['gameid'] in test)
history = defaultdict(list)
games = defaultdict(list)
for s in states:
    if s['gameid'] in train and s['action']=='pick':
        history[s['patch'],s['slot']].append(s)
    if s['gameid'] in test:
        games[s['gameid']].append(s)
rows = []
for game in games.values():
    game.sort(key=lambda s:s['turn'])
    for i, s in enumerate(game):
        future = next((p for p in game[i+1:] if p['action']=='pick' and p['actor_side']!=s['actor_side']),None)
        # Only the target and its scheduled slot come from the later record.
        if future is None or not s['enemy_bans']:continue
        bans = set(s['enemy_bans'])
        base, conditional = Counter(), Counter()
        for past in history[s['patch'],future['slot']]:
            name = past['target_champion']
            if name in s['unavailable']:continue
            base[name] += 1
            # Compare equal-length observed prefixes. Later bans are hidden.
            conditional[name] += len(bans.intersection(past['own_bans'][:len(bans)]))
        if not base:continue
        target = future['target_champion']
        baseline = sorted(base,key=lambda c:(-base[c],c))
        predicted = sorted(base,key=lambda c:(-conditional[c],-base[c],c))
        rows.append(dict(target=target,action=s['action'],phase=1 if s['turn']<=12 else 2,
                         support=base[target],covered=target in base,matched=bool(sum(conditional.values())),
                         baseline=target in baseline[:5],with_bans=target in predicted[:5]))

def summary(items):
    if not items:return {'queries':0}
    champions={r['target'] for r in items}
    result=dict(queries=len(items),champions=len(champions),coverage=mean(r['covered'] for r in items),
                matched=mean(r['matched'] for r in items))
    for method in ['baseline','with_bans']:
        result[method]=dict(top5=mean(r[method] for r in items),
                            macro=mean(mean(r[method] for r in items if r['target']==c) for c in champions))
    return result

result=dict(test_games=len(games),overall=summary(rows),
            sparse=summary([r for r in rows if r['support']<5]),
            decision={a:summary([r for r in rows if r['action']==a]) for a in ['ban','pick']},
            phase={p:summary([r for r in rows if r['phase']==p]) for p in [1,2]},
            patches=sorted({s['patch'] for game in games.values() for s in game}))
Path(__file__).with_name('results.json').write_text(json.dumps(result,indent=2),encoding='utf8')
print(json.dumps(result))
