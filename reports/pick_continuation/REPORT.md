# Đối chứng phương án chọn đồng đội kế tiếp

Đây là đối chứng phiên bản đầu trên 616 lượt. Với cấu hình web hiện hành, xem [kiểm tra chốt dự án](../final_review/REPORT.md).

Phạm vi gồm hai phe, năm vị trí và mọi lượt pick của ván 1 có thể dựng lại, trên hai patch cuối có dữ liệu của LCK và Worlds 2026. Đối chứng dùng cùng bàn draft và cùng lịch sử trước mốc kiểm tra. Mốc đóng băng là trước ván đầu của hai phần ba series muộn hơn trong từng giải/patch. Khi vai trò lịch sử không còn suy ra được từ các vị trí trống, dừng replay tại đó. Vai trò thực tế chỉ dùng làm nhãn đánh giá.

Ứng viên được ghép với các tướng khác còn chọn được ở vị trí trống khác. Từng cặp cần ít nhất một lần ghép cùng đội đúng vai trò trong cửa sổ gần hoặc phần đầu cùng mùa. Tỷ số số lần ghép quan sát trên kỳ vọng độc lập được làm trơn bằng prior của snapshot, rồi kết hợp hai cửa sổ theo số mẫu gần. Tỷ số này điều chỉnh odds điểm đồng đội. Điểm hai lượt là trung bình nhân của điểm hiện tại và điểm đồng đội đã điều chỉnh. Điểm đồng đội dùng trạng thái bàn hiện tại; lượt thứ hai khi đến lượt thực tế sẽ được tính lại. Các lớp ưu tiên kế hoạch, ít mẫu và an toàn cặp hiện hành vẫn áp dụng trước điểm này.

Nếu còn lượt cấm hoặc lượt chọn địch xen giữa, thử tình huống mỗi lượt lấy mất một phương án mạnh nhất. Tướng linh hoạt chỉ tính một lần trong số phương án dự phòng. Đây là kịch bản tập trung loại lựa chọn. Khi chưa có cặp quan sát, hệ thống dùng điểm cá nhân; ở lượt cuối của mỗi đội, hệ thống dùng cách xếp hạng hiện hành.

| Trên 616 lượt pick | Contextual | Xét lượt kế tiếp |
|---|---:|---:|
| Trúng Top 1 | 151 | 133 |
| Trúng Top 5 | 326 | 323 |
| Top 5 trung bình đều theo tướng | 37,04% | 37,30% |
| Trúng Top 5 nhóm dưới 5 mẫu | 1/18 | 1/18 |
| Có tướng thực trong danh sách rút gọn trả về | 405 | 395 |

Pool đầu vào chứa tướng thật ở 598/616 lượt, trải trên 76 tướng đích. Có 502 lượt còn một lượt chọn sau của cùng đội. Cả 502 đều có phương án nối ở gợi ý đầu, nhưng chỉ 11 lượt khớp cả hai tướng đúng thứ tự. Mười hai ván có ghi nhận loại hoặc dừng sớm trong `excluded_or_truncated`.

Giữ Contextual mặc định. Mức tăng 11 lượt Top 5 ở đường dưới đi kèm mức giảm 7 lượt ở giữa, 4 lượt ở rừng, 3 lượt ở trên và hòa ở hỗ trợ. Đây là độ khớp với hành vi draft lịch sử. Dữ liệu quan sát chưa đo được xác suất thắng của phương án chưa chơi, và ván 1 chưa kiểm chứng tác dụng khi nhiều tướng bị khóa ở các ván sau.

Chạy `.venv/Scripts/python.exe reports/pick_continuation/evaluate.py`. [Dữ liệu theo lượt](replay.csv) và [chỉ số chi tiết](results.json) gồm độ phủ, mẫu ít, lượt, pha, vị trí, patch, giải và hai phe.
