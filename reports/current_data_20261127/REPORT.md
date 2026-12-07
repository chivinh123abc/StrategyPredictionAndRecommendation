# Hoàn thiện trên dữ liệu hiện có — 27/11/2026

Theo yêu cầu người dùng, sử dụng kho hiện có thay vì đợi 10.000 trận. Đã hoàn thiện nguồn bằng chứng và các lỗi ảnh hưởng độ đúng; giữ nguyên model/điểm Pro và phạm vi legacy/contextual. Không thu thêm trận hoặc commit/push.

## Kết quả dữ liệu thực

Snapshot riêng gồm **2.029 trận / 20.290 observations**, patch dataset 16.23, diễn ra 23–25/11: KR 640, NA1 605, EUW1 564, VN2 220. Có **8.294 cặp có hướng pooled**; **940/256/60/2** cặp đạt **n>=5/10/20/50**. Bảng tách máy chủ/patch có 12.464 cặp có hướng, 490 cặp n>=5; không trộn số pooled với số phân tầng.

Cặp n>=5 bao phủ 42,91% observations; theo Top/Jungle/Mid/Bot/Support: 32,08%/39,53%/29,57%/56,83%/56,53%. Trung vị n mỗi cặp bằng 1; trung vị Wilson width ở n>=5 bằng 55,74 điểm phần trăm. Đây là cơ sở mô tả thiếu mẫu, không phải bảo đảm counter.

![Độ phủ Rank](../rank_snapshot_20261127/coverage.png)

Minh chứng: [phân tích snapshot](../rank_snapshot_20261127/ANALYSIS.md), [coverage](../rank_snapshot_20261127/coverage_summary.json), [manifest](../rank_snapshot_20261127/manifest.json). DB private snapshot `data/database/ranked_evidence_report.db` gitignored; public CSV không có PUUID. Nguồn live và DB canonical được giữ nguyên. Mốc báo cáo975trận trước đây được thay bằng snapshot này trong bản cuối kỳ; report review ban đầu vẫn giữ đúng trạng thái trước sửa.

## Đã sửa và giới hạn còn lại

| Phát hiện review | Kết quả hiện hành |
|---|---|
| R1: explain bỏ qua snapshot | Shared `validated_session` trước view/action/swap/explain; regression ID/config/source thay đổi. |
| R2: kết luận thống kê cố định | Theo dấu hiệu số và dữ liệu, không gán FF15/kỷ luật hoặc tương đương từ p lớn. |
| R3: ngưỡng tổng trận | SQL4 gold_n>=15; gold_n/cs_n riêng, benchmark theo lượt chơi đo được. |
| R4: đơn vị SQL5 | Blue cố định, 2.431 trận Pro/1.009 Rank; không đếm đôi dòng đội. |
| R5: mốc Rank lệch | Snapshot/public manifest riêng làm mốc nộp. Output live2.023 cũ không ghi đè và không còn được trích làm snapshot hiện hành. |
| R6: mô tả Wilson | Markdown/Word sửa display-only trong lane-review; giữ nguyên ranking. |
| R7: nhóm rỗng crash | Trả unavailable/degenerate có lý do; extreme-lead CLI chạy không crash. |
| R8: thiếu identity Rank | Hash nội dung normalized Rank/catalog cùng identity Pro; export kèm explanation_sources. |

Cảnh báo pair tier không luôn chặn auto và hai phía cùng tên My Team vẫn là giới hạn cũ, chưa sửa policy. Chưa thêm Rank vào model/score, chưa chứng minh tăng Recall/winrate, chưa có fresh final tactical test. Hai nhánh Rank1.009 và2.029 không được cộng thành một số trận độc lập.

## Kiểm chứng đã thực thi

- **196/196 unittest PASS**, lần cuối 187,262 giây: [python_tests.log](python_tests.log).
- **TS/Vite build PASS**; **5/5 Edge workflows PASS** sau sửa tối ưu nạp dữ liệu: [browser log](../project_review_20261127/post_fix_browser_final.log), [ảnh desktop](browser/desktop.png), [export](browser/export.json). Có kiểm tra export chứa hash và số trận Rank, thao tác draft/swap/undo/Fearless/phiên lệch.
- Lượt browser trước tối ưu thất bại 1/5 do nạp Rank lần đầu vượt 30 giây. Đã chuyển parser thời gian từ khoảng 40.000 lượt scalar sang xử lý cột; chạy lại trên server mới 5/5 PASS. Hash Rank normalized giữ nguyên `178eb856...`; lần đo nạp provider 1,672 giây, không phải benchmark toàn bộ độ trễ API.
- Hai model khớp fingerprint/test manifest/metrics; DB canonical và hai model không bị sửa, SHA-256 trong [validation.json](validation.json).
- Hash public snapshot và DB private PASS; runtime nhận đủ 2.029 trận, không có trận bị loại do unknown catalog.
- SQL4/5 đã xuất lại; Snowball xuất CSV phân tầng và ba kiểm định chính. [SQL log](../project_review_20261127/post_fix_sql.log), [Snowball log](../project_review_20261127/post_fix_snowball.log), [nhóm rỗng CLI](empty_cohort_cli.log).
- [Báo cáo Word](../final_report/BAO_CAO_CUOI_KY_PTIT.docx) và [Markdown](../final_report/BAO_CAO_CUOI_KY.md) đã cập nhật. Đọc lại DOCX xác nhận 14 hình và các mốc mới; kiểm 39 link, không có link thiếu: [document_checks.json](document_checks.json).

Kết quả model giữ nguyên: Draft Accuracy0.5517 so với prior0.5650 (log loss tốt hơn nhẹ); Snowball Accuracy0.6718. Content-based Recall@5 cũ0.2990 thấp hơn popularity0.4652, không đổi thành tuyên bố cải thiện do2.029trận.

## Dùng để báo cáo/demo

Chạy `start_ui.ps1`, tạo phiên mới; phiên cũ có thể409 do identity bổ sung Rank/catalog. UI hiển thị số trận toàn snapshot, bảng từng kèo vẫn áp cutoff và số đo thực. Để bảo vệ, trình bày luồng dữ liệu → độ phủ/bất định → gợi ý có giải thích → giới hạn, kèm baseline. Không cần chạy collector hoặc retrain trước demo.

Tài liệu vận hành và tái lập: [hướng dẫn hiện hành](../../docs/HOAN_THIEN_TREN_DU_LIEU_HIEN_CO.md). Script kiểm chứng `verify_current_data.py` không gọi mạng/train; mỗi lần chạy lại kiểm tra Python/build và đặt browser pending cho tới khi browser được kiểm chứng riêng. Snapshot builder từ chối ghi đè đích đã có.
