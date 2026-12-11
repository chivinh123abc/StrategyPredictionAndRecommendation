# Trọng số mùa cho lượt chọn Pro

Đối chứng trên ván 1 của LCK và Worlds 2026 theo cùng giao thức phát lại của `reports/pick_continuation/evaluate.py`. Chạy bằng `.venv/Scripts/python.exe reports/pick_continuation/evaluate.py --season-weighting`. Dùng LCK để chọn giữa hai hệ số theo Top 5 trung bình đều theo tướng, khi bằng nhau xét Top 5 theo lượt. Xem Worlds như phần kiểm tra muộn hơn. Các ván này từng dùng để phát triển dự án.

Mỗi nhóm gồm các đội hình đủ năm vai trò trong kho CSV. Thời điểm bắt đầu ván phải trước cửa sổ 60 ngày gần đây. Nhóm tuổi mùa 0, 1, 2 và từ 3 trở lên nhận trọng số tương đối 1, d, d², d³. Thử d = 0,50 và 0,75. Gộp tất cả ván nhóm cũ trước khi chuẩn hóa tần suất, nên tổng tỷ trọng nhóm cũ bị giới hạn. Khi thiếu nhóm, chuẩn hóa lại các nhóm có dữ liệu. Phần trong cửa sổ 60 ngày vẫn dùng chu kỳ bán rã 21 ngày.

Các nhóm cung cấp tần suất chọn theo vị trí để bổ sung thành phần hiện diện gần đây với sức nặng tương đương 10 ván, cùng tần suất ghép đúng hai vai trò để so với kỳ vọng độc lập. Tỷ trọng nêu trên chỉ phân bổ phần lịch sử. Không diễn giải số đếm quy đổi là số ván thực. Dữ liệu các năm xa chỉ làm nguồn tham chiếu khi có đội hình xác định được vai trò. Các tướng ngoài pool hiện hành vẫn được tính là trượt khi đánh giá.

Đầu ra gồm replay.csv theo lượt và results.json phân theo tướng đích ít mẫu, patch, giải, phe, pha, vị trí và số thứ tự lượt. Chỉ số đo độ khớp với lựa chọn đã chơi.

Chọn d=0,75 bằng macro Top 5 LCK (40,51% so với 40,24% cho d=0,50 và 38,87% nền). Trên Worlds muộn hơn, Top 1 tăng 85 lên 87/325, Top 5 tăng 174 lên 180/325. Tổng 616 lượt: Top 1 tăng 151 lên 152, Top 5 tăng 326 lên 339, macro Top 5 tăng 37,04% lên 39,76%. LCK Top 1 giảm 66 xuống 65. Nhóm ít mẫu giữ 1/18 ở Top 5. Web Pro bật weighted_seasons cho lượt pick của phiên mới. Phiên cũ dùng cấu hình đã lưu.
