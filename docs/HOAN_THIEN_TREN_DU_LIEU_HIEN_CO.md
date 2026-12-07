# Hoàn thiện trên dữ liệu hiện có — 27/11/2026

Theo yêu cầu người dùng, dùng kho hiện có thay vì chờ 10.000 trận. Bản này giữ legacy/contextual, không thêm model hoặc thay điểm Pro.

## Mốc dữ liệu dùng báo cáo

- DB chính: 3.000 trận Pro và 1.009 trận Rank cho kiểm định/Snowball hiện có, không thay đổi.
- DB thu Rank: `data/database/ranked_evidence.db`, 2.029 trận accepted tại lúc chụp.
- DB snapshot riêng: `data/database/ranked_evidence_report.db`; runtime giải thích mặc định dùng bản này. DB chứa định danh người chơi nên được gitignore như DB nguồn.
- Public snapshot: [manifest](../reports/rank_snapshot_20261127/manifest.json), [phân tích](../reports/rank_snapshot_20261127/ANALYSIS.md), CSV và hình tại `reports/rank_snapshot_20261127/`. CSV observations không chứa PUUID.
- Script `src/01_data_pipeline/freeze_rank_evidence.py` dùng SQLite backup và exporter hiện có. Đích DB/output phải chưa tồn tại để tránh ghi đè mốc báo cáo. Tạo mốc khác bằng `--backup` và `--output` mới; không xóa snapshot cũ để chạy lại.

## Đã sử dụng thêm được gì từ 2.029 trận?

Có 20.290 dòng, 8.294 cặp có hướng gộp máy chủ; 940/256/60/2 cặp đạt n>=5/10/20/50. Cặp n>=5 bao phủ 42.91% observations. Đây là thống kê thực từ snapshot, không phải mục tiêu thu dữ liệu. Mỗi trận góp hai hướng cùng role, nên không cộng số hướng thành số mẫu độc lập.

Snapshot chỉ có patch dataset 16.23, diễn ra từ 23–25/11: KR 640, NA1 605, EUW1 564, VN2 220. Không đủ để nhận độ ổn định qua patch hoặc đại diện toàn bộ người chơi Rank. Master+ là bằng chứng snapshot gần trận, không phải xác minh lịch sử rank tại lúc thi đấu. Trung vị Wilson width nhóm n>=5 còn 55.74 điểm phần trăm; n=5 là ngưỡng hiển thị làm việc.

## Các sửa đổi đi cùng

1. `validated_session` pin cutoff và kiểm tra nguồn/identity trước view/action/swap/explain. Hash Rank/catalog được gắn vào identity cùng nguồn Pro. Cache Rank thống nhất trong vòng đời server; collector không ghi snapshot.
2. `read_rank_snapshot` chuyển thời gian theo cột, vẫn dùng max(qualification availability, ingestion availability), rồi áp cutoff cũ. UI hiển thị số trận của toàn snapshot; bảng từng kèo vẫn lọc theo ngày yêu cầu. Export phiên kèm `explanation_sources` để nhận biết dữ liệu giải thích.
3. Snowball: kết luận theo chiều dữ liệu; không gán nguyên nhân, không suy tương đương từ p lớn. Nhóm rỗng, ít mẫu, phương sai suy biến hoặc thiếu điều kiện Z trả trạng thái rõ ràng, không tạo p giả. Thêm CSV ba kiểm định chính, giữ CSV phân tầng.
4. SQL4 dùng >=15 số đo vàng, xuất tổng trận/gold_n/cs_n. Benchmark theo lượt chơi đo được. SQL5 cố định Blue một dòng/trận ở cả hai nguồn (2.431 Pro/1.009 Rank), không dùng 4.862 dòng đội như trận độc lập.
5. Báo cáo Markdown/Word mô tả Wilson đúng là display-only trong lane review; thống kê snapshot mới có bảng độ phủ và hình. Kết quả model/content-based cũ giữ nguyên mốc và giới hạn.

## Chạy và kiểm chứng

```powershell
.\start_ui.ps1
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe src/03_database_sql/execute_queries.py --export
.\.venv\Scripts\python.exe src/04_hypothesis_testing/test_snowball_effect.py
.\.venv\Scripts\python.exe reports/current_data_20261127/verify_current_data.py
```

Kiểm tra snapshot/model và trạng thái browser tại [validation.json](../reports/current_data_20261127/validation.json). Runner kiểm chứng chỉ ghi vào thư mục kết quả của đợt này; browser có log riêng. Word được tạo bằng `scratch/build_final_report_docx.py` trên máy dự án (script scratch không thuộc gói source theo gitignore).

Sau khi khởi động lại API với phiên bản này, phiên cũ có thể trả 409 vì identity đã bổ sung nguồn giải thích. Có thể xuất inputs cũ và tạo phiên mới; không hứa tái tạo code engine lịch sử chỉ từ hash. Không chạy collector để mở demo. Nếu mang sang máy khác, cần mang DB riêng và đối chiếu manifest; public CSV đã bỏ PUUID không thay thế toàn bộ DB private.

## Phạm vi kết luận

Đã làm bộ dữ liệu đang có thành mốc phân tích và demo truy vết được. Chưa biến Rank thành feature cho model Pro, chưa cải thiện Recall@5/winrate bằng dữ liệu Rank, chưa có fresh final tactical test. Draft accuracy/content-based vẫn thấp hơn baseline đã báo cáo. Cảnh báo giữ cặp có thể hạ tier mà không luôn chặn auto; hai phía cùng tên My Team vẫn bị từ chối. Không mở rộng hai chính sách đó trong đợt này.
