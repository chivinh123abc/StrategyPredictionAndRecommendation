# Thử nghiệm sáu lượt cấm đầu theo lịch sử series

## Câu hỏi

Khi dự đoán đội tuyển sẽ cấm gì, việc đếm số lần cấm theo patch, quyền chọn trước, lượt cấm và các ván đã hoàn tất trong series có cải thiện so với Auto contextual hiện tại không?

## Thiết kế

- Worlds 16.20. Dùng các tập theo thời gian và danh sách game huấn luyện từ `../ban_phase_comparison_20261128/results.json`. Lịch sử patch kết thúc trước series; trong series chỉ thêm lượt cấm của ván thật đã hoàn thành. Dữ liệu kiểm tra này từng được dùng trong dự án.
- Tất cả phương án dùng cùng pool contextual, cùng luật Fearless và loại ứng viên cần người dùng xác nhận. Cơ sở là hạng hiện tại. Thử xếp theo số lần cấm ở đúng lượt; hoặc ưu tiên trước số lần đội đó cấm ở đúng lượt; hoặc ưu tiên trước số lần đội cấm tướng trong series (mọi lượt mở màn hoặc đúng lượt F/S). Khi bằng nhau quay về lượt trên patch rồi thứ tự contextual theo định nghĩa từng phương án.
- Chọn trên 29 ván phát triển theo mức tăng nhỏ hơn giữa tỷ lệ trúng lượt và tỷ lệ trúng trung bình đều theo tướng. Đánh giá chỉ phương án đã chọn trên 58 ván muộn hơn. Lần này cho phép xếp lại toàn bộ ứng viên đủ điều kiện thay vì giới hạn trong năm gợi ý đầu.
- Báo độ phủ pool và top 5, kết quả nhóm dưới 5 mẫu và từng lượt. Mô phỏng lại sáu lượt nối tiếp để đo số tướng trùng với ván thật và độ lặp giữa các ván. Mỗi ván khởi đầu với khóa Fearless và lịch sử các ván trước **thực tế**. Đối chứng đo hành vi cấm quan sát được; lợi thế chiến thuật và tỷ lệ thắng cần đánh giá riêng.
- Tái lập từ thư mục dự án bằng `.venv/Scripts/python.exe reports/series_opening_trial/compare.py`. Kết quả từng lượt và từng ván được lưu trong `results.json` sau khi chạy.

## Kết quả

Worlds 16.20, 29 ván phát triển chọn phương án ưu tiên lượt cấm của chính đội đó ở ván trước cùng series, tiếp theo số lần cấm đúng lượt F/S trên patch, cuối cùng điểm contextual. 58 ván/22 series kiểm tra có 348 lượt và 42 tướng đích. Đúng lượt 52 → 86 (14,94% → 24,71%); trung bình đều theo tướng 8,33% → 9,38%; Top 5 47,99% → 68,10%; độ phủ pool 98,28% cho cả hai. Trong 217 lượt ít mẫu, Top 1 giảm 12,44% → 10,14%. Số tướng trùng với sáu ban thật 2,28 → 3,84. Số tướng cấm lặp ở 28 cặp ván 2,86 → 3,57, thực tế 3,75. Đúng lượt tăng ở 17 series, hòa 3, giảm 2. Thử nghiệm ngoại tuyến, giới hạn một giải/patch, tập kiểm tra đã dùng cho các thử nghiệm trước, chưa đo lợi thế thắng.

| Lượt | Hiện tại, đúng lượt | Thử nghiệm, đúng lượt |
|---|---:|---:|
|1|8.62%|24.14%|
|2|18.97%|31.03%|
|3|12.07%|25.86%|
|4|17.24%|27.59%|
|5|8.62%|18.97%|
|6|24.14%|20.69%|
