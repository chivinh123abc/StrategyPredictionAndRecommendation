"""Observed snowball cohorts: two-sided tests with explicit unavailable states.

The original 1,009-game Rank cohort stays separate from matchup evidence.
Chapter 1 application; no causal attribution or equivalence claim.
"""
import argparse
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / 'src')]
from src.config.settings import OUTPUT_DB, PROCESSED_DATA_DIR
from analysis_data import open_clean_connection


class SnowballHypothesisTester:
    def __init__(self, db_path=OUTPUT_DB, alpha=.05, lead_gold=2000):
        if not 0 < alpha < 1 or lead_gold <= 0:
            raise ValueError('alpha must be in (0,1); lead_gold must be positive')
        self.db_path, self.alpha, self.lead_gold = Path(db_path), alpha, lead_gold

    def load_data(self):
        conn = open_clean_connection(self.db_path)
        try:
            pro = pd.read_sql_query('''SELECT gameid,side,teamname,league,result,
                gamelength/60.0 AS duration_min,golddiffat10 AS gold_diff
                FROM tournament_matches_10min WHERE golddiffat10>=?''', conn, params=[self.lead_gold])
            rank = pd.read_sql_query('''SELECT gameId,
                CASE WHEN blueGoldDiff>0 THEN 'Blue' ELSE 'Red' END AS lead_side,server,
                CASE WHEN blueGoldDiff>0 THEN blueWins ELSE 1-blueWins END AS result,
                gameDuration/60.0 AS duration_min,ABS(blueGoldDiff) AS gold_diff
                FROM matches_10min WHERE ABS(blueGoldDiff)>=?''', conn, params=[self.lead_gold])
            return pro, rank
        finally:
            conn.close()

    def _record(self, name, pro, rank, unit, stat_name):
        return dict(test_name=name, pro_sample_size=len(pro), rank_sample_size=len(rank),
            pro_metric=None, rank_metric=None, metric_unit=unit, stat_value=None,
            stat_name=stat_name, p_value=None, reject_h0=None, status='insufficient_samples',
            conclusion='Không đủ mẫu để kiểm định; không đưa ra kết luận khác biệt.',
            interpretation='Observational association; repeated players/teams and patch confounding remain.')

    def _finish(self, row, statistic, p, description):
        if not np.isfinite(statistic) or not np.isfinite(p):
            row.update(status='degenerate_data', conclusion='Dữ liệu suy biến; không đưa ra kết luận kiểm định.')
            return row
        reject = bool(p < self.alpha)
        row.update(status='ok', stat_value=round(float(statistic), 4), p_value=float(p), reject_h0=reject,
            conclusion=(f'Bác bỏ H0 (p={p:.6g}); {description}. Chỉ là liên hệ quan sát.' if reject else
                        f'Chưa đủ bằng chứng bác bỏ H0 (p={p:.6g}); không chứng minh hai nhóm tương đương.'))
        return row

    def test_winrate_difference(self, df_pro, df_rank):
        pro, rank = df_pro.result.dropna(), df_rank.result.dropna()
        row = self._record('1. So sánh tỷ lệ thắng khi dẫn vàng (Two-sample Z-test)', pro, rank, '% Winrate', 'Z-score')
        if any(not x.isin([0, 1]).all() for x in (pro, rank)):
            raise ValueError('Results must be binary')
        row.update(pro_metric=round(float(pro.mean()*100), 2) if len(pro) else None,
                   rank_metric=round(float(rank.mean()*100), 2) if len(rank) else None)
        if min(len(pro), len(rank)) < 2:
            return row
        pooled = float((pro.sum()+rank.sum())/(len(pro)+len(rank)))
        if min(len(x)*p for x in (pro, rank) for p in (pooled, 1-pooled)) < 5:
            row.update(status='insufficient_normal_approximation',
                       conclusion='Không đủ số thắng/thua kỳ vọng cho xấp xỉ Z; không kết luận từ p-value.')
            return row
        se = np.sqrt(pooled*(1-pooled)*(1/len(pro)+1/len(rank)))
        z = float((pro.mean()-rank.mean())/se)
        direction = 'cao hơn' if pro.mean() > rank.mean() else 'thấp hơn' if pro.mean() < rank.mean() else 'bằng'
        return self._finish(row, z, 2*stats.norm.sf(abs(z)), f'tỷ lệ thắng Pro {direction} Rank trong mẫu')

    def _durations(self, df_pro, df_rank, name, unit, stat_name):
        values = [pd.to_numeric(f.duration_min, errors='coerce').dropna() for f in (df_pro, df_rank)]
        values = [v[np.isfinite(v)] for v in values]
        return (*values, self._record(name, *values, unit, stat_name))

    def test_duration_difference(self, df_pro, df_rank):
        pro, rank, row = self._durations(df_pro, df_rank, '2. So sánh thời lượng (Welch t-test)', 'phút (mean)', 't-statistic')
        row.update(pro_metric=round(float(pro.mean()), 2) if len(pro) else None,
                   rank_metric=round(float(rank.mean()), 2) if len(rank) else None)
        if min(len(pro), len(rank)) < 2:
            return row
        if pro.var()+rank.var() == 0:
            row.update(status='degenerate_data', conclusion='Hai nhóm có phương sai bằng 0; không áp dụng Welch t-test.')
            return row
        statistic, p = stats.ttest_ind(pro, rank, equal_var=False)
        diff = float(pro.mean()-rank.mean())
        direction = 'dài hơn' if diff > 0 else 'ngắn hơn' if diff < 0 else 'bằng'
        return self._finish(row, statistic, p, f'thời lượng Pro {direction} Rank {abs(diff):.2f} phút')

    def test_variance_stability(self, df_pro, df_rank):
        pro, rank, row = self._durations(df_pro, df_rank, '3. So sánh phương sai thời lượng (Levene)', 'phút (std)', 'Levene Stat')
        row.update(pro_metric=round(float(pro.std()), 2) if len(pro)>1 else None,
                   rank_metric=round(float(rank.std()), 2) if len(rank)>1 else None)
        if min(len(pro), len(rank)) < 2:
            return row
        deviations = [np.abs(v-v.median()) for v in (pro, rank)]
        if sum(float(v.var()) for v in deviations) == 0:
            row.update(status='degenerate_data', conclusion='Độ lệch tuyệt đối suy biến; không áp dụng Levene.')
            return row
        statistic, p = stats.levene(pro, rank)
        direction = 'cao hơn' if pro.std() > rank.std() else 'thấp hơn' if pro.std() < rank.std() else 'bằng'
        return self._finish(row, statistic, p, f'độ lệch chuẩn thời lượng Pro {direction} Rank trong mẫu; không đo kỷ luật thi đấu')

    def run_multi_tier_analysis(self):
        rows = []
        for lead in [1000, 1500, 2000, 3000]:
            tester = type(self)(self.db_path, self.alpha, lead)
            pro, rank = tester.load_data()
            win = tester.test_winrate_difference(pro, rank)
            duration = tester.test_duration_difference(pro, rank)
            rows.append(dict(tier_gold_lead=f'>=+{lead}g', pro_matches=len(pro),
                pro_winrate_pct=win['pro_metric'], pro_duration_avg=round(float(pro.duration_min.mean()), 1) if len(pro) else None,
                rank_matches=len(rank), rank_winrate_pct=win['rank_metric'],
                rank_duration_avg=round(float(rank.duration_min.mean()), 1) if len(rank) else None,
                duration_diff_min=round(float(pro.duration_min.mean()-rank.duration_min.mean()), 1) if len(pro) and len(rank) else None,
                duration_t_stat=duration['stat_value'], duration_p_value=duration['p_value'],
                winrate_z_score=win['stat_value'], winrate_p_value=win['p_value'],
                duration_status=duration['status'], winrate_status=win['status']))
        return pd.DataFrame(rows)

    def display_report(self, export=True):
        pro, rank = self.load_data()
        summary = pd.DataFrame([self.test_winrate_difference(pro, rank),
            self.test_duration_difference(pro, rank), self.test_variance_stability(pro, rank)])
        tiers = self.run_multi_tier_analysis()
        print(summary.to_string(index=False))
        print(tiers.to_string(index=False))
        print('Quan sát, không phải A/B ngẫu nhiên. Phân tầng là khám phá, chưa hiệu chỉnh đa kiểm định hoặc kiểm soát team/player/patch.')
        if export:
            summary.to_csv(Path(PROCESSED_DATA_DIR)/'hypothesis_test_2_snowball_tests.csv', index=False, encoding='utf-8-sig')
            tiers.to_csv(Path(PROCESSED_DATA_DIR)/'hypothesis_test_2_snowball.csv', index=False, encoding='utf-8-sig')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--db', type=Path, default=OUTPUT_DB)
    parser.add_argument('--lead', type=int, default=2000)
    parser.add_argument('--alpha', type=float, default=.05)
    parser.add_argument('--no-export', action='store_true')
    args = parser.parse_args()
    SnowballHypothesisTester(args.db, args.alpha, args.lead).display_report(not args.no_export)


if __name__ == '__main__':
    main()
