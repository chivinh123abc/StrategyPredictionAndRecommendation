"""Freeze existing evidence and describe coverage; never calls Riot or trains.

The private SQLite backup is ignored by git. Public tables contain no PUUIDs.
A snapshot destination must be new, so a report's evidence cannot be overwritten.
"""
import argparse
from contextlib import closing
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sqlite3
import sys
from types import SimpleNamespace

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/'src'), str(ROOT/'src/07_recommender')]
from rank_lake import RankLake
from rank_matchup_tables import export_tables
from ranked_matchups import write_json


def freeze(source, backup, output):
    source, backup, output = Path(source).resolve(), Path(backup).resolve(), Path(output).resolve()
    if source == backup or backup.exists() or output.exists():
        raise ValueError('Snapshot DB and output must be new destinations; existing evidence is never overwritten')
    backup.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(source.as_uri()+'?mode=ro', uri=True)) as live:
        with closing(sqlite3.connect(backup)) as frozen:
            live.backup(frozen)
    with closing(sqlite3.connect(backup.as_uri()+'?mode=ro', uri=True)) as conn:
        conn.row_factory = sqlite3.Row
        conn.execute('BEGIN')
        if conn.execute('PRAGMA integrity_check').fetchone()[0] != 'ok':
            raise ValueError('Snapshot integrity check failed')
        bad = conn.execute('''SELECT COUNT(*) FROM observations o JOIN jobs j USING(match_id)
                              WHERE j.status != 'accepted' ''').fetchone()[0]
        incomplete = conn.execute('''SELECT COUNT(*) FROM (
            SELECT match_id FROM observations GROUP BY match_id HAVING COUNT(*) != 10)''').fetchone()[0]
        if bad or incomplete:
            raise ValueError('Snapshot contains rejected/incomplete observation cohorts')
        lake = SimpleNamespace(db=conn, path=backup)
        lake.counts = lambda: RankLake.counts(lake)
        summary = export_tables(lake, output)
    public = pd.read_csv(output/'observations.csv')
    pooled = pd.read_csv(output/'pooled_all_matchups.csv')
    strata = pd.read_csv(output/'all_matchups.csv')
    coverage = []
    for role, group in pooled.groupby('role', sort=True):
        for threshold in [1, 5, 10, 20, 50]:
            covered = group.games.ge(threshold)
            coverage.append(dict(role=role, min_games=threshold, directed_pairs=int(covered.sum()),
                observed_pair_fraction=float(covered.mean()),
                observation_fraction=float(group.loc[covered,'games'].sum()/group.games.sum())))
    coverage = pd.DataFrame(coverage)
    coverage.to_csv(output/'coverage_by_role.csv', index=False)
    games = public.drop_duplicates('match_id')
    by_scope = games.groupby(['platform','patch']).size().rename('games').reset_index()
    by_scope.to_csv(output/'games_by_platform_patch.csv', index=False)
    totals = {str(n):int(pooled.games.ge(n).sum()) for n in [1, 5, 10, 20, 50]}
    analysis = dict(games=len(games), observations=len(public),
        pooled_directed_pairs=len(pooled), stratified_directed_pairs=len(strata),
        pooled_pairs_by_min_games=totals,
        pooled_observation_fraction_at_n5=float(pooled.loc[pooled.games.ge(5),'games'].sum()/pooled.games.sum()),
        median_pooled_pair_games=float(pooled.games.median()),
        median_wilson_width_n5=float((pooled.loc[pooled.games.ge(5),'win_ci95_high']-
                                      pooled.loc[pooled.games.ge(5),'win_ci95_low']).median()),
        played_from=str(games.played_at.min()), played_through=str(games.played_at.max()),
        historical_rank_verified=False, affects_main_score=False,
        independence_unit='match; ten player observations are dependent; directed mirrors are not extra matches',
        threshold_meaning='descriptive coverage cutoffs, not guarantees of reliability',
        no_fresh_tactical_test=True)
    write_json(output/'coverage_summary.json', analysis)
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    coverage.pivot(index='role', columns='min_games', values='directed_pairs').plot.bar(ax=axes[0])
    axes[0].set(title='Observed directed pairs by sample threshold', ylabel='Pairs', xlabel='Role')
    scope_counts = games.groupby('platform').size()
    scope_counts.plot.bar(ax=axes[1], color='#27658d')
    axes[1].set(title=f'Frozen Rank cohort: {len(games):,} matches', ylabel='Matches', xlabel='Platform')
    fig.tight_layout()
    fig.savefig(output/'coverage.png', dpi=200)
    plt.close(fig)
    manifest = dict(schema='report-rank-snapshot-v1', frozen_at=datetime.now(timezone.utc).isoformat(),
        source_db=source.name, snapshot_db=backup.name,
        private_db_sha256=hashlib.sha256(backup.read_bytes()).hexdigest(),
        dataset_sha256=summary['dataset_sha256'], games=len(games), observations=len(public),
        files_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(output.iterdir()) if p.is_file()})
    write_json(output/'manifest.json', manifest)
    lines = ['# Phân tích trên kho Rank hiện có — snapshot 27/11/2026', '',
        f"{len(games):,} trận, {len(public):,} dòng quan sát; {len(pooled):,} cặp có hướng gộp patch/server.",
        f"Số cặp đạt n>=5/10/20/50: {totals['5']}/{totals['10']}/{totals['20']}/{totals['50']}.",
        f"Tỷ lệ observations nằm trong cặp n>=5: {analysis['pooled_observation_fraction_at_n5']:.2%}.",
        f"Trung vị độ rộng Wilson CI95 ở cặp n>=5: {analysis['median_wilson_width_n5']:.3f} (thang 0–1).", '',
        '![Độ phủ dữ liệu](coverage.png)', '',
        'Đủ để báo cáo thống kê, độ phủ và độ bất định của dữ liệu đã thu. Không đủ để gọi mọi kèo là counter.',
        'Hai hướng của một kèo dùng cùng các trận; không cộng chúng thành hai mẫu độc lập. Số liệu pooled gộp patch/server phải đọc cùng bảng phân tầng.',
        'Master+ là snapshot gần trận, chưa xác minh chính xác rank tại lúc thi đấu. Người chơi lặp và selection bias vẫn tồn tại.',
        'Rank dùng để giải thích riêng; chưa đổi điểm Pro, chưa retrain hoặc chứng minh tăng thắng. Đây không phải fresh tactical test.', '',
        'Snapshot DB riêng được giữ ở data/database (gitignored); public CSV không có PUUID. manifest.json định danh file và dữ liệu.',
        'Không thu thêm dữ liệu. Dùng script freeze_rank_evidence.py với đích mới để tạo mốc tiếp theo; không ghi đè mốc này.']
    (output/'ANALYSIS.md').write_text('\n'.join(lines)+'\n', encoding='utf-8')
    print(json.dumps(analysis, ensure_ascii=False, indent=2))
    return analysis


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=ROOT/'data/database/ranked_evidence.db')
    parser.add_argument('--backup', type=Path, default=ROOT/'data/database/ranked_evidence_report.db')
    parser.add_argument('--output', type=Path, default=ROOT/'reports/rank_snapshot_20261127')
    args = parser.parse_args()
    freeze(args.source, args.backup, args.output)
