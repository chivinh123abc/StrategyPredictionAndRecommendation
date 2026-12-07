"""Descriptive Rank workspace over the existing frozen evidence provider.

Reuses the original aggregate/Wilson/resource intervals, with no new score or
professional-history blend. A role overview pools opponents explicitly;
selecting either champion switches to named, directed matchup rows.
"""
from functools import lru_cache
import hashlib
import json

import pandas as pd

from rank_matchup_tables import aggregate

ROLES = ['top', 'jng', 'mid', 'bot', 'sup']
SORTS = ['games', 'winrate', 'win_ci95_low', 'gold_diff_15_mean']
EVIDENCE_MIN_GAMES = 5


class RankWorkspace:
    def __init__(self, provider):
        self.rows = provider.rank_rows.copy()
        self.catalog = provider.catalog
        self.sources = dict(provider.source_identity)
        self.snapshot_id = hashlib.sha256(json.dumps(self.sources, sort_keys=True).encode()).hexdigest()
        self.options = {field: sorted(self.rows[field].astype(str).unique().tolist()) if len(self.rows) else []
                        for field in ['platform', 'patch', 'queue', 'tier_floor']}

    def metadata(self):
        champions = []
        if len(self.rows):
            for name, group in self.rows.groupby('champion', sort=True):
                champions.append(dict(name=name, roles=sorted(group.role.unique().tolist()),
                                      games=int(group.match_id.nunique()), image=self.catalog.images[name],
                                      champion_id=int(group.champion_id.iloc[0])))
        return dict(status='ok' if len(self.rows) else 'no_data', snapshot_id=self.snapshot_id,
            sources=self.sources, champions=champions, roles=ROLES,
            platforms=self.options['platform'], patches=self.options['patch'],
            queues=self.options['queue'], tier_floors=self.options['tier_floor'],
            played_from=str(self.rows.played_at.min()) if len(self.rows) else None,
            played_through=str(self.rows.played_at.max()) if len(self.rows) else None,
            evidence_min_games=EVIDENCE_MIN_GAMES,
            notice='Rank snapshot gần trận; thống kê kết quả cả đội, không phải xác suất thắng dự đoán hoặc counter đã xác nhận.')

    def _filter(self, role, platform, patch, queue, tier_floor, champion, opponent):
        if role not in ROLES:
            raise ValueError('Vị trí Rank không hợp lệ')
        selected = self.rows
        if selected.empty:
            return selected.copy()
        selected = selected[selected.role.eq(role)]
        for field, value in [('platform',platform), ('patch',patch), ('queue',queue), ('tier_floor',tier_floor)]:
            if value is None:
                if len(self.options[field]) != 1:
                    raise ValueError(f'Hãy chọn bộ lọc {field}')
                value = self.options[field][0]
            if value == 'ALL' and field in ['platform','patch']:
                continue
            if value not in self.options[field]:
                raise ValueError(f'Giá trị bộ lọc {field} không có trong snapshot')
            selected = selected[selected[field].astype(str).eq(value)]
        for field, value in [('champion',champion), ('opponent',opponent)]:
            if value:
                name = self.catalog.name(value)
                selected = selected[selected[field].eq(name)]
        return selected.copy()

    @lru_cache(maxsize=24)
    def _table(self, role, platform, patch, queue, tier_floor, champion, opponent):
        rows = self._filter(role,platform,patch,queue,tier_floor,champion,opponent)
        summary = dict(games=int(rows.match_id.nunique()) if len(rows) else 0,
                       observations=len(rows))
        overview = not champion and not opponent
        if rows.empty:
            return [], summary, overview
        if overview:
            # Structural grouping sentinel only, never a fabricated champion or
            # measurement: aggregate all opponents from the original observations.
            rows = rows.assign(opponent_id=0, opponent='ALL_OPPONENTS')
        table = aggregate(rows, min_games=EVIDENCE_MIN_GAMES, pooled=True)
        result = table.to_dict('records')
        for row in result:
            row['patches'] = json.loads(row['patches'])
            row['platforms'] = json.loads(row['platforms'])
            row['ci95_wilson'] = [row['win_ci95_low'],row['win_ci95_high']]
            if overview:
                row['opponent'], row['opponent_id'] = None, None
        return result, summary, overview

    def query(self, *, role='top', platform='ALL', patch='ALL', queue=None, tier_floor=None,
              champion=None, opponent=None, min_games=5, sort='games', limit=30):
        if sort not in SORTS or min_games < 1 or not 1 <= limit <= 100:
            raise ValueError('Ngưỡng mẫu, số kết quả hoặc cách sắp xếp không hợp lệ')
        table, scope, overview = self._table(role,platform,patch,queue,tier_floor,champion,opponent)
        eligible = [row for row in table if row['games'] >= min_games]
        if sort == 'gold_diff_15_mean':
            eligible = [row for row in eligible if row['gold_diff_15_n'] >= min_games
                        and pd.notna(row['gold_diff_15_mean'])]
        eligible = sorted(eligible, key=lambda row: (-float(row[sort]), -row['games'],
                                                    row['champion'], row['opponent'] or ''))
        return dict(snapshot_id=self.snapshot_id, sources=self.sources,
            filters=dict(role=role,platform=platform,patch=patch,queue=queue,tier_floor=tier_floor,
                         champion=champion,opponent=opponent,min_games=min_games,sort=sort,limit=limit),
            scope=scope, kind='role_overview' if overview else 'directed_matchups',
            observed_rows=len(table), eligible_rows=len(eligible), returned_rows=min(limit,len(eligible)),
            evidence_min_games=EVIDENCE_MIN_GAMES, rows=eligible[:limit],
            ranking_kind='observed_statistic_descending_not_model_probability',
            notice='Mỗi hàng là thống kê lịch sử; hai hướng cùng kèo chia sẻ trận. Ngưỡng mẫu không bảo đảm chất lượng.')
