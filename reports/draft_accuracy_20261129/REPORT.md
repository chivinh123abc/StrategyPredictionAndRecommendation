# Thử nghiệm cải thiện gợi ý draft Pro ngày 29/11/2026

Đơn vị đo là một lượt cấm hoặc chọn. Top 5 tính một lần đúng khi tướng đội thực sự chọn xuất hiện trong năm gợi ý. Macro Top 5 tính tỷ lệ đúng cho từng tướng có mặt trong nhãn rồi lấy trung bình đều. Cả hai đo hành vi draft lịch sử. Việc đánh giá lợi thế chiến thuật sau một quyết định cần thiết kế khác.

## So sánh theo thời gian

993 ván, 378 series tái dựng, 9.930 lượt mỗi hành động. Dùng bộ dựng trạng thái Fearless hiện có, theo lịch sử cùng giải và patch năm 2026. Khóa thống kê trước lúc bắt đầu series, chỉ dùng ván có thời điểm kết thúc trước mốc này. Bỏ qua 101 series khi chưa có 10 ván lịch sử. Mỗi lượt chỉ xét tướng từng xuất hiện ở hành động tương ứng và còn hợp lệ. Tướng thực tế ngoài danh sách vẫn tính là trượt. Phương pháp theo pha làm trơn về tần suất chung với 10 quan sát giả. Phương pháp theo lượt và theo đội làm trơn về pha với cùng trọng số quy ước.

| Căn cứ xếp hạng | Ban đúng Top 5 | Pick đúng Top 5 |
|---|---:|---:|
| Tần suất cùng patch và giải | 4.636 | 2.952 |
| Tách theo pha | 4.785 | 3.316 |
| Tách theo lượt và quyền chọn trước | 4.687 | 3.339 |
| Tách theo đội và pha | 4.586 | 3.032 |

Ban theo pha tăng 149 lượt tổng cộng, nhưng giảm từ 1.070 xuống 995 trên 3.972 lượt ban pha hai. Pick theo lượt tăng 387 lượt so với tần suất chung, nhưng trên 320 lượt trùng với tập đối chứng Worlds chỉ đạt 117 so với 158 của bộ gợi ý hiện hành. So sánh 320 lượt này ghép cùng nhãn, hai quy trình có lịch sử và tập ứng viên khác nhau. Thử nghiệm bên dưới giữ hai yếu tố đó cố định.

## Đối chứng Worlds trên dữ liệu đầu vào đã lưu

| Ban pha đầu | Validation đúng /174 | Test đúng /348 | Macro Top 5 test |
|---|---:|---:|---:|
| V5 | 66 | 167 | 25,19% |
| Tần suất ban theo pha, ứng viên gốc | 65 | 220 | 24,17% |
| Tần suất ban theo pha, mở rộng ứng viên | 74 | 220 | 24,17% |
| Kết hợp ngữ cảnh V5 và tần suất, ứng viên gốc | 73 | 209 | 27,37% |
| Cùng công thức kết hợp, mở rộng ứng viên | 81 | 209 | 27,37% |

Hai bảng hạng đóng góp bằng nghịch đảo thứ hạng, đồng điểm dùng hạng trung bình. Giữ thứ tự ưu tiên theo tầng bằng chứng. Mở rộng dùng ứng viên bổ sung trong snapshot đã lưu (ít nhất năm lần ban). Bản kết hợp trên ứng viên gốc lấy lại 57 lượt V5 dự đoán trượt và mất 15 lượt V5 dự đoán đúng. Nocturne tăng 29→39 trên 39 lượt, Vi tăng 24→34 trên 34 lượt, Wukong giảm 2→0 trên 7 lượt. Trên validation, macro của bản kết hợp gốc giảm từ 34,53% xuống 28,08%. Điểm test cao chưa bảo đảm hiệu quả trên patch mới.

| Pick | Validation đúng /200 | Test đúng /320 | Top 1 test |
|---|---:|---:|---:|
| Hiện hành | 103 | 158 | 19,38% |
| Công thức đơn giản | 85 | 136 | 13,44% |
| Mức xuất hiện gần đây | 84 | 144 | 15,94% |
| Hiện hành kết hợp công thức đơn giản | 99 | 160 | 18,13% |
| Hiện hành kết hợp mức xuất hiện gần đây | 102 | 162 | 15,63% |

Hai bản kết hợp pick chỉ nhận năm đề xuất đầu của từng công thức, cộng nghịch đảo hạng, ưu tiên thứ tự xuất hiện trong danh sách hiện hành khi hòa. Các nguồn có cùng tập ứng viên theo vai trò và cùng mốc lịch sử. Đánh giá lại tập test đã xem cho mục đích thăm dò. Chưa có tập xác nhận mới hoặc ước lượng bất định theo series. Chưa đo riêng AP bot, ban theo cặp hay hiệu quả quyết định đối với tỷ lệ thắng. Khuyến nghị thử ban kết hợp ở pha đầu trên patch giữ riêng, giữ công thức pick hiện tại cho gợi ý đầu tiên. Tất cả biến thể đã chạy ngoại tuyến.

## Tái lập

Từ gốc dự án, chạy từng script bằng Python của dự án.

```powershell
.venv\Scripts\python.exe reports/draft_accuracy_20261129/evaluate.py
.venv\Scripts\python.exe reports/draft_accuracy_20261129/ban_ablation.py
.venv\Scripts\python.exe reports/draft_accuracy_20261129/pick_fusion.py
```

`ranks.csv` lưu hạng theo từng lượt (0 khi ngoài tập ứng viên). `results.json` tách theo giải, pha hai, ván sau và lượt có đối chứng. `opening_bans.json`, `opening_champions.json` và `pick_fusion.json` lưu các phép so sánh trên snapshot.
