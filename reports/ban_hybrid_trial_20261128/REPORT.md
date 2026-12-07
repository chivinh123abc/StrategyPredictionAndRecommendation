# Thử hybrid ban pha đầu — 28/11/2026

**Cập nhật 29/11.** Đây là giao thức lịch sử. Chạy `evaluate_hybrid.py` mặc định sẽ đọc lại dự đoán và dùng điều kiện toàn tướng. Cờ `--reproduce-archived-protocol` dành cho việc tái lập ở đúng phiên bản nguồn/DB gốc. [Đối chứng chung](../champion_scope/REPORT.md).

## Thiết kế và phạm vi

522 lượt ban pha đầu / 87 ván / 43 series Worlds 2026 patch 16.20; lịch sử chỉ gồm trận đã kết thúc trước series cần dự đoán. Dùng lại split 174 lượt development và 348 lượt confirmation của đối chứng trước. Đây là đánh giá hồi cứu: kết quả baseline trên confirmation đã được xem trước, không phải blind prospective test.

Policy tự thiết kế: prior = (1−a) × tần suất ban tổng + a × tần suất ban pha1; điểm hợp nhất = (1−b) × percentile prior + b × percentile contextual. Percentile lấy hạng trung bình khi bằng điểm, ứng viên thiếu contextual dùng mức trung lập 0,5. Giữ evidence tier v5 trước điểm. Nhánh mở pool thêm tướng có ít nhất 5 ván bị ban trong lịch sử patch, loại tướng không khả dụng; không tạo giả pick WR hoặc pool loss. Không có luật riêng cho tên tướng.

Grid 12 cấu hình: a ∈ {0; 0,5; 1}, b ∈ {0; 0,25}, mở pool ∈ {không; có}. Chọn bằng Recall@5, rồi MRR@5, Recall@1 trên development; tie ưu tiên b nhỏ, không mở pool, a nhỏ. `selection.json` được ghi và đóng băng trước khi tính confirmation. Không sửa hệ số sau khi xem confirmation.

Cấu hình chọn: `{"phase_weight": 1.0, "context_weight": 0.25, "expand_pool": true}`.

## Kết quả

| Phương pháp | Development R@5 | Confirmation R@1 | R@3 | R@5 | MRR@5 |
|---|---:|---:|---:|---:|---:|
| Contextual v5 | 37.93% | 14.94% | 36.49% | 47.99% | 0.2662 |
| Tần suất ban tổng | 34.48% | 19.83% | 45.98% | 59.77% | 0.3346 |
| Tần suất ban pha1 | 37.36% | 21.26% | 48.85% | 63.22% | 0.3615 |
| Hybrid được chọn | 43.68% | 20.40% | 49.43% | 61.49% | 0.3579 |

### Tách ảnh hưởng mở pool (chỉ dùng development)

- Mở pool=False: cấu hình tốt nhất trên development `{'phase_weight': 0.5, 'context_weight': 0.25, 'expand_pool': False}`, R@5=39.66%, coverage=70.69%.
- Mở pool=True: cấu hình tốt nhất trên development `{'phase_weight': 1.0, 'context_weight': 0.25, 'expand_pool': True}`, R@5=43.68%, coverage=86.21%.

### Nhóm kiểm tra trên confirmation

| Ban thứ mấy của đội | v5 R@5 | Hybrid R@5 |
|---|---:|---:|
| 1 | 44.83% | 62.93% |
| 2 | 54.31% | 66.38% |
| 3 | 44.83% | 55.17% |

Akali: 9 lượt; số lần vào top5 theo phương pháp: `{'v5': 3, 'total_ban_frequency': 6, 'phase1_ban_frequency': 1, 'hybrid': 5}`. Đây là nhóm chẩn đoán nhỏ, không phải căn cứ tạo luật riêng tên tướng.

So hybrid với baseline pha1 theo từng series: `{'wins': 9, 'ties': 2, 'losses': 11}`.

## Quyết định theo protocol

- development_recall5_at_least_v5: PASS.
- confirmation_gain_over_best_original_at_least_2pp: FAIL.
- confirmation_recall1_and_3_at_least_v5: PASS.
- each_ban_number_recall5_at_least_v5: PASS.
- akali_hits_at_least_v5: PASS.
- paired_series_wins_at_least_losses: FAIL.

**Không áp dụng prototype vào sản phẩm:** chưa qua toàn bộ tiêu chí đã chốt. Giữ v5; không đổi pick/pha2, UI/API, DB hoặc models. Không tiếp tục chỉnh hệ số để khớp confirmation. Hồi quy sản phẩm mới không cần chạy vì không tích hợp code sản phẩm.

## Minh chứng và tái lập

Chạy từ gốc dự án bằng `.venv/Scripts/python.exe`: `collect.py`, `evaluate_hybrid.py`, `check.py`, `make_report.py` trong thư mục báo cáo này. Lần replay đầu bị ngắt trước khi có output cuối; lần chạy lại lưu `collect.log`. Instrumentation chỉ thay hàm trong tiến trình evaluator và trả nguyên rows v5; kết quả ba baseline được assert giống bản đối chứng trước.

Output: `protocol.json`, `features.jsonl`, `selection.json`, `results.json`, `predictions.jsonl`, `ranks.csv`, `checks.json`; `replay/` lưu baseline và manifest thời gian; `baseline_sources/` lưu mã sản phẩm trước thử. Kiểm tra độc lập tính lại Recall/MRR, pool hợp lệ, thời gian và hash source/DB/models. Kiểm tra đơn giản của policy đã chạy: ties, contextual thiếu, bật/tắt pool, tier không bị vượt qua.

## Giới hạn

Chỉ đo khả năng đưa lượt ban đã quan sát vào top k; không chứng minh ban đó tốt nhất hay tăng tỷ lệ thắng. Chỉ một giải/một patch, dữ liệu nhỏ và không độc lập giữa lượt/series. Ban order và nhóm series theo dữ liệu lưu, chưa đối chiếu VOD. Giữ giả định Hard Fearless của builder. Chưa đánh giá chiến thuật pha2 hoặc tín hiệu người chơi theo ban-slot. Không train model, nạp thêm dữ liệu, restart API, commit/push hoặc xuất lại Word.
