# Đánh giá Pro Draft với trọng số cặp chung đường 1,25

## Cấu hình được đánh giá

Khi bật **Ưu tiên phối hợp đội mình**, cả Contextual và Theo series nhân trọng số của quan hệ bot–hỗ trợ với 1,25 trước khi lấy trung bình các quan hệ đồng đội. Quy tắc áp dụng hai chiều, kể cả tướng phép chơi đường dưới. Điểm tổng còn phụ thuộc meta, tuyển thủ và các đồng đội khác. Mức +50% chỉ dùng trong thử nghiệm.

## Dự đoán lượt chọn ở Worlds

Đối chứng dùng cùng 58 ván ở patch 16.20. Top 1 và Top 5 đo tướng được chọn thật có xuất hiện ở hạng đầu hoặc trong năm gợi ý. Macro Top 5 lấy trung bình đều theo tướng đích. Các lượt cùng ván có liên quan. Tập này đã dùng khi so sánh nhiều công thức.

| Phạm vi lịch sử | Lượt đánh giá / tổng | Tướng đích | Top 1 | Top 5 | Macro Top 5 | Top 5 nhóm ít mẫu |
|---|---:|---:|---:|---:|---:|---:|
| ALL | 567/580 | 89 | 25,93% | 57,14% | 39,42% | 0/16 |
| WLDS | 555/580 | 88 | 23,06% | 54,95% | 35,93% | 6/124 |

Trong ALL, Top 1 pha đầu đạt 31,99%, pha sau 16,36%. Khi chỉ xét lượt chọn người đi cùng đường dưới, mức +25% đoán đúng hạng đầu 65/115 lần, so với 64/115 cho cả +0% và +50%. Trong WLDS cả ba bằng nhau ở 55/112. Ưu thế riêng của hệ số này nhỏ. [ALL](../lane_partner_weight/all/metrics.json) · [WLDS](../lane_partner_weight/wlds/metrics.json)

## Dự đoán lượt cấm ở Worlds

Trên sáu lượt mở đầu, Contextual có Top 1 14,94%, Top 5 47,99%. Theo series đạt 24,71% và 68,10% trên cùng 348 lượt. Macro Top 1 tăng từ 8,33% lên 9,38%, trong khi nhóm ít mẫu giảm từ 12,44% xuống 10,14%. Hai cách có cùng độ phủ tập ứng viên 98,28%. Kết quả này chỉ áp dụng cho sáu lượt cấm đầu và sử dụng lịch sử các ván đã hoàn tất trong series thật. [Đối chứng theo lượt](../series_opening_trial/REPORT.md)

## Kiểm tra ngoài tập chọn trọng số

Chạy `.venv/Scripts/python.exe reports/pro_draft_overall/evaluate.py` để tái lập. Dùng hai patch LCK 2026 gần nhất có ván 1 trong kho SQLite. Trong từng patch, lấy một phần ba số ván 1 đầu theo thứ tự thời gian làm giai đoạn khởi đầu (làm tròn xuống). Khóa dữ liệu trước phần còn lại, chỉ cho vào lịch sử những ván đã kết thúc. Kho ghép cặp cùng mùa kết thúc trước cửa sổ meta. Kiểm tra ván 1 để không phải giả định danh sách khóa từ ván trước. Dùng Contextual, phạm vi ALL, không có kế hoạch tướng và không lọc vai trò thủ công.

Tại mỗi lượt, mô phỏng lại bàn draft thật và lưu hạng của tướng thực tế. Nếu lịch sử chưa cho phép gán một vị trí còn trống, giữ các lượt đã đo rồi dừng ván đó. Đây là đánh giá trên các lượt riêng lẻ với lịch sử trước lượt là thật. Chất lượng cả ván Auto Draft và khả năng tăng tỷ lệ thắng cần thước đo độc lập. [Kết quả theo patch và pha](results.json) · [Từng lượt](replay.csv)

Trên 30 ván mở màn của series (14 ở patch 16.15, 16 ở patch 16.16), độ phủ đạt 291/300 lượt chọn và 300/300 lượt cấm. Chín lượt chọn còn lại nằm sau thời điểm phép dựng lại đã mất thông tin vị trí.

| Hành động | Đúng Top 1 | Đúng Top 5 | Macro Top 5 | Top 5 nhóm có dưới 5 ván chọn trong cửa sổ lịch sử |
|---|---:|---:|---:|---:|
| Chọn | 66/291 (22,68%) | 152/291 (52,23%) | 38,87% | 0/6 |
| Cấm Contextual | 51/300 (17,00%) | 128/300 (42,67%) | 31,40% | 0/2 |

Top 5 theo vị trí thực tế của lượt chọn đạt 24/60 ở top, 41/59 ở rừng, 26/59 ở mid, 26/57 ở bot và 35/56 ở hỗ trợ. Mỗi tỷ lệ được tính trên mọi lượt chọn vị trí đó, kể cả chọn mù. Quy mô từng nhóm còn nhỏ.

## Kết luận

Dữ liệu hỗ trợ việc trình bày hệ thống như một công cụ thu hẹp danh sách ứng viên và giải thích lựa chọn bằng lịch sử đấu giải. Top 5 bao phủ hơn nửa lượt chọn trên hai tập, trong khi Top 1 chỉ khớp khoảng một phần tư. Mức giảm khi tính đều theo tướng và kết quả nhóm ít mẫu cho thấy cần đánh giá kỹ các tướng ít xuất hiện. Đối với LCK, nên xem lại các lượt top và mid rơi khỏi Top 5 trước khi chỉnh trọng số chung. Chưa đo được phần lợi thế thắng do một quyết định cấm/chọn gây ra.

Đối chiếu trực tiếp trên cùng 291 lượt chọn LCK, trọng số gốc 1,0 đạt Top 1 66/291, Top 5 151/291, macro Top 5 38,69%. Mức 1,25 đạt Top 1 66/291, Top 5 152/291, macro Top 5 38,87%. Hiệu quả tăng thêm là một lượt Top 5. Bộ kiểm thử Python đạt 256/256 và frontend build thành công.
