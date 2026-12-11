# Phát lại Worlds theo từng ván

Mục tiêu là dự đoán tướng đội tuyển sẽ cấm hoặc chọn khi đã biết các lượt trước. Dùng các ván của mọi giải thuộc kho Pro, gồm cả các ván Worlds đủ điều kiện. Bản chụp cho mỗi ván chốt ngay trước giờ bắt đầu của ván đó trong nguồn. Một ván chỉ đủ điều kiện khi giờ bắt đầu cộng thời lượng đã qua mốc kết thúc trước lúc chốt. Thời điểm ghi trong nguồn là đại diện cho thời điểm draft. Kho hiện tại không có dấu thời gian công bố của từng bản ghi.

Hai cách dùng cùng thuật toán của phiên web mới, cùng lịch sử cấm chọn và khóa Fearless đã quan sát. Cách thứ nhất tra kết quả đối chứng đã lưu với dữ liệu chốt từ đầu giải. Cách thứ hai tính lại bản chụp, danh sách tuyển thủ quan sát được, tần suất và bằng chứng phối hợp trước mỗi ván. Lượt pick dùng hiện diện theo vai trò và trọng số mùa. Lượt ban dùng Contextual. Vai trò đang draft được suy ra từ lịch sử của từng phương pháp. Vai trò thực tế chỉ dùng để phân tầng sau dự đoán. Khi không thể suy ra vị trí còn trống, phép phát lại dừng ở ván đó. Bảng so sánh chỉ tính những lượt cả hai cách đã dự đoán. CSV cũng giữ các lượt chỉ một cách dự đoán được.

Trong CSV, `prior_worlds` đếm tất cả ván cùng giải đã kết thúc trong kho sạch trước ván đang xét. `recent_worlds` đếm các ván ấy thực sự nằm trong cửa sổ gần. Nhóm ít mẫu dùng dưới 5 ván trong bản chụp cập nhật. Với pick, đếm theo tướng và đúng vai trò. Với ban, đếm số ván có tướng xuất hiện trên patch. Không suy ra giờ cập nhật từ API trực tiếp hay lợi thế thắng của phương án chưa được chọn.

## Tái lập

Chạy từ thư mục gốc với Python trong .venv. Hai lệnh đầu tạo dữ liệu đối chứng cố định. Có thể dùng lại các CSV tương ứng khi cùng nguồn và cấu hình.

```powershell
.venv/Scripts/python.exe reports/pick_continuation/evaluate.py --role-presence --before-worlds --year 2026
.venv/Scripts/python.exe reports/before_worlds_role_meta/evaluate_bans.py --year 2026
.venv/Scripts/python.exe reports/rolling_worlds/evaluate.py --year 2026
```

Khi kho sạch đã có mùa mới, thay năm ở cả ba lệnh. Lọc theo nhãn WLDS trong dữ liệu Oracle’s Elixir, với loạt đấu có thể dựng lại theo quy tắc Fearless. Đầu ra nằm trong thư mục theo năm. [Các lượt dự báo](2026/replay.csv) · [Chỉ số phân tầng và độ phủ](2026/results.json)

## Kết quả trên 110 ván WLDS 2026

| Đích | Lượt so sánh | Top 1 cố định → cập nhật | Top 5 cố định → cập nhật | Macro Top 5 cố định → cập nhật |
|---|---:|---:|---:|---:|
| Ban | 1.080 | 139 → 179 | 388 → 494 | 24,86% → 28,45% |
| Pick | 1.053 | 216 → 260 | 534 → 559 | 37,23% → 32,04% |

Phương án cập nhật dự báo được thêm 4 lượt ban và 8 lượt pick mà phương án cố định không dự báo được. Chiều ngược lại có 8 lượt ban và 16 lượt pick. Trong nhóm dưới 5 mẫu, Top 5 pick giảm 13 xuống 6/67 và ban giảm 46 xuống 42/173. Ở patch 16.17, Top 5 pick giảm 62 xuống 60/117; ở patch 16.20 tăng 472 lên 499/936. Cập nhật giúp khớp thêm các lựa chọn phổ biến theo lượt trong giải này, đồng thời làm giảm độ khớp pick khi tính trung bình đều theo tướng. Ván đầu có 0 ván WLDS 2026 trước đó; ván cuối có 109. Các lượt của cùng loạt phụ thuộc nhau. Chưa có số đo mùa 2027.

## Ca tái hiện Corki và Kai’Sa khi đã chọn Nautilus

Phiên T1 – Gen.G, ALL, patch kho 16.20, ván 3, lượt 18, T1 đã chọn Akali, Wukong và Nautilus. Cả hai xạ thủ còn mở. Tái tạo từ 17 hành động đầu của ván và khóa Fearless của hai ván trước, với cùng đội hình, trọng số mùa và meta theo vai trò. Trong 31 ván gần có Nautilus hỗ trợ, Kai’Sa đi cùng 7 ván (5 thắng), Corki 2 ván (2 thắng). Điểm riêng lần lượt 24,30 và 22,31. Bật xét lượt kế tiếp đổi sang điểm hai lượt: Corki → Jax 20,73, Kai’Sa → Ornn 20,55. Mẫu Corki – Jax là 0 ván trong cửa sổ gần và 45 ván sớm hơn trong mùa. T1 chốt Renekton ở lượt kế tiếp trong file xuất. Tùy chọn này không ràng buộc lựa chọn tiếp theo và không cho biết cặp Corki – Nautilus tốt hơn. Ca tái hiện có bật planner thử nghiệm; bảng phát lại tổng thể dùng cấu hình web mặc định tắt planner.

Đếm trên CSV mùa 2026 theo cùng gameid, cùng side, đúng bot và sup, bỏ ván ngắn hơn 600 giây, bỏ vai trò mơ hồ. Tất cả giải có 231 Kai’Sa – Nautilus và 168 Corki – Nautilus. Riêng WLDS có 6 và 2, riêng LCK có 7 và 10.
