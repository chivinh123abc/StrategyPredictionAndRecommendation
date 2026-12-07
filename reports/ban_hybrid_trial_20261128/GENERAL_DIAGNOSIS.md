# Chẩn đoán chung theo tướng và hướng cải thiện — 28/11/2026

## Kết quả đã có

`diagnose_champions.py` nhóm toàn bộ target trong predictions, không thay ranking, không chọn lại cấu hình. Chạy bằng `.venv/Scripts/python.exe reports/ban_hybrid_trial_20261128/diagnose_champions.py`; output `champion_diagnostics.json` và CSV. Đây là phân tích hậu nghiệm, không phải tập kiểm tra mới. Tướng không có lượt ban quan sát không thể được đánh giá bằng phép đo này.

Trên348lượt confirmation có42tướng: hybrid so v5 tốt hơn14, bằng21, kém7 về Recall@5 riêng từng tướng. Có23/42tướng dưới5lượt, nên không kết luận chắc chắn chất lượng từng tướng. Ví dụ Cassiopeia16/26→25/26, Jayce5/19→14/19; Lulu6/10→2/10, Nautilus5/6→2/6, Orianna5/10→3/10. Không chỉ Akali được tác động.

Recall@5 lấy trung bình đều từng tướng (macro) trên development: v5=34,53%, hybrid=23,40%, trong khi trung bình theo lượt (micro) tăng37,93%→43,68%. Điều này cho thấy tối ưu theo số lượt có thể tăng điểm chung nhưng giảm khả năng bao phủ các tướng ít xuất hiện. Trên confirmation macro v5=25,19%, hybrid=28,91%; kết quả giữa hai giai đoạn chưa ổn định. Đây là bằng chứng mô tả, không kiểm định ý nghĩa thống kê hoặc chứng minh nguyên nhân.

Akali9lượt chỉ là chẩn đoán theo câu hỏi cũ. Cả prototype lẫn sản phẩm không có công thức theo tên Akali. Protocol cũ có gate riêng cho Akali: đó là kiểm tra hồi quy tình huống, chưa phải bộ tiêu chí đầy đủ cho tất cả tướng. Giữ nguyên protocol/kết quả lịch sử; không sửa gate để hợp thức hóa prototype.

## Hướng cải thiện chung (dự kiến, chưa triển khai hoặc có kết quả mới)

1. **Sửa cách nghiệm thu trước khi sửa điểm:** đánh giá micro và macro theo tất cả tướng có quan sát, coverage và MRR; phân nhóm độ nhiều/ít dữ liệu theo lịch sử tại thời điểm dự đoán. Báo cáo nhóm giảm chất lượng và số mẫu; không ưu tiên tên tướng cố định. Dùng nhiều mốc thời gian/series và patch phù hợp từ kho hiện có. Chốt cách chia/tiêu chí trước thử mới; tập đã xem chỉ là dữ liệu phát triển, không gọi là blind test.
2. **Tách mục tiêu ban và pick:** rà soát pool ban từ lịch sử ban hợp lệ, tránh chỉ lấy từ pool pick khiến tướng thường bị ban nhưng ít có mẫu pick bị loại. Không tạo WR/role/context giả cho tướng thiếu dữ liệu. Giữ thông tin thiếu mẫu và fallback công khai.
3. **Dùng ngữ cảnh đúng chỗ:** prior ban theo pha/lượt và patch; điều chỉnh bằng lựa chọn còn mở của đối thủ, cơ hội tự lấy, role đã lộ và Fearless. Thử thành phần riêng để biết tác dụng. Tần suất ban chỉ là hành vi quan sát, không đồng nghĩa giá trị chiến thuật. Trọng số cố định75/25 hiện bị loại, chưa có bằng chứng thay bằng một tỷ lệ khác tốt hơn.
4. **Giữ quy tắc chung cho cặp, flex và AP bot:** giảm phần giá trị cặp khi một đầu không còn khả dụng; vẫn xét giá trị độc lập và đối tác khác. Không đồng nhất bot với AD; đánh giá vai trò từ dữ liệu hoặc chỉ định hợp lệ. Thiếu cặp/sát thương quan sát phải ghi thiếu, không suy ra bằng tên tướng.
5. **Mở nghiệm thu sang toàn luồng:** ban pha1/pha2, pick theo role, suy luận vị trí/AP bot/flex, series/Fearless và giải thích UI. Ưu tiên correctness và minh bạch dữ liệu trước tối ưu điểm. Rank giữ nguồn/chế độ riêng, chưa được dùng làm bằng chứng cải thiện Pro. Các phép replay mới và bộ tiêu chí toàn luồng này chưa tồn tại; không nhận thử nghiệm opening-ban đã đánh giá toàn dự án.

Không cam kết mọi tướng cùng tăng trong một bảng top5 hữu hạn. Mục tiêu là quy tắc áp dụng nhất quán, tăng chất lượng tổng thể và chất lượng giữa các nhóm đủ mẫu, công khai phần giảm/thiếu bằng chứng. Không đổi source sản phẩm/DB/models, không retrain; v5 giữ nguyên trong đợt chẩn đoán này.
