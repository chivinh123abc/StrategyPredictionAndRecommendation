# Vì sao Gen.G tự cấm năm tướng rừng trước T1?

## Tái hiện và đối chứng

ALL, 29/11/2026, T1 xanh chọn trước, Gen.G đỏ, contextual v5, đội hình do API lấy từ snapshot. Dùng cùng cách chọn Top 1 như nút auto, bật tùy chọn test cho pick thiếu bằng chứng để hoàn tất chuỗi, không đặt bộ lọc vị trí. Giả lập năm draft Fearless với quyền chọn trước luân phiên; đây là kịch bản kiểm thử. Ván đầu Gen.G cấm Nocturne, Vi, Lee Sin, Wukong, Pantheon. Bốn ván sau Gen.G lần lượt cấm 0, 2, 1, 1 tướng được phân loại rừng. [Trace](base.json).

V5 so mức sụt điểm trung bình của tối đa ba tướng đầu mỗi vị trí còn mở bên địch, trừ chi phí tự mất lựa chọn. Mẫu số của mỗi vị trí giữ cố định ở ba. Sau ba lượt ban, Gen.G đã chọn Jarvan IV cho Canyon; T1 lộ Cassiopeia, Nautilus, Jhin và còn cả top lẫn rừng. Wukong và Pantheon có điểm ròng tương ứng 0,380 và 0,671 trên thang hiển thị, chi phí tự cấm bằng 0, lựa chọn khác vị trí tốt nhất ở cả hai lượt là Jayce 0,158. Cách tính từng lượt không ước lượng đối thủ sẽ phản ứng ra sao hoặc liệu lần ban rừng tiếp theo có giúp tăng xác suất thắng. [Điểm và trạng thái từng lượt](game1_explanations.json).

## Tần suất lịch sử

Một quan sát là năm lượt ban của một đội trong một ván. Bỏ chuỗi có NoBan. Suy vị trí từ các lượt pick cùng patch (mọi giải trong kho): ít nhất năm lượt pick và ít nhất 60% ở cùng một vị trí. Đây là phân loại hồi cứu vì dữ liệu ban không ghi người hoặc đường bị nhắm tới. Trong 5.995 chuỗi đủ năm tên, 4.481 phân loại được đủ cả năm; 6 chuỗi toàn rừng (0,13% của nhóm phân loại đủ), thêm 84 chuỗi chưa xác định mà về lý thuyết vẫn có thể toàn rừng. Tại Worlds là 1/276 chuỗi phân loại đủ; thêm 5 chuỗi có thể. Trên 88 chuỗi T1 gặp Gen.G, 60 phân loại đủ và 28 còn lại đều có ít nhất một tướng nhận diện được ở vị trí khác. Khi siết điều kiện lên 80%, vẫn nhận diện được trường hợp Worlds; riêng đối đầu T1–Gen.G có một chuỗi chưa thể loại trừ. [Thống kê và các ván cụ thể](history.json).

Ví dụ Worlds, ván 2 KC–T1, ngày 06/11/2026 UTC. Karmine Corp ban Vi, Qiyana, Nocturne, Xin Zhao, Wukong. Oner lấy Trundle ở lượt pick thứ năm của T1 và T1 thắng. Việc rừng T1 còn mở tới cuối draft phù hợp với giả thuyết KC muốn thu hẹp lựa chọn của Oner. Dữ liệu không ghi ý đồ huấn luyện viên.

## Hai phương án thử

1. Ước lượng tần suất tiếp tục ban cùng vị trí sau số lượt ban trước đó, đối chiếu với tần suất ban vị trí ở đúng slot. Làm trơn bằng 10 quan sát giả, chỉ giảm điểm khi tỷ lệ có điều kiện thấp hơn. Bỏ qua điều chỉnh khi thiếu vai trò. Ván mẫu vẫn là cả năm lượt ban rừng.
2. Khi lựa chọn đứng đầu định tiếp tục nhắm một vai trò đội đã ban ít nhất hai lần, kết hợp hạng điểm ngữ cảnh với hạng số lần tướng bị ban cùng pha trên patch bằng tổng hai nghịch đảo hạng. Các tướng đồng điểm dùng hạng trung bình; giữ nguyên tầng bằng chứng và tập ứng viên. Ván đầu chuyển thành Nocturne, Vi, Renata Glasc, Renekton, Jarvan IV. [Năm ván thử](phase.json).

| Ban pha đầu Worlds, cùng lượt và tập ứng viên | Validation Top 1 / Top 5 (174 lượt) | Test Top 1 / Top 5 (348 lượt) |
|---|---:|---:|
| V5 | 14 / 66 | 52 / 167 |
| Giảm điểm theo tần suất lặp | 14 / 66 | 47 / 166 |
| Kết hợp hạng khi ban tập trung | 14 / 66 | 51 / 168 |

Các tần suất trong đối chứng dùng lịch sử trước series. Test hồi cứu đã được xem, chỉ đo ban pha đầu, chưa xác nhận pha hai hoặc chất lượng chiến thuật. Cả hai phương án là thử nghiệm ngoại tuyến. Trong sản phẩm, phần giải thích của contextual đã bổ sung số lượt cùng vai trò, trạng thái vị trí bên địch, đóng góp điểm ở vai trò đó và phương án khác vị trí cùng tầng bằng chứng từ lượt tập trung thứ ba nếu có. [Kết quả ghép từng phương pháp](paired.json).

Tái lập bằng Python của dự án, chạy `reports/ban_role_concentration/audit.py` không đối số để tạo bảng lịch sử và đối chứng 522 lượt. Chạy thêm với đối số `base`, `trial`, `phase` lần lượt để tái lập ba chuỗi giả lập.
