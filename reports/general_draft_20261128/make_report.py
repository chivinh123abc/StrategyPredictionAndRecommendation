"""Render the predeclared replay with subgroup limits; never tune on results."""
import json
from pathlib import Path

OUT=Path(__file__).resolve().parent
if __name__=='__main__':
    r=json.loads((OUT/'results.json').read_text(encoding='utf-8'))
    methods=r['methods'];names={'v5':'V5 hiện hành','phase_frequency':'Tần suất ban theo pha, pool union','reciprocal_rank_union':'Hợp nhất reciprocal rank, pool union'}
    lines=['# Cải thiện chung draft — 28/11/2026','',
      '## Phần đã tích hợp','',
      '`src/07_recommender/ban_history.py` tách pool bằng chứng ban khỏi eligibility pick, đếm game trên đúng patch của snapshot, tổng/pha1/pha2. '
      'Pool loại unavailable/protected, lọc role chỉ khi có quan sát; không tạo role/WR/utility giả cho ban-only. '
      'Cache nằm trên snapshot đã chốt cutoff/region, không dùng cache chung xuyên thời gian.', '',
      'API `/api/draft/view` thêm `ban_pool_evidence` trên lượt ban contextual, và recommendation/explanation contextual có `ban_history`. '
      'UI thêm hai mục thu gọn: Lịch sử ban độc lập và Lịch sử ban theo từng gợi ý. Tướng ngoài pool ngữ cảnh vẫn có bằng chứng để xem xét chọn tay. '
      'Thông tin ghi rõ chưa cộng vào điểm, không phải xác suất thắng hoặc ban tối ưu. Chưa thay ranking/auto gate v5. '
      'Nếu phản hồi thiếu trace, trạng thái ngoài pool là null (chưa biết), không suy ra ngoài pool.', '',
      '`draft_quality.py` cung cấp micro Recall@1/3/5, macro Recall@5 trung bình đều theo target tướng, MRR@5, coverage và nhóm region/patch/phase/time/support. '
      'Target bị bỏ sót vẫn nằm trong mẫu số; nhóm không có dữ liệu trả null, không báo 0 giả. Không có gate riêng tên tướng.', '',
      '## Đối chứng đã chạy','',
      f"Chọn {len(r['manifest'])} series theo thời gian, 4 mỗi vùng LCK/LPL/WLDS; chỉ ván đầu. "
      f"Có {methods['v5']['overall']['queries']} query, {methods['v5']['overall']['champions']} tướng target, "
      f"{len(methods['v5']['patch'])} patch: {', '.join(methods['v5']['patch'])}. "
      f"Loại {len(r['skipped_queries'])} lượt vì không suy được role của pick đã lộ bằng lịch sử trước series; xem skipped_queries trong results. "
      'Nguồn/scaling chỉ từ game cùng vùng đã kết thúc trước series; loại toàn bộ game target-series. Role hiện tại suy từ pick đã lộ bằng tần suất frozen, không dùng final role.', '',
      'Trial duy nhất đã chốt trước metrics: tổng nghịch đảo hạng trung bình khi bằng điểm của contextual score và tần suất ban theo pha; '
      'hai phần trọng số bằng nhau, không tune. Pool là union contextual + tướng bị ban ≥5 game patch. Thiếu contextual đóng góp 0, tier v5 giữ trước điểm. '
      'Baseline phase_frequency dùng cùng pool union; v5 dùng pool hiện hành. Vì vậy kết quả trial gồm cả thay pool và thay ranking, không coi đây là ablation tách riêng hai tác động.', '',
      '| Phương pháp | Recall@5 theo lượt | Macro theo tướng | Coverage | MRR@5 |',
      '|---|---:|---:|---:|---:|']
    for m,v in methods.items():
        o=v['overall'];lines.append(f"| {names[m]} | {o['recall_at_5']:.2%} | {o['macro_champion_recall5']:.2%} | {o['candidate_coverage']:.2%} | {o['mrr_at_5']:.4f} |")
    lines+=['','| Pha | Số lượt | V5 micro/macro | Trial micro/macro |','|---|---:|---:|---:|']
    for phase,v in methods['v5']['phase'].items():
        t=methods['reciprocal_rank_union']['phase'][phase]
        lines.append(f"| {phase} | {v['queries']} | {v['recall_at_5']:.2%} / {v['macro_champion_recall5']:.2%} | {t['recall_at_5']:.2%} / {t['macro_champion_recall5']:.2%} |")
    lines+=['',f"So trial với v5 theo series: `{r['paired_vs_v5']}`. Gate đã chốt:",'']
    for k,v in r['gates'].items():lines.append(f"- {k}: {'PASS' if v else 'FAIL'}.")
    assert not r['ranking_adopted']
    if not r['ranking_eligible']:
        lines+=['','**Không tích hợp ranking trial:** macro theo tướng ở pha2 giảm, không qua toàn bộ gate. '
                'Không đổi hệ số hoặc sửa gate sau kết quả; không tự chuyển thành policy chỉ pha1 từ kết quả đã xem. '
                'Giữ v5 và các guard cặp/role/Fearless; phần evidence/UI/metrics mới vẫn được tích hợp vì không đổi scoring.']
    lines+=['','## Kiểm chứng và tái lập','',
      'Chạy bằng `.venv/Scripts/python.exe` từ gốc: `reports/general_draft_20261128/evaluate.py`, `check.py`, `verify_pick_regression.py`, `make_report.py`. '
      '`protocol.json`/`selection.json` đã ghi trước ranking. `results.json` có manifest history/cutoff/IDs, builder rejections, skip và mọi nhóm metrics. '
      '`queries.jsonl` ghi target/rank/top5/pool/unavailable/tier. `check.py` độc lập tính micro/macro/MRR, temporal/legal/tier, hash DB/model và so source scoring cũ. '
      'Unit tests `test_ban_history_quality.py` kiểm tra duplicate game, pha, patch, ban-only/role unknown, exclusions, cache cutoff, micro/macro và uncovered. '
      'Test API kiểm bằng chứng độc lập và loại tướng vừa ban; case mock trace thiếu từng làm fail 1/238 test, đã sửa xử lý null. '
      'Log lần đầu giữ `unittest.log`; kết quả sau sửa trong `unittest_after_fix.log`. '
      'Browser `browser.log` bao gồm evidence mới, cặp, AP bot, draft và Rank. '
      '`pick_regression.json`/log xác minh 30 trạng thái pick frozen giữ nguyên thứ tự/score. Build TS/Vite đã PASS.', '',
      '## Giới hạn và phần chưa làm','',
      'Đây là mẫu đánh giá hồi cứu nhỏ để sàng lọc, không chứng minh chất lượng mọi champ hoặc tăng thắng. '
      'Worlds chồng với dữ liệu từng audit, không nhận là blind prospective test; kết quả các lượt/series không độc lập. '
      'Series/ban order/Hard Fearless là giả định builder chưa VOD-verified cho mọi giải; chỉ ván đầu nên không đo trực tiếp chất lượng các ván sau Fearless. '
      'Nhóm target ít mẫu chỉ mô tả, không tạo luật theo tên. Pick quality chưa có replay nhiều vùng mới; 30 frozen states chỉ là hồi quy. '
      'Chưa thay score bằng mô hình mới, chưa fit tham số, chưa nhập thêm data hoặc trộn Rank vào Pro. '
      'Cần đánh giá riêng các tướng/pick-roles có bằng chứng yếu và pha2 trên tập thời gian được chốt trước lần thử tiếp; không suy kết quả toàn dự án từ ban retrieval. '
      'Không retrain/commit/push hoặc xuất lại Word.']
    if (OUT/'validation.json').exists():
        v=json.loads((OUT/'validation.json').read_text(encoding='utf-8'))
        lines+=['','## Nghiệm thu cuối','',
          f"{v['python_tests']} unittest PASS, 2 targeted API regressions PASS với runner exit0; "
          f"{v['browser_tests']} Edge tests PASS; TS/Vite build PASS; {v['frozen_pick_states']} pick frozen giữ nguyên. "
          'Full test sau sửa có summary OK; PowerShell đánh dấu native stderr nên wrapper exit1, ghi rõ trong validation.json. '
          f"API8000 đã xác minh: {v['live_ban_evidence_candidates']} tướng evidence còn mở trên98game patch16.20; test8367 đã dừng. "
          'Mở http://127.0.0.1:8000 và tải lại để xem UI mới.']
    (OUT/'REPORT.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print('REPORT.md written')
