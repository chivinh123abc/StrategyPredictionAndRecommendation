# Rà soát dự án — 27/11/2026

Đánh giá trên working tree hiện hành, bao gồm các thay đổi chưa commit có sẵn trước phiên này. Đây là đợt review: chưa sửa lỗi ứng dụng, chưa thay công thức, chưa thu dữ liệu, chưa retrain hoặc commit/push.

## Kết luận về tính khả thi

**Khả thi để hoàn thành đồ án Nhập môn KHDL và trình diễn một công cụ hỗ trợ cấm/chọn theo thống kê. Chưa đủ minh chứng để nhận là hệ thống chọn chiến thuật tối ưu, counter cơ chế hoặc làm tăng tỷ lệ thắng.**

Pipeline dữ liệu sạch dùng chung, SQL, EDA, chia tập có nhóm/thời gian, model manifest và UI đều đã có. Phần khó hiện tại là diễn giải đúng kết quả và giữ nhất quán giữa code, dữ liệu và báo cáo; không phải thiếu thêm model hay framework.

| Mục tiêu | Đánh giá | Căn cứ và giới hạn |
|---|---|---|
| Đồ án vận dụng Chương 1–6 | Khả thi | Có dữ liệu, phân tích, SQL, ML, content-based và demo. Cần sửa diễn giải và đối chiếu artifact trước nộp. |
| Demo local legacy/contextual/Fearless | Khả thi | 188 test PASS, build PASS; phát hiện thiếu guard ở API giải thích lịch sử. |
| Dự đoán sau phút 10 | Có tín hiệu hữu ích | Accuracy 0.6718, AUC 0.7413; gold-sign đạt 0.6536 accuracy. Chưa kiểm định chênh lệch ghép cặp so với gold-sign. |
| Dự đoán đội thắng chỉ từ draft | Bằng chứng còn yếu | Accuracy 0.5517 thấp hơn prior 0.5650; log loss 0.6834 tốt hơn prior 0.6873. Không thể nói vô ích hoàn toàn hoặc đã dự đoán tốt. |
| Content-based để tái hiện lựa chọn | Hiện kém baseline | Recall@5 0.2990 so với popularity 0.4652 và player-frequency 0.4839, trên validation hồi cứu. Vẫn có giá trị minh họa học phần. |
| Gợi ý chiến thuật tốt hơn người/chứng minh tăng thắng | Chưa được chứng minh | Recall/MRR đo truy hồi pick lịch sử; không có nhãn lựa chọn tối ưu hoặc thử nghiệm can thiệp. |
| Tối ưu toàn BO5/dịch vụ quy mô lớn | Ngoài phạm vi hiện hành | Runtime duy trì legacy/contextual, không có global BO5 planner. Không cần phát triển thêm để hoàn thành môn. |

## Kiểm chứng thực tế

- `.\.venv\Scripts\python.exe -m unittest discover -s tests -v`: **188 tests PASS**, 142.667 giây.
- `npm run build` trong `web`: **PASS** (`tsc --noEmit && vite build`). Không chạy lại browser E2E trong phiên review.
- Nạp hai model và chạy `evaluate_models.verified_test`: **PASS** fingerprint, manifest số dòng và metric đã lưu. Draft 600 trận; Snowball 1.374 dòng/687 trận.
- Cả 5 truy vấn SQL: **PASS** thực thi, lần lượt 495 / 122 / 20 / 15 / 10 dòng kết quả. Chạy được không đồng nghĩa diễn giải thống kê đúng.
- Dữ liệu canonical: 3.000 trận Pro, 6.000 dòng đội, 30.000 dòng tuyển thủ; 1.009 trận Rank trong DB chính.
- Pro DB SHA-256 đọc tại cuối probe: `20e3d9739b271283f35a1ba33f345e3593bafe4e31212906d35939d91b2f740c`.
- `.venv` không cài `pytest`; bộ test dùng `unittest` và đã chạy thành công bằng runner đó.

Minh chứng mới: [probe_results.json](probe_results.json), [artifact_verification.json](artifact_verification.json). Hai script chỉ ghi kết quả trong thư mục review, không ghi DB/model hoặc chạy collector.

## Phát hiện cần sửa

### R1 — P1: API giải thích lịch sử bỏ qua kiểm tra snapshot

Vị trí: [app.py](../../src/api/app.py), `make_view` dòng 222–235 và `explain` dòng 311–338.

`make_view` kiểm tra Pro DB và `session.snapshot_id`; `explain` gọi `states_for`/`context` trực tiếp, không qua cùng guard. Đã tái hiện với cùng phiên có ID `000…000`: `/api/draft/view` trả **409**, `/api/draft/explain` trả **200**. Khi mock fingerprint nguồn khác, `/explain` vẫn trả **200**.

Tác động: người dùng có thể xem một lời giải thích tính lại bằng cấu hình/nguồn không khớp phiên được lưu, trong khi giao diện chính từ chối phiên đó. Đây là lỗi nhất quán/tái lập, không phải bằng chứng thay đổi được DB trên server.

Đề nghị: dùng chung bước pin cutoff, xác minh nguồn và identity cho mọi endpoint tính gợi ý, trước khi tính lại giải thích. Thêm regression cho `/explain` với ID sai, cấu hình đổi và DB đổi.

### R2 — P1: Câu kết luận thống kê được gán sẵn, có thể nói ngược dữ liệu và suy diễn nguyên nhân

Vị trí: [test_snowball_effect.py](../../src/04_hypothesis_testing/test_snowball_effect.py), dòng 125, 162 và 195; [báo cáo cuối kỳ](../final_report/BAO_CAO_CUOI_KY.md), mục 3.3.

Hàm Welch luôn nói Rank kết thúc nhanh hơn nếu p nhỏ; Levene luôn nói Pro có độ lệch chuẩn thấp hơn. Probe với mean Pro=30, Rank=100 vẫn sinh “Rank nhanh hơn ... -70 phút”; std Pro=16.45, Rank=0.07 vẫn sinh “Pro ... thấp hơn”.

Câu “do văn hóa đầu hàng sớm FF15” không được phép kiểm định thời lượng chứng minh. Báo cáo cũng gán khác biệt cho kỷ luật phòng thủ và cơ chế đầu hàng mà chưa đo/kiểm soát hai yếu tố này. Ngoài ra, p không nhỏ không chứng minh “sự chênh lệch là ngẫu nhiên” hoặc hai môi trường tương đương.

Đề nghị: sinh chiều chênh lệch từ dấu của hiệu số; tách kết luận kiểm định khỏi giả thuyết giải thích. Nêu “chưa đủ bằng chứng về khác biệt”; chỉ ghi FF15/kỷ luật là giả thuyết chưa kiểm chứng nếu muốn thảo luận. Các cảnh báo quan sát ở cuối output không sửa được câu kết luận sai ở trên.

### R3 — P2: Xếp hạng phút 10 dùng ngưỡng tổng trận thay vì số đo thực có

Vị trí: [queries.sql](../../src/03_database_sql/queries.sql), Query 4 dòng 126–146.

`COUNT(*) AS games_played` và `HAVING games_played >= 15` đếm cả trận có `golddiffat10` NULL; `AVG(golddiffat10)` bỏ NULL. Dữ liệu thực có 24.370/30.000 dòng tuyển thủ có số đo này; **53 nhóm** đạt 15 trận tổng nhưng có dưới 15 số đo vàng. Chưa khẳng định cả 53 nhóm đều lọt top 3; đây là lỗi ngưỡng đủ mẫu áp dụng cho tập ứng viên.

`AVG(avg_gold_diff_10) OVER (...)` còn là trung bình không trọng số của các nhóm player/team/league đủ điều kiện, không phải trung bình mọi lượt chơi cùng vị trí của toàn bộ giải. Cách tính này có thể dùng nếu chủ đích là trung bình nhóm, nhưng tên benchmark phải nói đúng.

Đề nghị: xuất riêng `total_games`, `gold_n`, `cs_n`; áp ngưỡng lên đúng chỉ số được xếp hạng. Chọn và ghi rõ benchmark theo lượt chơi hay theo nhóm.

### R4 — P2: Query 5 dùng hai đơn vị quan sát khác nhau dưới cùng tên “total_matches”

Vị trí: [queries.sql](../../src/03_database_sql/queries.sql), Query 5 dòng 172–190.

Phía Pro đếm hai dòng Blue/Red của mỗi trận; phía Rank chỉ đếm một góc nhìn Blue mỗi trận. Tổng SQL thực tế là **4.862 dòng đội Pro**, tức 2.431 trận, đối chiếu **1.009 trận Rank**. Đây không phải 4.862 trận Pro độc lập.

Đề nghị: thống nhất góc nhìn, hoặc ghi rõ `team_observations` và `unique_games` cho từng nguồn. Không dùng số dòng đội như số quan sát độc lập khi suy luận thống kê. Không kết luận Query 5 hiện đã làm sai toàn bộ tỷ lệ trung bình: lỗi đã xác minh là đơn vị và khả năng diễn giải nhầm.

### R5 — P2: Ba mốc Rank khác nhau nhưng báo cáo dẫn tới artifact có thể bị ghi đè

Vị trí: [báo cáo cuối kỳ](../final_report/BAO_CAO_CUOI_KY.md), mục 2.1; [summary hiện tại](../rank_matchups_live/summary.json); DB `ranked_evidence.db`.

- Báo cáo nêu mốc lịch sử 24/11: **975 trận**, 9.750 observations.
- `summary.json` được tạo 25/11: **2.023 trận**, 20.230 observations.
- DB thực đọc trong phiên: **2.029 trận accepted**, 20.290 observations; tất cả observations join vào jobs accepted.

Không coi số 975 tự thân là sai vì báo cáo đã ghi ngày đóng băng. Vấn đề là liên kết minh chứng trỏ vào file live đã ghi đè; ngay cả summary live cũng thiếu 6 trận so với DB. Chưa xác định nguyên nhân lệch export, không quy kết collector đang chạy hoặc đã mất dữ liệu.

Đề nghị: giữ snapshot bất biến đúng mốc nộp, gồm cutoff/fingerprint và bảng kết quả; tách rõ historical snapshot với trạng thái live. Chỉ đổi số liệu báo cáo nếu chủ động chọn một mốc mới và đồng bộ các bảng/hình liên quan.

### R6 — P2: Báo cáo mô tả Wilson đang đảo thứ tự nhưng code hiện chỉ dùng để hiển thị

Vị trí: [báo cáo cuối kỳ](../final_report/BAO_CAO_CUOI_KY.md), dòng 234; [script Word](../../scratch/build_final_report_docx.py), đoạn lane_review; [draft_safety.py](../../src/07_recommender/draft_safety.py), dòng 7–14.

Báo cáo nói ưu tiên cận dưới Wilson trong cùng mức bằng chứng. `lane_support_priority` thực tế chỉ trả boolean thiếu mẫu; thứ tự sau đó dùng điểm gốc trong `pick_candidates`. `ranking_confidence_bound` được lưu/hiển thị nhưng không dùng để sắp xếp trong hàm này.

Đề nghị: sửa Markdown và nội dung sinh Word cho đúng code hiện hành. Không âm thầm đổi ranking để khớp câu chữ cũ; đó là thay thuật toán và cần baseline riêng. Chưa xuất lại Word trong phiên review.

### R7 — P2: Cohort rỗng làm kiểm định tỷ lệ crash

Vị trí: [test_snowball_effect.py](../../src/04_hypothesis_testing/test_snowball_effect.py), dòng 104–105.

Có guard cho phép tính p của từng nhóm nhưng sau đó vẫn tính `1 / n_pro`, `1 / n_rank`. Probe với Pro rỗng trả **ZeroDivisionError**. CLI cho đặt `--lead`, nên lọc ngưỡng quá cao có thể tạo nhóm rỗng.

Đề nghị: trả trạng thái không đủ mẫu và lý do thay vì p-value/kết luận giả; kiểm tra nhóm rỗng, mẫu quá nhỏ và phương sai suy biến trước các kiểm định liên quan.

### R8 — P2: Identity phiên chưa bao gồm nguồn Rank dùng trong lời giải thích

Vị trí: [app.py](../../src/api/app.py), identity dòng 225–232; [matchup_evidence.py](../../src/07_recommender/matchup_evidence.py), dòng 138–163.

Identity chứa hash Pro DB cùng cấu hình/roster, còn `MatchupExplanations` nạp và đóng băng Rank riêng. Không có fingerprint nội dung Rank trong identity. Sau khi nguồn Rank thay đổi và API khởi động lại, cùng identity phần Pro có thể đi kèm bảng Rank khác. `rank_frozen_at` chỉ là thời gian khởi tạo bộ đọc, không định danh nội dung dữ liệu.

Đây là phát hiện từ code; chưa thực hiện kịch bản restart/thay DB thật. Điểm xếp hạng Pro không chịu tác động vì Rank hiện chỉ là bằng chứng phụ.

Đề nghị: thêm identity riêng cho nguồn giải thích Rank/catalog, hoặc ghi rõ phạm vi `snapshot_id` chỉ bảo vệ điểm Pro và lưu manifest giải thích khi export.

## Hai điểm cần chốt yêu cầu, chưa coi là lỗi chắc chắn của chiến lược

1. **Cảnh báo giữ cặp không đồng nhất với chặn auto.** Probe trả `partner_pool_wiped`, tier=2, dependency=0.9 nhưng `requires_review=False`; `needs_tactical_review` cho phép auto nếu không vướng gate khác. Hạ tier có thể là chủ đích và thường đủ tránh top 1. Nếu muốn mọi cảnh báo mất cặp chặn auto thì cần chốt invariant và sửa gate; hiện không nên tuyên bố mọi cảnh báo đều buộc xác nhận tay.
2. **Không thể chọn hai đội trung lập.** Chọn `My Team` cho cả Blue/Red trả 400 “Hai đội cần khác tên”. Đây là giới hạn đã tái hiện do tên hiển thị đồng thời làm định danh; có cần hỗ trợ hai đội tự tạo hay không phụ thuộc phạm vi demo.

## Nhận xét phương pháp và lập luận

- Các model hiện có đã chia train/validation/calibration/test; feature draft dùng expanding historical blocks, kiểm tra gameid và fingerprint. Review này không tìm thấy bằng chứng phải vứt bỏ kết quả ML hiện tại vì rò rỉ trực tiếp nhãn test. Điều đó không chứng minh không còn mọi dạng leakage.
- Draft accuracy thua prior nhưng log loss tốt hơn: phải nêu cả hai. Snowball tốt hơn rule vàng về accuracy khoảng 1.82 điểm phần trăm; cần phép so sánh ghép cặp nếu muốn khẳng định khác biệt đáng tin, không suy từ riêng CI của model.
- Content-based hiện đo truy hồi slot hồi cứu có biết 9 pick còn lại, không mô phỏng thứ tự draft thực. JSON evaluator đã công khai giới hạn này; cần giữ khi trình bày bảng metric rút gọn.
- Đánh giá current/simple và sửa policy dùng lại audit WLDS: dữ liệu có giá trị phát triển nhưng chưa là fresh final test. Các con số tăng Recall@5 của giữ cặp không chứng minh tăng thắng hoặc chọn chiến thuật tốt hơn.
- Winrate của cặp tướng là kết quả cả đội, chịu ảnh hưởng tuyển thủ, đội, patch và selection; co-pick/lift không phải phụ thuộc cơ chế. Ngưỡng n=5 hoặc share=0.60 là policy làm việc, không tự trở thành tiêu chuẩn tin cậy khoa học.
- Bảng vector chiến thuật trong `cluster_archetypes.py` và `CHAMPION_METADATA` có số do chuyên gia gán; runtime expert đã có nhãn phân biệt. Không được gọi toàn dự án “100% mọi chỉ số đều học từ DB”. Nên giới hạn tuyên bố vào từng luồng có minh chứng.
- Đội/tuyển thủ lặp lại và phụ thuộc theo series vẫn là giới hạn của kiểm định/CI lấy mẫu theo game. Bộ test PASS xác nhận hành vi được kiểm tra, không xác nhận lợi ích chiến thuật.
- `AI/PROJECT_STATE.md` còn đoạn cuối nói `src/api`/`web` chưa tạo và model đang chờ train, trái với trạng thái đã kiểm chứng. Đã bổ sung ghi chú hiện hành, chưa viết lại toàn bộ lịch sử quản trị.

## Thứ tự xử lý đề xuất

1. Sửa R1, R2 và R7, bổ sung regression đúng hành vi lỗi; không cần retrain model.
2. Sửa mô tả Wilson, số mẫu/đơn vị SQL và minh chứng snapshot; đồng bộ Markdown/Word/sổ kiến thức theo cùng mốc.
3. Chốt một luồng demo và cách trình bày baseline; giữ rõ nhãn policy/giới hạn. Hoàn thiện identity nguồn giải thích nếu hứa tái lập bảng bằng chứng.
4. Chỉ khi cần kết luận ngoài phạm vi đồ án mới thu fresh evaluation hoặc kiểm định cải thiện. Không tự thêm model/search/global BO5 để xử lý những lỗi trên.

## Phạm vi và giới hạn của review

Đã rà các luồng chính pipeline → canonical cleaning → SQL/thống kê/EDA → ML/evaluator → recommender/Fearless → API/UI, cùng tài liệu và các thay đổi chưa commit. Có đọc code collector nhưng không gọi Riot/Google Drive, không tái nạp DB, không kiểm chứng roster hay patch hiện hành trên Internet. Không thực thi lại toàn bộ notebook, mọi report lịch sử, browser E2E hoặc huấn luyện K-Means/XGBoost. Chưa benchmark tải lớn hay đánh giá chiến thuật bằng chuyên gia.

Các hướng sửa trong báo cáo là đề xuất, **chưa hiện thực**. Chỉ thêm report/probe và cập nhật truy vết review; không thay phương pháp/chức năng sản phẩm trong đợt này.
