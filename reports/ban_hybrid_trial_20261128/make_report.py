"""Render recorded metrics without changing the selection or rankings."""
import json
from pathlib import Path

OUT=Path(__file__).resolve().parent
if __name__=='__main__':
    r=json.loads((OUT/'results.json').read_text(encoding='utf-8'))
    s=json.loads((OUT/'selection.json').read_text(encoding='utf-8'))
    lines=['# Thử hybrid ban pha đầu — 28/11/2026','',
        '## Thiết kế và phạm vi','',
        '522 lượt ban pha đầu / 87 ván / 43 series Worlds 2026 patch 16.20; lịch sử chỉ gồm trận đã kết thúc trước series cần dự đoán. '
        'Dùng lại split 174 lượt development và 348 lượt confirmation của đối chứng trước. Đây là đánh giá hồi cứu: kết quả baseline trên confirmation đã được xem trước, không phải blind prospective test.', '',
        'Policy tự thiết kế: prior = (1−a) × tần suất ban tổng + a × tần suất ban pha1; '
        'điểm hợp nhất = (1−b) × percentile prior + b × percentile contextual. '
        'Percentile lấy hạng trung bình khi bằng điểm, ứng viên thiếu contextual dùng mức trung lập 0,5. '
        'Giữ evidence tier v5 trước điểm. Nhánh mở pool thêm tướng có ít nhất 5 ván bị ban trong lịch sử patch, loại tướng không khả dụng; '
        'không tạo giả pick WR hoặc pool loss. Không có luật riêng cho tên tướng.', '',
        'Grid 12 cấu hình: a ∈ {0; 0,5; 1}, b ∈ {0; 0,25}, mở pool ∈ {không; có}. '
        'Chọn bằng Recall@5, rồi MRR@5, Recall@1 trên development; tie ưu tiên b nhỏ, không mở pool, a nhỏ. '
        '`selection.json` được ghi và đóng băng trước khi tính confirmation. Không sửa hệ số sau khi xem confirmation.', '',
        'Cấu hình chọn: `'+json.dumps(r['selected_config'])+'`.', '',
        '## Kết quả','',
        '| Phương pháp | Development R@5 | Confirmation R@1 | R@3 | R@5 | MRR@5 |',
        '|---|---:|---:|---:|---:|---:|']
    names={'v5':'Contextual v5','total_ban_frequency':'Tần suất ban tổng','phase1_ban_frequency':'Tần suất ban pha1','hybrid':'Hybrid được chọn'}
    for method,name in names.items():
        d=r['summary']['validation'][method];t=r['summary']['test'][method]
        lines.append(f"| {name} | {d['recall_at_5']:.2%} | {t['recall_at_1']:.2%} | {t['recall_at_3']:.2%} | {t['recall_at_5']:.2%} | {t['mrr_at_5']:.4f} |")
    lines+=['','### Tách ảnh hưởng mở pool (chỉ dùng development)','']
    for expand in [False,True]:
        subset=[t for t in s['development_grid'] if t['config']['expand_pool']==expand]
        best=max(subset,key=lambda t:(t['development']['recall_at_5'],t['development']['mrr_at_5'],t['development']['recall_at_1']))
        lines.append(f"- Mở pool={expand}: cấu hình tốt nhất trên development `{best['config']}`, R@5={best['development']['recall_at_5']:.2%}, coverage={best['development']['candidate_coverage']:.2%}.")
    lines+=['','### Nhóm kiểm tra trên confirmation','',
            '| Ban thứ mấy của đội | v5 R@5 | Hybrid R@5 |','|---|---:|---:|']
    for slot,m in r['test_by_ban_number'].items():lines.append(f"| {slot} | {m['v5']['recall_at_5']:.2%} | {m['hybrid']['recall_at_5']:.2%} |")
    lines+=['',f"Akali: {r['test_akali_queries']} lượt; số lần vào top5 theo phương pháp: `{r['test_akali_hits']}`. Đây là nhóm chẩn đoán nhỏ, không phải căn cứ tạo luật riêng tên tướng.",
            '',f"So hybrid với baseline pha1 theo từng series: `{r['paired_vs_phase_baseline']}`.",'',
            '## Quyết định theo protocol','']
    for name,value in r['adoption_gates'].items():lines.append(f"- {name}: {'PASS' if value else 'FAIL'}.")
    if not r['eligible_for_production_regression']:
        lines+=['','**Không áp dụng prototype vào sản phẩm:** chưa qua toàn bộ tiêu chí đã chốt. Giữ v5; không đổi pick/pha2, UI/API, DB hoặc models. Không tiếp tục chỉnh hệ số để khớp confirmation. Hồi quy sản phẩm mới không cần chạy vì không tích hợp code sản phẩm.']
    else:lines+=['','Đã qua gate đánh giá; cần hoàn tất hồi quy pick/pha2 và kiểm tra tích hợp trước khi áp dụng.']
    lines+=['','## Minh chứng và tái lập','',
        'Chạy từ gốc dự án bằng `.venv/Scripts/python.exe`: `collect.py`, `evaluate_hybrid.py`, `check.py`, `make_report.py` trong thư mục báo cáo này. '
        'Lần replay đầu bị ngắt trước khi có output cuối; lần chạy lại lưu `collect.log`. '
        'Instrumentation chỉ thay hàm trong tiến trình evaluator và trả nguyên rows v5; kết quả ba baseline được assert giống bản đối chứng trước.', '',
        'Output: `protocol.json`, `features.jsonl`, `selection.json`, `results.json`, `predictions.jsonl`, `ranks.csv`, `checks.json`; '
        '`replay/` lưu baseline và manifest thời gian; `baseline_sources/` lưu mã sản phẩm trước thử. '
        'Kiểm tra độc lập tính lại Recall/MRR, pool hợp lệ, thời gian và hash source/DB/models. '
        'Kiểm tra đơn giản của policy đã chạy: ties, contextual thiếu, bật/tắt pool, tier không bị vượt qua.', '',
        '## Giới hạn','',
        'Chỉ đo khả năng đưa lượt ban đã quan sát vào top k; không chứng minh ban đó tốt nhất hay tăng tỷ lệ thắng. '
        'Chỉ một giải/một patch, dữ liệu nhỏ và không độc lập giữa lượt/series. Ban order và nhóm series theo dữ liệu lưu, chưa đối chiếu VOD. '
        'Giữ giả định Hard Fearless của builder. Chưa đánh giá chiến thuật pha2 hoặc tín hiệu người chơi theo ban-slot. '
        'Không train model, nạp thêm dữ liệu, restart API, commit/push hoặc xuất lại Word.']
    (OUT/'REPORT.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print('REPORT.md written')
