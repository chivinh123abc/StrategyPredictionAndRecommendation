# Xem xét trộn Pro–Rank — 29/11/2026

## Kết luận

Có thể nghiên cứu Rank như một nguồn bổ sung có kiểm soát cho thành phần đối đầu cùng role. Chưa có căn cứ trộn vào điểm Pro mặc định với kho hiện tại. Giữ riêng dữ liệu nguồn, không cộng thẳng số trận/WR, không dùng Rank để thay meta ban/slot tuyển thủ hoặc synergy thi đấu đội.

## Kiểm tra trực tiếp kho hiện tại

`audit.py` chỉ đọc `lol_live_data.db` và snapshot runtime `ranked_evidence_report.db`, parse timestamp ISO8601 hỗn hợp độ chính xác và kiểm hash trước/sau. Chạy `.venv/Scripts/python.exe reports/pro_rank_mixing_review_20261129/audit.py`; output `audit.json`.

- Pro có3.000ván, trận mới nhất bắt đầu15/11/2026 lúc06:18 giờ Việt Nam (14/11 lúc23:18UTC), patch mới nhất16.20.
- Rank snapshot có2.029trận, tất cả patch16.23; played_at từ23–25/11, available_at từ24–25/11.
- Số trận Rank đã kết thúc và khả dụng trước trận Pro mới nhất: **0**. Số trận đồng thời đúng patch và đúng thời gian: **0**.

Đây là hai vấn đề riêng: không có lịch sử Rank trước các query Pro cũ, và không cùng patch. Không phải kết luận Pro và Rank không thể trộn trong tương lai. Không dùng snapshot Rank mới hơn để đánh giá cải thiện trên Worlds16.20; chỉ có thể gọi đó là thăm dò hành vi có dữ liệu tương lai, không dùng để áp dụng sản phẩm.

## Bằng chứng thử nghiệm cũ

[Rank transfer cũ](../rank_transfer_evaluation/REPORT.md) dùng83trận Rank hợp patch/time của một cache khác: test320query, Pro-only và hybrid đềuRecall@5=49,375%. Chỉ13query có ứng viên Rank đủ mẫu. Không có cải thiện quan sát được; coverage thấp không đủ kết luận mọi cách trộn đều vô dụng. Seed Challenger cũng chưa xác minh rank lịch sử của cả10người, nên không đánh đồng với snapshot đủ10Master+ hiện tại.

[Thử contextual cũ](../contextual_rank_experiment/REPORT.md) dùng261trận, diagnostic30query/tập, không đổi top5 và chưa có prospective Pro sau freeze. Kết quả diagnostic có thể dùng dữ liệu Rank sau query nên không phải kiểm chứng nâng chất lượng.

[Snapshot2029](../rank_snapshot_20261127/ANALYSIS.md) có940cặp có hướng n≥5 khi **gộp patch/server**, trung vị độ rộng WilsonCI95 của nhóm này55,7đpt. Lọc đúng server/patch/role không được giả định giữ nguyên số mẫu. Hai hướng cùng kèo không phải hai mẫu độc lập; Master+ là thời điểm kiểm tra, không phải rank lịch sử đã xác nhận. Ngưỡng5 là ngưỡng làm việc, không bảo đảm counter đáng tin.

## Cách trộn hợp lý nếu đánh giá tiếp — đề xuất, chưa hiện thực/chưa có kết quả mới

1. Pro giữ meta, ban theo pha, draft-order, tuyển thủ, co-pick và luật draft/Fearless. Rank chỉ bổ sung một tín hiệu đối đầu cùng role, áp dụng đồng nhất mọi tướng gồm APbot/flex theo role quan sát.
2. Lọc danh tính tướng, role, server, patch và thời gian kết thúc/khả dụng trước query. Không biến tổng2.029trận thành số mẫu của từng kèo. Khi thiếu bằng chứng hoặc domain mâu thuẫn, giữ Pro và công khai thiếu/bất đồng thay vì ép kết luận counter.
3. Không gộp thẳng win/loss và không tự chọn tỷ lệ70/30 hoặc50/50 làm mặc định. Mức đóng góp Rank phải giới hạn và được kiểm tra trên development theo cả độ đủ dữ liệu lẫn sai lệch miền; nhiều trận Rank không tự chứng minh khả năng chuyển sang Pro. Chưa chốt công thức/hệ số mới hoặc giả định kèo mạnh ở solo queue sẽ mạnh ở giải.
4. Đối chứng riêng Pro-only, Rank-bổ-sung-khi-thiếu và hybrid có kiểm soát; cùng pool để tách tác động thành phần matchup. Nếu muốn mở pool, đánh giá thành một nhánh khác. Tập xác nhận Pro phải nằm sau nguồn Rank khả dụng và chốt trước khi xem kết quả; so micro/macro theo tướng, role, patch, coverage và bootstrap theo series.
5. Dữ liệu hiện không có Pro tương lai phù hợp, nên **chưa thể chạy kiểm chứng chuyển miền đúng thời gian bằng snapshot này**. Có thể dùng kho lịch sử Rank cũ đã có timestamp/patch tương thích nếu thực sự tìm được, hoặc sau này bổ sung Pro diễn ra sau freeze với patch phù hợp. Các output prospective mới chưa tồn tại; không cần thu thêm Rank một cách mù quáng để giải quyết thiếu Pro về sau.

Thống kê tài nguyên từ các trận lịch sử đã kết thúc có thể là một hướng nghiên cứu khác; tài nguyên phút10/15 của chính trận đang dự đoán không được dùng trước draft. Đợt này không thêm feature, không fit/trộn hệ số, không sửa scorer/UI, không ghi DB/retrain/restartAPI/commit/push/Word. Chỉ đánh giá tính khả thi, giữ nguyên các kết quả cũ và phân biệt snapshot hiện tại với cache nghiên cứu trước.
