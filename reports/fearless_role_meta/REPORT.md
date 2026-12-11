# Dự báo draft và khóa Fearless

## Câu hỏi và dữ liệu

Đo khả năng đặt tướng đội tuyển thực sự chọn hoặc cấm vào Top 5 trước mỗi lượt. Đích dự báo là tên tướng. Vai trò cuối ván chỉ dùng để phân nhóm kết quả. Khi phát lại, vị trí của một tướng vừa chọn được gán theo tần suất ở các vị trí còn trống trong tập lịch sử. Dừng ván nếu không thể gán. Điểm này hạn chế độ phủ ở những lượt cuối.

Dùng SQLite đã làm sạch, CSV Oracle’s Elixir theo mùa cho thành phần lịch sử và bộ dựng trạng thái Fearless hiện có. Ghép loạt theo giải, mùa, split, hai đội và số ván liên tiếp trong 24 giờ. Mỗi lượt chỉ nhìn thấy tướng đã dùng ở ván trước và các hành động đã xảy ra trong ván. Loạt thiếu tiền tố hoặc có hành động không hợp lệ bị loại. Báo cáo dùng nhãn WLDS của nguồn, gồm cả 12 ván patch 16.17 và 98 ván patch 16.20 ở thử nghiệm trước giải.

* **Đã có mẫu trên patch**. Dùng hai patch cuối trong kho của mỗi giải LCK và WLDS 2026. Đóng băng dữ liệu trước hai phần ba số ván sau của từng patch, dùng phạm vi ALL cho cả hai phương pháp. Đo được 1.564 lượt pick của 109 tướng. Tướng đích còn trong pool ở 1.500 lượt. Có 87 lượt mà tướng đích có dưới 5 mẫu đúng vị trí.
* **Chưa có ván nào của giải**. Chốt dữ liệu trước ván đầu mang nhãn WLDS, lúc 09:11:41.999999 UTC ngày 17/09/2026. Cửa sổ gần gồm 500 ván, patch mới nhất là 16.17. Giữ nguyên bản chụp cho cả giải. Đo được 1.069 lượt pick, trong đó 1.022 lượt có tướng thật trong pool, và 1.088 lượt ban. Mỗi lượt vẫn biết các hành động trước đó. Bài đo không dự báo đồng thời đủ 20 hành động từ bàn trống.

## Các tín hiệu được đối chứng

Giữ trọng số mùa 0,75, hệ số đồng đội đường dưới 1,25, cùng đội hình, lịch cấm chọn và tập tướng hợp lệ. Planner hai lượt tắt theo thiết lập mặc định. Phương án hiện hành tính hiện diện từ số ván gần có pick hoặc ban. Thử thay riêng thành phần meta bằng tần suất pick đúng vai trò, hoặc nhân hiện diện với tỷ lệ tướng thực sự chơi vai trò đó. Một thử nghiệm riêng ưu tiên hoàn tất cặp bot có đủ bằng chứng nếu cùng vị trí còn đối tác hợp lệ đạt ngưỡng 5 ván và lift từ 1. Cả ba dùng một quy tắc cho các tướng cùng điều kiện.

Trên 1.564 lượt, dùng riêng tần suất pick theo vai trò làm Top 5 giảm từ 822 xuống 780, macro theo tướng giảm từ 31,98% xuống 31,09%. Ở ván 5, kết quả tăng từ 10 lên 13 trên 39 lượt. Trước giải, Top 5 giảm từ 514 xuống 479 trên 1.069 lượt. Riêng ban trước giải, Contextual khớp 393/1.088 ở Top 5, so với 332 khi xếp theo tần suất cấm gần đây trong pool còn mở. Macro lần lượt là 25,09% và 11,71%.

## Tái lập

Chạy bằng Python trong .venv từ thư mục dự án.

```powershell
.venv/Scripts/python.exe reports/pick_continuation/evaluate.py --role-meta
.venv/Scripts/python.exe reports/pick_continuation/evaluate.py --before-worlds
.venv/Scripts/python.exe reports/pick_continuation/evaluate.py --role-presence
.venv/Scripts/python.exe reports/pick_continuation/evaluate.py --role-presence --before-worlds
.venv/Scripts/python.exe reports/pick_continuation/evaluate.py --pair-priority
.venv/Scripts/python.exe reports/before_worlds_role_meta/evaluate_bans.py
```

Thêm `--year 2027` khi kho sạch đã có nhãn đích của năm 2027. Kết quả năm khác ghi vào thư mục con theo năm. Mỗi thư mục so sánh có CSV từng lượt và JSON theo lượt, vai trò, phe, pha, patch, giải, số ván trong loạt và nhóm ít mẫu. Ban có bảng riêng theo pha, patch, lượt, cỡ mẫu và số ván. Độ chính xác ở Worlds 2027 chưa đo được. Các số liệu trên là độ khớp lựa chọn lịch sử. Dữ liệu hiện tại chưa xác định được tác động nhân quả lên kết quả thắng.

## Quyết định sau đối chứng

| Phương pháp | Top 1 / 1.564 | Top 5 / 1.564 | Top 5 trung bình đều theo tướng |
|---|---:|---:|---:|
| Hiện diện cũ | 368 | 822 | 31,98% |
| Chỉ tần suất chọn đúng vai trò | 326 | 780 | 31,09% |
| Ưu tiên cứng cặp bot đủ mẫu | 373 | 817 | 32,13% |
| Hiện diện nhân tỷ lệ chơi đúng vai trò | 391 | 850 | 32,98% |

Triển khai phương án cuối cho các phiên web mới. Top 5 tăng từ 432 lên 456/838 ở LCK và từ 390 lên 394/726 ở WLDS. Cả năm vai trò đều tăng số lượt trúng Top 5. Khi tính trung bình đều theo tướng trong từng vai trò, top và mid giảm nhẹ. Nhóm dưới 5 mẫu giữ 3/87, còn ván 5 tăng từ 10 lên 13/39. Trước Worlds, Top 1 tăng 213 lên 218/1.069, Top 5 tăng 514 lên 541/1.069 và macro Top 5 tăng 34,28% lên 37,05%. Một số lượt bị dừng khi không thể suy ra vị trí hợp lệ. Các tập phát lại có phần giao nhau. Worlds từng được dùng để phát triển dự án nên cần kiểm tra lại ở mùa mới.

Trong bản chụp ALL đến 14/11/2026, Sivir đi với Karma 2 ván, Alistar 2, Rakan 1, Lulu 1 và Leona 0. Mẫu gần đây của Sivir chỉ có 6 ván. API trả cả tử số và mẫu số theo đúng đồng đội hiện có. Top 5 phản ánh mức ưu tiên trong pool hợp lệ khi tới lượt, bao gồm ảnh hưởng từ các tướng đã bị khóa.

[Theo lượt và phân tầng của phương án triển khai](../fearless_role_presence/results.json) · [Trước Worlds](../before_worlds_role_presence/results.json) · [Ưu tiên cặp](../fearless_pair_priority/results.json) · [Ban trước Worlds](../before_worlds_role_meta/ban_results.json)
