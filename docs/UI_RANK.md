# UI Rank — 27/11/2026

Chọn **Rank · Đối đầu** ở thanh chuyển chế độ phía trên ứng dụng. Đây là workspace tra cứu và sắp thống kê Rank trên snapshot hiện có, có thể dùng để tham khảo lựa chọn khi đã biết đối thủ cùng vị trí. Không phải mô hình xác suất thắng hoặc bộ tối ưu draft Rank.

## Cách sử dụng

1. Chọn vị trí. Khi chưa chọn tướng, bảng hiển thị tổng quan các tướng đã chơi ở role đó, gộp những đối thủ thực sự gặp trong dữ liệu.
2. Chọn **Đối thủ cùng vị trí** để xem các lựa chọn đã gặp đối thủ đó. Có thể chọn thêm **Tướng của bạn** để tra một kèo cụ thể. Chỉ chọn tướng của bạn sẽ xem các kèo đã quan sát của tướng đó.
3. Lọc máy chủ và patch; ALL chỉ gộp những nguồn đã có. Queue và ngưỡng bậc chỉ có giá trị thực trong snapshot. Hiện dữ liệu có queue420 và cohort Master+ gần trận, không tự tạo nhóm Challenger/Diamond hoặc xác nhận rank lịch sử.
4. Chọn số trận tối thiểu 1/5/10/20/50 và sắp giảm dần theo số trận, winrate cả trận hoặc GD15. Xếp GD15 chỉ dùng hàng có đủ số đo phút15 theo ngưỡng chọn.
5. Bấm tên tướng trong bảng để xem n, Wilson CI95 và trung bình/CI/số đo vàng, XP, CS ở phút10/15. Dấu dương theo góc nhìn tướng cột trái. “—” là thiếu dữ liệu; không tự điền0.
6. Xuất CSV hoặc JSON của các hàng đang hiển thị (mặc định tối đa30). JSON kèm bộ lọc, scope, số hàng đủ điều kiện/trả về và identity nguồn; không phải bản xuất toàn bộ DB. CSV có số mẫu và các cột CI của winrate/GD15.

Chuyển lại **Đấu giải · Draft** sẽ nạp phiên Pro đã lưu trong trình duyệt; các lượt draft đã được API chấp nhận vẫn được giữ. Nếu đang tự draft, rời workspace dừng vòng lặp tự động sau lượt đang xử lý. Bản này chưa lưu riêng bộ lọc Rank qua reload.

## Nguồn và cách tính

`RankWorkspace` dùng cùng provider `MatchupExplanations` đã đóng băng từ `data/database/ranked_evidence_report.db`; không gọi Riot và không đọc lịch sử Pro để tạo bảng Rank. Snapshot được xác minh có 2.029 trận và 20.290 observations. Xem [manifest](../reports/rank_snapshot_20261127/manifest.json).

Các bộ lọc áp lên observations trước khi gọi `rank_matchup_tables.aggregate`. Cách tính WR/Wilson/Student-t và giữ missing được tái sử dụng, không có composite score mới. Tổng quan role gộp từ observations gốc; không trung bình các winrate của kèo. API trả `kind=role_overview` và `opponent=null`, tách rõ với `directed_matchups`. Queue và tier_floor vẫn được giữ riêng.

Sắp xếp: metric được chọn giảm dần, rồi games giảm dần, tên tướng/đối thủ tăng dần để kết quả xác định. Đây là policy hiển thị, chưa được tối ưu hay benchmark lợi ích chiến thuật. Display threshold và evidence threshold tách riêng: chọn min_games=1 vẫn có cảnh báo n<5. Ngưỡng 5 là quy định hiển thị làm việc, không bảo đảm độ tin cậy.

## API và dữ liệu public

- `GET /api/rank/catalog`: lựa chọn thực có, thời gian nguồn, identity/hash và số trận snapshot.
- `POST /api/rank/matchups`: role, platform, patch, queue, tier_floor, champion, opponent, min_games, sort, limit, snapshot_id.
- Snapshot ID không khớp trả409; trường/bộ lọc sai trả400/422. Thiếu source trả catalog `no_data` và UI có trạng thái rõ ràng, không dựng bảng giả.
- Payload chỉ chứa thống kê tổng hợp. Không có PUUID, danh sách tài khoản hoặc Riot API key. Endpoint và bảng không thay schema/DB/model hoặc điểm Pro.
- Provider cache theo vòng đời server, bảng cache tối đa24 tổ hợp truy vấn. Thay snapshot cần khởi động lại API; UI có nút tải lại snapshot nếu identity xung đột. UI hủy request cũ khi đổi bộ lọc và không cho xuất bảng cũ khi đang nạp/lỗi.

## Chạy và kiểm chứng

```powershell
.\start_ui.ps1
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_rank_workspace.py -v
```

Minh chứng sau triển khai được lưu tại `reports/ui_rank_20261127/`: [báo cáo](../reports/ui_rank_20261127/REPORT.md), `checks.json`, log kiểm thử, ảnh desktop/mobile và export. Trạng thái chỉ được ghi PASS sau khi chạy thực tế.

## Giới hạn

Winrate là kết quả cả đội và chịu tác động người chơi/đội hình/patch; GD15 không phải cơ chế counter riêng. Hai hướng một kèo dùng chung trận, mỗi trận có10observations phụ thuộc. Snapshot ngắn và thưa nên các cực trị WR cần đọc với n/CI. Full Rank draft, Fearless cho Rank, tuyển thủ, cập nhật live tự động và model Rank riêng chưa được triển khai trong workspace này.
Trong **Sắp xếp giảm dần**, chọn **Cận dưới tỷ lệ thắng (Wilson 95%)** để so bằng đầu thấp của khoảng ở cột WR. Có thể chọn đối thủ để chỉ xét các kèo đã gặp ở cùng vị trí. Mỗi hàng vẫn cho biết số trận, số đo phút 15 và tỷ lệ thắng quan sát của cả đội.
Ảnh trong bảng và phần chi tiết dùng danh mục tướng Data Dragon cùng phiên bản với màn hình draft. Ở kèo cụ thể, ảnh bên trái là tướng đang xét và ảnh bên phải là đối thủ. Khi ảnh chưa tải được, ô ảnh hiển thị chữ đầu tên tướng. Thay đổi này chỉ ảnh hưởng cách hiển thị (NV-25).
