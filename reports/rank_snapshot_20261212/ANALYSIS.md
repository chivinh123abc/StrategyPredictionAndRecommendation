# Phân tích trên kho Rank hiện có — snapshot 12/12/2026

4,455 trận, 44,550 dòng quan sát; 12,760 cặp có hướng gộp patch/server.
Số cặp đạt n>=5/10/20/50: 2448/920/242/46.
Tỷ lệ observations nằm trong cặp n>=5: 61.74%.
Trung vị độ rộng Wilson CI95 ở cặp n>=5: 0.533 (thang 0–1).

![Độ phủ dữ liệu](coverage.png)

Đủ để báo cáo thống kê, độ phủ và độ bất định của dữ liệu đã thu. Không đủ để gọi mọi kèo là counter.
Hai hướng của một kèo dùng cùng các trận; không cộng chúng thành hai mẫu độc lập. Số liệu pooled gộp patch/server phải đọc cùng bảng phân tầng.
Master+ là snapshot gần trận, chưa xác minh chính xác rank tại lúc thi đấu. Người chơi lặp và selection bias vẫn tồn tại.
Rank dùng để giải thích riêng; chưa đổi điểm Pro, chưa retrain hoặc chứng minh tăng thắng. Đây không phải fresh tactical test.

Snapshot DB riêng được giữ ở data/database (gitignored); public CSV không có PUUID. manifest.json định danh file và dữ liệu.
Không thu thêm dữ liệu. Dùng script freeze_rank_evidence.py với đích mới để tạo mốc tiếp theo; không ghi đè mốc này.
