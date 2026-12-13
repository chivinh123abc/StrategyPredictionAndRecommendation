# BÁO CÁO ĐỒ ÁN CUỐI KỲ MÔN NHẬP MÔN KHOA HỌC DỮ LIỆU

> **HỌC VIỆN CÔNG NGHỆ BƯU CHÍNH VIỄN THÔNG (CƠ SỞ TẠI TP. HỒ CHÍ MINH)**  
> **KHOA CÔNG NGHỆ THÔNG TIN**  
> **Môn học:** Nhập môn Khoa học Dữ liệu  
> **Giảng viên hướng dẫn:** TS. Thái Tuyết Hải  
> **Tên đề tài:** *Hệ Thống Trợ Lý Phân Tích Cấm/Chọn (Fearless Draft BO5), Dự Đoán Thắng Thua Hai Giai Đoạn và Đối Chiếu Chiến Thuật Đấu Giải với Đấu Xếp Hạng trong Esports Liên Minh Huyền Thoại*  
> **Sinh viên thực hiện:** *[Điền Họ và Tên, MSSV, Lớp]*  
> **Tháng 12 năm 2026**

---

## TÓM TẮT ĐỒ ÁN

Đồ án này xây dựng một hệ thống phân tích dữ liệu và hỗ trợ quyết định trong bộ môn Thể thao điện tử **Liên Minh Huyền Thoại (League of Legends)**. Bài toán xuất phát từ thay đổi lớn ở mùa giải 2025–2026, khi thể thức **Fearless Draft BO5** khiến 30 đến 40 vị tướng mạnh nhất bị khóa dần qua từng ván đấu. Báo cáo trình bày theo trình tự 6 bước của quy trình Khoa học Dữ liệu: đặt vấn đề, làm sạch và khai thác dữ liệu, trực quan hóa, kiểm định giả thuyết, thực nghiệm Học máy hai giai đoạn, xây dựng Hệ thống Gợi ý Cấm/Chọn và đóng gói thành ứng dụng Web.

Các kết quả chính thu được gồm:

- Kho dữ liệu sạch đa nguồn tổng hợp `3.000` ván Đấu giải chuẩn hóa 6 giải hàng đầu (`2.431` ván đầy đủ chỉ số phút 10), `1.009` ván Đấu xếp hạng phút 10 (có đủ thời lượng trận và mục tiêu Sâu/Rồng phục vụ 3 kiểm định), `4.455` ván kèo đối đầu xếp hạng (`44.550` lượt đối đầu có hướng trên 4 cụm máy chủ), cùng kho lưu trữ lịch sử Đấu giải toàn cầu **`103.164` ván (`2014–2026`, `2.485` đội tuyển, `284` phiên bản patch)** và hồ sơ `173` vị tướng.
- Ba kết quả kiểm định giữa Đấu giải (Pro) và Đấu xếp hạng (Rank): Phe Xanh thắng **`53,83%`** ở Đấu giải nhưng chỉ đạt **`45,49%`** ở Đấu xếp hạng (ngược chiều). Khi dẫn từ `1.000` vàng trở lên ở phút thứ 10, tỷ lệ thắng giữa Đấu giải (`77,08%`) và Đấu xếp hạng (`80,37%`) không chênh lệch có ý nghĩa thống kê, nhưng trận đấu giải kéo dài hơn trung bình **`+6,6` phút** (`31,5` so với `25,0` phút). Ở Đấu xếp hạng, kiểm soát cả Sâu Hư Không và Rồng đầu tiên gắn liền với tỷ lệ thắng tăng từ `32,61%` lên **`75,27%`**.
- Thực nghiệm Học máy hai giai đoạn cho thấy dự đoán thắng thua chỉ bằng đội hình phút 0 đạt độ chính xác **`55,17%`** (thấp hơn mức nền `56,50%`), còn khi bổ sung kinh tế phút 10 thì độ chính xác tăng lên **`67,61%`** (ROC-AUC đạt **`0,7413`**) qua đối chiếu đủ 9 thuật toán phân loại. Kết quả này là cơ sở để nhánh Gợi ý Cấm/Chọn tập trung xếp hạng tướng theo ngữ cảnh đội hình và bể tướng tuyển thủ, tách riêng khỏi bài toán dự đoán thắng thua.
- Hệ thống Gợi ý Lai kết hợp **Lọc cộng tác theo tướng (Item-Item CF, 60%)** và **Gợi ý theo nội dung (Content-Based, 40%)** đạt thứ hạng cao nhất trên tập đánh giá chuẩn (`MRR@10 = 0,2607`, Recall trung bình theo tướng `49,30%` so với `44,20%` của gợi ý theo độ phổ biến). Qua 4 vòng cải tiến kiểm chứng trên `129` ván đấu năm 2026 (`1.229` lượt chọn), tỷ lệ gợi ý trúng trong Top 5 tăng từ `54,60%` lên **`56,63%`**, riêng lượt ghép cặp Đường dưới tăng từ `66,95%` lên **`71,55%`**. Sau khi hoàn tất 20 lượt Cấm/Chọn trên Web, hệ thống hiển thị thêm bảng **Phân tích sau Cấm/Chọn** gồm ước lượng ưu thế tham khảo, đề xuất lối đánh (*Đánh sớm / Snowball* hay *Kéo dài / Câu Late*), nhóm cấu trúc đội hình K-Means và đối chiếu 5 kèo đi đường.

---

## MỤC LỤC

1. [Bước 1: Đặt bài toán, động lực thực tế và luật chơi tóm tắt](#bước-1-đặt-bài-toán-động-lực-thực-tế-và-luật-chơi-tóm-tắt)
2. [Bước 2: Chuẩn bị dữ liệu, gỡ 4 bẫy thực tế và khai thác SQL/Pandas](#bước-2-chuẩn-bị-dữ-liệu-gỡ-4-bẫy-thực-tế-và-khai-thác-sqlpandas)
3. [Bước 3: Khám phá dữ liệu và ba kiểm định giả thuyết](#bước-3-khám-phá-dữ-liệu-và-ba-kiểm-định-giả-thuyết)
4. [Bước 4: Thực nghiệm Học máy, hồi quy và phân cụm](#bước-4-thực-nghiệm-học-máy-hồi-quy-và-phân-cụm)
5. [Bước 5: Xây dựng Hệ thống Gợi ý Lai và sản phẩm Web thực tế](#bước-5-xây-dựng-hệ-thống-gợi-ý-lai-và-sản-phẩm-web-thực-tế)
6. [Bước 6: Tổng kết kiến thức môn học, hạn chế và hướng phát triển](#bước-6-tổng-kết-kiến-thức-môn-học-hạn-chế-và-hướng-phát-triển)

---

## BƯỚC 1: ĐẶT BÀI TOÁN, ĐỘNG LỰC THỰC TẾ VÀ LUẬT CHƠI TÓM TẮT

### 1.1. Bối cảnh và lý do thực hiện đề tài

Liên Minh Huyền Thoại (LMHT) là bộ môn Esports có nguồn dữ liệu thi đấu công khai, đầy đủ và có cấu trúc rõ ràng. Từ mùa giải 2025–2026, Riot Games áp dụng thể thức **Fearless Draft BO5** (loạt trận tối đa 5 ván) tại hầu hết các giải đấu lớn.

Theo luật này, **mọi vị tướng đã được hai đội chọn ở các ván trước sẽ bị khóa vĩnh viễn cho cả hai đội trong phần còn lại của loạt đấu**. Đến Ván 4 hoặc Ván 5, từ **30 đến 40 vị tướng mạnh nhất của phiên bản đã không còn khả dụng**. Lúc này, huấn luyện viên và người phân tích rất khó ghi nhớ bằng cảm tính xem những cặp tướng nào còn nguyên vẹn, vị tướng nào khớp với bể tướng tuyển thủ, hay cấm con bài nào sẽ gây sức ép lớn nhất cho đối thủ.

Song song với bài toán Cấm/Chọn, người chơi và giới phân tích thường đặt câu hỏi liệu kinh nghiệm ở **Đấu giải chuyên nghiệp (Pro Play)** có áp dụng trực tiếp sang **Đấu xếp hạng đơn (Solo Queue Rank)** được hay không, chẳng hạn về lợi thế chọn phe hay hiệu quả dẫn vàng đầu trận.

Đề tài phù hợp trực tiếp với môn *Nhập môn Khoa học Dữ liệu* vì cần đi qua đủ các chặng: thu thập và làm sạch dữ liệu, truy vấn SQL/Pandas, trực quan hóa, kiểm định thống kê, Học máy hai giai đoạn và Hệ thống Gợi ý thực tế.

![Hình 1: Toàn cảnh hành trình 6 bước của đồ án từ bài toán Fearless BO5 đến Hệ thống Gợi ý Lai](../reports/figures/fig_story_1_journey_roadmap.png)  
*Hình 1: Sơ đồ 6 bước triển khai đồ án. Mỗi bước bắt đầu từ một câu hỏi cụ thể, kiểm chứng bằng dữ liệu thật và dẫn sang quyết định thiết kế ở bước kế tiếp.*

### 1.2. Tóm tắt luật chơi trong 1 phút (dành cho người đọc ngoài ngành)

Với người đọc chưa từng chơi LMHT, có thể hình dung một ván đấu như một bàn cờ chiến thuật 5 đấu 5 với 4 quy tắc chính:

1. Hai phe và 5 vị trí cố định: Mỗi trận gồm **Phe Xanh (Blue)** và **Phe Đỏ (Red)**. Mỗi đội có 5 người giữ 5 vai trò riêng biệt: **Đường trên (Top)**, **Đi rừng (Jungle)**, **Đường giữa (Mid)**, **Đường dưới (Bot)** và **Hỗ trợ (Support)**. Riêng Đường dưới và Hỗ trợ đi cùng một đường nên sự ăn ý của cặp đôi rất quan trọng. Danh mục trò chơi hiện có **`173` vị tướng**.
2. Giai đoạn Cấm/Chọn (Phút 0, gồm 20 lượt): Trước khi vào trận, hai đội thực hiện 20 lượt chia làm 2 pha. Ở Pha 1 (12 lượt), hai bên cấm 6 tướng (`3` cấm mỗi đội) rồi lần lượt chọn 6 tướng đầu tiên (`3` tướng mỗi đội). Ở Pha 2 (8 lượt), hai bên cấm thêm 4 tướng (`2` cấm mỗi đội) nhắm vào các vị trí đối thủ còn thiếu, rồi chọn nốt 4 tướng hoàn thiện đội hình.
3. Luật Fearless BO5: Cả 10 tướng đã *chọn* trong mỗi ván bị khóa sang các ván sau của cùng loạt đấu, làm số tướng bị khóa tăng dần (`0 → 10 → 20 → 30 → 40` tướng qua 5 ván). Các tướng bị *cấm* được mở lại bình thường ở ván kế tiếp.
4. Mốc Phút 10 trong trận (Lăn cầu tuyết / Snowball): Sau 10 phút đầu, đội đánh tốt hơn sẽ tạo cách biệt về **Vàng** (mua trang bị), **Kinh nghiệm** (lên cấp kỹ năng), **Chỉ số lính** và kiểm soát hai mục tiêu lớn sớm là **Sâu Hư Không** và **Rồng đầu tiên**.

### 1.3. Bốn câu hỏi dẫn dắt đồ án

1. Dữ liệu thi đấu thực tế chứa những sai lệch cấu trúc nào, và cần làm sạch ra sao để kết quả phân tích không bị méo?
2. Chiến thuật ở Đấu giải chuyên nghiệp và Đấu xếp hạng giống và khác nhau ở điểm nào (về lợi thế phe Xanh, dẫn vàng phút 10 và mục tiêu lớn)?
3. Chỉ nhìn đội hình Cấm/Chọn lúc phút 0 có đủ để đoán đội thắng hay không, hay phải chờ tới diễn biến phút thứ 10?
4. Làm sao xây dựng hệ thống gợi ý Cấm/Chọn cho thể thức Fearless BO5 vừa chính xác, vừa giải thích rõ lý do cho người dùng?

---

## BƯỚC 2: CHUẨN BỊ DỮ LIỆU, GỠ 4 BẪY THỰC TẾ VÀ KHAI THÁC SQL/PANDAS

### 2.1. Tổng quan 4 nguồn dữ liệu thực tế

Đồ án thu thập dữ liệu từ 4 nguồn công khai trong hệ sinh thái Esports LMHT và tổ chức vào cơ sở dữ liệu quan hệ SQLite:

| Nguồn dữ liệu | Mục đích sử dụng trong đồ án | Quy mô dữ liệu sạch |
|---|---|---|
| **Oracle's Elixir (Đấu giải chuyên nghiệp)** | Phân tích Đấu giải, huấn luyện Học máy, gợi ý Cấm/Chọn và tra cứu lịch sử nhiều mùa | **`3.000` ván đấu sạch** (2025–2026) thuộc 6 giải hàng đầu (`LPL, LCK, LCP, EWC, WLDs, MSI`), gồm `30.000` lượt tuyển thủ thuộc `76` đội (trong đó **`2.431` ván** đủ thông số phút 10). Kho lưu trữ lịch sử toàn cầu `13` mùa (`2014–2026`) đạt **`103.164` ván đấu**, **`2.485` đội tuyển** trên **`284` phiên bản patch**. |
| **Riot Match-v5 API (Đấu xếp hạng phút 10)** | Đối chiếu Đấu giải với Đấu xếp hạng trong 3 kiểm định giả thuyết (cần thời lượng trận, Sâu Hư Không, Rồng 1) và mô hình phút 10 | **`1.009` ván xếp hạng sạch** (đã loại trận hủy sớm dưới 10 phút) từ hai máy chủ Hàn Quốc (`KR`, `459` ván) và Việt Nam (`VN2`, `550` ván). |
| **Kho kèo đối đầu Xếp hạng (đóng băng)** | Cung cấp dữ liệu tra cứu kèo 1v1 độc lập cho trang Xếp hạng và bảng đối chiếu 5 đường trên Web | **`4.455` ván đóng băng** trên 4 máy chủ (`KR: 1.294`, `NA1: 1.248`, `EUW1: 1.137`, `VN2: 776`), tương đương **`44.550` lượt đối đầu có hướng** (`2.448` cặp đạt `≥ 5` trận, chiếm `61,74%` lượt quan sát) kèm chỉ số phút 10 và phút 15. |
| **Riot Data Dragon & PandaScore API** | Cung cấp chỉ số gốc của tướng, logo đội tuyển và lịch thi đấu trực tuyến | **`173` vị tướng** kèm 5 chỉ số cơ bản chuẩn hóa; **`76/76` logo đội tuyển** và lịch thi đấu cập nhật theo giờ Việt Nam. |

### 2.2. Bốn cái bẫy dữ liệu thực tế và cách xử lý

Khi xử lý dữ liệu thô, có 4 vấn đề dễ gây sai lệch nặng nếu làm sạch theo kiểu máy móc:

1. Nhầm đơn vị quan sát (10 dòng tuyển thủ không phải 10 trận đấu): Trong tệp dữ liệu Đấu giải, mỗi trận lưu thành `12` dòng (`10` dòng cho 10 tuyển thủ và `2` dòng tổng hợp cho hai đội). Nếu tính tỷ lệ thắng hay chia tập train/test theo từng dòng mà không gom theo mã trận, mẫu số bị nhân sai 10 lần và cùng một trận sẽ lọt vào cả hai tập. Cách xử lý là tách thành 3 bảng độc lập theo đúng đơn vị: bảng cấp trận Cấm/Chọn (`3.000` ván), bảng cấp trận phút 10 (`2.431` ván) và bảng cấp tuyển thủ (`30.000` dòng).
2. Hiểu nhầm chênh lệch vàng âm ở Đấu xếp hạng là dữ liệu lỗi: Trong `1.009` ván Xếp hạng, có **`525` ván** mang chênh lệch vàng phút 10 âm (`< 0`). Do bảng ghi nhận theo góc nhìn Phe Xanh (`Vàng Xanh − Vàng Đỏ`), giá trị âm đơn giản là các ván Phe Đỏ đang dẫn trước. Đồ án giữ nguyên toàn bộ `525` giá trị âm để không làm lệch bức tranh hai phe.
3. Không điền số `0` giả vào `569` ván Đấu giải thiếu thông số phút 10: Trong `3.000` ván Đấu giải, có `569` ván khuyết đồng loạt cả 3 cột kinh tế phút 10 (vàng, kinh nghiệm, lính). Điền mặc định `0` hay trung bình sẽ tạo ra `569` ván "hòa tuyệt đối ở phút 10" làm nhiễu mô hình. Đồ án giữ đủ `3.000` ván cho Cấm/Chọn và chỉ dùng đúng **`2.431` ván có số đo thực** cho mọi bài toán phút 10.
4. Ngăn rò rỉ dữ liệu tương lai: Khi kiểm tra khả năng dự đoán cho một trận tháng 6, hệ thống tuyệt đối không được đọc thống kê từ tháng 7 đến tháng 11. Mọi bước đánh giá Học máy và Gợi ý đều khóa chặt mốc thời gian quá khứ (`date < cutoff`) và tách nhóm theo từng trận đấu.

### 2.3. Kiểm chứng các kỹ thuật Chuẩn bị dữ liệu (Chương 1 & Chương 2)

Trước khi bước vào phân tích sâu, đồ án kiểm chứng 4 nguyên lý cơ bản ngay trên kho dữ liệu sạch để chọn phương pháp có căn cứ:

![Hình 2: Kiểm chứng nền móng dữ liệu (Quy mô sạch, Lấy mẫu phân tầng giảm 18 lần sai lệch và Đối chứng 4 kỹ thuật điền khuyết)](../reports/figures/fig_story_2_data_pipeline_audit.png)  
*Hình 2: (A) Quy mô từng kho dữ liệu sạch theo phạm vi đo; (B) Lấy mẫu phân tầng theo giải đấu giảm sai lệch phân bố 18 lần so với lấy mẫu ngẫu nhiên; (C) Sai số khôi phục vàng phút 10 của 4 kỹ thuật điền khuyết trên 1.100 ô bị che ngẫu nhiên.*

- Về Định lý Giới hạn Trung tâm (CLT): Thời lượng ván Đấu giải (`2.431` ván) lệch phải rõ rệt (độ lệch `+0,81`, trung bình `32,4` phút) vì một số ván kéo dài 45–55 phút. Khi lấy mẫu lặp `1.000` lần với cỡ mẫu `30` ván, phân phối trung bình mẫu hội tụ về dạng chuông đối xứng chuẩn (độ lệch giảm còn `+0,05`, sai số chuẩn thực nghiệm `0,96` phút sát với lý thuyết `0,95` phút).
- Về Lấy mẫu phân tầng (Stratified Sampling): Rút thử `10%` dữ liệu lặp `200` lần trên `3.000` ván cho thấy lấy mẫu phân tầng theo 6 giải đấu giảm sai lệch tỷ lệ giữa các giải xuống **nhỏ hơn 18 lần** (từ `0,0430` còn `0,0024`). Vì vậy, ở Bước 5, tập kiểm tra `129` ván năm 2026 của hệ thống gợi ý được lấy mẫu phân tầng theo giải và phiên bản.
- Về Điền khuyết dữ liệu: Khi che ngẫu nhiên `15%` (`1.100` ô) trong 3 cột kinh tế phút 10, phương pháp hồi quy lặp đa biến **MICE** đạt sai số thấp nhất (**`322,9` vàng**), bỏ xa **kNN** (`458,8` vàng), **Median** (`931,4` vàng) và **Mean** (`932,4` vàng). Kết quả này cũng xác nhận MICE chỉ hiệu quả khi còn giữ 2 trong 3 cột tương quan, củng cố quyết định không điền giả lên `569` ván bị trống cả 3 cột.
- Về Lựa chọn đặc trưng tự động: Cả chọn tiến (Forward Selection) và loại lùi (Backward Elimination) đều hội tụ độc lập vào đúng 3 biến mạnh nhất lúc phút 10 là **chênh lệch vàng, chênh lệch kinh nghiệm và chênh lệch lính**.

![Hình 3: Độ phủ dữ liệu của kho Xếp hạng 4.455 ván theo cụm máy chủ và theo ngưỡng số trận tối thiểu](../reports/rank_snapshot_20261212/coverage.png)  
*Hình 3: Phân bố `4.455` ván Xếp hạng (`44.550` lượt đối đầu) theo 4 cụm máy chủ (phải) và số cặp kèo giữ lại theo ngưỡng số trận tối thiểu (trái: `2.448` cặp đạt `n ≥ 5`, `920` cặp `n ≥ 10`, `242` cặp `n ≥ 20`). Ngưỡng tối thiểu **`5` trận** giúp loại bỏ nhiễu từ 1–4 trận ngẫu nhiên nhưng vẫn giữ được `61,74%` tổng số quan sát trên cả 5 vị trí.*

### 2.4. Tổ chức và khai thác dữ liệu bằng SQL & Pandas (Chương 5 & 5x)

Đồ án chọn SQLite vì dữ liệu có quan hệ bảng chặt chẽ (trận đấu, đội tuyển, tuyển thủ, tướng) ở quy mô vài nghìn đến hai chục nghìn ván. SQLite xử lý các phép nối bảng và hàm cửa sổ trong vài mili-giây và gói gọn trong một tệp duy nhất, dễ kiểm tra và tái lập mà không cần cài máy chủ phức tạp.

Một số kết quả khai thác trực tiếp qua SQL và Pandas:

- Kèo đối đầu 1v1 phổ biến nhất đường trên (Self-JOIN): `Ambessa vs Rumble` (`80` ván, Phe Xanh thắng `53,8%`), `Rumble vs Ornn` (`79` ván), `K'Sante vs Rumble` (`77` ván).
- Cặp đôi Đường dưới hiệu quả nhất (Intra-team JOIN + HAVING): `Varus + Poppy` dẫn đầu với tỷ lệ thắng **`76,5%`** (`13/17` ván), theo sau là `Sivir + Poppy` (`75,0%`), `Sivir + Braum` (`75,0%`) và `Caitlyn + Braum` (`72,7%`).
- Tướng ưu tiên Cấm/Chọn cao nhất toàn kho `3.000` ván (CTE + Subquery): `Orianna` (`59,87%` số trận xuất hiện trong cấm hoặc chọn), `Varus` (`58,80%`), `Vi` (`55,23%`) và `Rumble` (`55,07%`).
- Xếp hạng tuyển thủ đi đường (Window Function): Trong nhóm đấu từ `15` ván trở lên, `Peyz` (`T1`, Đường dưới, trung bình **`+382` vàng** phút 10) và `Xun` (`BLG`, Đi rừng, **`+193` vàng** phút 10) dẫn đầu theo vị trí.
- So sánh 5 mức chênh lệch vàng phút 10 giữa Đấu giải và Đấu xếp hạng theo góc nhìn Phe Xanh (`UNION ALL` + `CASE WHEN`):

| Mức chênh lệch vàng phút 10 (Phe Xanh) | Đấu giải (`2.431` ván) | Tỷ lệ thắng Pro | Thời lượng Pro | Xếp hạng (`1.009` ván) | Tỷ lệ thắng Rank | Thời lượng Rank |
|---|---:|---:|---:|---:|---:|---:|
| 1. Dẫn lớn (`≥ +2.000` vàng) | 158 | **87,97%** | 29,3 phút | 186 | **83,87%** | 24,4 phút |
| 2. Dẫn vừa (`+1.000` đến `+1.999`) | 370 | 79,46% | 32,0 phút | 130 | 67,69% | 26,0 phút |
| 3. Cân bằng (`-999` đến `+999`) | 1.480 | 51,69% | 33,0 phút | 352 | 44,89% | 27,1 phút |
| 4. Thua vừa (`-1.000` đến `-1.999`) | 343 | 30,32% | 32,3 phút | 133 | 24,06% | 25,5 phút |
| 5. Thua sâu (`≤ -2.000` vàng) | 80 | 23,75% | 30,5 phút | 208 | 12,02% | 24,5 phút |

Bên cạnh 5 truy vấn chính, đồ án còn sử dụng các truy vấn lồng nâng cao (`EXISTS` tìm `16` đội dự cả giải quốc nội lẫn CKTG; `NOT EXISTS` tìm `9` tướng được chọn `≥ 3` trận nhưng chưa từng bị cấm; `EXCEPT` tách `6` tướng chỉ xuất hiện ở CKTG mà vắng mặt ở LCK; truy vấn tương quan tìm `12` đội thắng vượt trung bình giải) cùng các thao tác Pandas như `MultiIndex`, `pivot_table` và chuẩn hóa theo nhóm `groupby.transform`.

---

## BƯỚC 3: KHÁM PHÁ DỮ LIỆU VÀ BA KIỂM ĐỊNH GIẢ THUYẾT

### 3.1. Bức tranh trực quan từ dữ liệu (Chương 3)

Trước khi huấn luyện mô hình, dữ liệu được trực quan hóa qua các biểu đồ phân tích đa chiều. Mỗi biểu đồ đều gợi mở một nhận định kỹ thuật cho các bước tiếp theo:

![Hình 4: Ma trận tương quan giữa các chỉ số phút 10 và kết quả trận đấu](../reports/figures/fig1_correlation_heatmap.png)  
*Hình 4 (Biểu đồ nhiệt tương quan): Chênh lệch vàng, kinh nghiệm và lính ở phút 10 tương quan chặt với nhau và gắn liền nhất với kết quả thắng trận. Điều này báo trước thuật toán Naive Bayes (vốn giả định các biến độc lập) sẽ bị lệch chất lượng xác suất ở Bước 4.*

![Hình 5: Phân phối chênh lệch vàng phút 10 theo Thắng/Thua ở Đấu giải và Đấu xếp hạng](../reports/figures/fig2_gold_diff_distribution_kde.png)  
*Hình 5 (Biểu đồ tần suất & Mật độ): Phân bố chênh lệch vàng của Đấu xếp hạng trải rộng hơn hẳn Đấu giải chuyên nghiệp, cho thấy trận Xếp hạng dễ xảy ra cách biệt lớn và vỡ trận sớm hơn.*

![Hình 6: Phân phối chỉ số kinh tế phút 10 theo 5 vai trò](../reports/figures/fig3_lane_economy_boxplot.png)  
*Hình 6 (Biểu đồ hộp Box Plot): Lượng vàng và lính khác biệt rõ giữa 3 vị trí chủ lực (Đường trên, Đường giữa, Đường dưới) với Hỗ trợ. Do đó, mọi hồ sơ tướng ở Bước 5 đều phải chuẩn hóa và so sánh **riêng trong từng vị trí**.*

![Hình 7: Khoảng tin cậy 95% Wilson theo mức chênh vàng và minh họa Định lý Giới hạn Trung tâm](../reports/figures/fig_ch3_errorbars_clt.png)  
*Hình 7 (Thanh sai số CI 95% & Định lý CLT): Bên trái thể hiện biên độ tin cậy 95% của tỷ lệ thắng theo từng mức dẫn vàng ở Pro và Rank; bên phải minh họa sự hội tụ chuẩn của thời lượng ván đấu khi lấy mẫu lặp.*

![Hình 8: Biểu đồ mật độ hai chiều và đường đồng mức của chênh lệch vàng và kinh nghiệm](../reports/figures/fig_ch3_2d_kde_contour.png)  
*Hình 8 (Mật độ 2 chiều kèm chú thích): Tâm phân bố nhóm Thắng (góc trên bên phải: cùng dẫn vàng và kinh nghiệm) tách chéo khỏi nhóm Thua (góc dưới bên trái).*

![Hình 9: Biểu đồ phân tán 3 chiều của bộ ba Vàng, Kinh nghiệm và Lính phút 10](../reports/figures/fig_ch3_3d_scatter.png)  
*Hình 9 (Phân tán 3 chiều): Hai đám mây điểm Thắng và Thua trong không gian 3 chiều tách nhau gần như bởi một mặt phẳng thẳng, giải thích vì sao mô hình tuyến tính (`SVM Linear`) đạt kết quả cao ở Bước 4.*

### 3.2. Ba kiểm định giả thuyết thống kê (Chương 1)

Đồ án tiến hành 3 kiểm định giả thuyết với mức ý nghĩa $\alpha = 0,05$ (có hiệu chỉnh đa kiểm định Holm-Bonferroni) để tách xu hướng có thật khỏi dao động ngẫu nhiên:

#### Kiểm định 1: Lợi thế Phe Xanh có giống nhau giữa Đấu giải và Đấu xếp hạng không?

| Phạm vi kiểm định | Số ván | Phe Xanh thắng | Tỷ lệ thắng Phe Xanh | Khoảng tin cậy 95% | Giá trị $p$ (sau Holm) | Kết luận thống kê |
|---|---:|---:|---:|---|---:|---|
| **Đấu giải (Toàn bộ)** | **3.000** | **1.615** | **53,83%** | `[52,05% ; 55,62%]` | **0,00027** | **Phe Xanh có lợi thế rất rõ** |
| Giải `LCP` | 474 | 267 | 56,33% | `[51,86% ; 60,79%]` | **0,0468** | Phe Xanh có lợi thế |
| Giải `MSI` / `LCK` | 151 / 812 | 89 / 434 | 58,94% / 53,45% | không áp dụng | 0,168 / 0,247 | Có xu hướng nghiêng Xanh |
| **Xếp hạng (Toàn bộ)** | **1.009** | **459** | **45,49%** | `[42,42% ; 48,56%]` | **0,0376** | **Ngược chiều: Phe Đỏ thắng nhiều hơn** |
| Máy chủ Hàn Quốc (`KR`) | 459 | 200 | 43,57% | `[39,04% ; 48,11%]` | **0,0468** | Phe Đỏ thắng nhiều hơn |
| Máy chủ Việt Nam (`VN2`) | 550 | 259 | 47,09% | `[42,92% ; 51,26%]` | 0,517 | Chưa đủ bằng chứng chênh lệch |

Trên cùng một bản đồ, hai môi trường cho kết quả **trái ngược nhau**. Ở Đấu giải, Phe Xanh thường đi kèm quyền chọn trước tướng mạnh nhất phiên bản và góc nhìn thuận lợi quanh hang Baron. Ngược lại, trong Đấu xếp hạng, hệ thống ghép trận của Riot xếp đội có điểm trình độ trung bình cao hơn nhẹ sang Phe Đỏ để bù góc nhìn, khiến Phe Đỏ thắng tới `54,51%` trong mẫu thu thập.

#### Kiểm định 2: Đấu giải chuyên nghiệp có "lăn cầu tuyết" mạnh hơn Đấu xếp hạng không?

| Ngưỡng dẫn vàng phút 10 | Đấu giải (Số ván · WR · Thời lượng) | Xếp hạng (Số ván · WR · Thời lượng) | Khác biệt tỷ lệ thắng ($p$) | Khác biệt thời lượng ($t$ / $p$) |
|---|---|---|---|---|
| **`≥ +1.000` vàng** | `951` · `77,08%` · **`31,5` phút** | `657` · `80,37%` · **`25,0` phút** | `0,115` *(không khác biệt)* | **`+6,6` phút** (`p = 1,21 × 10⁻⁸⁶`) |
| `≥ +1.500` vàng | `485` · `81,85%` · `30,8` phút | `472` · `84,53%` · `24,8` phút | `0,267` *(không khác biệt)* | **`+6,0` phút** (`p = 2,13 × 10⁻⁴⁹`) |
| `≥ +2.000` vàng | `238` · `84,03%` · `29,7` phút | `394` · `86,04%` · `24,4` phút | `0,491` *(không khác biệt)* | **`+5,3` phút** (`p = 5,48 × 10⁻²⁶`) |
| `≥ +3.000` vàng | `53` · `92,45%` · `28,1` phút | `208` · `89,90%` · `23,9` phút | `0,574` *(không khác biệt)* | **`+4,2` phút** (`p = 1,24 × 10⁻⁶`) |

Trái với suy đoán thông thường rằng tuyển thủ chuyên nghiệp dẫn vàng sẽ kết thúc ván nhanh và thắng áp đảo hơn, dữ liệu cho thấy **tỷ lệ thắng ở mọi ngưỡng dẫn vàng tương đương nhau về mặt thống kê**, thậm chí trận Đấu giải còn **kéo dài hơn trung bình `6,6` phút**. Lý do khá rõ: người chơi Xếp hạng hay đầu hàng sớm khi thua vàng, còn các đội chuyên nghiệp phòng thủ kỷ luật và cố kéo dài trận đấu tìm cơ hội giao tranh lật ngược thế cờ.

#### Kiểm định 3: Tác động của Sâu Hư Không và Rồng đầu tiên (Xếp hạng `1.009` ván)

![Hình 10: Tỷ lệ thắng theo 4 kịch bản kiểm soát Sâu Hư Không và Rồng đầu tiên trên dữ liệu Xếp hạng](../reports/figures/fig5_neutral_objectives_scenarios_bar.png)  
*Hình 10: Khi không ăn được mục tiêu nào ở phút 10, tỷ lệ thắng chỉ đạt `32,61%` (`151/463` ván); chỉ ăn từ 3 Sâu Hư Không đạt `51,23%` (`146/285`); chỉ ăn Rồng 1 đạt `54,76%` (`92/168`); kiểm soát đồng thời cả hai đưa tỷ lệ thắng lên **`75,27%`** (`70/93` ván).*

*(Lưu ý: Dữ liệu Đấu giải không ghi nhận mốc thời gian ăn mục tiêu tại đúng phút 10 nên mục này chỉ thống kê trên dữ liệu Xếp hạng. Đây cũng là mối liên hệ quan sát được vì đội đánh mạnh hơn đầu trận thường dễ ăn mục tiêu hơn, không khẳng định quan hệ nhân quả tuyệt đối.)*

> **Quyết định thiết kế từ Bước 3:** Vì Đấu giải và Đấu xếp hạng vận hành theo hai quy luật thống kê rất khác nhau (lợi thế phe trái chiều, nhịp độ trận chênh `6,6` phút), đồ án tách riêng hoàn toàn công cụ phân tích Đấu giải và trang tra cứu Xếp hạng, không trộn điểm từ hai nguồn vào nhau.

---

## BƯỚC 4: THỰC NGHIỆM HỌC MÁY, HỒI QUY VÀ PHÂN CỤM

### 4.1. So sánh khả năng dự đoán kết quả trận đấu: Phút 0 so với Phút 10

Ở nhánh Học máy có giám sát, đồ án kiểm tra xem đội hình trước trận (phút 0) đóng góp bao nhiêu vào khả năng dự báo thắng thua so với trạng thái kinh tế đầu trận ở phút thứ 10.

Hai mô hình được huấn luyện và đánh giá song song theo quy trình chống rò rỉ dữ liệu: chia tập theo thời gian và theo từng mã trận, mọi thống kê lịch sử chỉ tính trên các ván đã kết thúc trước mốc đó.

| Chỉ số đánh giá trên tập kiểm tra | Mô hình Phút 0 (chỉ dựa vào Cấm/Chọn) | Mô hình Phút 10 (bổ sung kinh tế đầu trận) |
|---|---:|---:|
| **Độ chính xác (Accuracy)** | **55,17%** *(thấp hơn mức nền `56,50%`)* | **67,18%** *(vượt quy tắc dẫn vàng `65,36%`)* |
| **Chỉ số phân tách (ROC-AUC)** | **0,5628** *(sát mức đoán ngẫu nhiên `0,50`)* | **0,7413** *(phân loại tốt và ổn định)* |
| **Sai số xác suất (Log-Loss / Brier)** | `0,6834` / `0,2452` | **`0,6004`** / **`0,2066`** |

![Hình 11: So sánh đường cong ROC-AUC giữa Mô hình Phút 0 (Cấm/Chọn) và Mô hình Phút 10 (Snowball)](../reports/figures/fig6_roc_auc_comparison.png)  
*Hình 11: Đường cong ROC của mô hình Cấm/Chọn (phút 0) nằm sát đường chéo ngẫu nhiên (`AUC = 0,5628`), còn mô hình phút 10 tách lớp rõ ràng hơn (`AUC = 0,7413`).*

![Hình 12: Biểu đồ độ tin cậy xác suất (Calibration Curve) của hai mô hình](../reports/figures/fig8_calibration_curve.png)  
*Hình 12: Xác suất dự đoán của mô hình phút 10 bám sát đường chuẩn lý tưởng, còn dự đoán từ giai đoạn Cấm/Chọn co cụm quanh vùng bất định `50%–60%`.*

![Hình 13: Mức độ đóng góp của các đặc trưng giữa bài toán Cấm/Chọn và bài toán phút 10](../reports/figures/fig9_draft_vs_snowball_feature_importance.png)  
*Hình 13: Khi trận đấu bước sang phút thứ 10, chênh lệch vàng và kinh nghiệm chi phối gần như toàn bộ khả năng dự đoán kết quả.*

> **Ý nghĩa của kết quả Phút 0 (`55,17%`) so với Phút 10 (`67,61%`):** Trong thi đấu chuyên nghiệp, đội hình lúc phút 0 mới chỉ là điểm xuất phát; phong độ tuyển thủ, di chuyển kiểm soát bản đồ và diễn biến kinh tế trong trận mới quyết định phần lớn kết quả. Do đó, nhánh **Gợi ý Cấm/Chọn** ở Bước 5 được tách riêng khỏi bài toán dự đoán thắng thua: thay vì ước lượng tỷ lệ thắng để chọn tướng, hệ thống xếp hạng xem nên Cấm và Chọn vị tướng nào phù hợp với phiên bản, đội hình và tuyển thủ kèm bằng chứng lịch sử rõ ràng.

### 4.2. Đối chiếu trọn bộ 9 thuật toán phân loại, Hồi quy và Phân cụm (Chương 4)

Để kiểm tra thuật toán nào trong Chương 4 khớp nhất với bài toán phút 10, đồ án đánh giá công bằng cả 9 họ mô hình phân loại kết hợp kiểm định chéo 5 lần (`5-Fold GroupKFold`) và dò siêu tham số tự động (`GridSearchCV`):

| Thuật toán Phân loại (Chương 4) | 5-Fold CV AUC | Độ chính xác Test | F1-Score | Test ROC-AUC | Test Log-Loss |
|---|---:|---:|---:|---:|---:|
| **SVM tuyến tính (`Linear`)** | **0,7502** | **67,61%** | 0,6768 | 0,7406 | **0,5995** |
| **Bagging (Cây quyết định)** | 0,7466 | 66,52% | 0,6647 | **0,7413** | 0,6000 |
| Random Forest (`100` cây) | 0,7466 | 66,52% | 0,6652 | 0,7387 | 0,6022 |
| Stacking (`NB + SVM + RF`) | 0,7488 | 67,39% | 0,6706 | 0,7384 | 0,6042 |
| Gradient Boosting | 0,7429 | 67,25% | 0,6725 | 0,7383 | 0,6018 |
| Naive Bayes (`GaussianNB`) | 0,7465 | 66,67% | 0,6498 | 0,7348 | 0,9393 |
| SVM phi tuyến (`RBF`) | 0,7438 | **67,61%** | **0,6773** | 0,7300 | 0,6118 |
| AdaBoost | 0,7457 | 65,50% | 0,6550 | 0,7297 | 0,6073 |
| Cây quyết định (Entropy, sâu 4) | 0,7390 | 66,08% | 0,6491 | 0,7279 | 0,6107 |
| *Đối chiếu mở rộng: XGBoost GPU* | *không áp dụng* | *67,18%* | *không áp dụng* | *0,7413* | *0,6004* |

Kết quả thực nghiệm khớp với quan sát ở Bước 3: `SVM tuyến tính` đạt độ chính xác cao nhất (`67,61%`) và sai số xác suất thấp nhất (`0,5995`), còn `Bagging` đạt ROC-AUC `0,7413` ngang `XGBoost`, đúng với ranh giới gần phẳng trên biểu đồ 3D (Hình 9). Ngược lại, `Naive Bayes` bị sai số xác suất vọt lên `0,9393` vì ba biến vàng, kinh nghiệm và lính tương quan chặt với nhau.

![Hình 14: Đường cong cân bằng Bias–Variance theo độ sâu của Cây quyết định](../reports/figures/fig_ch4_bias_variance.png)  
*Hình 14 (Cân bằng Bias–Variance): Cây quá nông (độ sâu `1–2`) bị học thiếu (Underfitting); cây sâu từ `8` trở đi học thuộc tập huấn luyện làm điểm kiểm tra tụt dốc (Overfitting); điểm cân bằng nằm ở **độ sâu `4`**.*

Với bài toán **Hồi quy dự đoán thời lượng trận đấu** (`2.431` ván Pro), **Hồi quy tuyến tính đa biến** cho kết quả tốt nhất với sai số trung bình RMSE `5,18` phút (so với đoán bằng trung bình `5,30` phút), $R^2 = 0,0463$. Khi mở rộng sang **Hồi quy đa thức bậc 2**, mô hình gặp quá khớp ($R^2$ tập học lên `0,0585` nhưng tập kiểm tra tụt xuống `0,0343`); thêm điều chuẩn **Lasso (L1)** loại bớt hạng tử bậc hai nhiễu giúp $R^2$ kiểm tra hồi phục về `0,0383`. Mức $R^2$ nhỏ phản ánh đúng thực tế rằng thời lượng ván đấu phụ thuộc lớn vào các pha giao tranh Baron và Rồng Ngàn Tuổi sau phút 10.

Với bài toán **Phân cụm đội hình không giám sát (`K-Means` kết hợp `PCA`)**, đồ án gom nhóm toàn bộ **`6.000` lượt đội hình** theo 5 chỉ số cơ bản chuẩn từ Riot Data Dragon `16.20.1` (hoàn toàn khách quan, không chấm điểm tay). Phép giảm chiều `PCA` giữ lại **`66,68%`** phương sai trên 2 trục chính và `K-Means (k = 4)` tách rõ 4 nhóm cấu trúc đội hình đặc trưng.

![Hình 15: Phân cụm K-Means (k=4) và giảm chiều PCA trên 6.000 lượt đội hình Đấu giải](../reports/champion_scope/team_clusters.png)  
*Hình 15: Bốn nhóm cấu trúc đội hình phân tách trong không gian 2 thành phần chính (`PC1 = 46,90%`, `PC2 = 19,78%`) từ 5 chỉ số gốc chuẩn hóa của trò chơi.*

---

## BƯỚC 5: XÂY DỰNG HỆ THỐNG GỢI Ý LAI VÀ SẢN PHẨM WEB THỰC TẾ

### 5.1. Lựa chọn thuật toán gợi ý tốt nhất (Chương 6)

Theo khung kiến thức Chương 6, đồ án cài đặt và so sánh 4 hướng gợi ý tướng cho từng tuyển thủ trên cùng tập kiểm tra theo thời gian gồm **`299` ván đấu (`2.990` lượt chọn)**:

1. Gợi ý theo nội dung (Content-Based): Biểu diễn mỗi tướng ở từng vai trò bằng 5 chỉ số lối chơi thực tế (sát thương/phút, lính/phút, cắm mắt/phút, sát thương gánh chịu/phút và tỷ lệ vàng), dựng hồ sơ tuyển thủ từ các tướng từng đánh và xếp hạng bằng độ tương đồng Cosine.
2. Lọc cộng tác theo tuyển thủ (User-User CF): Tìm các tuyển thủ có bể tướng gần nhau trên ma trận tần suất chọn $\log(1 + \text{số trận})$ để gợi ý chéo.
3. Lọc cộng tác theo tướng (Item-Item CF): Tìm những vị tướng thường cùng xuất hiện trong bể tướng của cùng nhóm tuyển thủ.
4. Mô hình Lai (Hybrid `60% Item-Item CF + 40% Content-Based`): Ghép khả năng nắm bắt bể tướng của Lọc cộng tác với ưu thế vẫn gợi ý được cho tuyển thủ mới (cold-start) của Content-Based.

| Phương pháp Gợi ý (Chương 6) | Đúng trong Top 5 | Đúng trong Top 10 | Thứ hạng nghịch đảo (MRR@10) | Trung bình đều theo tướng (Macro Recall@10) |
|---|---:|---:|---:|---:|
| Gợi ý theo độ phổ biến (Baseline) | **46,52%** | **74,92%** | 0,2582 | 44,20% |
| Gợi ý theo nội dung (Content-Based) | 29,90% | 49,36% | 0,1645 | 36,65% |
| Lọc cộng tác tuyển thủ (User-User CF) | 44,05% | 69,50% | 0,2551 | 47,16% |
| Lọc cộng tác tướng (Item-Item CF) | 44,62% | 69,70% | 0,2586 | **49,83%** |
| **Mô hình Lai (`60% Item-Item CF + 40% CB`)** | **44,75%** | **71,20%** | **0,2607 (Cao nhất)** | **49,30%** |

Gợi ý theo độ phổ biến tuy dễ trúng các tướng xuất hiện dày đặc nhưng lại bỏ quên các tướng tầm trung và tướng tủ (`Macro Recall` chỉ `44,20%`). Trong khi đó, **Mô hình Lai (60/40)** đạt **thứ hạng đưa đúng tướng lên đầu danh sách cao nhất (`MRR@10 = 0,2607`)**, vượt cách gợi ý theo độ phổ biến `+5,1` điểm phần trăm về độ công bằng giữa các tướng (`49,30%`), đồng thời giảm sai số dự đoán trên ma trận tiện ích ở cả 5 vai trò so với mức trung bình toàn cục.

### 5.2. Cơ chế gợi ý Chọn và Cấm trên bàn Fearless BO5

Trên bàn Cấm/Chọn thực tế gồm 20 lượt, quyết định ở từng lượt còn phụ thuộc đồng đội đã khóa, tướng địch đã lộ và các tướng bị khóa Fearless từ ván trước. Hệ thống thiết kế cơ chế xếp hạng theo 4 nguyên tắc:

1. Gợi ý CHỌN TƯỚNG (Pick) tổng hợp 4 nhóm tín hiệu đã làm trơn:
   - *Xu hướng phiên bản, cửa sổ lịch sử linh động và thứ tự lượt (trọng số chính):* Tính tần suất xuất hiện của tướng ở đúng vai trò trên **cửa sổ lịch sử tùy chọn `60` / `120` / `180` ngày** (`128` / `594` / `923` ván Đấu giải để vượt qua các khoảng nghỉ giữa mùa giải, ưu tiên trận gần theo chu kỳ bán rã `21` ngày và trọng số năm gần nhất) kèm thói quen chọn đúng thứ tự lượt.
   - *Tỷ lệ thắng lịch sử có kiểm soát cỡ mẫu:* Có sử dụng tỷ lệ thắng khi đối đầu các tướng địch đã lộ, tỷ lệ thắng khi đi cùng đồng đội đã khóa và cận dưới tin cậy Wilson 95% của tỷ lệ thắng nền. Tất cả đều làm trơn theo công thức $n / (n + 10)$ và chỉ tính khi đạt ít nhất `5` trận để 1–2 trận thắng `100%` không làm lệch bảng xếp hạng.
   - *Độ ăn ý ghép cặp và nhìn trước 1 lượt chọn:* Điều chỉnh điểm theo tần suất ghép cặp với đồng đội đã khóa, đồng thời **nhìn trước 1 lượt chọn kế tiếp** (`70%` điểm lượt này + `30%` điểm đối tác tốt nhất còn mở ở lượt sau, có tính số lượt cấm/chọn xen giữa của đối thủ).
   - *Bể tướng tuyển thủ:* Kết hợp độ quen tay cá nhân với **Mô hình Lai `60% Item-Item CF + 40% Content-Based`** từ Mục 5.1.
2. Không cộng trực tiếp chênh lệch vàng phút 15 (`GD15`) vào điểm Ban/Pick: Nhiều tướng mạnh cuối trận (như `Smolder`, `Zeri`, `Aphelios`) chấp nhận thua vàng trong 15 phút đầu rồi lật ngược ở giao tranh tổng sau phút 25. Cộng trực tiếp `GD15` vào công thức sẽ làm hệ thống thiên lệch sang tướng đánh sớm. Vì vậy `GD15` chỉ hiển thị cạnh tỷ lệ thắng trên giao diện như thông tin bổ sung để người dùng tự cân nhắc.
3. Gợi ý CẤM TƯỚNG (Ban): Hệ thống giả lập từng phương án cấm để tính xem **nếu cấm vị tướng đó, 3 lựa chọn mạnh nhất của đối thủ (kể cả cặp Đường dưới) bị giảm giá trị bao nhiêu**, trừ đi **mức độ tự làm hẹp bể tướng của đội mình**, rồi cộng thêm **thói quen cấm riêng của đội đang cấm** ở đúng lượt cấm đó (tính từ các trận gặp đối thủ khác để giữ khách quan).
4. Bảng Phân tích sau Cấm/Chọn khi đủ 20 lượt (tách biệt, không can thiệp vào thứ tự gợi ý Ban/Pick):
   - *Ước lượng ưu thế theo meta hiện tại:* Dùng **Hồi quy Logistic** huấn luyện trực tiếp trên `2.800` ván Đấu giải trước mốc phiên (không gán trọng số tay hay cắt ngưỡng nhân tạo), trích 3 đặc trưng (5 kèo 1v1, tỷ lệ thắng gần đây của 10 tướng và phối hợp cặp Mid–Rừng/Bot–Hỗ trợ) từ đúng cửa sổ `60 / 120 / 180` ngày đang chọn, kèm dòng đối chiếu mô hình Học máy đóng băng phút 0 (`55,17%`).
   - *Đề xuất nhịp độ và lối chơi theo bố cục 2 cột đối xứng:* Tính `GD15` trung bình và chuẩn hóa ưu thế trận ngắn (`< 30` phút) cùng trận dài (`≥ 35` phút) giữa hai đội về tổng đúng **`100%`** (hiển thị kèm tỷ lệ thắng lịch sử 5 tướng bên dưới), chia rõ cột Phe Xanh bên trái và Phe Đỏ bên phải ngăn bằng đường kẻ dọc ở giữa.
   - *Nhóm cấu trúc đội hình (K-Means) và bảng 5 đường:* Gắn nhãn 1 trong 4 cụm cấu trúc chỉ số gốc, đối chiếu nhịp độ cá nhân đầu/cuối trận từng đường và kèo 1v1 (tự động thêm dòng `Pro 2025–2026` khi cửa sổ hiện tại `< 5` mẫu, đối chiếu Xếp hạng Rank, tô màu Xanh/Đỏ và ghi dạng số ván thắng/tổng ván khi dưới `5` mẫu).

### 5.3. Quá trình 4 vòng cải tiến dựa trên kiểm chứng thực tế (`129` ván năm 2026)

Toàn bộ quy tắc được viết tổng quát áp dụng đồng nhất cho cả `173` vị tướng (không ưu tiên hay phạt riêng tên tướng nào) và kiểm chứng trên cùng bộ mẫu phân tầng gồm **`129` ván đấu năm 2026 (`1.229` lượt chọn, `111` tướng đích, độ phủ ứng viên `92,7%`)**:

![Hình 16: Đối chứng Chương 6 và Quá trình cải tiến 4 vòng của Hệ thống Gợi ý trên 129 ván năm 2026](../reports/figures/fig_story_3_recommender_evolution.png)  
*Hình 16: (A) Mô hình Lai `60/40` đạt thứ hạng #1 (`MRR@10 = 0,2607`) và công bằng hơn hẳn cách gợi ý theo độ phổ biến; (B) Đường tiến bộ qua 4 vòng cải tiến trên `129` ván năm 2026, nổi bật là lượt ghép cặp Đường dưới tăng từ `66,95%` lên **`71,55%`**.*

| Vòng phát triển (đo trên `129` ván / `1.229` lượt chọn) | Đúng Hạng 1 | Đúng Top 5 | Thứ hạng MRR@5 | Trung bình đều theo tướng | Pha chọn thứ 2 | Ghép cặp Đường dưới | Nhóm ít mẫu (`n = 75`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Vòng 0: Phiên bản ban đầu** | 21,48% | 54,60% | 33,15% | 37,99% | 53,43% | 66,95% | 12,00% |
| **Vòng 1: Ưu tiên cặp mùa gần & Mở khóa cặp Ván 4–5 Fearless** | 21,72% | 56,22% *(+20 lượt)* | 33,97% | 38,65% | 54,29% | 69,87% | 12,00% |
| **Vòng 2: Hoàn thiện thuật toán nhìn trước 1 lượt chọn** | **22,05%** | 56,55% *(+24 lượt)* | 34,19% | 38,92% | 54,72% | 70,29% | **13,33%** |
| **Vòng 3 (Chốt): Tích hợp Mô hình Lai (CB + Item-Item CF)** | **22,05%** | **56,63%** *(+25 lượt)* | **34,20%** | **39,09%** | **55,15%** | **71,55%** | **13,33%** |

Qua 3 vòng nâng cấp, từng thay đổi đều xuất phát từ lỗi quan sát thật trên dữ liệu:

- *Vòng 1:* Sửa hai hạn chế là cặp Đường dưới mùa gần bị pha loãng bởi dữ liệu quá cũ, và các cặp kinh điển ở Ván 4–5 Fearless (`Zeri–Yuumi`, `Aphelios–Thresh`, `Jinx–Tahm Kench`) bị đẩy xuống cuối chỉ vì mới xuất hiện `1–4` trận trong 60 ngày. Cách xử lý là nhân hệ số ưu tiên năm gần nhất (`0,75` mỗi năm), ưu tiên tương tác cùng đường Bot–Sup hơn khác đường, và cho phép các tướng đã tích lũy `≥ 50` ván qua nhiều mùa được xếp bình đẳng theo điểm trong khi vẫn giữ nhãn cảnh báo `Ít mẫu`.
- *Vòng 2:* Sửa hai lỗi trong thuật toán nhìn trước 1 lượt (tính độ tin cậy theo lượng mẫu của chính tướng đang xét thay vì của đối tác, và bỏ điểm rơi đột ngột về `0` khi số đối tác ít hơn số lượt xen giữa của đối thủ), đưa tỷ lệ trúng ở hai lượt cuối Pha 1 từ `59,68%` lên **`61,26%`**.
- *Vòng 3:* Đưa trực tiếp Mô hình Lai `60% Item-Item CF + 40% Content-Based` vào lõi gợi ý, giúp cải thiện đồng đều điểm trung bình theo tướng (`39,09%`), Pha chọn thứ 2 (`55,15%`) và ghép cặp Đường dưới (`71,55%`).
- *Loại bỏ các thử nghiệm làm giảm chất lượng:* Những ý tưởng kém hiệu quả khi đo lại (như bỏ thành phần đối đầu/đồng đội, đổi cách đếm lượt xen giữa làm lượt cuối Pha 1 tụt còn `59,29%`, hay trộn dữ liệu quá cũ thay cho dữ liệu cùng mùa làm giảm nhóm tướng phổ biến) đều bị loại bỏ.

### 5.4. Trải nghiệm sản phẩm Web hoàn thiện

Toàn bộ kết quả nghiên cứu và hệ thống gợi ý được tích hợp vào ứng dụng Web gồm **8 không gian chức năng**: *Trang chủ, Bàn Cấm/Chọn Đấu giải (Fearless BO5) kèm Phân tích sau Cấm/Chọn, Tra cứu kèo Xếp hạng (Rank Workspace), Khám phá lịch sử 103.164 ván đấu (2014–2026), Danh mục 173 Tướng, Hồ sơ 76 Đội tuyển kèm logo, Lịch thi đấu trực tuyến* và *Thư viện Báo cáo*.

Để thao tác trên dữ liệu lớn (`13` mùa lịch sử CSV và `44.550` lượt đối đầu Rank) vẫn mượt mà, backend áp dụng bốn tối ưu không làm thay đổi điểm số: bộ đệm đĩa có kiểm tra phiên bản cho bảng đếm cặp nhiều mùa, tra cứu kèo Rank qua chỉ mục `groupby.indices` (giữ đủ `100%` `13.442` cặp tướng mà không cắt sẵn bảng con dư thừa), vector hóa phép gom nhóm thống kê và lưu đệm bảng tổng kết cho các ván đã chốt xong. Nhờ đó thời gian phản hồi mỗi lượt Ban/Pick duy trì khoảng `0,2–0,6` giây và không bị chậm dần sang Ván 4–5 Fearless.

![Hình 17: Giao diện Bàn Cấm/Chọn Đấu giải và khung Hiểu lựa chọn cảnh báo khi thiếu dữ liệu đối đầu](../reports/general_draft_20261128/browser/lane-audit.png)  
*Hình 17 (Ảnh chụp giao diện thực tế): Bố cục 3 cột (Gợi ý bên trái, Bàn Cấm/Chọn ở giữa, Chọn tay bên phải) kết hợp bảng **Hiểu lựa chọn** bên dưới. Khi kèo `Renekton gặp Ambessa` mới có `2` trận Đấu giải (dưới ngưỡng `5` trận), hệ thống cảnh báo thiếu căn cứ và đặt song song số liệu Đấu giải với Xếp hạng (`10` trận) kèm `GD15` để người dùng tự quyết định.*

![Hình 18: Giao diện Bàn Cấm/Chọn phiên bản hoàn thiện với chân dung tướng, Điểm hai lượt và Lượt sau dự kiến](../reports/figures/fig_story_4_ui_prodraft_latest.png)  
*Hình 18 (Ảnh chụp giao diện thực tế, phiên bản hoàn thiện): Ở giai đoạn thiếu tướng của Fearless BO5, hệ thống gợi ý các cặp Đường dưới còn nguyên vẹn (`Tristana–Rell`, `Zeri–Yuumi`, `Varus–Renata Glasc`, `Aphelios–Thresh`), hiển thị rõ **Điểm hai lượt**, **Lượt sau dự kiến**, phương án dự phòng nếu bị cấm mất 2 lựa chọn đầu, và giữ nhãn **`Ít mẫu`** khi cần lưu ý.*

![Hình 19: Khung Phân tích sau Cấm/Chọn hiển thị ước lượng theo meta hiện tại, bố cục 2 cột sớm/late, nhóm K-Means và 5 kèo đi đường](../reports/figures/fig_story_5_post_draft_analysis.png)  
*Hình 19 (Ảnh chụp giao diện thực tế sau khi chốt đủ 20 lượt): Giao diện chia 2 cột đối xứng có đường kẻ dọc ở giữa cho hai đội, hiển thị ước lượng ưu thế theo đúng cửa sổ lịch sử đang chọn (kèm đối chiếu mô hình đóng băng), nhận định lối đánh (`T1` thiên hướng Kéo dài/Câu Late so với `Gen.G` thiên hướng Đánh sớm/Snowball), nhóm K-Means và bảng chi tiết 5 đường tô màu Xanh/Đỏ.*

![Hình 20: Giao diện Tra cứu kèo Xếp hạng độc lập trên 4.455 ván đấu](../reports/general_draft_20261128/browser/rank-desktop.png)  
*Hình 20 (Ảnh chụp giao diện thực tế, Không gian Xếp hạng): Cho phép lọc kèo đối đầu theo vị trí, tướng, máy chủ và phiên bản (ví dụ `Đường trên gặp Jayce` tại máy chủ Hàn Quốc), xem tỷ lệ thắng kèm khoảng tin cậy Wilson 95%, chỉ số vàng/kinh nghiệm/lính phút 10–15 và xuất bảng ra tệp CSV/JSON.*

---

## BƯỚC 6: TỔNG KẾT KIẾN THỨC MÔN HỌC, HẠN CHẾ VÀ HƯỚNG PHÁT TRIỂN

### 6.1. Tổng hợp các kiến thức môn học đã vận dụng

Bảng dưới đây đối chiếu cách toàn bộ 6 chương (và phần Pandas) của môn *Nhập môn Khoa học Dữ liệu* được áp dụng vào từng phần của đồ án:

| Chương môn học | Kiến thức đã áp dụng thực tế trong đồ án | Phần mở rộng thực tế & Ghi chú phạm vi |
|---|---|---|
| **Chương 1:** Toán, Xác suất & Thống kê | Vector/ma trận, xác suất có điều kiện, thống kê mô tả, độ lệch (Skewness), Định lý Giới hạn Trung tâm (CLT), 3 Kiểm định giả thuyết A/B | Hiệu chỉnh đa kiểm định Holm-Bonferroni, khoảng tin cậy Wilson 95%, làm trơn Empirical-Bayes |
| **Chương 2:** Chuẩn bị dữ liệu | Thu thập API/CSV, xử lý thiếu/sai và 4 bẫy dữ liệu, chuẩn hóa Min-Max/Z-Score, Lấy mẫu phân tầng vs ngẫu nhiên, Điền khuyết (`Mean/Median/kNN/MICE`), Chọn đặc trưng (`Forward/Backward`), PCA | Cơ chế đóng băng dữ liệu theo mốc thời gian và mã hóa mở rộng chống rò rỉ |
| **Chương 3:** Trực quan hóa dữ liệu | Đủ 10 nhóm biểu đồ 300 DPI: Heatmap, Histogram + KDE, Box Plot, Grouped Bar, Line/ROC, Error Bars & CI Band, 2D KDE Contour + Annotations, 3D Scatter, Subplots | Giao diện Web tương tác bằng React/TypeScript |
| **Chương 4:** Học máy | Chia tập Holdout & 5-Fold GroupKFold CV, GridSearchCV, Đường cong Bias–Variance, đối chiếu đủ 9 mô hình Phân loại, 5 mô hình Hồi quy (`Linear/Poly/Ridge/Lasso`), Phân cụm `K-Means` | Bổ sung `XGBoost` chạy GPU và hiệu chỉnh xác suất (Calibration). *Không dùng CNN ảnh hay Học tăng cường vì dữ liệu là bảng thống kê ngoại tuyến* |
| **Chương 5 & 5x:** CSDL SQL & Pandas | Thiết kế SQLite, `JOIN`, `GROUP BY/HAVING`, CTEs, Window Functions, `EXISTS/NOT EXISTS/EXCEPT`, Subquery; Pandas `MultiIndex`, `pivot_table`, `groupby.filter/transform` | *Dùng SQLite thay vì NoSQL vì quy mô bảng quan hệ gọn nhẹ, dễ tái lập* |
| **Chương 6:** Hệ thống Gợi ý | Hồ sơ Item/User (sở thích ngầm), Content-Based (Cosine), User-User CF, Item-Item CF, Mô hình Lai (Hybrid CB + Item-Item CF), đánh giá Recall, Precision@10, MRR, Masked RMSE | Mở rộng sang bài toán Cấm/Chọn theo lượt Fearless BO5, nhìn trước 1 lượt chọn và ứng dụng Web 8 trang |

### 6.2. Những hạn chế thẳng thắn của đồ án

1. Tương quan thống kê không đồng nghĩa với quan hệ nhân quả: Tỷ lệ thắng lịch sử và điểm ưu tiên Cấm/Chọn phản ánh xu hướng quan sát được trong dữ liệu, chịu ảnh hưởng bởi trình độ của cả tập thể đội tuyển, không phải lời khẳng định tuyệt đối về sức mạnh kỹ năng hay xác suất thắng.
2. Độ trễ thích ứng khi xuất hiện chiến thuật dị hoàn toàn mới (Cold-Start ở `1–3` trận đầu): Khi một lối chơi lạ (như mang tướng Đấu sĩ hoặc Pháp sư sang Đường dưới/Hỗ trợ) mới xuất hiện ở 1–3 ván đầu tiên, con người có thể nhận ra ngay qua ghi chú cập nhật phiên bản, còn mô hình thuần thống kê không phân biệt chắc chắn ở `1–3` mẫu xem đó là xu hướng sắp phổ biến hay chỉ là thử nghiệm lẻ tẻ. Thống kê toàn giải CKTG 2026 (`110` ván, `1.100` lượt chọn) cho thấy **`95,9%`** lượt Đường dưới vẫn là Xạ thủ thuần, **`95,0%`** lượt Hỗ trợ là tướng Hỗ trợ chuẩn, và chỉ **`2,64%`** (`29/1.100` lượt) là lựa chọn lệch vai trò phụ. Vì vậy, giữ ngưỡng `5` trận là đánh đổi có chủ đích để bảo vệ độ chính xác cho ~95% lượt chọn chuẩn; phần `0–4` ván đầu được bù bằng cơ chế **con người phối hợp (Human-in-the-loop)** qua nút **Đặt mục tiêu (`+ Mục tiêu`)** và **Chọn tay gán vị trí tự do** trên giao diện.
3. Bộ gợi ý cấm tối ưu từng lượt đơn lẻ chưa nhìn trước chuỗi cấm đối với cặp phụ thuộc bất đối xứng: Trong `60` ngày gần nhất (`128` ván), `Ashe` đi kèm `Seraphine` tới **`20/21` ván (`95,2%`)** với độ hiện diện nền chỉ `18,8%` (`3` lượt cấm), còn `Seraphine` có độ hiện diện nền **`41,4%`** (`29` lượt cấm). Do bộ cấm hiện tại tối ưu hiệu số từng lượt (`làm yếu đối thủ − tự làm hẹp bể tướng đội mình`), ở Ván 5 Fearless khi bể Hỗ trợ cạn kiệt, hệ thống có thể cấm `Ashe` ở B1 (vì giữ `Seraphine` ít làm thiệt bể tướng mình hơn) rồi sang B2 vẫn cấm tiếp `Seraphine`, thay vì cấm thẳng `Seraphine` từ B1 để làm tụt giá trị cả cặp chỉ bằng **1 lượt cấm**.
4. Chưa tối ưu chiến lược để dành tướng xuyên cả 5 ván BO5: Hệ thống tuân thủ đúng luật khóa tướng qua 5 ván và xét trước 1 lượt chọn kế tiếp, nhưng chưa xây dựng cây tìm kiếm đa ván để tính toán việc "để dành tướng cho Ván 5", vì thực nghiệm Bước 4 đã cho thấy hàm dự đoán thắng thua từ đội hình phút 0 chưa đủ độ tin cậy cho tìm kiếm sâu.

### 6.3. Hướng phát triển và Kết luận

Đồ án có thể mở rộng theo bốn hướng thực tế: (1) bổ sung cơ chế **nhìn trước chuỗi cấm đa lượt (multi-ban lookahead)** xét độ phụ thuộc bất đối xứng giữa hai tướng trong cặp để ưu tiên cấm tướng trụ cột trong 1 lượt cấm; (2) khai thác tốc độ tăng lượt chọn/cấm ở bậc Xếp hạng Cao thủ/Thách đấu (thường đi trước giải chuyên nghiệp 1–2 tuần) để bắt xu hướng sớm hơn; (3) thêm cửa sổ theo dõi ngắn hạn `7` ngày bên cạnh nền `60` ngày để nhận diện các tướng đang tăng tốc đột biến; và (4) mã hóa thông tin tăng/giảm sức mạnh trong ghi chú cập nhật (Patch Notes) nhằm rút ngắn độ trễ ngay từ ván đầu phiên bản mới.

Đi trọn 6 bước từ bài toán thực tế của thể thức Fearless Draft BO5 tới ứng dụng Web hoạt động đầy đủ, đồ án vận dụng toàn bộ khung kiến thức của môn *Nhập môn Khoa học Dữ liệu* theo cách làm việc thực chứng: làm sạch dữ liệu cẩn trọng, kiểm định giả thuyết có kiểm soát, tách bạch giữa dự đoán kết quả trận đấu với gợi ý Cấm/Chọn, và kiểm chứng lại từng vòng cải tiến bằng số liệu thật.
