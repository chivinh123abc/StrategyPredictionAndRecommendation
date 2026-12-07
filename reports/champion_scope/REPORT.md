# Rà soát toàn bộ tướng trong dự án · 29/11/2026

## Kết quả kiểm kê

Kho Pro có 3.000 ván tại sáu giải, 30.000 dòng tuyển thủ và 29.995 lượt cấm có tên tướng. Đối chiếu với danh mục Data Dragon 16.20.1 gồm 173 tướng cho thấy 159 tướng có lượt chọn và 140 tướng có lượt cấm. Cả 173 tướng đều có dòng trong [bảng tổng thể](champions.csv), kể cả khi số quan sát bằng 0. [Bảng theo giải, patch và lượt cấm](ban_counts.csv) giữ số đếm gốc.

Để đếm vị trí bị cấm, dùng vai trò xuất hiện ở ít nhất 60% lượt pick của tướng trên cùng patch, với ít nhất 5 lượt pick. Đây là suy luận hồi cứu. Trong 5.995 chuỗi có đủ năm tên tướng ban của một đội, 1.514 chuỗi có ít nhất một vai trò chưa xác định. Trong 4.481 chuỗi xác định được trọn vẹn, có 10 chuỗi tập trung một vị trí, 542 chuỗi nhắm hai vị trí, 2.313 chuỗi nhắm ba, 1.485 nhắm bốn và 131 nhắm năm. Ba hoặc bốn vị trí chiếm 84,76%. Con số này phụ thuộc cách xử lý tướng flex và mẫu số đã lọc.

## Đường chạy được rà và thay đổi

Quét 220 tệp mã, notebook, kiểm thử và script thí nghiệm. Đối chiếu chuỗi tên với danh mục, kiểm tra các vị trí sử dụng và lần theo nhánh chạy. Trong `web/src`, từ `brand` là tên lớp giao diện. Notebook minh họa có tên tướng cụ thể. Quét tĩnh chỉ là một lớp kiểm tra. Đối chứng trên dữ liệu và kiểm thử đầu vào xác nhận hành vi. [Kiểm kê mã](source_inventory.json).

| Phạm vi | Phát hiện và xử lý |
|---|---|
| Thu thập, làm sạch, SQL, Rank workspace, FastAPI, giao diện và scorer Pro hiện hành | Kiểm tra trực tiếp mã dưới `src`, cấu hình, truy vấn và `web/src`. Các bộ lọc tướng do người dùng chọn, gợi ý theo vai trò, ngưỡng mẫu và khóa Fearless có mục đích nghiệp vụ. Không phát hiện luật riêng theo tên quyết định điểm trong scorer Pro hiện hành. |
| Bảng lượt ban Pro và Rank trong engine cũ | Hai bộ lọc xếp một tên tướng hợp lệ vào danh sách đánh dấu dữ liệu trống. Trong kho Pro có 159 lượt ban tên này. Đã dùng chung tập dấu hiệu thiếu dữ liệu và kiểm tra cả 173 tướng qua hai hàm xuất bảng. So với dữ liệu gốc, bảng Pro khớp đủ 17.999 lượt pha đầu và 11.996 lượt pha sau. [Kiểm tra đối chiếu](runtime_checks.json) |
| Suy vị trí trong recommender cũ | Bỏ cộng 5 lượt chơi giả khi bảng chuyên gia khớp vị trí, bỏ gán 1 lượt khi hết bằng chứng và bỏ thưởng 40 điểm khi suy vị trí đối thủ. Vai trò thiếu lịch sử trả danh sách rỗng. |
| Định danh và đầu vào CLI | Dùng ID/tên chính thức từ cùng danh mục. Trước đây một tên hợp lệ nhưng ngoài từ vựng của mô hình có thể được thay bằng một tướng khác. Bỏ đường khớp chuỗi con mơ hồ và các đội hình đặt sẵn trong lệnh dự đoán thường. Demo có thể lấy đội hình từ dữ liệu. |
| Phân tích đội hình và K-Means | Thay bảng chấm điểm từng tên và vector mặc định cho tướng thiếu bằng năm thông số cùng nguồn cho toàn danh mục: máu, giáp, kháng phép, tầm đánh và tốc độ di chuyển cơ bản. Thẻ đội hình báo giá trị trung bình; bộ phân cụm chuẩn hóa năm trục trước khi fit. Tên lạ trả thiếu dữ liệu. Nhánh kiểm tra cấu trúc đội hình chỉ báo bằng chứng danh mục về tầm đánh. Các kết luận về khắc chế, chủ lực và thời điểm mạnh theo điểm chuyên gia cũ đã được rút khỏi đầu ra. |
| Tiêu chí chọn phương pháp | Evaluator ban cũ mặc định chạy đánh giá lại toàn bộ nhãn. Giữ năm điều kiện đối chứng chung, thêm macro Top 5 và độ phủ ứng viên trên cả validation và test. Gate theo một tướng chỉ còn trong đường tái lập thí nghiệm lưu trữ có cờ tường minh. Kết quả trước đây và protocol đã đóng băng được giữ để truy vết. |
| Notebook, test và báo cáo ca cụ thể | Ví dụ có tên trong notebook EDA/content-based, fixture UI, ca hồi quy và báo cáo theo yêu cầu vẫn dùng để minh họa hoặc tái hiện. Một ca không đại diện cho kết quả toàn bộ tướng. Quy tắc này đã ghi ở AGENTS.md và AI_RULES.md. |

## Đối chứng toàn bộ lượt cấm có thể tái dựng

So hai cách trên cùng tập ứng viên từng bị ban trong **cùng pha, giải và patch**, còn hợp lệ ở lượt hiện tại. Cách cơ sở dùng tần suất theo pha. Cách thử đếm có điều kiện theo tướng đội mình vừa cấm, làm trơn về tần suất theo pha bằng 10 quan sát giả. Khóa lịch sử trước lúc series bắt đầu, cần ít nhất 10 ván đã kết thúc. Các lượt không thể tái dựng theo luật Fearless hoặc chưa đủ lịch sử bị loại. Tướng thực tế ngoài tập ứng viên được tính là trượt.

| Phép đo trên 22.170 lượt, 2.217 ván, 818 series, 26 patch, 6 giải | Tần suất theo pha | Thêm tướng vừa cấm |
|---|---:|---:|
| Top 1 | 15,53% | 14,60% |
| Top 5 | 10.261 (46,28%) | 9.870 (44,52%) |
| Top 5 trung bình đều trên 133 tướng có nhãn | 20,81% | 20,75% |
| Top 5 pha đầu / pha sau | 59,62% / 26,29% | 57,59% / 24,92% |
| Độ phủ ứng viên | 85,90% | 85,90% |

35 tướng tăng số lượt đúng Top 5, 51 bằng và 47 giảm. Tần suất gắn với đúng tên tướng vừa cấm làm mất ròng 391 lượt đúng. Thử nghiệm này chưa đo lợi ích của việc xét vị trí đối thủ còn mở, đội hình đã lộ hoặc độ sâu bể tướng. Đây là đánh giá truy hồi, chưa đo khả năng thắng. [Số liệu từng nhóm](overview.json) · [Hạng của từng lượt](replay.csv).

Trong đối chứng cũ gồm 522 lượt ban pha đầu, phương án lai vẫn chưa đủ điều kiện áp dụng sau khi bỏ gate riêng một tướng. Trên validation, macro Top 5 giảm từ 34,53% xuống 23,40%; trên test tăng từ 25,19% lên 28,91%. [Đánh giá lại và toàn bộ điều kiện](frozen_gate.json).

## Minh chứng và tái lập

Đã chạy đủ 246 kiểm thử Python, tất cả đạt (212,749 giây). TypeScript/Vite build đạt. Demo CLI dùng đội hình lấy từ dữ liệu và trả được cụm. Log test có cảnh báo SQLite về kết nối chưa đóng và XGBoost về chuyển thiết bị khi dự đoán. [Log kiểm thử](tests.log).

- Chạy `.venv/Scripts/python.exe reports/champion_scope/audit.py` để đối chiếu độ phủ, mẫu ban, macro và kết quả theo tướng.
- Chạy `.venv/Scripts/python.exe src/06_machine_learning/cluster_archetypes.py --train` để tái lập [thống kê K-Means](clusters.json) và [hình PCA](team_clusters.png) trên 6.000 đội hình. Artifact mới là `models/team_base_stats_kmeans.pkl`. Phép phân cụm mô tả đội hình qua cùng một phiên bản danh mục; thay đổi chỉ số giữa các patch, trang bị và kỹ năng trong trận chưa được mô hình hóa. Mô hình thắng/thua Draft và Snowball là hai bài toán riêng.
- Chạy `.venv/Scripts/python.exe -m unittest discover -s tests -p test_champion_scope.py` để kiểm tra danh mục, định danh, thiếu dữ liệu, hoán vị đội hình, suy vị trí và tương thích đặc trưng model.
