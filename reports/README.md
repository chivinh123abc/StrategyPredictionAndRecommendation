# Báo cáo dự án

## Tài liệu để nộp và trình bày

| Tài liệu | Dùng khi |
|---|---|
| [Báo cáo cuối kỳ (Word)](final_report/BAO_CAO_CUOI_KY_PTIT.docx) · [bản Markdown](final_report/BAO_CAO_CUOI_KY.md) | Trình bày quy trình khoa học dữ liệu, mô hình và kết quả đã chốt ở mốc viết báo cáo. |
| [Đánh giá Pro Draft hiện tại](pro_draft_overall/REPORT.md) | Trình bày độ chính xác của cấu hình +25%, độ phủ, kết quả theo vị trí và giới hạn trên LCK, Worlds. |
| [Các hình dùng trong báo cáo](figures/README.md) | Tìm biểu đồ, chú thích và nguồn số liệu. |
| [Sổ kiến thức theo chương](../docs/TONG_HOP_KIEN_THUC_VA_MO_RONG_BAO_CAO.md) | Tra phần kiến thức đã áp dụng, mã nguồn và cách kiểm chứng. |

## Minh chứng cho các quyết định trong bản demo

- **Phương án lượt pick kế tiếp cho mọi vị trí.** [Đối chứng 616 lượt tại LCK và Worlds](pick_continuation/REPORT.md).

- **Sáu lượt cấm đầu theo series.** [So sánh trên 348 lượt cấm ở Worlds](series_opening_trial/REPORT.md).
- **Phối hợp đội hình và cặp chung đường.** [Đối chứng nền cùng mùa](season_pair_trial/all/metrics.json) và [kết quả theo lượt ở ba mức 0%, +25%, +50%](lane_partner_weight/all/plus50/three_weights.csv).
- **Dữ liệu Rank.** [Phạm vi và độ phủ của bộ dữ liệu dùng viết báo cáo](rank_snapshot_20261127/ANALYSIS.md).
- **Học máy.** [Kết quả đánh giá mô hình](../src/06_machine_learning/evaluation_report.md) và [đánh giá gợi ý theo độ tương đồng](content_based_evaluation.md).

## Tra cứu trận

Các bảng [Corki + Leona](corki_leona_2025_2026.csv) và [Corki + Nami](corki_nami_2025_2026.csv) chứa danh sách ván năm 2025–2026, gồm đội tuyển, cặp bot đối thủ và kết quả.

## Lịch sử phát triển

[Kho lưu trữ](archive/README.md) chứa các ảnh UI cũ, phiên BO5 minh họa và kết quả chẩn đoán đã được thay thế. Một số thư mục mang ngày chạy vẫn nằm ở vị trí cũ vì script đánh giá hoặc báo cáo cuối kỳ dùng dữ liệu bên trong. Ví dụ, các phép replay Worlds đọc danh sách ván và mốc chia thời gian trong [bộ đối chứng theo pha](ban_phase_comparison_20261128/results.json).

- 07/12/2026 · Đã triển khai điểm hiện diện theo vai trò cho phiên web mới, sửa bố cục thẻ gợi ý và hiển thị mẫu ghép theo đồng đội. Đối chứng theo lượt và theo tướng có trong [báo cáo Fearless](../reports/fearless_role_meta/REPORT.md).

- Pro Draft đã hỗ trợ chọn mốc trước từng ván đến giây, tương thích phiên cũ dùng ngày UTC. Bộ phát lại cập nhật dữ liệu sau mỗi ván đủ điều kiện. [Đối chứng theo thời gian](../reports/rolling_worlds/REPORT.md).
- Đã triển khai tần suất pick theo vị trí và đồng đội cho phiên Pro mới; đánh giá trên 1.834 lượt. [Đối chứng pick phổ biến](../reports/common_pick/REPORT.md).

### 07/12/2026 · Hồ sơ đội trong Pro Draft

Đối chứng mức cá nhân hóa, 1.274 lượt cấm và 1.229 lượt chọn trên mẫu ALL. [Kết quả và giới hạn](team_profile/REPORT.md).
