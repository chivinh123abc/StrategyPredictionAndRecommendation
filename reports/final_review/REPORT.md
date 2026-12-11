# Rà soát bản chốt Pro Draft · 08/12/2026

## Phạm vi kiểm tra

Đối chiếu các chuỗi định danh trong mã Python của recommender và API với danh mục tướng và tên đội trong SQLite. Đọc đường đi từ cấu hình web qua API tới hàm xếp hạng, mô phỏng dòng lệnh và nguồn đội hình. Các lựa chọn mặc định trên màn hình và các ví dụ kiểm thử có tên riêng. Trong các hàm tính điểm được rà, ứng viên được xử lý theo vai trò, dữ liệu và trạng thái bàn draft.

Phát hiện và xử lý ba điểm:

- CLI từng dùng đội hình ghi sẵn cho một số đội khi thiếu ván gần. CLI nay dùng đội hình người dùng nhập hoặc đội hình quan sát được. Thiếu cả hai thì trả hồ sơ trống và ghi nguồn `no_recent_observation`.
- Hồ sơ cấm theo đội nay dùng cùng cách chuẩn hóa tên với truy vấn đội hình, bao gồm khi loại trận gặp trực tiếp đối thủ. Bộ kiểm thử kiểm tra cả chữ hoa/thường và dữ liệu thiếu.
- Bảng so sánh chiến lược lấy tên hai đội từ kết quả từng series. Hai bài kiểm thử trình duyệt đã được đồng bộ với tên chế độ Contextual đang hiển thị.

Các giá trị 5 ván cho bằng chứng gần, hệ số 1,25 cho đồng đội cùng đường dưới, mức suy giảm 0,75 theo mùa và các trọng số ưu tiên là chính sách dùng chung do nhóm chọn. Chúng vẫn là giả định của phương pháp. Dữ liệu quyết định tướng nào có bằng chứng và ứng viên nào được xếp trên theo các quy tắc đó.

## Cách tái lập

Chạy `.venv/Scripts/python.exe reports/team_profile/evaluate.py --final-review`. Cùng 129 ván của sáu giải, dùng lịch sử ALL đã kết thúc trước từng ván và khóa Fearless của series. Cả hai cấu hình giữ cá nhân hóa nhẹ, ưu tiên đội hình và pick phổ biến. Trong [từng lượt](replay.csv), `base` là tắt xét lượt kế tiếp, `light` là bật như phiên web mới; từ 1 đến 5 là hạng trúng, 0 là ngoài Top 5. Hai cấu hình dùng cùng cách cấm. Cột `trial` được giữ từ mẫu lịch sử để đối soát. [Kết quả phân tầng](results.json) gồm lượt, pha, vai trò, patch, giải, nhóm phổ biến và ít mẫu.

Mẫu này đã được dùng để so sánh các biến thể trong quá trình phát triển. Việc phát lại kiểm tra được hành vi của bản chốt nhưng chưa đo khả năng khái quát trên một mùa hoàn toàn mới. Top 5 đo thứ hạng của lựa chọn thực tế trong dữ liệu quan sát. Kết quả ván sau các lựa chọn giả định chưa được quan sát.

| Chỉ số trên 1.229 lượt chọn, 111 tướng | Tắt xét lượt sau | Bật xét lượt sau |
|---|---:|---:|
| Trúng hạng 1 | 269 (21,89%) | 271 (22,05%) |
| Trúng Top 5 | 682 (55,49%) | 695 (56,55%) |
| Top 5 trung bình đều theo tướng | 37,80% | 38,92% |
| Top 5 ở 612 lượt phổ biến | 457 | 462 |
| Top 5 ở 75 lượt dưới 5 mẫu | 9 | 10 |

Có tướng đích trong tập ứng viên ở 1.139/1.229 lượt (92,68%). Top 5 tăng từ 431 lên 440 ở pha một và từ 251 lên 255 ở pha hai. Ở LCK, Top 5 tăng từ 173 lên 176/334 lượt; tại Worlds tăng từ 30 lên 31/58 lượt. LCP giữ 163/306 nhưng trung bình đều theo tướng giảm nhẹ từ 42,19% xuống 42,13%. Contextual đạt hạng 1 ở 198 và Top 5 ở 612 trên 1.274 lượt cấm của 101 tướng. Top 5 cấm trung bình đều theo tướng đạt 33,11%, nhóm dưới 5 mẫu đạt 49/186. Kết quả theo từng patch và lượt nằm trong JSON.

## Kết luận nghiệm thu

Chốt bản làm việc cho mục tiêu gợi ý và giải thích draft giải đấu. Bộ Python đạt 268/268. Web build thành công. Trong 28 kịch bản Playwright, 25 đạt ở lượt chạy toàn bộ, ba ca dùng nhãn UI cũ hoặc bộ chọn chưa đủ cụ thể đều đạt sau khi sửa và chạy lại. SQLite Pro có 3.000 ván độc lập, 6.000 dòng đội và 30.000 dòng tuyển thủ. Các tổng này thuộc kho Pro sạch; replay dùng mẫu đánh giá nhỏ hơn đã nêu trên.
