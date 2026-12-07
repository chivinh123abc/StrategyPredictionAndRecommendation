# Ưu tiên pick khi đối tác đường dưới bị khóa

## Chẩn đoán ở F1

Với ALL, mốc 29/11/2026, đội hình T1, Peyz ở bot và hai đội chưa chọn tướng, hai điểm khớp ảnh là Ezreal 25,02 và Lucian 17,42. Ảnh không cung cấp toàn bộ lịch sử khóa Fearless nên các trạng thái khóa dưới đây là đối chứng có kiểm soát.

| Thành phần trước chuẩn hóa trọng số | Trọng số | Ezreal | Lucian |
|---|---:|---:|---:|
| Hiện diện meta | 1 | 0,4927 | 0,2556 |
| Ưu tiên lượt F1 | 1 | 0,0771 | 0,0284 |
| Cận dưới Wilson của tỷ lệ thắng lịch sử | 0,25 | 0,2867 | 0,3143 |
| Tần suất của tuyển thủ | 0,5 | 0 | 0,0913 |
| Tương đồng hồ sơ | 0,1 | 0,7144 | 0,8812 |

Điểm nền là trung bình có trọng số nhân 100. Khi chưa có đồng đội, scorer không kích hoạt điểm phối hợp. Bộ giữ cặp sau đó xét ngưỡng mẫu, mức đồng xuất hiện và lịch ban. Ở F1, đối thủ có thể chọn hỗ trợ trước lượt kế của T1. Không có lượt *ban* xen giữa. Cơ chế hạ bậc khi toàn bộ đối tác biến mất còn yêu cầu các cặp đủ mẫu chiếm ít nhất 60% lịch sử.

Lucian có 20/24 ván với Milio, 4 với Nami. Ezreal có 13/37 với Karma, 8 với Alistar, 16 với các hỗ trợ khác. Chỉ Karma và Alistar đạt đồng thời hai điều kiện hiện dùng cho Ezreal. Kể cả khi cả hai bị khóa, 21/37 = 56,76% vẫn thấp hơn ngưỡng 60%. Vì vậy có thể xuất hiện trạng thái không còn cặp đủ mẫu nhưng điểm nền vẫn thắng. Số ván đi cùng đo hành vi chọn, chưa chứng minh cặp mạnh hơn về chiến thuật.

## Thử độ nhạy và đối chứng lịch sử

Thử giảm điểm nền theo tỷ lệ số ván đi cùng các đối tác đủ mẫu nay thực sự bị khóa, với 10 quan sát giả trong mẫu số để giảm tác động khi ít dữ liệu. Tướng ngoài danh sách gợi ý nhưng chưa bị khóa không bị trừ. Giữ nguyên tầng bằng chứng và tập ứng viên. Đây là policy thăm dò cho pick bot F1.

Kịch bản T1 lần lượt giữ cả hai hỗ trợ mở, khóa riêng Alistar, khóa riêng Karma, khóa cả hai và khóa riêng Milio. Script cũng dựng lại các lượt F1 Worlds patch 16.20, dùng lịch sử kết thúc trước series có tối thiểu 10 ván Worlds cùng patch. Chỉ chấm lượt tướng được chọn thực tế chơi bot để mô phỏng bộ lọc bot trên ảnh. Vai trò cuối trận chỉ chọn tập đánh giá, không dùng lập danh sách ứng viên. Lịch sử đã được dùng ở các đợt nghiên cứu trước. Số lượt đúng đo khả năng truy hồi lựa chọn thực tế.

Tái lập bằng `.venv/Scripts/python.exe reports/pick_partner_availability/evaluate.py`. [Số liệu từng kịch bản và từng ván](results.json). Bảng chi tiết gợi ý trong UI nay hiển thị các đối tác đủ mẫu còn chọn được, số ván, các đối tác đã khóa hoặc ngoài danh sách ứng viên. Phần hiển thị dùng dữ liệu của chính phiên draft.
## Kết quả ngoại tuyến

Trong 9 lượt F1 đạt tiêu chí, Top 1 tăng từ 6 lên 7, Top 5 cùng đúng 9. Lượt thay đổi đầu bảng duy nhất là LOLTMNT05_234191, từ Jhin sang Lucian. Một lượt trên một patch chưa đủ để đổi mặc định. Trong thử nghiệm giữ nguyên các yếu tố khác, điểm Ezreal là 25,02 khi cả hai hỗ trợ còn mở, 20,76 khi khóa Alistar, 18,10 khi khóa Karma và 13,84 khi khóa cả hai. Lucian giữ 17,42 nếu Milio mở và giảm còn 7,17 nếu chỉ khóa Milio.

