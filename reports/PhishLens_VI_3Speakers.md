# PhishLens — Phát hiện website giả mạo bằng học máy

Kịch bản tiếng Việt cho nhóm N23DCAT034 · 21 trang · 3 người trình bày

Lương Chí Vinh trình bày trang 01–07, Phạm Minh Khang trình bày trang 08–14 và Dư Hoàng Phi trình bày trang 15–21.

## Trang 01/21 · Lương Chí Vinh — Phát hiện website giả mạo bằng học máy

*Giới thiệu nhóm và mời khán giả thử nhận diện liên kết giả mạo.*

Em xin chào cô và các bạn. Em là Lương Chí Vinh. Hôm nay, em cùng Phạm Minh Khang và Dư Hoàng Phi trình bày PhishLens, đồ án môn Nhập môn Khoa học dữ liệu tại PTIT. Nhóm dùng học máy để nhận diện những liên kết có nguy cơ dẫn tới trang giả mạo. Khi một mô hình đạt điểm rất cao, làm sao biết nó thực sự nhận ra dấu hiệu giả mạo hay chỉ học được cách người ta thu thập dữ liệu? Trước khi xem kết quả, mời cô và các bạn thử nhận diện hai liên kết có trong bộ dữ liệu của nhóm.

**Nguồn đối chiếu**  
báo cáo N23DCAT034.pdf, trang 1–2. Thứ tự trình bày theo kế hoạch của nhóm.

## Trang 02/21 · Lương Chí Vinh — Theo bạn, liên kết nào là giả mạo?

*Mời khán giả giơ tay chọn A, B hoặc cần thêm thông tin. Dừng vài giây và để dành đáp án cho trang 4.*

Giả sử bạn vừa nhận được một trong hai liên kết trên màn hình. Bạn nghi ngờ liên kết nào hơn? Bạn nào chọn A? Ai chọn B? Có bạn nào cảm thấy chưa đủ thông tin để quyết định không? Cả hai đều dùng HTTPS, có tiền tố www và dẫn đến trang chủ. Chỉ dựa vào những dấu hiệu này, chúng ta chưa thể phân biệt hai nhãn. Vậy khi URL giả mạo có cùng định dạng với trang chủ hợp lệ, mô hình còn nhận ra được bao nhiêu trường hợp? Muốn trả lời câu hỏi đó, trước tiên nhóm cần tìm một bộ dữ liệu có cả URL gốc và nhãn đi kèm.

**Nguồn đối chiếu**  
PhiUSIIL_Phishing_URL_Dataset.csv, dòng dữ liệu 2 và 333 tính sau tiêu đề. Nhãn mô tả bản ghi tại thời điểm thu thập. Nhóm không đánh giá trạng thái hiện tại của hai website.

## Trang 03/21 · Lương Chí Vinh — Vì sao nhóm chọn PhiUSIIL (UCI 967) để đánh giá mô hình?

*Chỉ vào hai ảnh UCI rồi so sánh các nguồn trong bảng.*

Nhóm cần URL có nhãn và còn nguyên chuỗi gốc. Hai bộ UCI 327 và 379 cung cấp các thuộc tính đã mã hóa. Với PhiUSIIL, nhóm có thể tự tách giao thức, tên miền và đường dẫn từ URL. Prasad và Chandra công bố bộ dữ liệu này năm 2024. Tệp CSV gồm 235.795 dòng dữ liệu và 56 cột, kể cả mã định danh và nhãn. Nhóm kiểm tra mã SHA-256 của tệp tải về rồi so sánh CSV sau giải nén với bản lưu trong dự án. Hai bản trùng khớp từng byte. Để tái hiện kết quả, còn cần đúng mã nguồn, cách chia tập và môi trường chạy.

**Nguồn đối chiếu**  
các bộ UCI 967, 327 và 379, src/download_data.py và data/raw/phiusiil_uci_967.zip.

## Trang 04/21 · Lương Chí Vinh — PhiUSIIL ghi nhận A hợp lệ, B giả mạo

*Công bố đáp án của câu hỏi mở đầu rồi chỉ ra các trường dễ làm lộ nhãn.*

Theo PhiUSIIL, đáp án là B. Dòng 333 mang nhãn giả mạo, còn liên kết A ở dòng 2 mang nhãn hợp lệ. Nhãn gốc mô tả thời điểm thu thập, chưa cho biết tình trạng hiện nay của hai website. Cả hai dòng đều có độ dài ghi nhận bằng 23 và cùng cờ HTTPS. Nhóm chú ý đến hai trường có thể làm bài toán dễ hơn một cách bất thường. Toàn bộ URL hợp lệ cùng 786 URL giả mạo có chỉ số tương đồng bằng 100. Do chưa xác minh được danh sách tham chiếu, nhóm loại chỉ số này. Nhóm cũng loại tên tệp vì tiền tố mw xuất hiện ở 36.286 bản ghi giả mạo và không xuất hiện ở lớp hợp lệ. Khi huấn luyện, nhóm đổi nhãn để số 1 đại diện cho URL giả mạo.

**Nguồn đối chiếu**  
CSV gốc của PhiUSIIL, các dòng 1, 2, 12 và 333 tính sau tiêu đề, thống kê tiền tố mw trong FILENAME và reports/logs/phase1_audit_summary.json.

## Trang 05/21 · Lương Chí Vinh — Mọi URL hợp lệ trong PhiUSIIL đều có cùng định dạng

*Đọc tỷ lệ theo từng hàng và chỉ rõ mẫu số.*

Trong 134.850 URL hợp lệ, cả 134.850 đều là trang chủ dùng HTTPS, có tiền tố www, không có đường dẫn con, truy vấn hay phần neo. Nhóm chấp nhận dấu gạch chéo cuối địa chỉ. Trong 100.945 URL giả mạo, chỉ có 1.038 URL cùng định dạng, tương đương 1,03%. Với HTML, không bản ghi hợp lệ nào có dưới 102 dòng. Trong khi đó, 77.508 bản ghi giả mạo dưới ngưỡng này, gồm 26.357 bản ghi chỉ có hai dòng. Chưa thể kết luận các trang đó đã ngừng hoạt động. Nếu chỉ xét mẫu có ít nhất 102 dòng, AUC của LargestLineLength giảm từ 0,8163 xuống 0,5201.

**Nguồn đối chiếu**  
các trường LineOfCode và URL trong CSV gốc cùng reports/logs/phase2_eda_summary.json. Biểu đồ phân tích gốc dùng cờ IsHTTPS đi kèm dữ liệu.

## Trang 06/21 · Lương Chí Vinh — Cờ IsHTTPS sai ở 493 URL giả mạo

*Phân biệt cờ có sẵn với giao thức đọc trực tiếp từ URL.*

Trong lớp giả mạo, tệp CSV đánh dấu 49.689 bản ghi có IsHTTPS bằng 1. Khi đọc trực tiếp đầu chuỗi, nhóm chỉ đếm được 49.196 URL bắt đầu bằng https://. Tất cả 493 trường hợp còn lại dùng HTTP và chứa chuỗi chữ https ở phía sau. Trong số đó, 305 URL có cả cụm https:// trong phần truy vấn. Chưa đủ bằng chứng để khẳng định cách bộ trích xuất gốc hoạt động. Nhóm còn thấy 187.151 dòng lệch độ dài, trong đó 187.149 dòng có chuỗi gốc dài hơn một ký tự. Nhóm bỏ IsHTTPS và ghi nhận riêng sai lệch của URLLength.

**Nguồn đối chiếu**  
các trường URL, URLLength, IsHTTPS, label trong CSV gốc và bảng 3 của báo cáo. URLLength vẫn được dùng trong thí nghiệm chính.

## Trang 07/21 · Lương Chí Vinh — Các URL cùng nhóm tên miền được đưa vào cùng một tập

*Giải thích cách chia theo nhóm rồi chuyển lời cho Khang.*

Nhóm chuyển URL về chữ thường, bỏ giao thức, tiền tố www và dấu gạch chéo cuối nhưng giữ đường dẫn con. Có 43 khóa chuẩn hóa mang nhãn mâu thuẫn. Sau khi loại 86 dòng liên quan và 3.962 dòng trùng, còn 231.747 mẫu. Chia ngẫu nhiên khiến 9.316 mẫu kiểm thử trùng nhóm tên miền với dữ liệu huấn luyện. Nhóm chia dữ liệu thành bảy phần có cân đối nhãn, dùng năm phần để huấn luyện, một để xác thực và một để kiểm thử. Các tập không trùng nhóm theo khóa của dự án. Khóa gần đúng này vẫn có thể bỏ qua các trang liên quan. Tiếp theo, mời Khang trình bày cách chọn đặc trưng.

**Nguồn đối chiếu**  
src/phase3_cleaning_split.py, reports/logs/phase3_cleaning_summary.json và reports/logs/phase8_bias_study.json.

## Trang 08/21 · Phạm Minh Khang — F1 thay đổi thế nào khi bỏ các đặc trưng HTML?

*So sánh các hàng trong cùng thí nghiệm Random Forest.*

Cảm ơn Vinh. Em là Phạm Minh Khang. Từ 50 đặc trưng dạng số, nhóm bỏ chỉ số tương đồng và còn 49 biến. Tiếp theo, nhóm bỏ cờ HTTPS cùng hai biến dư thừa để có 46 đặc trưng ở nhánh A. Random Forest vẫn đạt F1 trên tập xác thực là 0,9985. Khi bỏ thêm 27 đặc trưng HTML, nhánh B chỉ còn 19 đặc trưng URL và F1 giảm xuống 0,9342. Trang tiếp theo dùng cấu hình mô hình khác. Nhóm cũng thử phiên bản 17 biến vì chưa rõ nguồn gốc của hai đặc trưng xác suất đi kèm dữ liệu.

**Nguồn đối chiếu**  
reports/logs/phase4_feature_selection.json, mục ablation_validation. Giai đoạn 8 còn thử bỏ TLDLegitimateProb và URLCharProb.

## Trang 09/21 · Phạm Minh Khang — HistGradientBoosting đạt F1 cao nhất với 19 đặc trưng URL

*Nêu tiêu chí chọn mô hình và ngưỡng trước khi mở tập kiểm thử.*

Ở giai đoạn 5, nhóm so sánh năm mô hình trên cùng 19 đặc trưng và 33.108 mẫu xác thực. Mô hình luôn chọn lớp đa số không phát hiện URL giả mạo nào nên F1 của lớp giả mạo bằng 0. Sau khi chọn ngưỡng, hồi quy logistic đạt 95,17%, cây quyết định đạt 98,33% và Random Forest đạt 99,49%. HistGradientBoosting đứng đầu với 99,75%. Mô hình này có thể học tương tác giữa các đặc trưng, dù thí nghiệm chưa tách được nguyên nhân cụ thể giúp nó dẫn đầu. Nhóm chọn ngưỡng 0,38 trên tập xác thực để dùng cho bước kiểm thử.

**Nguồn đối chiếu**  
reports/logs/phase5_model_development.json, mục track_b_url_only_19. Dự án dùng tên PR-AUC cho chỉ số average precision.

## Trang 10/21 · Phạm Minh Khang — Kiểm thử trên 33.110 URL thuộc 24.331 nhóm tên miền

*Đọc hàng cuối và giải thích hai loại lỗi.*

Tập kiểm thử có 33.110 URL thuộc 24.331 nhóm tên miền gần đúng. Khi có thêm đặc trưng trang web, HistGradientBoosting đạt F1 99,91%. Khi chỉ dùng 19 đặc trưng URL, F1 đạt 99,71%. Trong 13.850 URL giả mạo, mô hình phát hiện 13.801 và bỏ sót 49. Ngoài ra, 32 URL hợp lệ bị báo nhầm. Điểm xác thực và kiểm thử khá gần nhau, nhưng cả hai tập đều đến từ PhiUSIIL. Chỉ riêng kết quả này chưa đủ để loại trừ hiện tượng quá khớp hoặc dự đoán hiệu quả ở nguồn khác. Nhóm xem kỹ 49 ca bỏ sót để tìm điểm chung.

**Nguồn đối chiếu**  
reports/logs/phase6_test_evaluation.json, mục test_at_val_best_f1 và bảng ảo test_scores trong SQLite, mô hình url19. Các chỉ số đã làm tròn.

## Trang 11/21 · Phạm Minh Khang — Mô hình phát hiện 76 trong 119 trang chủ giả mạo

*Đặt tỷ lệ phát hiện của nhóm trang chủ cạnh F1 toàn tập.*

Quay lại hai liên kết mở đầu, nhóm xét các URL giả mạo cùng dạng trang chủ HTTPS có tiền tố www. Trong 1.038 trang chủ giả mạo ban đầu, còn 744 sau làm sạch và 119 thuộc tập kiểm thử. Mô hình phát hiện 76, bỏ sót 43, tức tỷ lệ phát hiện chỉ đạt 63,87%. Nhóm lấy mẫu lại từ 103 nhóm tên miền để ước lượng khoảng tin cậy từ 53,51% đến 73,11%. Với 13.731 URL giả mạo còn lại, tỷ lệ phát hiện đạt 99,96%. Một quy tắc coi mọi URL có dạng trang chủ này là hợp lệ bỏ sót cả 119 ca mà vẫn đạt F1 chung 99,57%. Dữ liệu cho thấy chúng giống nhau về định dạng, chưa đủ để xác định kỹ thuật tấn công từng trường hợp.

**Nguồn đối chiếu**  
reports/logs/phase8_bias_study.json với 10.000 lần lấy mẫu bootstrap, test_scores trong SQLite, hình 5 và bảng 9 của báo cáo.

## Trang 12/21 · Phạm Minh Khang — Ba bộ dữ liệu bổ sung cung cấp 1.242.541 dòng trước khi lọc

*Giải thích vì sao phải tìm thêm đường dẫn hợp lệ.*

Trong PhiUSIIL, mọi URL hợp lệ đều là trang chủ. Muốn học cách phân biệt đường dẫn con, nhóm cần thêm đường dẫn hợp lệ từ hai bộ Kaggle. Bảng ghi số dòng trước khi lọc. Bộ Kaggle thứ nhất có cả mã độc và các trang bị thay đổi giao diện trái phép. Nhóm chỉ giữ hai lớp hợp lệ và giả mạo. Bộ thứ hai có thêm tuổi tên miền và DNS để làm thí nghiệm riêng. Nhóm dành Mendeley cho kiểm thử và không dùng để chọn ngưỡng. Kết quả gộp dùng 44.530 đường dẫn từ Kaggle và Mendeley. Nhóm xét riêng 2.061 đường dẫn giả mạo từ PhiUSIIL. Năm công bố có thể khác năm thu thập từng URL.

**Nguồn đối chiếu**  
reports/external_study.md, reports/infrastructure_study.md, reports/scope_study.md và reports/logs/scope_study.json. Con số 130.195 tên miền thuộc bước chuẩn bị dữ liệu hạ tầng.

## Trang 13/21 · Phạm Minh Khang — Vì sao cần kiểm tra dữ liệu tuổi tên miền và DNS bị thiếu?

*Phân biệt tác động của dữ liệu thiếu với tác động của giá trị thực.*

Trên 19.196 mẫu kiểm thử, mô hình dùng đặc trưng tên miền và Tranco đạt F1 90,02%. Chỉ cần thêm hai cờ cho biết có dữ liệu tuổi tên miền và DNS hay không, F1 đã tăng lên 96,37%. Như vậy, tình trạng thiếu dữ liệu đã chứa thông tin về nhãn. Để giảm ảnh hưởng này, nhóm xét các mẫu đầy đủ, gồm 42.618 mẫu huấn luyện, 9.418 mẫu xác thực và 8.818 mẫu kiểm thử. Thêm tuổi và DNS giúp F1 tăng từ 88,84% lên 90,37%, chênh 1,54 điểm phần trăm trước làm tròn. Riêng trên UCI 327, thêm trường SSL giúp F1 tăng từ 78,45% lên 90,53%. Bản demo không kiểm tra chứng chỉ trực tiếp.

**Nguồn đối chiếu**  
reports/logs/infrastructure_study.json, các mục experiments.new_test, matched và ssl_control. Thí nghiệm SSL dùng kiểm định chéo 5 phần trên UCI 327.

## Trang 14/21 · Phạm Minh Khang — Mô hình tên miền phụ giảm 74% cảnh báo nhầm mức cao

*Nêu cả số cảnh báo nhầm giảm và số ca cần kiểm tra tăng. Chuyển lời cho Phi.*

Mô hình tên miền dùng 21 đặc trưng cấu trúc và bốn thứ hạng. Mô hình đường dẫn dùng 18 đặc trưng, độc lập với điểm tên miền. Với tên miền phụ, nhóm kết hợp mô hình cây với hồi quy logistic dùng TF-IDF ký tự. Trên 12.184 mẫu, v2 giảm số cảnh báo nhầm mức cao từ 360 xuống 92, nhưng số ca cần kiểm tra tăng từ 987 lên 1.837. Ở v2.1, miền cha rủi ro thấp phải thuộc 10.000 hạng đầu ở cả hai thời điểm và không thuộc nền tảng dùng chung. Quy tắc này chuyển một ca hợp lệ sang mức thấp. Vì nhóm đã xem kết quả kiểm thử khi điều chỉnh, cần đánh giá lại trên dữ liệu mới. Mời Phi trình bày phần SQL.

**Nguồn đối chiếu**  
src/subdomains.py, hàm inherit và reports/logs/scope_study.json. F1 nhị phân dùng một ngưỡng. Giao diện dùng hai ngưỡng để chia ba mức rủi ro.

## Trang 15/21 · Dư Hoàng Phi — Dùng SQL kiểm tra 231.747 mẫu và 132.440 dự đoán

*Đọc kết quả truy vấn SQL cho nhóm 119 trang chủ giả mạo.*

Cảm ơn Khang. Em là Dư Hoàng Phi. Nhóm dùng SQLite để đối chiếu trực tiếp số liệu trên biểu đồ. Bảng cases có 231.747 bản ghi sau làm sạch. Mỗi phương án trong bốn phương án tạo ra 33.110 dự đoán kiểm thử, tổng cộng 132.440 dòng. Bảng ảo test_scores nối cases, variants và predictions. Truy vấn trên màn hình đếm số ca phát hiện và bỏ sót trong 119 trang chủ giả mạo. Quy tắc định dạng không phát hiện ca nào, còn mô hình 19 đặc trưng phát hiện 76 ca. Cơ sở dữ liệu nghiên cứu lưu mã định danh và trường đã xử lý. Ứng dụng có cơ sở dữ liệu riêng để lưu tối đa 100 kết quả tên miền.

**Nguồn đối chiếu**  
sql/schema.sql, sql/metrics.sql, src/phase8_bias_study.py, src/demo_server.py và cơ sở dữ liệu data/processed/phiusiil.sqlite.

## Trang 16/21 · Dư Hoàng Phi — Năm hồ sơ gần nhất có thường trùng nhãn với mẫu cần tra?

*Dùng hồ sơ 170345 để giải thích vì sao các nhãn tương tự chỉ dùng tham khảo.*

Nhóm chọn một hồ sơ đại diện cho mỗi nhóm trong 121.702 nhóm huấn luyện. Sau khi biến đổi và chuẩn hóa 17 đặc trưng URL, nhóm dùng độ tương đồng cosin để tìm năm hồ sơ gần nhất. Với 1.000 truy vấn xác thực ngẫu nhiên, 4.890 trong 5.000 cặp trùng nhãn. Với 104 trang chủ giả mạo, chỉ 317 trong 520 cặp trùng nhãn, tức 60,96%. Ở hồ sơ 170345, cả năm điểm tương đồng đều trên 0,99 nhưng chỉ hai hồ sơ có nhãn giả mạo. Ứng dụng đối chiếu riêng bằng 14 đặc trưng tên miền. Các nhãn hiển thị không tham gia tính điểm rủi ro.

**Nguồn đối chiếu**  
src/case_recommendations.py, src/demo_model.py và kết quả nối recommendations với cases. Mức kỳ vọng ngẫu nhiên dựa trên phân bố nhãn trong kho tham chiếu huấn luyện.

## Trang 17/21 · Dư Hoàng Phi — F1 của mô hình tên miền dao động từ 60,33% đến 93,05%

*Tách kết quả trên từng nguồn khỏi phép kiểm tra độ phổ biến.*

Trên 49.904 mẫu kiểm thử tên miền, F1 chung đạt 81,42%. Theo từng nguồn, kết quả thấp nhất là 60,33% trên Mendeley và cao nhất là 93,05% trên Kaggle URL Features. Mô hình đường dẫn đạt F1 63,76% trên tập riêng gồm 44.530 đường dẫn. Nhóm cũng kiểm tra các trang chủ gốc quan sát được trong 10.000 tên miền dẫn đầu Tranco năm 2026. Có 320 trong 323 trang chủ hợp lệ và 7 trong 8 trang chủ giả mạo được chấm rủi ro thấp. Tám ca là quá ít để ước lượng tỷ lệ lỗi ổn định. Tuy vậy, một tên miền phổ biến vẫn có thể nhận điểm thấp khi bản ghi lưu trữ mang nhãn giả mạo.

**Nguồn đối chiếu**  
reports/logs/scope_study.json, reports/logs/scope_audit.json, mục observed_homepages và src/audit_scopes.py. Nhóm đã xem kết quả kiểm thử trong quá trình phát triển.

## Trang 18/21 · Dư Hoàng Phi — Khi nào PhishLens đề nghị kiểm tra thêm một liên kết?

*Minh họa việc thêm hoặc bỏ đường dẫn /docs.*

Hai liên kết lúc mở đầu đều dẫn đến trang chủ. Nếu thêm một đường dẫn con thì ứng dụng đánh giá thế nào? Ở ví dụ thứ nhất, tên miền có điểm 5,86 trên 100, còn /docs có điểm 28,64 và cần kiểm tra thêm. Xóa /docs thì điểm tên miền vẫn giữ nguyên. Ở ví dụ thứ hai, tên miền phụ đạt 78,59, thuộc mức cao. Đường dẫn đạt 32,72, thuộc mức cần kiểm tra. Bảng ghi hai chữ số thập phân, giao diện hiển thị một chữ số, còn ứng dụng dùng giá trị chưa làm tròn để so với ngưỡng. Trình duyệt gửi phần gốc của URL và 18 đặc trưng số đến máy chủ cục bộ. Nhóm đã kiểm tra rằng trình duyệt không gửi nguyên văn đường dẫn hay truy vấn và không kết nối tới trang đích.

**Nguồn đối chiếu**  
web/app.js, web/public/app.js, web/smoke.mjs, src/demo_server.py và reports/logs/scope_study.json. Hai địa chỉ là ví dụ minh họa do nhóm tạo.

## Trang 19/21 · Dư Hoàng Phi — Phân công của nhóm và kết quả kiểm tra

*Trình bày phân công mà nhóm đã xác nhận và phạm vi kiểm thử.*

Theo phân công trong báo cáo, Vinh điều phối dự án và chuẩn bị dữ liệu, đóng góp 40%. Khang phụ trách mô hình học máy và GitHub, đóng góp 30%. Em phụ trách SQL, giao diện và kiểm thử, đóng góp 30%. Cột trình bày cho biết từng người phụ trách những trang nào. Nhóm đã chạy 31 kiểm thử Python trong bảy mô-đun, kiểm tra thao tác trên trình duyệt Chrome và đối chiếu các tệp minh chứng với mã băm đã lưu. Các kiểm thử này bao quát những hành vi cụ thể của ứng dụng. Kết quả đo khi cài đặt ở môi trường khác vẫn có thể thay đổi.

**Nguồn đối chiếu**  
trang 2 của báo cáo, thư mục tests/, web/smoke.mjs, requirements-demo.txt, PhishLens.cmd và gói minh chứng.

## Trang 20/21 · Dư Hoàng Phi — PhishLens còn cần cải thiện ở đâu?

*Ghép mỗi hạn chế ở cột trái với đề xuất tương ứng ở cột phải.*

PhishLens chấm điểm mà không mở trang đích nên có thể bỏ qua một biểu mẫu đăng nhập giả ngay trên trang. Nhóm đề xuất thử thêm HTML và dữ liệu hạ tầng đã lưu để xem khả năng phát hiện có cải thiện không. F1 tên miền còn thay đổi đáng kể giữa các nguồn. Một số thứ hạng phổ biến có sau thời điểm ghi nhận URL. Vì vậy, nhóm muốn cố định mô hình rồi thử trên nguồn mới, chỉ dùng thông tin có sẵn vào ngày thu thập. Hơn một nửa đường dẫn vẫn cần kiểm tra thêm. Khi chỉnh ngưỡng để giảm khối lượng này, cần theo dõi cả số URL giả mạo bị xếp vào mức thấp.

**Nguồn đối chiếu**  
bảng 10 và hình 6 trong báo cáo, reports/logs/scope_study.json và reports/infrastructure_study.md. Có 22.723/49.904 tên miền và 23.404/44.530 đường dẫn cần kiểm tra. Cột phải là đề xuất.

## Trang 21/21 · Dư Hoàng Phi — Điểm thấp chưa đủ để xác nhận website an toàn

*Trở lại câu hỏi mở đầu và mời đặt câu hỏi.*

Điểm rủi ro thấp chưa đủ để xác nhận một website an toàn. Trên PhiUSIIL, 43 trong 49 URL giả mạo bị bỏ sót có cùng định dạng trang chủ với các mẫu hợp lệ. Khi kiểm thử ứng dụng, nhóm rủi ro thấp vẫn có 331 tên miền và 1.473 đường dẫn mang nhãn giả mạo. Bảy ca trong phép kiểm tra độ phổ biến đã nằm trong 331 tên miền này nên không cộng thêm. Bước tiếp theo nhóm đề xuất là kiểm thử trên URL mới, chỉ dùng dữ liệu đã có vào ngày thu thập từng URL. Nhóm em xin cảm ơn cô và các bạn đã lắng nghe. Nhóm sẵn sàng trả lời câu hỏi và trình diễn ứng dụng.

**Nguồn đối chiếu**  
các bảng 9–12 của báo cáo, reports/logs/scope_audit.json và reports/scope_study.md. Kiểm thử theo thời gian là đề xuất cho bước tiếp theo.
