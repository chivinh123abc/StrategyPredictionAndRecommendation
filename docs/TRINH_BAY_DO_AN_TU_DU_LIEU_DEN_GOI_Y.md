# Từ dữ liệu trận đấu đến gợi ý cấm/chọn

**Bản trình bày đồ án Nhập môn Khoa học dữ liệu · Đối chiếu ngày 29/11/2026**

**Câu hỏi dẫn dắt.** Khi một đội chuẩn bị cấm hoặc chọn tướng, lịch sử thi đấu giúp thu hẹp lựa chọn đến đâu? Để trả lời, nhóm cần biết dữ liệu nào đã có *ngay trước lượt đó*, tướng nào còn được phép chọn và làm sao đo một gợi ý là đúng. Câu hỏi phụ là khi trận đã diễn ra 10 phút, số liệu trong trận giúp dự đoán kết quả tới đâu.

## 1. Dự án đáp ứng kiến thức nào?

Trang 4 của Chương 0 liệt kê sáu chương. Cả sáu đều có mã và đầu ra để bảo vệ. Slide có thêm các chủ đề như NoSQL và collaborative filtering. Dự án dùng SQLite và content-based filtering làm hai lựa chọn cụ thể. Đề cương trong kho liệt kê chủ đề nhưng không có bảng chấm chi tiết cho từng kỹ thuật. [Slide môn học](course_slides/) · [Sổ đối chiếu từng phương pháp, mục MH-01 đến MH-14](TONG_HOP_KIEN_THUC_VA_MO_RONG_BAO_CAO.md)

| Chương | Nhóm đã vận dụng ở đâu? | Minh chứng để mở khi được hỏi |
|---|---|---|
| 1. Kiến thức nền | Dùng vector biểu diễn tướng. Tính tỷ lệ thắng có điều kiện khi một đội dẫn vàng. Đặt giả thuyết về khác biệt giữa Pro và Rank (tr. 23–27, 37–44). | [Bảng kết quả theo ngưỡng vàng](../data/processed/hypothesis_test_2_snowball.csv) |
| 2. Chuẩn bị dữ liệu | Kiểm tra khóa, hai phe, giá trị thiếu và miền giá trị. Chuẩn hóa min–max theo vị trí trước khi tính tương đồng (tr. 32–39). | [Hàm làm sạch dùng chung](../src/analysis_data.py) · [Mã tạo hồ sơ tướng](../src/07_recommender/content_based.py) |
| 3. Trực quan hóa | Dùng biểu đồ phân phối để thấy cả hai chiều dẫn vàng. Dùng boxplot để so độ phân tán kinh tế giữa các vị trí. | [Phân phối chênh lệch vàng](../reports/figures/fig2_gold_diff_distribution_kde.png) · [Boxplot theo vị trí](../reports/figures/fig3_lane_economy_boxplot.png) |
| 4. Học máy | Chia tập theo ván, đánh giá ngoài tập huấn luyện, so mô hình với mốc cơ sở (tr. 9). Boosting là nền kiến thức (tr. 59–75), XGBoost chạy CUDA là phần mở rộng. | [Đánh giá Draft](../models/draft_model.evaluation.json) · [Đánh giá phút 10](../models/snowball_model.evaluation.json) |
| 5 và 5x. SQL, Pandas | Dùng khóa ván/phe để nối bảng, dùng lọc, groupby và tổng hợp theo giải, tướng, vai trò. Khi tính tỷ lệ theo trận, chọn một góc nhìn cho mỗi ván. | [Năm truy vấn SQL](../src/03_database_sql/queries.sql) · [Kết quả truy vấn 5](../data/processed/sql_query_5_result.csv) |
| 6. Hệ gợi ý | Lập hồ sơ tướng theo vai trò và hồ sơ tuyển thủ theo lịch sử chọn, xếp hạng bằng cosine, đánh giá với cùng tập ứng viên (tr. 11–13, 16–20, 45–47). | [Notebook minh họa](../notebooks/02_content_based_recommender.ipynb) · [So sánh với hai mốc cơ sở](../reports/content_based_evaluation.md) |

## 2. Nhóm thu dữ liệu như thế nào?

| Nguồn và cách lấy | Một quan sát là gì? | Dùng để làm gì? |
|---|---|---|
| **Pro.** Đồng bộ CSV Oracle’s Elixir theo năm, lọc các giải mục tiêu, lấy ván mới và bổ sung ván gần nhất từ năm trước khi thiếu ngưỡng. Tập hoạt động chứa 3.000 mã ván, thuộc LCK, LPL, LCP, Worlds, MSI và EWC. | Một ván có hai dòng đội và mười dòng tuyển thủ. SQLite có 6.000 dòng đội, 30.000 dòng tuyển thủ sau làm sạch. | Lịch sử draft, vị trí đã chơi, kiểm định và mô hình. [Đồng bộ CSV](../src/01_data_pipeline/sync_google_drive.py) · [Nạp vào SQLite](../src/01_data_pipeline/load_esports_to_db.py) |
| **Rank phục vụ phân tích phút 10.** Collector lấy danh sách người chơi, tra mã trận Solo/Duo (queue 420) qua Riot API rồi đọc kết quả và timeline. Tổng hợp vàng, kinh nghiệm và chỉ số theo phe ở phút 10. | 1.009 dòng sạch, mỗi dòng một ván. | So sánh Pro/Rank và đầu vào cho bài toán phút 10. [Collector và xử lý timeline](../src/01_data_pipeline/crawl_riot_matches.py) |
| **Rank phục vụ tra cứu kèo.** Nhánh thu theo lô lưu chứng cứ về hạng gần thời điểm trận, ghép hai đối thủ cùng vị trí rồi đóng băng kho để tái lập kết quả. | 2.029 ván tạo 20.290 quan sát có hướng. Cùng một kèo có thể được nhìn từ cả hai người chơi. | Tra số trận, tỷ lệ thắng và độ bất định trên UI Rank. Chỉ 940/8.294 cặp có hướng đạt ít nhất 5 mẫu. [Phân tích snapshot](../reports/rank_snapshot_20261127/ANALYSIS.md) |

Hai con số Rank trả lời hai câu hỏi và được lấy từ hai tập riêng. Khi trình bày, ghi đúng mẫu dưới mỗi biểu đồ. Snapshot 2.029 trận ở patch 16.23 xuất hiện sau các lượt Pro gần nhất trong kho, vì vậy không thể dùng nó để giả lập thông tin mà đội đã biết trước những lượt đó. [Đối chiếu thời gian và patch](../reports/pro_rank_mixing_review_20261129/REPORT.md)

## 3. Từ dữ liệu thô đến bảng phân tích

1. **Xác nhận đúng tập ván.** Đếm mã ván duy nhất trong CSV hoạt động và bảng đội SQLite. Khi đối chiếu, cả hai có cùng 3.000 mã. Ngày thi đấu trải từ 10/05/2025 đến 14/11/2026. Có 18 ván mang nhãn mùa 2027. Với câu hỏi “biết gì trước trận?”, nhóm dùng thời điểm thi đấu thực tế.
2. **Kiểm tra tính hợp lệ theo đơn vị.** Với Pro, khử dòng lặp theo ván và phe, chỉ nhận ván dài ít nhất 600 giây có đủ hai phe và đúng một đội thắng. Với tuyển thủ, dùng khóa ván và mã người tham dự, kiểm tra tướng, vị trí và phe có trong bảng đội. Ô ban trống được đánh dấu `NoBan`. Khi tái dựng đủ 20 lượt để chấm draft, lượt thiếu hoặc bỏ ban khiến series tương ứng bị loại khỏi phép đo. [Quy tắc làm sạch](../src/analysis_data.py) · [Quy tắc dựng lại draft](../src/07_recommender/draft_states.py)
3. **Giữ ý nghĩa các phép đo.** Với Rank phút 10, tính lại chênh lệch vàng bằng tổng vàng Blue trừ tổng vàng Red. Có **525/1.009 ván** cho kết quả âm, tức Blue đang bị dẫn. Xóa số âm sẽ bỏ hơn nửa mẫu. Giá trị cực đoan hợp lệ được giữ lại. Hai hàm IQR/Z-score trong mã phục vụ khảo sát riêng. [Luồng xuất dữ liệu sạch](../src/02_preprocessing/cleaner.py)
4. **Tạo tập phù hợp với câu hỏi.** Phân tích phút 10 của Pro yêu cầu nguồn đánh dấu đầy đủ, cả hai phe có đủ số đo vàng, XP, CS, hạ gục và tử vong hợp lệ. **2.431/3.000 ván** đạt điều kiện, **569 ván** còn lại vẫn có thể dùng cho các câu hỏi về draft nếu đạt điều kiện riêng. Điền 0 cho một số đo thiếu sẽ khiến mô hình hiểu nhầm hai phe hòa nhau. [Hàm complete_10min](../src/analysis_data.py)
5. **Tách lịch sử trước khi chấm.** Với replay draft, dựng trạng thái ngay trước mỗi lượt, loại tướng đã bị khóa và đóng băng lịch sử trước series. Với mô hình phút 10, giữ các dòng cùng ván trong cùng tập. Nhánh Pro chia theo thời gian, nhánh Rank cũ thiếu thời gian sự kiện nên chia theo nhóm ván. [Thiết kế chia tập ML](../src/06_machine_learning/validation.py) · [Thiết kế replay](../reports/draft_accuracy_20261129/REPORT.md)

## 4. Ba kết quả nên trình bày

**Một câu hỏi thống kê.** Trong nhóm đội dẫn ít nhất 1.000 vàng ở phút 10, đội dẫn thắng 77,08% trên 951 ván Pro và 80,37% trên 657 ván Rank. Phép so sánh hai tỷ lệ cho p = 0,115. Ở ngưỡng 5%, mẫu này chưa đủ để kết luận hai tỷ lệ khác nhau. Thời lượng trung bình của chính hai nhóm là 31,5 và 25,0 phút. Đây là hai đại lượng khác nhau, cần trình bày thành hai câu hỏi riêng. [Bảng kết quả và số mẫu](../data/processed/hypothesis_test_2_snowball.csv)

**Một bài toán dự đoán.** Ở cuối draft, mô hình đoán đúng đội thắng 55,17%, thấp hơn mốc dự đoán theo tỷ lệ lớp trong tập huấn luyện (56,50%). Mô hình phút 10 đạt 67,18% và ROC-AUC 0,7413 trên tập đánh giá của nó. Hãy trình bày hai thời điểm dự đoán riêng. Hai tập đánh giá có thành phần khác nhau nên phép trừ hai điểm accuracy chưa đo được tác dụng riêng của mười phút thông tin. [Kết quả rà soát mô hình](../reports/project_review_20261127/REPORT.md)

**Một bài toán gợi ý.** Với 2.990 truy vấn trong 299 ván validation, hệ content-based so hồ sơ tuyển thủ với hồ sơ tướng cùng vị trí. Năm đặc trưng lần lượt là sát thương gây ra/phút, lính/phút, mắt cắm/phút, sát thương nhận/phút và tỷ trọng vàng kiếm được. Tướng thực tế lọt Top 5 ở 29,90% lượt, so với 46,52% khi xếp theo độ phổ biến và 48,39% khi xếp theo tần suất chọn của tuyển thủ. Kết luận có thể bảo vệ là hồ sơ tương đồng giải thích được phong cách, còn lịch sử chọn dự đoán hành vi tốt hơn ở phép thử này. [Bảng đối chứng](../reports/content_based_evaluation.md)

**Liên hệ với sản phẩm.** Trong thử nghiệm riêng về ban pha đầu Worlds, kết hợp ngữ cảnh và tần suất theo pha giúp Top 5 khớp 209/348 lượt, so với 167/348 của V5 và 220/348 của tần suất đơn thuần. Khi tính đều theo tướng, ba tỷ lệ tương ứng là 27,37%, 25,19% và 24,17%. Thước đo theo lượt ưu tiên chiến thuật phổ biến, còn thước đo theo tướng cho thấy mô hình phục vụ các tướng khác nhau ra sao. Đây là thử nghiệm ngoại tuyến trên tập đã xem. UI Pro vẫn dùng V5. [Thực nghiệm và giới hạn](../reports/draft_accuracy_20261129/REPORT.md)

## 5. Gợi ý trình bày cho nhóm ba người trong 10 phút

| Thời gian | Người trình bày và nội dung | Minh họa và câu chuyển |
|---|---|---|
| 0–3 phút | **Người 1 · Nguồn và làm sạch.** Mở bằng câu hỏi “Một ván có mười tuyển thủ. Đếm mười dòng đó như mười ván sẽ sai thế nào?”. Đi theo một mã ván từ CSV qua bảng đội đến tập phút 10. | Chiếu sơ đồ ngắn **CSV/API → SQLite → bảng sạch theo câu hỏi**. Chốt bằng con số 3.000 → 2.431 và giải thích 569 ván. |
| 3–6 phút | **Người 2 · SQL, thống kê và biểu đồ.** Mở biểu đồ chênh lệch vàng, giải thích dấu âm theo góc nhìn Blue. Sau đó đặt câu hỏi liệu đội dẫn 1.000 vàng ở Rank có thắng thường xuyên hơn ở Pro. | Chiếu đúng một hàng của bảng kiểm định, chỉ vào số ván trước khi đọc tỷ lệ và p-value. Chuyển ý: “Đó là mô tả theo nhóm. Nếu cần dự đoán từng ván thì sao?” |
| 6–9 phút | **Người 3 · Mô hình và hệ gợi ý.** So Draft với mốc 56,50%; trình bày kết quả phút 10. Sau đó mở một lượt Pro, chỉ ra năm ứng viên, tướng bị khóa và bằng chứng lịch sử. | Giải thích hai chữ “đúng”: mô hình dự đoán đúng **đội thắng**, hệ gợi ý đoán trúng **tướng được chọn**. Nếu mạng hoặc UI gián đoạn, dùng bảng so sánh ở mục 4. |
| 9–10 phút | **Cả nhóm · Kết luận.** Chốt bằng một quyết định thiết kế có số liệu: giữ hai nguồn Pro/Rank riêng và kiểm tra mô hình với một mốc đơn giản trước khi đổi cách gợi ý. | Nếu được hỏi vì sao chưa tối ưu toàn bộ draft, giải thích rằng dữ liệu chỉ ghi lựa chọn thực tế và kết quả của trận đã chơi. Muốn biết kết quả của một lựa chọn khác cần phép đánh giá khác. |

Phân chia trên là đề xuất phân vai **thuyết trình**. Khi ghi đóng góp cá nhân trong hồ sơ nộp, nhóm điền người thực sự phụ trách từng phần.

## 6. Giới hạn & Hướng phát triển (cập nhật 08/12/2026)

- **Giới hạn Cold-Start / Dịch chuyển Meta sớm (`1–3` trận đầu):** Hệ thống gợi ý vận hành thuần trên thống kê quan sát từ dữ liệu trận giải đã nạp vào SQLite (`lol_live_data.db`), với cửa sổ `60` ngày (`half_life = 21` ngày) và ngưỡng đủ mẫu `min_games = 5` (chỉ gỡ rào xếp cuối cho các bài cũ từng dày lịch sử nhiều mùa `w_arch ≥ 50`). Vì vậy, khi một cặp bài dị mới chỉ xuất hiện `1–3` trận, mô hình không thể tự kết luận đó là meta mới hay chỉ là lựa chọn đột biến đơn lẻ — thực tế trên toàn bộ **Worlds 2026 (`110` ván, `1.100` lượt chọn)**, nhóm chọn lệch vai trò phụ (`role_share < 25%`) chỉ chiếm **`2,64%` (`29/1.100`)**, còn Pháp sư/bài dị đường dưới chiếm `4,1%` (`9/220`: `Ziggs 6`, `Cassiopeia 1`, `Taliyah 1`, `Mel 1`) và hỗ trợ dị chiếm `5,0%` (`11/220`: `Camille 3`, `Shen 3`, `Poppy 2`, `Pyke 2`, `Elise 1`). Giữ ngưỡng thận trọng giúp bảo vệ ~95% luồng draft tiêu chuẩn; còn khi HLV muốn đón đầu meta mới ở `0–4` trận, giao diện hỗ trợ sẵn **`+ Mục tiêu`** và **Chọn tay** (Human-in-the-loop).
- **Hướng phát triển (dự kiến, chưa triển khai):** (1) dùng tốc độ tăng pick/ban trên patch mới ở dữ liệu **Rank Cao thủ/Thách đấu** làm tín hiệu cảnh báo meta sớm trước khi bùng nổ ở giải Pro; (2) bổ sung cửa sổ phát hiện gia tốc ngắn hạn (7 ngày / 15–20 ván gần nhất và tỷ lệ cấm tăng đột biến) song song với nền 60 ngày; (3) tích hợp đặc trưng thay đổi **Patch Notes (buff/nerf)** để giảm độ trễ ở những trận đầu của bản cập nhật mới. Chi tiết đối chiếu ghi tại [Sổ kiến thức báo cáo](TONG_HOP_KIEN_THUC_VA_MO_RONG_BAO_CAO.md).
