# BÁO CÁO ĐỒ ÁN CUỐI KỲ MÔN NHẬP MÔN KHOA HỌC DỮ LIỆU

> **HỌC VIỆN CÔNG NGHỆ BƯU CHÍNH VIỄN THÔNG — CƠ SỞ TẠI TP. HỒ CHÍ MINH**  
> **KHOA CÔNG NGHỆ THÔNG TIN**  
> **Môn học:** Nhập môn Khoa học Dữ liệu  
> **Giảng viên hướng dẫn:** TS. Thái Tuyết Hải  
> **Tên đề tài:** *Hệ Thống Trợ Lý Phân Tích Cấm/Chọn (Fearless Draft BO5), Dự Đoán Thắng Thua Hai Giai Đoạn và Đối Chiếu Chiến Thuật Đấu Giải với Đấu Xếp Hạng trong Esports Liên Minh Huyền Thoại*  
> **Sinh viên thực hiện:** *[Điền Họ và Tên — MSSV — Lớp]*  
> **Tháng 12 năm 2026**

---

## TÓM TẮT ĐỒ ÁN

Đồ án này xây dựng một hệ thống phân tích và hỗ trợ ra quyết định bằng Khoa học Dữ liệu trong lĩnh vực Thể thao điện tử (Esports) — cụ thể là bộ môn **Liên Minh Huyền Thoại (League of Legends)**. Xuất phát từ bài toán rất thực tế của mùa giải 2025–2026 khi thể thức thi đấu **Fearless Draft BO5** khiến 30 đến 40 vị tướng mạnh nhất bị khóa dần qua từng ván, báo cáo dẫn dắt người đọc đi qua trọn vẹn 6 bước của một quy trình Khoa học Dữ liệu thực tế: từ việc đặt bài toán, làm sạch dữ liệu, trực quan hóa, kiểm định giả thuyết, thực nghiệm Học máy hai giai đoạn, cho tới thiết kế Hệ thống Gợi ý Cấm/Chọn và đóng gói thành một ứng dụng Web hoàn chỉnh.

Những kết quả nổi bật nhất của đồ án bao gồm:

- **Kho dữ liệu đa nguồn đã làm sạch:** Tổng hợp `3.000` ván Đấu giải chuyên nghiệp (`2.431` ván đầy đủ chỉ số phút 10), `1.009` ván Đấu xếp hạng phút 10, `2.029` ván thống kê kèo đối đầu xếp hạng (`20.290` lượt đối đầu có hướng), cùng kho lịch sử mở rộng `19.992` ván đấu giải (`2025–2026`) và hồ sơ `173` vị tướng.
- **Ba phát hiện thống kê thú vị giữa Đấu giải (Pro) và Đấu xếp hạng (Rank):** Phe Xanh có lợi thế thắng rõ rệt ở Đấu giải (**`53,83%`**) nhưng lại **thấp hơn Phe Đỏ** ở Đấu xếp hạng (**`45,49%`**). Khi dẫn trước từ `1.000` vàng trở lên ở phút thứ 10, tỷ lệ thắng giữa Đấu giải (`77,08%`) và Đấu xếp hạng (`80,37%`) không chênh lệch có ý nghĩa thống kê, nhưng trận đấu giải kéo dài hơn tới **`+6,6` phút** (`31,5` so với `25,0` phút). Ở Đấu xếp hạng, kiểm soát đồng thời Sâu Hư Không và Rồng đầu tiên giúp tỷ lệ thắng tăng từ `32,61%` lên **`75,27%`**.
- **Thực nghiệm Học máy hai giai đoạn (Phút 0 so với Phút 10):** Khi thử dự đoán kết quả thắng thua, mô hình chỉ dùng đội hình trước trận (phút 0) chỉ đạt độ chính xác **`55,17%`** (thấp hơn mức nền `56,50%`), trong khi bổ sung trạng thái kinh tế phút thứ 10 giúp độ chính xác tăng lên **`67,61%`** (ROC-AUC đạt **`0,7413`**) qua đối chiếu đủ 9 thuật toán phân loại. Điều này cho thấy diễn biến trong trận mới quyết định phần lớn kết quả — củng cố định hướng thiết kế của nhánh Gợi ý Cấm/Chọn là **tập trung gợi ý tướng phù hợp ngữ cảnh và đội hình**, không dùng bài toán đoán thắng/thua.
- **Hệ thống Gợi ý Lai & Phân tích sau Cấm/Chọn trên Web:** Kết hợp giữa **Lọc cộng tác theo tướng (Item-Item Collaborative Filtering — 60%)** và **Gợi ý theo nội dung (Content-Based — 40%)** đạt thứ hạng gợi ý tốt nhất trên tập đánh giá chuẩn (`MRR@10 = 0,2607`, Recall trung bình theo tướng `49,30%` vượt xa cách gợi ý theo độ phổ biến `44,20%`). Khi tích hợp lên ứng dụng Web và qua 4 vòng cải tiến kiểm chứng trên `129` ván đấu năm 2026 (`1.229` lượt chọn), tỷ lệ gợi ý đúng trong Top 5 tăng từ `54,60%` lên **`56,63%`**, riêng lượt ghép cặp Đường dưới tăng từ `66,95%` lên **`71,55%`**. Sau khi hoàn tất 20 lượt Cấm/Chọn, hệ thống hiển thị ngay bảng **Phân tích sau Cấm/Chọn** gồm tỷ lệ thắng tham khảo, đề xuất lối đánh (*Đánh sớm / Snowball* hay *Kéo dài / Câu Late*), nhóm đội hình K-Means và 5 kèo đi đường.

---

## MỤC LỤC

1. [Bước 1 — Đặt bài toán: Động lực thực tế và Luật chơi tóm tắt](#bước-1--đặt-bài-toán-động-lực-thực-tế-và-luật-chơi-tóm-tắt)
2. [Bước 2 — Chuẩn bị dữ liệu: Gỡ 4 bẫy thực tế và Khai thác SQL/Pandas](#bước-2--chuẩn-bị-dữ-liệu-gỡ-4-bẫy-thực-tế-và-khai-thác-sqlpandas)
3. [Bước 3 — Khám phá dữ liệu và Ba kiểm định giả thuyết](#bước-3--khám-phá-dữ-liệu-và-ba-kiểm-định-giả-thuyết)
4. [Bước 4 — Thực nghiệm Học máy: Dự đoán hai giai đoạn, Hồi quy và Phân cụm](#bước-4--thực-nghiệm-học-máy-dự-đoán-hai-giai-đoạn-hồi-quy-và-phân-cụm)
5. [Bước 5 — Xây dựng Hệ thống Gợi ý Lai và Sản phẩm Web thực tế](#bước-5--xây-dựng-hệ-thống-gợi-ý-lai-và-sản-phẩm-web-thực-tế)
6. [Bước 6 — Tổng kết kiến thức môn học, Hạn chế và Hướng phát triển](#bước-6--tổng-kết-kiến-thức-môn-học-hạn-chế-và-hướng-phát-triển)

---

## BƯỚC 1 — ĐẶT BÀI TOÁN: ĐỘNG LỰC THỰC TẾ VÀ LUẬT CHƠI TÓM TẮT

### 1.1. Bối cảnh và lý do thực hiện đề tài

Trong các giải đấu Thể thao điện tử (Esports) chuyên nghiệp, Liên Minh Huyền Thoại (LMHT) là một trong những bộ môn có lượng dữ liệu thi đấu phong phú, công khai và có cấu trúc rõ ràng nhất. Đặc biệt, từ mùa giải 2025–2026, nhà phát hành Riot Games áp dụng rộng rãi thể thức **Fearless Draft BO5** (loạt đấu tối đa 5 ván) tại các giải đấu lớn.

Theo luật mới này, **bất kỳ vị tướng nào đã được hai đội chọn thi đấu ở các ván trước sẽ bị khóa vĩnh viễn cho cả hai đội trong phần còn lại của loạt trận**. Chỉ sau 3 đến 4 ván đấu, từ **30 đến 40 vị tướng mạnh nhất của phiên bản đã không còn được phép chọn**. Điều này tạo ra một thách thức thực sự cho huấn luyện viên và người phân tích: ở những ván quyết định (Ván 4, Ván 5), không ai có thể nhớ hết bằng cảm tính xem những cặp tướng nào còn nguyên vẹn, tướng nào phù hợp với thói quen của từng tuyển thủ, hay cấm vị tướng nào sẽ gây khó khăn nhất cho đối thủ.

Bên cạnh bài toán Cấm/Chọn trước trận, cộng đồng người chơi và giới phân tích cũng luôn đặt ra nhiều câu hỏi thú vị về sự khác biệt giữa **Đấu giải chuyên nghiệp (Pro Play)** và **Đấu xếp hạng đơn (Solo Queue Rank)** — chẳng hạn lợi thế chọn phe có giống nhau không, hay lợi thế dẫn vàng đầu trận có quyết định kết quả theo cùng một cách hay không.

Đây là một bối cảnh lý tưởng cho môn *Nhập môn Khoa học Dữ liệu*, bởi bài toán tự nhiên đòi hỏi trọn vẹn toàn bộ quy trình từ làm sạch dữ liệu, truy vấn SQL/Pandas, trực quan hóa, kiểm định thống kê, học máy hai giai đoạn cho tới xây dựng hệ thống gợi ý thực tế.

![Hình 1: Toàn cảnh hành trình 6 bước của đồ án từ bài toán Fearless BO5 đến Hệ thống Gợi ý Lai](../reports/figures/fig_story_1_journey_roadmap.png)  
*Hình 1: Sơ đồ tổng thể 6 bước triển khai đồ án — mỗi bước xuất phát từ một câu hỏi cụ thể, được kiểm chứng bằng dữ liệu thật và dẫn trực tiếp tới quyết định thiết kế ở bước kế tiếp.*

### 1.2. Tóm tắt luật chơi trong 1 phút (dành cho người đọc ngoài ngành)

Để người đọc dù chưa từng chơi LMHT vẫn dễ dàng theo dõi toàn bộ báo cáo, một ván đấu được hiểu đơn giản như một trận cờ chiến thuật 5 đấu 5:

1. **Hai phe và 5 vị trí cố định:** Mỗi trận có hai đội là **Phe Xanh (Blue)** và **Phe Đỏ (Red)**. Mỗi đội gồm 5 người chơi đảm nhiệm 5 vai trò khác nhau: **Đường trên (Top)**, **Đi rừng (Jungle)**, **Đường giữa (Mid)**, **Đường dưới (Bot)** và **Hỗ trợ (Support)** — trong đó Đường dưới và Hỗ trợ đi chung một đường nên khả năng phối hợp cặp đôi rất quan trọng. Danh mục trò chơi hiện có **`173` vị tướng**.
2. **Giai đoạn Cấm/Chọn (Phút 0 — gồm 20 lượt):** Trước khi vào trận, hai đội lần lượt thực hiện 20 hành động chia thành 2 pha:
   - *Pha 1 (12 lượt):* Hai bên cấm trước 6 tướng (`3` cấm mỗi đội) rồi lần lượt chọn 6 tướng đầu tiên (`3` tướng mỗi đội).
   - *Pha 2 (8 lượt):* Hai bên cấm thêm 4 tướng (`2` cấm mỗi đội) để hạn chế các vị trí đối thủ chưa chọn, rồi chọn nốt 4 tướng hoàn thiện đội hình.
3. **Luật Fearless BO5:** Tướng đã *chọn* (10 tướng mỗi ván) bị khóa sang các ván tiếp theo trong cùng loạt trận (số tướng bị khóa tăng dần: `0 → 10 → 20 → 30 → 40` tướng qua 5 ván). Tướng bị *cấm* thì không bị khóa sang ván sau.
4. **Mốc Phút 10 trong trận (Lăn cầu tuyết — Snowball):** Sau 10 phút thi đấu, đội chơi tốt hơn sẽ tích lũy lợi thế về **Vàng** (để mua trang bị), **Kinh nghiệm** (để lên cấp độ kỹ năng), **Chỉ số lính** và kiểm soát hai mục tiêu lớn sớm là **Sâu Hư Không** và **Rồng đầu tiên**.

### 1.3. Bốn câu hỏi dẫn dắt toàn bộ đồ án

1. **Về dữ liệu:** Dữ liệu thi đấu thực tế ẩn chứa những sai lệch cấu trúc nào và cần làm sạch, tổ chức ra sao để kết quả phân tích không bị méo?
2. **Về thống kê:** Chiến thuật ở Đấu giải chuyên nghiệp và Đấu xếp hạng giống và khác nhau ở điểm nào (về lợi thế phe Xanh, hiệu quả dẫn vàng phút 10 và mục tiêu lớn)?
3. **Về Học máy:** Chỉ nhìn đội hình Cấm/Chọn lúc phút 0 có đủ để dự đoán đội thắng hay không, hay cần đến diễn biến phút thứ 10?
4. **Về Hệ thống Gợi ý:** Làm thế nào để xây dựng công cụ gợi ý Cấm/Chọn cho thể thức Fearless BO5 vừa chính xác, vừa minh bạch lý do cho người dùng?

---

## BƯỚC 2 — CHUẨN BỊ DỮ LIỆU: GỠ 4 BẪY THỰC TẾ VÀ KHAI THÁC SQL/PANDAS

### 2.1. Tổng quan 4 nguồn dữ liệu thực tế

Để có cái nhìn toàn diện và đối chiếu được giữa Đấu giải với Đấu xếp hạng, đồ án thu thập dữ liệu từ 4 nguồn uy tín trong hệ sinh thái Esports LMHT và hợp nhất vào hệ quản trị cơ sở dữ liệu quan hệ SQLite:

| Nguồn dữ liệu | Mục đích sử dụng trong đồ án | Quy mô dữ liệu sạch |
|---|---|---|
| **Oracle's Elixir (Đấu giải chuyên nghiệp)** | Phân tích Đấu giải, huấn luyện Học máy và làm nền cho công cụ gợi ý Cấm/Chọn | **`3.000` ván đấu sạch** (năm 2025–2026) thuộc 6 giải hàng đầu (`LPL, LCK, LCP, EWC, WLDs, MSI`), gồm `30.000` lượt thi đấu của tuyển thủ thuộc `76` đội; trong đó **`2.431` ván** đầy đủ thông số phút 10. Kho lịch sử mở rộng bổ sung `19.992` ván (`2025–2026`) và `9.947` ván thành tích đội (`2014–2026`). |
| **Riot Match-v5 API (Đấu xếp hạng phút 10)** | Đối chiếu Đấu giải vs Đấu xếp hạng trong Kiểm định giả thuyết và mô hình phút 10 | **`1.009` ván xếp hạng sạch** (đã loại bỏ các trận hủy sớm dưới 10 phút) thu thập từ hai máy chủ cạnh tranh cao là Hàn Quốc (`KR`, `459` ván) và Việt Nam (`VN2`, `550` ván). |
| **Kho kèo đối đầu Xếp hạng (đóng băng)** | Cung cấp dữ liệu tra cứu độc lập cho trang thống kê kèo Xếp hạng trên Web | **`2.029` ván đóng băng** trên 4 máy chủ (`EUW1, KR, NA1, VN2`), tương đương **`20.290` lượt đối đầu có hướng** kèm chỉ số phút 10 và phút 15. |
| **Riot Data Dragon & PandaScore API** | Cung cấp chỉ số gốc đồng nhất của tướng, logo đội tuyển và lịch thi đấu trực tuyến | **`173` vị tướng** kèm 5 chỉ số cơ bản chuẩn hóa; **`76/76` logo đội tuyển** và luồng lịch thi đấu cập nhật theo giờ Việt Nam. |

### 2.2. Bốn "cái bẫy dữ liệu" thực tế đã phát hiện và cách xử lý

Khi bắt tay vào xử lý dữ liệu thô, nhóm gặp ngay 4 vấn đề rất dễ dẫn tới sai lầm nếu làm sạch một cách máy móc:

1. **Nhầm lẫn đơn vị quan sát (10 dòng tuyển thủ không phải 10 trận đấu):** Trong tệp dữ liệu Đấu giải, mỗi trận đấu được lưu thành `12` dòng (`10` dòng cho 10 tuyển thủ và `2` dòng tổng hợp cho hai đội). Nếu tính tỷ lệ thắng hoặc chia tập huấn luyện/kiểm tra theo từng dòng mà không gom theo mã trận, mẫu số sẽ bị nhân sai gấp 10 lần và cùng một trận đấu sẽ rơi vào cả hai tập. *Cách xử lý:* Tách thành 3 bảng độc lập đúng đơn vị — bảng cấp trận Cấm/Chọn (`3.000` ván), bảng cấp trận phút 10 (`2.431` ván) và bảng cấp tuyển thủ (`30.000` dòng).
2. **Hiểu nhầm chênh lệch vàng âm ở Đấu xếp hạng là dữ liệu lỗi:** Trong `1.009` ván Xếp hạng, có **`525` ván** mang giá trị chênh lệch vàng phút 10 âm (`< 0`). Thực chất, dữ liệu được biểu diễn theo góc nhìn của Phe Xanh (`Vàng Xanh − Vàng Đỏ`), nên giá trị âm đơn giản là các trận Phe Đỏ đang dẫn trước. *Cách xử lý:* Giữ nguyên toàn bộ `525` giá trị âm để bảo toàn bức tranh cân bằng giữa hai phe.
3. **Không điền số `0` giả vào `569` ván Đấu giải thiếu thông số phút 10:** Trong `3.000` ván Đấu giải, có `569` ván bị khuyết đồng loạt cả 3 cột kinh tế phút 10 (vàng, kinh nghiệm, lính). Nếu điền mặc định bằng `0` (hoặc điền bằng giá trị trung bình), ta sẽ vô tình tạo ra `569` trận "hòa tuyệt đối ở phút 10" làm sai lệch mô hình. *Cách xử lý:* Giữ đủ `3.000` ván cho các bài toán chỉ cần kết quả và Cấm/Chọn, còn mọi phân tích liên quan đến phút 10 chỉ sử dụng đúng **`2.431` ván có số đo thực**.
4. **Ngăn chặn rò rỉ dữ liệu tương lai:** Khi đánh giá khả năng dự đoán cho một trận đấu diễn ra vào tháng 6, hệ thống tuyệt đối không được dùng số liệu từ các trận tháng 7–11. Mọi bước đánh giá Học máy và Gợi ý đều tuân thủ chặt chẽ mốc thời gian quá khứ và tách nhóm theo từng trận đấu.

### 2.3. Kiểm chứng các kỹ thuật Chuẩn bị dữ liệu (Chương 1 & Chương 2)

Trước khi chuyển sang bước phân tích sâu, đồ án kiểm chứng trực tiếp 4 nguyên lý nền tảng trên chính kho dữ liệu sạch để có căn cứ lựa chọn phương pháp hợp lý nhất:

![Hình 2: Kiểm chứng nền móng dữ liệu — Quy mô sạch, Lấy mẫu phân tầng giảm 18 lần sai lệch và Đối chứng 4 kỹ thuật điền khuyết](../reports/figures/fig_story_2_data_pipeline_audit.png)  
*Hình 2: (A) Tách rõ quy mô từng kho dữ liệu sạch theo phạm vi đo; (B) Lấy mẫu phân tầng theo giải đấu giảm sai lệch phân bố xuống gấp 18 lần so với lấy mẫu ngẫu nhiên; (C) So sánh sai số khôi phục vàng phút 10 của 4 kỹ thuật điền khuyết trên 1.100 ô bị che ngẫu nhiên.*

- **Định lý Giới hạn Trung tâm (CLT):** Thời lượng ván Đấu giải (`2.431` ván) có phân phối lệch phải rõ rệt (độ lệch `+0,81`, trung bình `32,4` phút) vì một số trận kéo dài 45–55 phút. Khi lấy mẫu lặp lại `1.000` lần với cỡ mẫu `30` ván, phân phối trung bình mẫu hội tụ về dạng hình chuông đối xứng chuẩn (độ lệch giảm còn `+0,05`, sai số chuẩn thực nghiệm `0,96` phút khớp sát lý thuyết `0,95` phút).
- **Lấy mẫu phân tầng (Stratified) vượt trội lấy mẫu ngẫu nhiên:** Rút thử `10%` dữ liệu lặp `200` lần trên `3.000` ván cho thấy lấy mẫu phân tầng theo 6 giải đấu giúp giảm sai lệch tỷ lệ giữa các giải xuống **nhỏ hơn 18 lần** (từ `0,0430` còn `0,0024`). Vì lý do này, ở Bước 5, tập kiểm tra `129` ván năm 2026 của hệ thống gợi ý được thiết kế theo đúng phương pháp lấy mẫu phân tầng theo giải và phiên bản.
- **So sánh 4 phương pháp điền khuyết:** Khi che ngẫu nhiên `15%` (`1.100` ô) trong 3 cột kinh tế phút 10, phương pháp hồi quy lặp đa biến **MICE** đạt sai số nhỏ nhất (**`322,9` vàng**), vượt trội so với **kNN** (`458,8` vàng), **Median** (`931,4` vàng) và **Mean** (`932,4` vàng). Điều này cũng khẳng định MICE chỉ phát huy sức mạnh khi còn giữ được 2 trong 3 cột liên quan — củng cố quyết định không điền giả lên `569` ván bị khuyết sạch cả 3 cột.
- **Lựa chọn đặc trưng tự động:** Cả hai thuật toán chọn tiến (Forward Selection) và loại lùi (Backward Elimination) đều hội tụ độc lập vào đúng 3 đặc trưng mạnh nhất lúc phút 10: **chênh lệch vàng, chênh lệch kinh nghiệm và chênh lệch lính**.

![Hình 3: Độ phủ dữ liệu của kho Xếp hạng 2.029 ván theo cụm máy chủ và theo ngưỡng số trận tối thiểu](../reports/rank_snapshot_20261127/coverage.png)  
*Hình 3: Phân bố `2.029` ván Xếp hạng theo 4 cụm máy chủ (phải) và số cặp kèo đối đầu giữ lại được theo ngưỡng số trận tối thiểu (trái). Biểu đồ này lý giải vì sao đồ án chọn ngưỡng tối thiểu **`5` trận** để đánh giá độ tin cậy kèo: đủ loại bỏ nhiễu từ 1–4 trận ngẫu nhiên nhưng vẫn giữ được độ phủ kèo rộng trên cả 5 vị trí.*

### 2.4. Tổ chức và khai thác dữ liệu bằng SQL & Pandas (Chương 5 & 5x)

**Lý do chọn cơ sở dữ liệu quan hệ SQLite:** Dữ liệu trận đấu có liên kết bảng chặt chẽ (trận đấu – đội tuyển – tuyển thủ – tướng) ở quy mô vài nghìn đến hai chục nghìn ván. SQLite xử lý mọi truy vấn kết nối bảng và hàm cửa sổ chỉ trong vài mili-giây, đồng thời lưu gọn trong một tệp duy nhất giúp dễ dàng kiểm tra và tái lập mà không cần cài đặt máy chủ phức tạp.

Một số kết quả tiêu biểu khai thác trực tiếp qua SQL và Pandas:

- **Kèo đối đầu 1v1 phổ biến nhất đường trên (Self-JOIN):** `Ambessa vs Rumble` (`80` ván, Phe Xanh thắng `53,8%`), `Rumble vs Ornn` (`79` ván), `K'Sante vs Rumble` (`77` ván).
- **Cặp đôi Đường dưới hiệu quả nhất (Intra-team JOIN + HAVING):** `Varus + Poppy` dẫn đầu với tỷ lệ thắng **`76,5%`** (`13/17` ván), tiếp theo là `Sivir + Poppy` (`75,0%`), `Sivir + Braum` (`75,0%`) và `Caitlyn + Braum` (`72,7%`).
- **Tướng được ưu tiên Cấm/Chọn cao nhất toàn kho `3.000` ván (CTE + Subquery):** `Orianna` (`59,87%` số trận xuất hiện trong cấm hoặc chọn), `Varus` (`58,80%`), `Vi` (`55,23%`) và `Rumble` (`55,07%`).
- **Xếp hạng tuyển thủ đi đường (Window Function):** Ở nhóm thi đấu từ `15` ván trở lên, `Peyz` (`T1`, Đường dưới, trung bình **`+382` vàng** phút 10) và `Xun` (`BLG`, Đi rừng, **`+193` vàng** phút 10) đứng đầu bảng xếp hạng theo vị trí.
- **So sánh 5 mức chênh lệch vàng phút 10 giữa Đấu giải và Đấu xếp hạng (góc nhìn Phe Xanh — `UNION ALL` + `CASE WHEN`):**

| Mức chênh lệch vàng phút 10 (Phe Xanh) | Đấu giải (`2.431` ván) | Tỷ lệ thắng Pro | Thời lượng Pro | Xếp hạng (`1.009` ván) | Tỷ lệ thắng Rank | Thời lượng Rank |
|---|---:|---:|---:|---:|---:|---:|
| 1. Dẫn lớn (`≥ +2.000` vàng) | 158 | **87,97%** | 29,3 phút | 186 | **83,87%** | 24,4 phút |
| 2. Dẫn vừa (`+1.000` đến `+1.999`) | 370 | 79,46% | 32,0 phút | 130 | 67,69% | 26,0 phút |
| 3. Cân bằng (`-999` đến `+999`) | 1.480 | 51,69% | 33,0 phút | 352 | 44,89% | 27,1 phút |
| 4. Thua vừa (`-1.000` đến `-1.999`) | 343 | 30,32% | 32,3 phút | 133 | 24,06% | 25,5 phút |
| 5. Thua sâu (`≤ -2.000` vàng) | 80 | 23,75% | 30,5 phút | 208 | 12,02% | 24,5 phút |

Ngoài 5 truy vấn lõi trên, đồ án cũng ứng dụng các truy vấn lồng nâng cao (`EXISTS` tìm `16` đội dự cả giải quốc nội lẫn CKTG; `NOT EXISTS` tìm `9` tướng được chọn `≥ 3` trận nhưng chưa từng bị cấm; `EXCEPT` tách `6` tướng chỉ xuất hiện ở CKTG mà vắng mặt ở LCK; truy vấn tương quan tìm `12` đội thắng vượt trung bình giải) cùng các kỹ thuật Pandas như chỉ mục đa tầng (`MultiIndex`), bảng xoay (`pivot_table`) và chuẩn hóa theo nhóm (`groupby.transform`).

---

## BƯỚC 3 — KHÁM PHÁ DỮ LIỆU VÀ BA KIỂM ĐỊNH GIẢ THUYẾT

### 3.1. Bức tranh trực quan từ dữ liệu (Chương 3)

Trước khi xây dựng mô hình, dữ liệu được trực quan hóa qua các biểu đồ phân tích đa chiều. Mỗi biểu đồ dưới đây đều mang lại một phát hiện thực tế định hướng trực tiếp cho các bước phía sau:

![Hình 4: Ma trận tương quan giữa các chỉ số phút 10 và kết quả trận đấu](../reports/figures/fig1_correlation_heatmap.png)  
*Hình 4 (Biểu đồ nhiệt tương quan): Chênh lệch vàng, kinh nghiệm và lính ở phút 10 có mối liên hệ rất chặt chẽ với nhau và gắn liền nhất với kết quả thắng trận. Quan sát này cũng báo trước rằng thuật toán Naive Bayes (vốn giả định các đặc trưng độc lập nhau) sẽ gặp bất lợi về chất lượng xác suất ở Bước 4.*

![Hình 5: Phân phối chênh lệch vàng phút 10 theo Thắng/Thua ở Đấu giải và Đấu xếp hạng](../reports/figures/fig2_gold_diff_distribution_kde.png)  
*Hình 5 (Biểu đồ tần suất & Mật độ): Đường phân bố chênh lệch vàng của Đấu xếp hạng trải rộng hơn hẳn so với Đấu giải chuyên nghiệp — cho thấy các trận Xếp hạng dễ xảy ra chênh lệch lớn và vỡ trận sớm hơn nhiều.*

![Hình 6: Phân phối chỉ số kinh tế phút 10 theo 5 vai trò](../reports/figures/fig3_lane_economy_boxplot.png)  
*Hình 6 (Biểu đồ hộp Box Plot): Nguồn lực vàng và lính phân bổ hoàn toàn khác biệt giữa 3 vị trí chủ lực (Đường trên, Đường giữa, Đường dưới) với vị trí Hỗ trợ. Do đó, ở Bước 5, mọi hồ sơ tướng trong Hệ thống Gợi ý đều bắt buộc phải được chuẩn hóa và so sánh **riêng trong từng vị trí**.*

![Hình 7: Khoảng tin cậy 95% Wilson theo mức chênh vàng và minh họa Định lý Giới hạn Trung tâm](../reports/figures/fig_ch3_errorbars_clt.png)  
*Hình 7 (Thanh sai số CI 95% & Định lý CLT): Bên trái minh họa biên độ tin cậy 95% của tỷ lệ thắng theo từng mức dẫn vàng ở Pro và Rank; bên phải trực quan hóa sự hội tụ chuẩn của thời lượng ván đấu khi lấy mẫu lặp lại.*

![Hình 8: Biểu đồ mật độ hai chiều và đường đồng mức của chênh lệch vàng và kinh nghiệm](../reports/figures/fig_ch3_2d_kde_contour.png)  
*Hình 8 (Mật độ 2 chiều kèm chú thích): Tâm phân bố của nhóm Thắng (góc trên bên phải: cùng dẫn vàng và kinh nghiệm) tách chéo rõ rệt khỏi nhóm Thua (góc dưới bên trái).*

![Hình 9: Biểu đồ phân tán 3 chiều của bộ ba Vàng, Kinh nghiệm và Lính phút 10](../reports/figures/fig_ch3_3d_scatter.png)  
*Hình 9 (Phân tán 3 chiều): Đám mây điểm của hai lớp Thắng và Thua trong không gian 3 chiều tách nhau gần như bởi một mặt phẳng thẳng — lời giải thích hình học trực quan cho việc mô hình tuyến tính (`SVM Linear`) đạt kết quả rất cao ở Bước 4.*

### 3.2. Ba kiểm định giả thuyết thống kê (Chương 1)

Để khẳng định các xu hướng quan sát không phải do ngẫu nhiên, đồ án tiến hành 3 kiểm định giả thuyết với mức ý nghĩa $\alpha = 0,05$ (có hiệu chỉnh đa kiểm định Holm-Bonferroni):

#### Kiểm định 1 — Lợi thế Phe Xanh có giống nhau giữa Đấu giải và Đấu xếp hạng không?

| Phạm vi kiểm định | Số ván | Phe Xanh thắng | Tỷ lệ thắng Phe Xanh | Khoảng tin cậy 95% | Giá trị $p$ (sau Holm) | Kết luận thống kê |
|---|---:|---:|---:|---|---:|---|
| **Đấu giải — Toàn bộ** | **3.000** | **1.615** | **53,83%** | `[52,05% ; 55,62%]` | **0,00027** | **Phe Xanh có lợi thế rất rõ** |
| — Giải `LCP` | 474 | 267 | 56,33% | `[51,86% ; 60,79%]` | **0,0468** | Phe Xanh có lợi thế |
| — Giải `MSI` / `LCK` | 151 / 812 | 89 / 434 | 58,94% / 53,45% | — | 0,168 / 0,247 | Có xu hướng nghiêng Xanh |
| **Xếp hạng — Toàn bộ** | **1.009** | **459** | **45,49%** | `[42,42% ; 48,56%]` | **0,0376** | **Ngược chiều: Phe Đỏ thắng nhiều hơn** |
| — Máy chủ Hàn Quốc (`KR`) | 459 | 200 | 43,57% | `[39,04% ; 48,11%]` | **0,0468** | Phe Đỏ thắng nhiều hơn |
| — Máy chủ Việt Nam (`VN2`) | 550 | 259 | 47,09% | `[42,92% ; 51,26%]` | 0,517 | Chưa đủ bằng chứng chênh lệch |

**Ý nghĩa thực tế:** Cùng một bản đồ nhưng hai môi trường cho kết quả **trái ngược hoàn toàn**. Ở Đấu giải, Phe Xanh thường đi kèm quyền chọn trước tướng mạnh nhất phiên bản và góc nhìn thuận lợi kiểm soát khu vực hang Baron. Ngược lại, trong Đấu xếp hạng, hệ thống ghép trận của Riot chủ động xếp đội có điểm trình độ trung bình cao hơn nhẹ sang Phe Đỏ để bù đắp góc nhìn, khiến Phe Đỏ thắng tới `54,51%` trong mẫu thu thập.

#### Kiểm định 2 — Đấu giải chuyên nghiệp có "lăn cầu tuyết" mạnh hơn Đấu xếp hạng không?

| Ngưỡng dẫn vàng phút 10 | Đấu giải (Số ván · WR · Thời lượng) | Xếp hạng (Số ván · WR · Thời lượng) | Khác biệt tỷ lệ thắng ($p$) | Khác biệt thời lượng ($t$ / $p$) |
|---|---|---|---|---|
| **`≥ +1.000` vàng** | `951` · `77,08%` · **`31,5` phút** | `657` · `80,37%` · **`25,0` phút** | `0,115` *(không khác biệt)* | **`+6,6` phút** (`p = 1,21 × 10⁻⁸⁶`) |
| `≥ +1.500` vàng | `485` · `81,85%` · `30,8` phút | `472` · `84,53%` · `24,8` phút | `0,267` *(không khác biệt)* | **`+6,0` phút** (`p = 2,13 × 10⁻⁴⁹`) |
| `≥ +2.000` vàng | `238` · `84,03%` · `29,7` phút | `394` · `86,04%` · `24,4` phút | `0,491` *(không khác biệt)* | **`+5,3` phút** (`p = 5,48 × 10⁻²⁶`) |
| `≥ +3.000` vàng | `53` · `92,45%` · `28,1` phút | `208` · `89,90%` · `23,9` phút | `0,574` *(không khác biệt)* | **`+4,2` phút** (`p = 1,24 × 10⁻⁶`) |

**Phát hiện bất ngờ:** Trái với suy đoán thông thường rằng tuyển thủ chuyên nghiệp dẫn vàng sẽ kết thúc ván nhanh và thắng áp đảo hơn, dữ liệu cho thấy **tỷ lệ thắng ở mọi ngưỡng dẫn vàng là tương đương nhau về mặt thống kê**, thậm chí trận Đấu giải còn **kéo dài hơn trung bình `6,6` phút**. Lý do rất thực tế: người chơi Xếp hạng thường chọn đầu hàng sớm khi bị dẫn vàng, trong khi các đội chuyên nghiệp phòng thủ rất kỷ luật và luôn cố gắng kéo dài trận đấu để tìm cơ hội giao tranh lật ngược thế cờ.

#### Kiểm định 3 — Tác động của Sâu Hư Không và Rồng đầu tiên (Xếp hạng `1.009` ván)

![Hình 10: Tỷ lệ thắng theo 4 kịch bản kiểm soát Sâu Hư Không và Rồng đầu tiên trên dữ liệu Xếp hạng](../reports/figures/fig5_neutral_objectives_scenarios_bar.png)  
*Hình 10: Khi không ăn được mục tiêu nào ở phút 10, tỷ lệ thắng chỉ đạt `32,61%` (`151/463` ván); chỉ ăn từ 3 Sâu Hư Không đạt `51,23%` (`146/285`); chỉ ăn Rồng 1 đạt `54,76%` (`92/168`); và kiểm soát đồng thời cả hai đẩy tỷ lệ thắng lên **`75,27%`** (`70/93` ván).*

*(Ghi chú: Dữ liệu Đấu giải không ghi nhận mốc thời gian ăn mục tiêu tại đúng phút thứ 10 nên phần này chỉ thống kê trên dữ liệu Xếp hạng; đồng thời đây là mối liên hệ quan sát — đội mạnh hơn đầu trận thường dễ ăn mục tiêu hơn — chứ không khẳng định quan hệ nhân quả tuyệt đối.)*

> **Kết luận chuyển tiếp từ Bước 3:** Vì Đấu giải và Đấu xếp hạng vận hành theo hai quy luật thống kê rất khác nhau (lợi thế phe trái chiều, nhịp độ trận chênh `6,6` phút), đồ án quyết định **tách riêng hoàn toàn công cụ phân tích Đấu giải và công cụ tra cứu Xếp hạng**, không trộn lẫn điểm số từ hai nguồn vào nhau.

---

## BƯỚC 4 — THỰC NGHIỆM HỌC MÁY: DỰ ĐOÁN HAI GIAI ĐOẠN, HỒI QUY VÀ PHÂN CỤM

### 4.1. So sánh khả năng dự đoán kết quả trận đấu: Phút 0 so với Phút 10

Ở nhánh nghiên cứu Học máy có giám sát, đồ án đặt ra một câu hỏi thực nghiệm quan trọng: *Đội hình trước trận (phút 0) đóng góp bao nhiêu vào khả năng dự báo kết quả thắng thua, so với trạng thái kinh tế đầu trận ở phút thứ 10?*

Đồ án huấn luyện và so sánh song song hai mô hình dưới quy trình chống rò rỉ dữ liệu nghiêm ngặt (chia tập theo thời gian và theo từng trận đấu, mọi thống kê lịch sử chỉ tính trên các trận đã kết thúc trước đó):

| Chỉ số đánh giá trên tập kiểm tra | Mô hình Phút 0 (chỉ dựa vào Cấm/Chọn) | Mô hình Phút 10 (bổ sung kinh tế đầu trận) |
|---|---:|---:|
| **Độ chính xác (Accuracy)** | **55,17%** *(thấp hơn mức nền `56,50%`)* | **67,18%** *(vượt quy tắc dẫn vàng `65,36%`)* |
| **Chỉ số phân tách (ROC-AUC)** | **0,5628** *(sát mức đoán ngẫu nhiên `0,50`)* | **0,7413** *(phân loại tốt và ổn định)* |
| **Sai số xác suất (Log-Loss / Brier)** | `0,6834` / `0,2452` | **`0,6004`** / **`0,2066`** |

![Hình 11: So sánh đường cong ROC-AUC giữa Mô hình Phút 0 (Cấm/Chọn) và Mô hình Phút 10 (Snowball)](../reports/figures/fig6_roc_auc_comparison.png)  
*Hình 11: Đường cong ROC của mô hình Cấm/Chọn (phút 0) nằm sát đường chéo ngẫu nhiên (`AUC = 0,5628`), trong khi mô hình phút 10 tạo độ tách biệt vượt trội (`AUC = 0,7413`).*

![Hình 12: Biểu đồ độ tin cậy xác suất (Calibration Curve) của hai mô hình](../reports/figures/fig8_calibration_curve.png)  
*Hình 12: Xác suất dự đoán của mô hình phút 10 bám sát đường chuẩn lý tưởng, còn dự đoán từ giai đoạn Cấm/Chọn co cụm quanh vùng bất định `50%–60%`.*

![Hình 13: Mức độ đóng góp của các đặc trưng giữa bài toán Cấm/Chọn và bài toán phút 10](../reports/figures/fig9_draft_vs_snowball_feature_importance.png)  
*Hình 13: Ngay khi trận đấu bước sang phút thứ 10, chênh lệch vàng và kinh nghiệm chi phối gần như toàn bộ khả năng dự đoán kết quả.*

> **Ý nghĩa của kết quả Phút 0 (`55,17%`) so với Phút 10 (`67,61%`):** Thực nghiệm chứng minh rõ ràng rằng trong thi đấu chuyên nghiệp, đội hình lúc phút 0 chỉ là điều kiện khởi đầu — phong độ tuyển thủ, di chuyển kiểm soát bản đồ và diễn biến kinh tế trong trận mới thực sự tạo ra tín hiệu dự báo kết quả. Vì vậy, nhánh **Gợi ý Cấm/Chọn** ở Bước 5 được thiết kế tách biệt hoàn toàn với bài toán dự đoán thắng thua: thay vì tìm cách ước lượng xác suất thắng từ đội hình, hệ thống tập trung giải đúng bài toán **gợi ý nên Cấm và Chọn vị tướng nào phù hợp nhất với meta, đội hình và tuyển thủ** kèm bằng chứng lịch sử minh bạch.

### 4.2. Đối chiếu trọn bộ 9 thuật toán phân loại, Hồi quy và Phân cụm (Chương 4)

Để kiểm chứng xem thuật toán nào trong Chương 4 phù hợp nhất với bài toán dự đoán phút 10, đồ án huấn luyện và đánh giá công bằng **cả 9 họ mô hình phân loại** kết hợp kiểm định chéo 5 lần (`5-Fold GroupKFold`) và dò siêu tham số tự động (`GridSearchCV`):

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
| *Đối chiếu mở rộng: XGBoost GPU* | *—* | *67,18%* | *—* | *0,7413* | *0,6004* |

Kết quả khẳng định hai điểm rất khớp với phân tích ở Bước 3: `SVM tuyến tính` đạt độ chính xác cao nhất (`67,61%`) và sai số xác suất thấp nhất (`0,5995`), còn `Bagging` đạt ROC-AUC `0,7413` ngang bằng `XGBoost` — đúng như hình dạng mặt phẳng phân tách trên biểu đồ 3D (Hình 9). Trong khi đó, `Naive Bayes` bị sai số xác suất tăng vọt lên `0,9393` do bộ ba vàng–kinh nghiệm–lính tương quan rất mạnh với nhau.

![Hình 14: Đường cong cân bằng Bias–Variance theo độ sâu của Cây quyết định](../reports/figures/fig_ch4_bias_variance.png)  
*Hình 14 (Cân bằng Bias–Variance): Cây quá nông (độ sâu `1–2`) bị học thiếu (Underfitting); cây quá sâu (từ độ sâu `8` trở đi) học thuộc lòng dữ liệu huấn luyện khiến điểm kiểm tra tụt dốc (Overfitting); điểm cân bằng tối ưu nằm ở **độ sâu `4`**.*

- **Bài toán Hồi quy dự đoán thời lượng trận đấu (`2.431` ván Pro):** Mô hình **Hồi quy tuyến tính đa biến** đạt kết quả tốt nhất (sai số trung bình RMSE `5,18` phút so với mức dự đoán trung bình `5,30` phút, $R^2 = 0,0463$). Khi thử mở rộng lên **Hồi quy đa thức bậc 2**, mô hình bộc lộ hiện tượng quá khớp ($R^2$ trên tập học tăng lên `0,0585` nhưng trên tập kiểm tra tụt xuống `0,0343`), và việc thêm điều chuẩn **Lasso (L1)** đã loại bỏ bớt các hạng tử bậc hai nhiễu để kéo $R^2$ kiểm tra hồi phục về `0,0383`. Mức $R^2$ khiêm tốn cũng phản ánh đúng thực tế là thời lượng trận đấu phụ thuộc lớn vào các diễn biến sau phút thứ 10.
- **Phân cụm đội hình không giám sát (`K-Means` kết hợp `PCA`):** Áp dụng trên toàn bộ **`6.000` lượt đội hình** biểu diễn bằng 5 chỉ số cơ bản chuẩn từ Riot Data Dragon `16.20.1` (khách quan hoàn toàn, không dùng điểm chấm tay chủ quan). Giảm chiều `PCA` giữ lại **`66,68%`** lượng thông tin trên 2 trục chính và `K-Means (k = 4)` tách rõ 4 nhóm cấu trúc đội hình đặc trưng.

![Hình 15: Phân cụm K-Means (k=4) và giảm chiều PCA trên 6.000 lượt đội hình Đấu giải](../reports/champion_scope/team_clusters.png)  
*Hình 15: Bốn nhóm cấu trúc đội hình được phân tách rõ ràng trong không gian 2 thành phần chính (`PC1 = 46,90%`, `PC2 = 19,78%`) dựa trên 5 thông số gốc chuẩn hóa của trò chơi.*

---

## BƯỚC 5 — XÂY DỰNG HỆ THỐNG GỢI Ý LAI VÀ SẢN PHẨM WEB THỰC TẾ

### 5.1. Lựa chọn thuật toán gợi ý tốt nhất (Chương 6)

Để xây dựng công cụ gợi ý chọn tướng cho từng tuyển thủ theo đúng nền tảng Chương 6, đồ án thiết kế và so sánh 4 hướng tiếp cận trên cùng một tập đánh giá theo thời gian gồm **`299` ván đấu (`2.990` lượt chọn)**:

1. **Gợi ý theo nội dung (Content-Based):** Mô tả mỗi vị tướng ở từng vai trò bằng 5 chỉ số lối chơi thực tế (sát thương/phút, lính/phút, cắm mắt/phút, sát thương gánh chịu/phút và tỷ lệ vàng kiếm được), xây dựng hồ sơ tuyển thủ từ các tướng họ từng đánh và xếp hạng theo độ tương đồng Cosine.
2. **Lọc cộng tác theo tuyển thủ (User-User CF):** Tìm những tuyển thủ có bể tướng giống nhau trên ma trận tần suất chọn $\log(1 + \text{số trận})$ để gợi ý chéo.
3. **Lọc cộng tác theo tướng (Item-Item CF):** Tìm những vị tướng thường cùng xuất hiện trong bể tướng của cùng nhóm tuyển thủ.
4. **Mô hình Lai — Hybrid (`60% Item-Item CF + 40% Content-Based`):** Kết hợp khả năng nắm bắt bể tướng của Lọc cộng tác với ưu điểm không bị "đứng hình" khi gặp tuyển thủ mới (cold-start) của Content-Based.

| Phương pháp Gợi ý (Chương 6) | Đúng trong Top 5 | Đúng trong Top 10 | Thứ hạng nghịch đảo (MRR@10) | Trung bình đều theo tướng (Macro Recall@10) |
|---|---:|---:|---:|---:|
| Gợi ý theo độ phổ biến (Baseline) | **46,52%** | **74,92%** | 0,2582 | 44,20% |
| Gợi ý theo nội dung (Content-Based) | 29,90% | 49,36% | 0,1645 | 36,65% |
| Lọc cộng tác tuyển thủ (User-User CF) | 44,05% | 69,50% | 0,2551 | 47,16% |
| Lọc cộng tác tướng (Item-Item CF) | 44,62% | 69,70% | 0,2586 | **49,83%** |
| **Mô hình Lai (`60% Item-Item CF + 40% CB`)** | **44,75%** | **71,20%** | **0,2607 (Cao nhất)** | **49,30%** |

**Lý do chọn Mô hình Lai:** Gợi ý theo độ phổ biến tuy dễ trúng các tướng xuất hiện dày đặc nhưng lại bỏ quên các tướng tầm trung và tướng tủ (`Macro Recall` chỉ `44,20%`). Trong khi đó, **Mô hình Lai (60/40)** vừa đạt **thứ hạng đưa tướng đúng lên đầu bảng cao nhất (`MRR@10 = 0,2607`)**, vừa vượt xa cách gợi ý phổ biến `+5,1` điểm phần trăm về độ công bằng giữa các tướng (`49,30%`), đồng thời giảm sai số dự đoán trên ma trận tiện ích ở cả 5 vai trò so với mức trung bình toàn cục.

### 5.2. Cơ chế gợi ý Chọn và Cấm trên bàn Fearless BO5: Dùng gì và không dùng gì?

Khi đưa lên bàn Cấm/Chọn thực tế gồm 20 lượt, quyết định ở mỗi lượt không chỉ phụ thuộc vào bể tướng tuyển thủ mà còn chịu tác động của đồng đội đã khóa, tướng địch đã lộ và các tướng bị khóa Fearless từ ván trước. Hệ thống giải quyết bài toán này bằng cơ chế xếp hạng minh bạch gồm 4 nguyên tắc:

1. **Khi gợi ý CHỌN TƯỚNG (Pick), hệ thống tổng hợp 4 nhóm tín hiệu đã làm trơn:**
   - *Xu hướng phiên bản, cửa sổ lịch sử linh động & thứ tự lượt (trọng số chính):* Mức độ xuất hiện của tướng ở đúng vai trò trên **cửa sổ lịch sử tùy chọn `60` / `120` / `180` ngày** (tương ứng `128` / `594` / `923` ván Đấu giải để linh hoạt vượt qua các khoảng nghỉ giữa mùa giải, có ưu tiên trận gần hơn theo chu kỳ bán rã `21` ngày và trọng số năm gần nhất) cùng thói quen chọn ở đúng thứ tự lượt hiện tại.
   - *Tỷ lệ thắng lịch sử có kiểm soát cỡ mẫu:* **Có sử dụng tỷ lệ thắng khi đối đầu với các tướng địch đã lộ**, tỷ lệ thắng khi đi cùng đồng đội đã khóa và cận dưới tin cậy Wilson 95% của tỷ lệ thắng nền. Tất cả đều được làm trơn theo công thức $n / (n + 10)$ và chỉ kích hoạt khi có ít nhất `5` trận để tránh việc 1–2 trận thắng `100%` đẩy tướng lên đầu bảng một cách sai lệch.
   - *Độ ăn ý ghép cặp đội hình & Nhìn trước 1 lượt chọn:* Điều chỉnh ưu tiên theo tần suất ghép cặp thực tế với đồng đội đã khóa, đồng thời **nhìn trước 1 lượt chọn kế tiếp** (`70%` điểm lượt này + `30%` điểm đối tác tốt nhất còn mở ở lượt sau, có tính số lượt cấm/chọn xen giữa của đối thủ).
   - *Sở thích và bể tướng tuyển thủ:* Kết hợp độ quen tay cá nhân với **Mô hình Lai `60% Item-Item CF + 40% Content-Based`** đã kiểm chứng ở Mục 5.1.
2. **Tại sao KHÔNG cộng trực tiếp chỉ số chênh lệch vàng phút 15 (`GD15`) vào điểm Ban/Pick?**
   - Nhiều vị tướng mạnh về cuối trận (như `Smolder`, `Zeri`, `Aphelios`) có lối chơi chủ động chấp nhận thua vàng trong 10–15 phút đầu rồi lật ngược ở giao tranh tổng sau phút 25. Nếu cộng trực tiếp `GD15` vào công thức xếp hạng, hệ thống sẽ bị thiên lệch sang các tướng mạnh đầu trận. Vì vậy, chỉ số `GD15` được **hiển thị trực tiếp trên giao diện như một bằng chứng bổ sung** cạnh tỷ lệ thắng cả trận để người dùng tự đánh giá.
3. **Khi gợi ý CẤM TƯỚNG (Ban):**
   - Hệ thống giả lập thử từng lựa chọn cấm và tính xem **nếu cấm vị tướng đó, 3 phương án tốt nhất của đối thủ (gồm cả các cặp Đường dưới) bị suy yếu đi bao nhiêu**, trừ đi **mức độ tự làm hẹp bể tướng của chính đội mình**, rồi cộng thêm **thói quen cấm riêng của đội đang cấm** ở đúng lượt cấm đó (tính từ các trận gặp đối thủ khác để giữ tính khách quan).
4. **Phân tích tổng kết ngay sau khi hoàn tất 20 lượt Cấm/Chọn (Tỷ lệ thắng tham khảo & Đề xuất lối đánh):**
   - Sau khi đủ 10 tướng hai bên, hệ thống tự động tổng hợp bảng **Phân tích sau Cấm/Chọn** từ dữ liệu lịch sử (không can thiệp vào quá trình xếp hạng Ban/Pick):
     - *Ước lượng ưu thế hai đội theo meta hiện tại:* Sử dụng **Hồi quy Logistic** huấn luyện trực tiếp trên `2.800` ván Đấu giải lịch sử trước mốc phiên (không dùng trọng số gán tay hay cắt ngưỡng nhân tạo), trích xuất 3 đặc trưng (5 kèo 1v1, WR gần đây của 10 tướng và phối hợp cặp Mid–Rừng/Bot–Hỗ trợ) từ đúng cửa sổ lịch sử đang chọn (`60 / 120 / 180` ngày), đồng thời hiển thị dòng đối chiếu với mô hình Học máy đóng băng phút 0 (`55,17%`).
     - *Đề xuất nhịp độ & lối chơi theo bố cục 2 cột đối xứng (Đánh sớm / Snowball vs Kéo dài / Câu Late vs Thận trọng đầu trận):* Tính chênh lệch vàng phút 15 trung bình (`GD15`) và chuẩn hóa ưu thế trận ngắn (`< 30` phút) cùng trận dài (`≥ 35` phút) giữa hai đội về tổng đúng **`100%`** (kèm tỷ lệ thắng lịch sử 5 tướng bên dưới), chia rõ 2 cột Phe Xanh bên trái và Phe Đỏ bên phải ngăn bằng đường kẻ dọc ở giữa để dễ so sánh nhanh.
     - *Nhóm cấu trúc đội hình (K-Means) & Bảng chi tiết 5 đường:* Phân loại đội hình theo 4 cụm cấu trúc chỉ số gốc, hiển thị đồng thời **nhịp độ cá nhân đầu/cuối trận của từng vị trí** và **kèo đối đầu 1v1** (cửa sổ hiện tại, tự động bổ sung dòng lịch sử `Pro 2025–2026` khi cửa sổ hiện tại `< 5` mẫu, đối chiếu Xếp hạng Rank, tô màu Xanh/Đỏ trực quan và chỉ ghi dạng số ván thắng/tổng ván khi dưới `5` mẫu).

### 5.3. Quá trình 4 vòng cải tiến dựa trên kiểm chứng thực tế (`129` ván năm 2026)

Để bảo đảm mỗi cải tiến đều mang lại giá trị thực chứ không phải sửa theo cảm tính cho một vài trận riêng lẻ, toàn bộ quy tắc đều được viết tổng quát áp dụng đồng nhất cho cả `173` vị tướng (không ưu tiên hay phạt riêng bất kỳ tên tướng nào) và kiểm chứng trên cùng một bộ mẫu phân tầng gồm **`129` ván đấu năm 2026 (`1.229` lượt chọn, `111` tướng đích, độ phủ ứng viên `92,7%`)**:

![Hình 16: Đối chứng Chương 6 và Quá trình cải tiến 4 vòng của Hệ thống Gợi ý trên 129 ván năm 2026](../reports/figures/fig_story_3_recommender_evolution.png)  
*Hình 16: (A) Mô hình Lai `60/40` đạt thứ hạng #1 (`MRR@10 = 0,2607`) và công bằng hơn hẳn cách gợi ý theo độ phổ biến; (B) Đường tiến bộ ổn định qua 4 vòng cải tiến trên `129` ván năm 2026 — nổi bật nhất là lượt ghép cặp Đường dưới tăng từ `66,95%` lên **`71,55%`**.*

| Vòng phát triển (đo trên `129` ván / `1.229` lượt chọn) | Đúng Hạng 1 | Đúng Top 5 | Thứ hạng MRR@5 | Trung bình đều theo tướng | Pha chọn thứ 2 | Ghép cặp Đường dưới | Nhóm ít mẫu (`n = 75`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Vòng 0 — Phiên bản ban đầu** | 21,48% | 54,60% | 33,15% | 37,99% | 53,43% | 66,95% | 12,00% |
| **Vòng 1 — Ưu tiên cặp mùa gần & Mở khóa cặp Ván 4–5 Fearless** | 21,72% | 56,22% *(+20 lượt)* | 33,97% | 38,65% | 54,29% | 69,87% | 12,00% |
| **Vòng 2 — Hoàn thiện thuật toán nhìn trước 1 lượt chọn** | **22,05%** | 56,55% *(+24 lượt)* | 34,19% | 38,92% | 54,72% | 70,29% | **13,33%** |
| **Vòng 3 (Chốt) — Tích hợp Mô hình Lai (CB + Item-Item CF)** | **22,05%** | **56,63%** *(+25 lượt)* | **34,20%** | **39,09%** | **55,15%** | **71,55%** | **13,33%** |

**Câu chuyện đằng sau 3 lần nâng cấp và các thử nghiệm đã loại bỏ:**
- *Vòng 1:* Khắc phục hai điểm yếu thực tế — các cặp Đường dưới của mùa gần bị lẫn với dữ liệu quá cũ, và ở Ván 4–5 Fearless các cặp kinh điển còn nguyên vẹn (`Zeri–Yuumi`, `Aphelios–Thresh`, `Jinx–Tahm Kench`) bị đẩy xuống đáy chỉ vì mới có `1–4` trận trong 60 ngày. Cách giải quyết: áp dụng hệ số ưu tiên năm gần nhất (`0,75` mỗi năm), ưu tiên tương tác cùng đường Bot–Sup hơn khác đường, và cho phép các tướng đã dày dạn kinh nghiệm qua nhiều mùa (`≥ 50` ván) được xếp bình đẳng theo điểm trong khi vẫn giữ nguyên nhãn cảnh báo `Ít mẫu`.
- *Vòng 2:* Sửa hai sai lệch trong thuật toán nhìn trước 1 lượt (tính độ tin cậy theo lượng mẫu của chính tướng đang xét thay vì của đối tác, và loại bỏ điểm rơi đột ngột về `0` khi đối tác ít hơn số lượt xen giữa của đối thủ), giúp tỷ lệ trúng ở hai lượt cuối Pha 1 tăng từ `59,68%` lên **`61,26%`**.
- *Vòng 3:* Tích hợp trực tiếp Mô hình Lai `60% Item-Item CF + 40% Content-Based` vào lõi gợi ý, giúp tăng đều cả điểm trung bình theo tướng (`39,09%`), Pha chọn thứ 2 (`55,15%`) lẫn ghép cặp Đường dưới (`71,55%`).
- *Trung thực loại bỏ thử nghiệm kém hiệu quả:* Các ý tưởng làm giảm chất lượng khi kiểm chứng (như bỏ bớt thành phần đối đầu/đồng đội, đổi cách đếm lượt xen giữa làm tụt lượt cuối Pha 1 về `59,29%`, hay trộn toàn bộ dữ liệu cũ thay cho dữ liệu cùng mùa làm giảm nhóm tướng phổ biến) đều bị loại bỏ thẳng thắn.

### 5.4. Trải nghiệm sản phẩm Web hoàn thiện

Toàn bộ kết quả nghiên cứu và hệ thống gợi ý được xây dựng thành một ứng dụng Web trực quan gồm **8 không gian chức năng**: *Trang chủ, Bàn Cấm/Chọn Đấu giải (Fearless BO5) kèm Phân tích sau Cấm/Chọn, Tra cứu kèo Xếp hạng (Rank Workspace), Khám phá lịch sử 19.992 ván đấu, Danh mục 173 Tướng, Hồ sơ 76 Đội tuyển kèm logo, Lịch thi đấu trực tuyến* và *Thư viện Báo cáo*. Bốn hình ảnh thực tế dưới đây minh họa cách sản phẩm trình bày thông tin rõ ràng cho người dùng:

![Hình 17: Giao diện Bàn Cấm/Chọn Đấu giải và khung Hiểu lựa chọn cảnh báo thẳng thắn khi thiếu dữ liệu đối đầu](../reports/general_draft_20261128/browser/lane-audit.png)  
*Hình 17 (Ảnh chụp giao diện thực tế): Bố cục 3 cột trực quan (Gợi ý bên trái — Bàn Cấm/Chọn ở giữa — Chọn tay bên phải) kết hợp bảng **Hiểu lựa chọn** bên dưới. Khi một kèo đấu như `Renekton gặp Ambessa` mới chỉ có `2` trận Đấu giải (dưới ngưỡng `5` trận), hệ thống lập tức cảnh báo thiếu căn cứ và đối chiếu song song số liệu Đấu giải với Xếp hạng (`10` trận) kèm chênh lệch vàng `GD15` để người dùng tự quyết định.*

![Hình 18: Giao diện Bàn Cấm/Chọn phiên bản hoàn thiện với chân dung tướng, Điểm hai lượt và Lượt sau dự kiến](../reports/figures/fig_story_4_ui_prodraft_latest.png)  
*Hình 18 (Ảnh chụp giao diện thực tế — Phiên bản hoàn thiện): Khi bước vào giai đoạn thiếu tướng của Fearless BO5, hệ thống tự động gợi ý những cặp Đường dưới còn nguyên vẹn (`Tristana–Rell`, `Zeri–Yuumi`, `Varus–Renata Glasc`, `Aphelios–Thresh`), hiển thị rõ **Điểm hai lượt**, **Lượt sau dự kiến**, phương án dự phòng nếu bị đối thủ cấm mất 2 lựa chọn đầu, và giữ rõ nhãn **`Ít mẫu`** khi cần lưu ý.*

![Hình 19: Khung Phân tích sau Cấm/Chọn hiển thị ước lượng theo meta hiện tại, bố cục 2 cột sớm/late, nhóm K-Means và 5 kèo đi đường](../reports/figures/fig_story_5_post_draft_analysis.png)  
*Hình 19 (Ảnh chụp giao diện thực tế — Phân tích sau khi chốt đủ 20 lượt Cấm/Chọn): Giao diện chia 2 cột đối xứng có đường kẻ dọc giữa cho hai đội, hiển thị ước lượng ưu thế đồng bộ theo đúng cửa sổ lịch sử đang chọn (kèm đối chiếu mô hình Học máy đóng băng), nhận định lối đánh (`T1` thiên hướng Kéo dài/Câu Late vs `Gen.G` thiên hướng Đánh sớm/Snowball), nhóm đội hình K-Means và bảng chi tiết 5 đường có tô màu Xanh/Đỏ trực quan.*

![Hình 20: Giao diện Tra cứu kèo Xếp hạng độc lập trên 2.029 ván đấu](../reports/general_draft_20261128/browser/rank-desktop.png)  
*Hình 20 (Ảnh chụp giao diện thực tế — Không gian Xếp hạng): Cho phép người chơi lọc kèo đối đầu theo vị trí, tướng, máy chủ và phiên bản (ví dụ `Đường trên gặp Jayce` tại máy chủ Hàn Quốc), xem tỷ lệ thắng kèm khoảng tin cậy Wilson 95%, đầy đủ chỉ số vàng/kinh nghiệm/lính phút 10–15 và xuất bảng sang tệp CSV/JSON.*

---

## BƯỚC 6 — TỔNG KẾT KIẾN THỨC MÔN HỌC, HẠN CHẾ VÀ HƯỚNG PHÁT TRIỂN

### 6.1. Tổng hợp các kiến thức môn học đã vận dụng

Bảng dưới đây tóm tắt gọn gàng cách toàn bộ 6 chương (và phần Pandas) của môn *Nhập môn Khoa học Dữ liệu* được áp dụng vào từng phần của đồ án:

| Chương môn học | Kiến thức đã áp dụng thực tế trong đồ án | Phần mở rộng thực tế & Ghi chú phạm vi |
|---|---|---|
| **Chương 1:** Toán, Xác suất & Thống kê | Vector/ma trận, xác suất có điều kiện, thống kê mô tả, độ lệch (Skewness), Định lý Giới hạn Trung tâm (CLT), 3 Kiểm định giả thuyết A/B | Hiệu chỉnh đa kiểm định Holm-Bonferroni, khoảng tin cậy Wilson 95%, làm trơn Empirical-Bayes |
| **Chương 2:** Chuẩn bị dữ liệu | Thu thập API/CSV, xử lý thiếu/sai và 4 bẫy dữ liệu, chuẩn hóa Min-Max/Z-Score, Lấy mẫu phân tầng vs ngẫu nhiên, Điền khuyết (`Mean/Median/kNN/MICE`), Chọn đặc trưng (`Forward/Backward`), PCA | Cơ chế đóng băng dữ liệu theo mốc thời gian và mã hóa mở rộng chống rò rỉ |
| **Chương 3:** Trực quan hóa dữ liệu | Đủ 10 nhóm biểu đồ 300 DPI: Heatmap, Histogram + KDE, Box Plot, Grouped Bar, Line/ROC, Error Bars & CI Band, 2D KDE Contour + Annotations, 3D Scatter, Subplots | Giao diện Web trực quan tương tác bằng React/TypeScript |
| **Chương 4:** Học máy | Chia tập Holdout & 5-Fold GroupKFold CV, GridSearchCV, Đường cong Bias–Variance, đối chiếu đủ 9 mô hình Phân loại, 5 mô hình Hồi quy (`Linear/Poly/Ridge/Lasso`), Phân cụm `K-Means` | Bổ sung `XGBoost` chạy GPU và hiệu chỉnh xác suất (Calibration). *Không dùng CNN ảnh hay Học tăng cường vì dữ liệu là bảng thống kê ngoại tuyến* |
| **Chương 5 & 5x:** CSDL SQL & Pandas | Thiết kế SQLite, `JOIN`, `GROUP BY/HAVING`, CTEs, Window Functions, `EXISTS/NOT EXISTS/EXCEPT`, Subquery; Pandas `MultiIndex`, `pivot_table`, `groupby.filter/transform` | *Dùng SQLite thay vì NoSQL vì quy mô bảng quan hệ gọn nhẹ, dễ tái lập* |
| **Chương 6:** Hệ thống Gợi ý | Hồ sơ Item/User (sở thích ngầm), Content-Based (Cosine), User-User CF, Item-Item CF, Mô hình Lai (Hybrid CB + Item-Item CF), đánh giá Recall, Precision@10, MRR, Masked RMSE | Mở rộng sang bài toán Cấm/Chọn theo lượt Fearless BO5, nhìn trước 1 lượt chọn và ứng dụng Web 8 trang |

### 6.2. Những hạn chế thẳng thắn của đồ án

1. **Tương quan thống kê không đồng nghĩa với quan hệ nhân quả:** Tỷ lệ thắng lịch sử và điểm ưu tiên Cấm/Chọn phản ánh xu hướng quan sát trong dữ liệu, chịu ảnh hưởng bởi trình độ của cả đội tuyển, không phải lời khẳng định tuyệt đối về sức mạnh kỹ năng hay xác suất thắng trận.
2. **Độ trễ thích ứng khi có chiến thuật dị hoàn toàn mới (Cold-Start ở `1–3` trận đầu):**
   - Khi một lối chơi lạ (như mang tướng Đấu sĩ/Pháp sư sang Đường dưới hoặc Hỗ trợ) mới xuất hiện ở 1–3 ván đầu tiên, con người có thể nhận ra ngay nhờ đọc ghi chú cập nhật phiên bản, còn mô hình thuần thống kê không thể phân biệt chắc chắn ở `1–3` mẫu xem đó là xu hướng mới sắp bùng nổ hay chỉ là thử nghiệm lẻ tẻ rồi biến mất.
   - Thống kê trên toàn bộ giải CKTG 2026 (`110` ván, `1.100` lượt chọn) cho thấy: **`95,9%`** lượt Đường dưới vẫn là Xạ thủ thuần, **`95,0%`** lượt Hỗ trợ là tướng Hỗ trợ chuẩn, và chỉ **`2,64%`** (`29/1.100` lượt) là các lựa chọn lệch vai trò phụ. Vì vậy, giữ ngưỡng tin cậy `5` trận là đánh đổi có chủ đích để bảo vệ độ chính xác cho ~95% lượt chọn tiêu chuẩn. Để bù đắp ở giai đoạn `0–4` ván, giao diện Web hỗ trợ sẵn cơ chế **con người phối hợp (Human-in-the-loop)** qua nút **Đặt mục tiêu (`+ Mục tiêu`)** và **Chọn tay gán vị trí tự do** giúp người dùng chủ động đưa bài dị vào kế hoạch ngay lập tức.
3. **Chưa tối ưu chiến lược để dành tướng xuyên cả 5 ván BO5:** Hệ thống hiện tại tuân thủ nghiêm ngặt luật khóa tướng qua 5 ván và xét trước 1 lượt chọn kế tiếp, chưa triển khai tìm kiếm cây trò chơi đa ván để tính toán việc "để dành tướng cho Ván 5" vì ở Bước 4 đã chứng minh hàm dự đoán thắng thua từ đội hình phút 0 chưa đủ độ tin cậy để tìm kiếm sâu.

### 6.3. Hướng phát triển và Kết luận

Trong tương lai, đồ án có thể mở rộng theo ba hướng thực tiễn: (1) khai thác tốc độ tăng trưởng lượt chọn/cấm ở bậc Xếp hạng Cao thủ/Thách đấu (vốn thường đi trước giải chuyên nghiệp 1–2 tuần) để phát hiện xu hướng mới sớm hơn; (2) bổ sung cửa sổ theo dõi ngắn hạn `7` ngày bên cạnh nền `60` ngày để nhận diện các vị tướng đang tăng tốc đột biến; và (3) mã hóa trực tiếp thông tin tăng/giảm sức mạnh trong bản cập nhật (Patch Notes) nhằm giảm độ trễ ngay từ trận đầu tiên của phiên bản mới.

**Kết luận:** Đi trọn 6 bước từ một nhu cầu thực tế của thể thức Fearless Draft BO5 tới ứng dụng Web hoạt động hoàn chỉnh, đồ án không chỉ vận dụng đầy đủ kiến thức của môn *Nhập môn Khoa học Dữ liệu*, mà quan trọng hơn đã thể hiện được tư duy làm khoa học thực chứng: làm sạch dữ liệu cẩn trọng, kiểm định giả thuyết bài bản, phân tách rõ giữa bài toán dự đoán kết quả trận đấu với bài toán gợi ý Cấm/Chọn, và kiên trì kiểm chứng để tạo ra một sản phẩm minh bạch, dễ hiểu và hữu ích cho người dùng.
