# Mức cá nhân hóa trong Pro Draft

Ngày 07/12/2026. Web dùng cấu hình mới khi tạo phiên. Phiên cũ thiếu trường cấu hình tiếp tục dùng hệ số cũ.

Hệ số thông thạo tuyển thủ giảm từ 0,50 xuống 0,375 và hệ số hồ sơ tướng của tuyển thủ từ 0,10 xuống 0,075. Với mỗi ứng viên cấm, lấy số lần chính đội đang cấm đã cấm tướng ở cùng số lượt và cùng quyền chọn trước/sau, khi gặp các đối thủ khác. Mỗi ván đóng góp một lần theo trọng số thời gian hiện có. Điểm cộng bằng 10% khoảng cách điểm ngữ cảnh cao nhất và thấp nhất nhân tỷ trọng có làm trơn (mẫu số cộng 10). Không có quan sát thì điểm cộng bằng 0. Các trận đối đầu trực tiếp vẫn góp vào thống kê meta chung.

## Kiểm chứng

Chạy `.venv/Scripts/python.exe reports/team_profile/evaluate.py`. Dùng 129 ván từ mẫu ALL của đối chứng common_pick, thuộc EWC, LCK, LCP, LPL, MSI, WLDS. Cắt dữ liệu trước mỗi ván. Mô phỏng dừng nếu không thể gán vai trò cho lượt chọn thật. Đối chứng khớp hạng pick đã công bố ở 1.229 lượt. Có 1.139/1.229 lượt mà tướng được chọn thực tế nằm trong tập ứng viên.

| Hành động | Số lượt / tướng | Top 1 cũ → mới | Top 5 cũ → mới | Top 5 trung bình đều theo tướng |
|---|---:|---:|---:|---:|
| Cấm | 1.274 / 101 | 196 → 198 | 614 → 612 | 32,90% → 33,11% |
| Chọn | 1.229 / 111 | 267 → 269 | 680 → 676 | 37,36% → 37,06% |
| Chọn phổ biến | 612 / 52 | 187 → 189 | 459 → 458 | 75,20% → 74,97% |

Nhóm dưới 5 mẫu có Top 5 cấm 51 → 49 trên 186 lượt và Top 5 chọn 8 → 8 trên 75 lượt. LCK có Top 5 cấm 172 → 174 và Top 5 chọn 176 → 170. WLDS có Top 5 cấm 31 → 31 và Top 5 chọn 30 → 30. Xem [toàn bộ phân tầng theo lượt, pha, vai trò, giải và patch](results.json) và [từng dự đoán](replay.csv). Mức thay đổi nhỏ. Đối chứng đo độ trùng với hành động thật trên mẫu lịch sử, chưa chứng minh lợi thế thắng. Hai thay đổi được đo cùng nhau nên chưa tách được tác động riêng.

Ví dụ ở snapshot ALL ngày 07/12/2026 có 13 ván T1 và 15 ván Gen.G, không có ván hai đội gặp nhau. Với quyền chọn trước, T1 cấm đầu Renata Glasc 4/8 ván và Gen.G cấm đầu Nocturne 3/10 ván. Với quyền chọn sau, T1 cấm đầu Cassiopeia 5/5 và Gen.G cấm đầu Nocturne 3/5. Các mẫu này mô tả xu hướng gần đây trong kho.
