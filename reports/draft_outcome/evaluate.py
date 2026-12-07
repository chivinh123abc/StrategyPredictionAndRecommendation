"""Compare nested pregame models on a later Worlds patch with outcomes held out."""
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from sklearn.feature_extraction import DictVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, brier_score_loss, log_loss

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parents[1] / 'src'))
from analysis_data import load_clean_tables


def features(game, stage):
    values = {}
    for row in game.itertuples():
        sign = 1 if row.side == 'Blue' else -1
        values['team/' + row.teamname] = sign
        if pd.notna(row.firstPick):
            values['blue_first'] = values.get('blue_first', 0) + sign * int(row.firstPick)
        for phase, slots in [('open', range(1, 4)), ('late', range(4, 6))]:
            if stage == 'teams' or (phase == 'late' and stage != 'full'):
                continue
            for i in slots:
                name = getattr(row, f'ban{i}')
                if pd.notna(name) and name.lower() not in ('', 'none', 'noban', 'null'):
                    values[f'ban/{phase}/{name}'] = sign
        if stage == 'full':
            for i in range(1, 6):
                values['pick/' + getattr(row, f'pick{i}')] = sign
    return values


def opening_agreement(matches):
    archive = OUT.parent/'ban_hybrid_trial_20261128/features.jsonl'
    queries = [json.loads(line) for line in archive.read_text(encoding='utf8').splitlines()]
    winners = matches[matches.result.eq(1)].set_index('gameid').teamname
    counts = {}
    for row in queries:
        if row['split'] != 'test':
            continue
        game = row['gameid']
        side = 'winner' if row['actor_team'] == winners[game] else 'loser'
        top = row['methods']['v5']['top5']
        side_counts = counts.setdefault(game, {}).setdefault(side, [])
        side_counts.append(row['target'] in top)
    assert all(len(v['winner']) == len(v['loser']) == 3 for v in counts.values())
    diffs = [sum(v['winner']) - sum(v['loser']) for v in counts.values()]
    return dict(games=len(diffs), winner_more=sum(d > 0 for d in diffs),
                loser_more=sum(d < 0 for d in diffs), equal=diffs.count(0))


def main():
    _, matches, _ = load_clean_tables()
    columns = ['gameid','side','teamname','firstPick','result','date','gamelength','league','patch','year']
    matches = matches[columns + [f'{kind}{i}' for kind in ('ban','pick') for i in range(1,6)]]
    games = []
    skipped = 0
    for _, g in matches.groupby('gameid'):
        if g[[f'pick{i}' for i in range(1, 6)]].isna().any().any():
            skipped += 1
            continue
        blue = g[g.side.eq('Blue')].iloc[0]
        start = pd.to_datetime(g.date, utc=True)
        games.append((g, int(blue.result), min(start),
                      max(start + pd.to_timedelta(g.gamelength, unit='s')),
                      blue.league.upper() == 'WLDS' and blue.patch == 16.2 and blue.year == 2026))
    cutoff = min(start for _, _, start, _, held in games if held)
    train = [game for game in games if game[3] < cutoff]
    test = [game for game in games if game[4]]
    assert not set(g.gameid.iloc[0] for g,*_ in train) & set(g.gameid.iloc[0] for g,*_ in test)
    y_train = [game[1] for game in train]
    y = np.array([game[1] for game in test])
    result = dict(cutoff=cutoff.isoformat(), training=len(train), test=len(test),
                  opening_agreement=opening_agreement(matches),
                  excluded_incomplete_picks=skipped, blue_wins=int(y.sum()), metrics={})
    days = np.array([game[2].date().isoformat() for game in test])
    unique_days = np.unique(days)
    rng = np.random.default_rng(2026)
    day_samples = rng.integers(len(unique_days), size=(2000,len(unique_days)))
    for stage in ('teams', 'opening_bans', 'full'):
        vectorizer = DictVectorizer()
        x = vectorizer.fit_transform(features(game[0], stage) for game in train)
        model = LogisticRegression(C=1, max_iter=1000).fit(x, y_train)
        probabilities = model.predict_proba(vectorizer.transform(features(game[0], stage) for game in test))[:, 1]
        result['metrics'][stage] = dict(log_loss=log_loss(y, probabilities),
            brier=brier_score_loss(y, probabilities), accuracy=accuracy_score(y, probabilities >= .5))
        losses = -np.log(np.where(y == 1, probabilities, 1 - probabilities))
        if stage == 'teams':
            reference = losses
        else:
            diff = losses - reference
            sums = np.array([diff[days == d].sum() for d in unique_days])
            sizes = np.array([(days == d).sum() for d in unique_days])
            changes = sums[day_samples].sum(axis=1) / sizes[day_samples].sum(axis=1)
            result['metrics'][stage]['paired_delta_logloss_day_bootstrap_ci95'] = np.quantile(
                changes,[.025,.975]).tolist()
    (OUT/'results.json').write_text(json.dumps(result, indent=2)+'\n',encoding='utf8')
    print(result)


if __name__ == '__main__':
    main()
