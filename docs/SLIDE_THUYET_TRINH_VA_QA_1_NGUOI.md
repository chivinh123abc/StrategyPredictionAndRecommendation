# KỊCH BẢN SLIDE THUYẾT TRÌNH BẢO VỆ (1 NGƯỜI TRÌNH BÀY) & BỘ Q&A PHẢN BIỆN

- **Môn học:** Nhập môn Khoa học Dữ liệu — PTIT HCM (GVHD: TS. Thái Tuyết Hải)
- **Tổng thời lượng khuyến nghị:** **12–15 phút** (10–12 phút thuyết trình `16` slide + 2–3 phút Demo trực tiếp) + 5–10 phút Q&A.
- **Phong cách kể chuyện (Storytelling 1 người):** Mạch nối liền mạch từ **Vấn đề thực tế → Nền tảng dữ liệu & Bẫy đã gỡ → Khám phá & Kiểm định bất ngờ → Bước ngoặt Học máy → Hệ thống Gợi ý Lai & Tiến hóa 4 chặng → Demo thực chiến → Giới hạn trung thực**. Mỗi slide đều có **Nội dung đưa lên slide (cô đọng)**, **Hình/Bảng gợi ý đính kèm**, **Lời thoại tự nhiên** và **Câu chuyển cảnh** sang slide tiếp theo.

---

## PHẦN I — NỘI DUNG CHI TIẾT 16 SLIDE & LỜI THOẠI CHO 1 NGƯỜI

### Slide 1 — Trang bìa & Câu hỏi mở màn *(30 giây)*
- **Trên slide:**
  - Tiêu đề: **HỆ THỐNG TRỢ LÝ CẤM/CHỌN PRO DRAFT (FEARLESS BO5), DỰ ĐOÁN 2 GIAI ĐOẠN & ĐỐI CHIẾU PRO PLAY VS SOLO QUEUE**
  - Phụ đề: *Từ dữ liệu thô đến Hệ thống Gợi ý Lai có bằng chứng — Bao quát trọn vẹn Chương 1–6 & 5x*
  - Thông tin: PTIT HCM · Môn Nhập môn Khoa học Dữ liệu · GVHD: TS. Thái Tuyết Hải · SV: `[Họ và Tên — MSSV]` · 10/12/2026
- **Lời thoại:**
  > "Em xin kính chào thầy và các bạn. Hôm nay em không trình bày đồ án như một danh sách thuật toán rời rạc, mà xin kể lại một câu chuyện làm Khoa học Dữ liệu trọn vẹn từ đầu đến cuối: bắt đầu từ bài toán Cấm/Chọn thực tế trong thể thức Fearless Draft BO5 của Esports Liên Minh Huyền Thoại, đi qua cách gỡ 4 bẫy dữ liệu thật, 3 kiểm định giả thuyết bất ngờ giữa Đấu giải và Xếp hạng, thực nghiệm Học máy hai giai đoạn, cho tới khi hoàn thiện hệ thống Gợi ý Cấm/Chọn chạy thật trên web."

---

### Slide 2 — Khởi nguồn: Vì sao chọn đề tài này? *(45 giây)*
- **Trên slide:**
  - Hình đính kèm: [fig_story_1_journey_roadmap.png](../reports/figures/fig_story_1_journey_roadmap.png) *(Sơ đồ toàn cảnh 6 bước của đồ án)*
  - **Áp lực thực tế 2025–2026 — Luật Fearless Draft BO5:** Tướng đã *chọn* ở ván trước bị khóa vĩnh viễn cho cả 2 đội ở các ván sau (`0 → 10 → 20 → 30 → 40` tướng mất dần qua 5 ván).
  - **2 thế giới song song:** Đấu giải chuyên nghiệp (**Pro Play**) vs Đấu xếp hạng (**Solo Queue Rank**).
  - **4 câu hỏi dẫn dắt dự án:** Dữ liệu có bẫy gì? → Pro và Rank khác nhau ra sao? → Phút 0 có đoán nổi thắng thua không? → Gợi ý Cấm/Chọn thế nào cho chuẩn và minh bạch?
- **Lời thoại:**
  > "Tại sao em lại chọn đề tài này? Từ mùa giải 2025–2026, Liên Minh Huyền Thoại chuyên nghiệp áp dụng luật Fearless Draft BO5: mỗi ván chọn 10 tướng thì 10 tướng đó bị khóa luôn cho các ván sau. Tới ván 4, ván 5, 30 đến 40 tướng mạnh nhất đã biến mất. Lúc này HLV không thể nhớ hết các cặp tướng còn lại bằng cảm tính. Song song đó, LMHT có cả dữ liệu giải chuyên nghiệp lẫn đấu xếp hạng, tạo điều kiện lý tưởng để ứng dụng trọn vẹn cả 6 chương môn Khoa học Dữ liệu."
- *Chuyển sang Slide 3:* "Để thầy và các bạn dù chưa từng chơi game vẫn theo dõi trọn vẹn, em xin tóm tắt luật chơi trong đúng 30 giây."

---

### Slide 3 — Những khái niệm cơ bản trong 30 giây *(45 giây)*
- **Trên slide:**
  - **1 ván đấu:** 2 phe (**Xanh / Blue** vs **Đỏ / Red**), mỗi phe 5 vai trò cố định: `Top · Jungle · Mid · Bot · Support` chọn từ `173` vị tướng.
  - **20 lượt Cấm/Chọn (2 pha):**
    - Pha 1: 6 Cấm (`B1–B6`) → 6 Chọn (`P1–P6`).
    - Pha 2: 4 Cấm (`B7–B10`) → 4 Chọn (`P7–P10`).
  - **Luật Fearless BO5:** Khóa tướng đã *chọn* qua các ván; lượt *cấm* không bị khóa sang ván sau. Quyền chọn trước (`First Pick`) tách riêng màu phe (luật 2026).
  - **Mốc Phút 10:** So sánh chênh lệch Vàng (`golddiffat10`), Kinh nghiệm (`xpdiffat10`), Lính (`csdiffat10`), Sâu Hư Không và Rồng 1.
- **Lời thoại:**
  > "Một ván LMHT giống như một ván cờ 5 đấu 5 theo 5 vị trí cố định. Trước khi vào trận, hai đội đi qua đúng 20 lượt cấm và chọn chia làm 2 pha để khóa 10 tướng không được chơi và chọn 10 tướng vào đội hình. Vào trận đến phút thứ 10, hai bên bắt đầu phân hóa về vàng, kinh nghiệm và mục tiêu lớn. Toàn bộ hệ thống của em bám sát đúng 2 mốc thời gian này: phút 0 khi cấm chọn và phút 10 trong trận."
- *Chuyển sang Slide 4:* "Khi đã hiểu luật chơi, bước đầu tiên trong quy trình Khoa học Dữ liệu là thu thập và kiểm tra xem dữ liệu thật bẩn ở đâu."

---

### Slide 4 — Nền móng Dữ liệu & 4 "Cạm bẫy" thực tế đã gỡ *(1 phút)*
- **Trên slide:**
  - **4 nguồn dữ liệu sạch:**
    - `Oracle's Elixir (Pro)`: **`3.000` ván sạch** SQLite (`2.431` đủ phút 10, 6 giải lớn `LPL/LCK/LCP/EWC/WLDs/MSI`, `30.000` dòng tuyển thủ, `76` đội) + kho lưu trữ lịch sử `13` mùa (`2014–2026`): **`103.164` ván đấu**, **`2.485` đội tuyển**, **`284` patch**.
    - `Riot Match-v5 API (Rank 10p)`: **`1.009` ván sạch** (`KR`, `VN2`).
    - `Snapshot Kèo Rank`: **`4.455` ván / `44.550` quan sát có hướng** (`KR: 1.294`, `NA1: 1.248`, `EUW1: 1.137`, `VN2: 776`).
    - `Data Dragon 16.20.1` (`173` tướng) & `PandaScore API` (lịch đấu + `76/76` logo).
  - **4 bẫy dữ liệu đã phát hiện & xử lý:**
    1. *10 dòng tuyển thủ ≠ 10 trận đấu* → tách bảng cấp ván, cấp phút 10, cấp tuyển thủ.
    2. *`525/1.009` trận Rank có vàng âm* → giữ nguyên dấu theo góc nhìn Blue (`Blue − Red`), không lọc xóa.
    3. *`569/3.000` trận Pro thiếu phút 10* → tuyệt đối không điền `0` giả; tách đúng `2.431` ván cho phút 10.
    4. *Chống rò rỉ tương lai* → ép mốc `date < cutoff`, chia theo `gameid`/series, không nhìn vai trò cuối trận.
- **Lời thoại:**
  > "Làm việc với dữ liệu thật, em gặp ngay 4 cái bẫy kinh điển. Thứ nhất, bảng thô có 12 dòng một trận; nếu không gom theo `gameid` sẽ đếm sai mẫu số gấp 10 lần. Thứ hai, có 525 trên 1.009 trận Rank có chênh lệch vàng âm — đó là phe Đỏ đang dẫn chứ không phải lỗi, tuyệt đối không được xóa. Thứ ba, 569 trận Pro khuyết thông số phút 10; nếu điền số 0 sẽ tạo ra 569 trận hòa giả tạo nên em tách riêng đúng 2.431 trận đủ phép đo. Và thứ tư, mọi đánh giá đều khóa chặt mốc thời gian `date < cutoff` để không bao giờ nhìn thấy tương lai."
- *Chuyển sang Slide 5:* "Trên nền dữ liệu sạch này, em đã kiểm chứng trực tiếp các phương pháp cốt lõi của Chương 1, 2, 5 và 5x."

---

### Slide 5 — Kiểm chứng Nền tảng Chương 1, 2, 5 & 5x *(1 phút)*
- **Trên slide:**
  - Hình đính kèm: [fig_story_2_data_pipeline_audit.png](../reports/figures/fig_story_2_data_pipeline_audit.png) *(Tách kho sạch · Stratified giảm 18× TVD · 4 kỹ thuật Imputation)*
  - **Chương 1 (CLT):** Thời lượng ván Pro lệch phải mạnh (`skew = +0,8096`) → lấy mẫu `n=30` (`1.000` lần) hội tụ chuẩn (`skew = +0,0505`, SE thực nghiệm `0,9621` ≈ lý thuyết `0,9500`).
  - **Chương 2:**
    - `Stratified Sampling` theo giải giảm sai lệch TVD **18 lần** so với `SRSWOR` (`0,04297 → 0,00235`).
    - Đối chứng 4 kỹ thuật điền khuyết (`1.100` ô che): **`MICE`** tốt nhất (`MAE gold = 322,9` vs `kNN 458,8`, `Mean 932,4`).
    - Cả `Forward Selection` và `Backward Elimination` độc lập hội tụ đúng 3 đặc trưng mạnh nhất: **`golddiffat10, xpdiffat10, csdiffat10`**.
  - **Chương 5 & 5x:** 5 truy vấn SQL lõi (`Self-JOIN`, `Intra-team JOIN`, `CTEs`, `Window Functions RANK()`, `UNION ALL`) + 4 truy vấn nâng cao (`EXISTS` 16 đội, `NOT EXISTS` 9 tướng, `EXCEPT` 6 tướng, `Correlated+Scalar` 12 đội) + Pandas `MultiIndex`, `pivot_table`, `groupby.filter/transform`.
- **Lời thoại:**
  > "Trước khi mô hình hóa, em kiểm chứng trực tiếp lý thuyết Chương 1, 2, 5 và 5x trên chính kho SQLite của dự án. Định lý Giới hạn Trung tâm kéo độ lệch thời lượng từ `0,81` xuống `0,05`. Lấy mẫu phân tầng giảm sai lệch phân bố tới 18 lần — đây cũng là lý do bộ test 129 ván ở phần sau được lấy mẫu phân tầng theo giải và patch. Thử nghiệm điền khuyết chứng minh MICE giảm sai số gần 3 lần so với Mean; và cả chọn tiến lẫn loại lùi đều hội tụ về đúng bộ ba vàng, kinh nghiệm, lính ở phút 10."
- *Chuyển sang Slide 6:* "Hãy cùng nhìn xem dữ liệu kể câu chuyện gì qua bộ biểu đồ 300 DPI ở Chương 3."

---

### Slide 6 — Lắng nghe dữ liệu lên tiếng: Trực quan hóa EDA 300 DPI *(45 giây)*
- **Trên slide:**
  - Ghép 4 hình tiêu biểu (trên tổng `14` hình 300 DPI trong báo cáo):
    - [fig1_correlation_heatmap.png](../reports/figures/fig1_correlation_heatmap.png) *(Heatmap tương quan)*
    - [fig2_gold_diff_distribution_kde.png](../reports/figures/fig2_gold_diff_distribution_kde.png) *(Histogram + 1D KDE Pro vs Rank)*
    - [fig_ch3_errorbars_clt.png](../reports/figures/fig_ch3_errorbars_clt.png) *(Error Bars CI95 + CLT)*
    - [fig_ch3_3d_scatter.png](../reports/figures/fig_ch3_3d_scatter.png) *(3D Scatter vàng–kinh nghiệm–lính)*
  - **3 thông điệp thị giác chính:**
    - Bộ ba vàng–kinh nghiệm–lính tách hai lớp Thắng/Thua gần như một **mặt phẳng tuyến tính** trong không gian 3D.
    - Phương sai chênh vàng ở Rank rộng hơn hẳn Pro Play (dễ "vỡ trận" sớm).
    - Đã phủ trọn bộ 10 loại biểu đồ Chương 3 (gồm cả 2D KDE Contour + Annotations và Boxplot 5 vị trí).
- **Lời thoại:**
  > "Qua 14 biểu đồ 300 DPI, em xin nhấn mạnh 3 phát hiện trực quan đắt giá. Thứ nhất, trên phân phối KDE, chênh lệch vàng ở Rank phân tán rộng hơn Pro rất nhiều. Thứ hai, biểu đồ CLT và Error Bars CI 95% cho thấy sự hội tụ chuẩn rất đẹp của thời lượng ván đấu. Và thứ ba, ở góc phải dưới là biểu đồ 3D của 3 chỉ số phút 10 — ta thấy hai đám mây Thắng và Thua tách nhau gần như bởi một mặt phẳng tuyến tính. Chi tiết hình học này sẽ giải thích một kết quả rất thú vị ở phần Học máy ngay sau đây."
- *Chuyển sang Slide 7:* "Từ những dấu hiệu trực quan đó, em đưa ra 3 Kiểm định Giả thuyết A/B chính thức để đo ý nghĩa thống kê."

---

### Slide 7 — Ba Kiểm định Giả thuyết bất ngờ: Pro Play vs Solo Queue *(1 phút)*
- **Trên slide:**
  - Hình đính kèm: [fig5_neutral_objectives_scenarios_bar.png](../reports/figures/fig5_neutral_objectives_scenarios_bar.png)
  - **Kiểm định 1 — Lợi thế Phe Xanh (Z-test + Holm):**
    - Pro (`3.000` ván): **`53,83%`** (`p_holm = 0,000268`) → **Blue lợi thế mạnh** (nhờ First Pick & góc Baron).
    - Rank (`1.009` ván): **`45,49%`** (`p_holm = 0,0376`) → **Ngược chiều hoàn toàn** (do Riot xếp MMR nhỉnh hơn sang Red để bù góc camera).
  - **Kiểm định 2 — Lăn cầu tuyết ở mốc `≥ +1.000g` phút 10:**
    - Tỷ lệ thắng Pro (`77,08%`) vs Rank (`80,37%`): **`p = 0,115` (không khác biệt có ý nghĩa!)** — phản bác giả định cảm tính ban đầu.
    - Thời lượng ván: Pro **`31,5` phút** vs Rank **`25,0` phút** (chênh **`+6,6` phút**, `t = 21,45`, `p = 1,21 × 10⁻⁸⁶`).
  - **Kiểm định 3 — Sâu Hư Không & Rồng 1 (Rank `1.009` ván):**
    - Không mục tiêu `32,61%` → Chỉ `≥3` Sâu `51,23%` → Chỉ Rồng 1 `54,76%` → **Cả hai `75,27%`** *(Pro thiếu timeline phút 10 → ghi nhận trung thực `unavailable`)*.
- **Lời thoại:**
  > "Ba kiểm định giả thuyết đem lại hai bất ngờ lớn. Bất ngờ thứ nhất: cùng một bản đồ nhưng phe Xanh thắng tới `53,83%` ở Đấu giải (`p = 0,00027`), trong khi ở Đấu xếp hạng phe Xanh lại thua nhiều hơn, chỉ đạt `45,49%` do cơ chế cân bằng MMR của Riot. Bất ngờ thứ hai: ban đầu em tưởng Pro dẫn 1.000 vàng sẽ thắng áp đảo hơn Rank, nhưng kiểm định cho thấy tỷ lệ thắng không khác biệt thống kê (`p = 0,115`); cái khác nhau khủng khiếp là thời lượng trận đấu — Pro kéo dài hơn tới `6,6` phút vì tuyển thủ chuyên nghiệp biết phòng thủ chứ không bấm đầu hàng sớm như Rank."
- *Chuyển sang Slide 8:* "Và ngay sau 2 bất ngờ thống kê đó là bước ngoặt lớn nhất của cả dự án ở Chương 4 — Học máy."

---

### Slide 8 — Thực nghiệm Học máy: Dự đoán kết quả Phút 0 vs Phút 10 *(1 phút)*
- **Trên slide:**
  - Hình đính kèm: [fig6_roc_auc_comparison.png](../reports/figures/fig6_roc_auc_comparison.png) & [fig8_calibration_curve.png](../reports/figures/fig8_calibration_curve.png)
  - Bảng đối chiếu (đã chống rò rỉ dữ liệu theo thời gian và từng trận):
    - **Phút 0 (chỉ dựa vào đội hình Cấm/Chọn):** Accuracy **`55,17%`** *(thấp hơn mức nền `56,50%`)* · ROC-AUC **`0,5628`** · Log-Loss `0,6834`.
    - **Phút 10 (bổ sung kinh tế đầu trận):** Accuracy **`67,18%`** *(vượt quy tắc dẫn vàng `65,36%`)* · ROC-AUC **`0,7413`** · Log-Loss **`0,6004`**.
  - **Ý nghĩa cho thiết kế hệ thống:** Đội hình lúc phút 0 chưa đủ quyết định thắng thua → **Nhánh Gợi ý Cấm/Chọn** ở Chương 6 tập trung đúng mục tiêu **gợi ý tướng phù hợp ngữ cảnh**, tách bạch với bài toán dự đoán thắng thua.
- **Lời thoại:**
  > "Ở phần Học máy phân loại, em kiểm chứng một câu hỏi rất thú vị: liệu chỉ nhìn đội hình lúc phút 0 có đủ đoán thắng thua không, hay phải chờ tới phút 10? Kết quả chống rò rỉ cho thấy mô hình phút 0 chỉ đạt `55,17%`, còn bổ sung kinh tế phút 10 giúp ROC-AUC vọt từ `0,56` lên `0,74`. Điều này hoàn toàn hợp lý vì kỹ năng tuyển thủ và diễn biến trong trận mới quyết định phần lớn kết quả — và cũng giải thích vì sao hệ thống Gợi ý Cấm/Chọn của em không làm chức năng đoán thắng thua, mà tập trung đúng vào bài toán Chương 6: gợi ý nên Cấm và Chọn tướng nào hợp lý nhất."
- *Chuyển sang Slide 9:* "Trước khi sang Chương 6, em cũng đối chứng trọn bộ toàn bộ 9 thuật toán Phân loại, Hồi quy và Phân cụm của Chương 4."

---

### Slide 9 — Đối chứng Trọn bộ Chương 4: 9 Phân loại, Bias–Variance, Hồi quy & K-Means *(1 phút)*
- **Trên slide:**
  - Hình đính kèm: [fig_ch4_bias_variance.png](../reports/figures/fig_ch4_bias_variance.png) & [team_clusters.png](../reports/champion_scope/team_clusters.png)
  - **Phân loại phút 10 (5-Fold GroupKFold + GridSearchCV):**
    - **`SVM Linear`**: 5-Fold AUC **`0,7502`**, Test Acc **`67,61%`**, Log-Loss **`0,5995`** *(khớp hoàn toàn với ranh giới tuyến tính 3D ở Slide 6!)*.
    - **`Bagging`**: Test ROC-AUC **`0,7413`** (bắt kịp `XGBoost CUDA` `0,7413`).
    - Đủ cả `Random Forest (0,7387)`, `Stacking (0,7384)`, `Gradient Boosting (0,7383)`, `Naive Bayes (0,7348, Log-Loss cao 0,9393 vì vi phạm độc lập)`, `SVM RBF`, `AdaBoost`, `Decision Tree Entropy (depth=4)`.
  - **Bias–Variance:** Underfit ở `depth 1–2` → Tối ưu ở **`depth = 4`** → Overfit mạnh từ `depth ≥ 8`.
  - **Hồi quy thời lượng (`duration_min`):** `Multiple Linear` tốt nhất (`Test R² = 0,0463`, RMSE `5,18`p); `Poly deg=2` overfit (`0,0585 → 0,0343`); **`Lasso L1`** thu hồi về `0,0383`.
  - **Phân cụm không giám sát:** `K-Means (k=4)` + `PCA` (`66,68%` phương sai) trên `6.000` đội hình từ 5 chỉ số chuẩn Data Dragon.
- **Lời thoại:**
  > "Em không dừng ở mỗi XGBoost mà đối chứng công bằng cả 9 thuật toán phân loại trong giáo trình Chương 4 bằng 5-Fold GroupKFold và GridSearchCV. Rất thú vị là `SVM Linear` đạt độ chính xác cao nhất `67,61%` và Log-Loss thấp nhất `0,5995`, còn `Bagging` hòa ngang ngửa `XGBoost CUDA` ở `0,7413` AUC — xác nhận đúng quan sát tuyến tính từ biểu đồ 3D. Bên cạnh đó, đường cong Bias–Variance chỉ rõ điểm tối ưu ở độ sâu 4; bài toán hồi quy thời lượng chứng minh rõ hiện tượng overfitting bậc 2 và tác dụng của Lasso L1; còn K-Means kết hợp PCA phân tách 6.000 đội hình thành 4 nhóm cấu trúc chỉ số rõ ràng."
- *Chuyển sang Slide 10:* "Bây giờ chúng ta bước sang trái tim của sản phẩm: Hệ thống Gợi ý ở Chương 6."

---

### Slide 10 — Chương 6: Từ Content-Based đến Collaborative Filtering & Hybrid *(1 phút)*
- **Trên slide:**
  - **Thiết kế bài toán Chương 6:** Item = `(tướng, vai trò)` (5 đặc trưng hành vi chuẩn Min-Max), User = tuyển thủ (sở thích ngầm $\log(1 + \text{picks})$).
  - **Bảng đối chứng chuẩn theo thời gian (`299` ván / `2.990` truy vấn):**

| Phương pháp Chương 6 | Recall@5 | Recall@10 | MRR@10 | Macro Recall@10 *(đều theo tướng)* |
|---|---:|---:|---:|---:|
| Popularity baseline | **46,52%** | **74,92%** | 0,2582 | 44,20% |
| Content-Based thuần | 29,90% | 49,36% | 0,1645 | 36,65% |
| User-User CF *(Pearson)* | 44,05% | 69,50% | 0,2551 | 47,16% |
| Item-Item CF | 44,62% | 69,70% | 0,2586 | **49,83%** |
| **Hybrid (`60% II-CF + 40% CB`)** | **44,75%** | **71,20%** | **0,2607 (#1)** | **49,30%** |

  - **Masked Utility RMSE (5 vai trò):** cả `UU-CF (0,468–0,519)` và `II-CF (0,553–0,656)` đều giảm sai số sâu so với baseline toàn cục (`0,652–0,722`).
- **Lời thoại:**
  > "Sang Chương 6, em đối chứng đầy đủ cả Content-Based, User-User CF, Item-Item CF và Hybrid trên cùng 299 ván validation theo thời gian. Nếu chỉ dùng Content-Based thuần, Recall@10 chỉ đạt `49,36%`. Khi chuyển sang Collaborative Filtering dựa trên Utility Matrix bể tướng tuyển thủ, Item-Item CF vượt cả User-User CF lẫn Popularity về độ phủ công bằng giữa các tướng — Macro Recall@10 vọt lên `49,83%` so với `44,20%` của Popularity. Và khi kết hợp thành **Hybrid 60% Item-Item CF + 40% Content-Based**, mô hình đạt **MRR@10 cao nhất bảng (`0,2607`)**, đồng thời tự lùi mượt về Content-Based cho tuyển thủ mới."
- *Chuyển sang Slide 11:* "Vậy làm sao đưa mô hình Hybrid này vào một bàn Cấm/Chọn Fearless BO5 thực chiến với 20 lượt tương tác liên tục?"

---

### Slide 11 — Cơ chế gợi ý Chọn & Cấm trên bàn Fearless BO5 *(1 phút)*
- **Trên slide:**
  - **Gợi ý Chọn (4 nhóm tín hiệu minh bạch):** Xu hướng phiên bản & thứ tự lượt · **Tỷ lệ thắng đối đầu & đồng đội (có làm trơn cỡ mẫu)** · Độ ăn ý ghép cặp đội hình & **Nhìn trước 1 lượt chọn** · Bể tướng tuyển thủ (**Mô hình Lai 60% Item-Item CF + 40% CB**).
  - **Không cộng trực tiếp vàng đi đường (`GD15`):** Chỉ hiển thị để người dùng đối chiếu, tránh thiên lệch về tướng mạnh đầu trận.
  - **Gợi ý Cấm:** Tính mức suy yếu bể Top-3 đối thủ trừ chi phí tự làm hẹp bể tướng mình + thói quen cấm của đội.
  - **Quy tắc chung cho toàn bộ `173` tướng:** Mọi cải tiến đều sửa công thức tổng quát, không ưu tiên hay phạt riêng theo tên tướng.
- **Lời thoại:**
  > "Khi đưa lên Web, bài toán khó hơn vì đội hình thay đổi theo từng lượt. Khi gợi ý Chọn, hệ thống kết hợp xu hướng meta, tỷ lệ thắng đối đầu đã làm trơn cỡ mẫu, độ ăn ý đội hình, tầm nhìn trước 1 lượt chọn và mô hình Lai `60% Item-Item CF + 40% CB` vừa kiểm chứng. Đặc biệt, chỉ số vàng đi đường `GD15` chỉ hiển thị để tham khảo chứ không cộng vào điểm, tránh đánh giá thấp các tướng mạnh cuối trận. Với lượt Cấm, hệ thống tính xem cấm tướng nào làm đối thủ yếu đi nhiều nhất mà ít ảnh hưởng tới bể tướng mình nhất."
- *Chuyển sang Slide 12:* "Và đây là bằng chứng định lượng cho hành trình tiến hóa 4 chặng trên 129 ván đấu chuẩn."

---

### Slide 12 — Quá trình 4 vòng cải tiến trên `129` ván năm 2026 *(1 phút)*
- **Trên slide:**
  - Hình đính kèm: [fig_story_3_recommender_evolution.png](../reports/figures/fig_story_3_recommender_evolution.png) *(Đối chứng Chương 6 & Đường cải tiến 4 vòng trên 129 ván)*
  - Bộ chuẩn phân tầng: **129 ván năm 2026 · 1.229 lượt chọn · 111 tướng đích · Độ phủ 92,7%**.

| Vòng phát triển | Đúng Hạng 1 | Đúng Top 5 | MRR@5 | Trung bình theo tướng | Pha chọn thứ 2 | Cặp Đường dưới |
|---|---:|---:|---:|---:|---:|---:|
| Vòng 0 — Phiên bản ban đầu | 21,48% | 54,60% | 33,15% | 37,99% | 53,43% | 66,95% |
| Vòng 1 — Ưu tiên cặp mùa gần & Ván 4–5 Fearless | 21,72% | 56,22% | 33,97% | 38,65% | 54,29% | 69,87% |
| Vòng 2 — Hoàn thiện nhìn trước 1 lượt chọn | **22,05%** | 56,55% | 34,19% | 38,92% | 54,72% | 70,29% |
| **Vòng 3 (Chốt) — Tích hợp Mô hình Lai (CB + Item-Item CF)** | **22,05%** | **56,63%** | **34,20%** | **39,09%** | **55,15%** | **71,55%** |

  - **Trung thực loại bỏ thử nghiệm kém hiệu quả:** đổi cách đếm lượt xen giữa (làm tụt lượt cuối Pha 1 về `59,29%`) hay trộn toàn bộ dữ liệu quá cũ (làm giảm nhóm tướng phổ biến) đều bị loại bỏ.
- **Lời thoại:**
  > "Mỗi lần cải tiến, em đều đo lại trên cùng 129 ván năm 2026 để chắc chắn kết quả tăng thực sự. Từ phiên bản ban đầu, qua 3 vòng nâng cấp — ưu tiên cặp mùa gần & mở khóa cặp Ván 4–5 Fearless, hoàn thiện thuật toán nhìn trước 1 lượt, và tích hợp Mô hình Lai của Chương 6 — toàn bộ chỉ số đều tăng đồng đều: Top 5 tăng thêm `+25` lượt (`54,60% → 56,63%`), trung bình đều theo tướng lên `39,09%`, và đặc biệt lượt ghép cặp Đường dưới vọt từ `66,95%` lên **`71,55%`**."
- *Chuyển sang Slide 13:* "Sau đây em xin chuyển sang Demo nhanh sản phẩm Web đang chạy thực tế."

---

### Slide 13 — Demo Sản phẩm Web Trực tiếp *(2–3 phút)*
- **Trên slide:**
  - Hình ảnh minh họa dự phòng trên slide: [fig_story_4_ui_prodraft_latest.png](../reports/figures/fig_story_4_ui_prodraft_latest.png) *(Pro Draft chốt)* · [fig_story_5_post_draft_analysis.png](../reports/figures/fig_story_5_post_draft_analysis.png) *(Phân tích sau Cấm/Chọn)* · [lane-audit.png](../reports/general_draft_20261128/browser/lane-audit.png) *(Hiểu lựa chọn)* · [rank-desktop.png](../reports/general_draft_20261128/browser/rank-desktop.png) *(Rank Workspace)*
  - 8 không gian làm việc trên Web (`FastAPI` + `React/TypeScript/Vite`, **`88/88` tests PASS**, build `0` lỗi):
    1. **Pro Draft (Fearless BO5)** — Bàn 20 lượt, giải thích 9 thành phần điểm (`CB+CF`), xét lượt kế tiếp, `+ Mục tiêu`, chọn tay kéo-thả.
    2. **Rank Workspace** — Tra cứu `4.455` ván Rank (`44.550` lượt đối đầu), xếp theo cận dưới Wilson 95%, xuất CSV/JSON.
    3. **Khám phá đấu giải (`103.164` ván · `2.485` đội · `284` patch)**, **Tướng (`173`)**, **Đội tuyển (`76` logo)**, **Lịch thi đấu PandaScore** & **Thư viện Báo cáo**.
- **Lời thoại:** *(Chuyển sang trình duyệt thực hiện Kịch bản Demo 3 phút ở Phần II bên dưới).*
- *Chuyển sang Slide 14:* "Sau phần Demo, em xin tổng kết ngắn gọn độ phủ giáo trình và những giới hạn trung thực của đồ án."

---

### Slide 14 — Tổng kết Độ phủ Kiến thức Môn học *(45 giây)*
- **Trên slide:**
  - Vận dụng trọn vẹn **Chương 1 đến Chương 6 & Pandas**: Thống kê/CLT/Kiểm định → Làm sạch/Lấy mẫu/MICE/PCA → 10 nhóm biểu đồ 300 DPI → 9 mô hình Phân loại + Hồi quy + K-Means → SQL/Pandas → Content-Based + Collaborative Filtering + Mô hình Lai.
  - **Không nhồi ép kỹ thuật ngoài bản chất bài toán:**
    - *CNN ảnh / Học tăng cường:* dữ liệu dạng bảng thống kê ngoại tuyến, không phải ảnh hay môi trường giả lập trận.
    - *NoSQL Server:* dữ liệu bảng quan hệ gọn nhẹ (`3.000–20.000` ván), SQLite tối ưu và dễ tái lập nhất.
- **Lời thoại:**
  > "Em đã rà soát kỹ đề cương môn học để bảo đảm mọi kiến thức phù hợp từ Chương 1 đến Chương 6 và Pandas đều được ứng dụng thực chất. Những kỹ thuật không đúng bản chất dữ liệu như mạng CNN xử lý ảnh, học tăng cường hay cài đặt máy chủ NoSQL thì em chủ động không nhồi ép."
- *Chuyển sang Slide 15:* "Một đồ án khoa học nghiêm túc cũng phải nhìn thẳng vào giới hạn của chính mình."

---

### Slide 15 — Giới hạn Thẳng thắn & Hướng phát triển *(1 phút)*
- **Trên slide:**
  - **Giới hạn 1 — Quan sát ≠ Nhân quả:** Điểm ưu tiên và WR lịch sử không phải xác suất thắng hay chứng minh khắc chế cơ học tuyệt đối.
  - **Giới hạn 2 — Cold-Start / Dịch chuyển Meta sớm (`1–3` trận đầu):**
    - Mô hình thuần thống kê không thể phân biệt chắc ở `n = 1..3` giữa meta mới sắp bùng nổ với bài dị đánh 1 lần rồi bỏ.
    - *Minh chứng Worlds 2026 (`110` ván / `1.100` pick):* **`95,9%`** Bot là ADC chuẩn, **`95,0%`** Sup là Hỗ trợ chuẩn, chỉ **`2,64%`** (`29/1.100`) là chọn lệch vai trò phụ → giữ ngưỡng `min_games = 5` là đánh đổi có chủ đích để bảo vệ ~95% luồng chuẩn, kết hợp **Human-in-the-loop** (`+ Mục tiêu` & Chọn tay) cho HLV.
  - **Giới hạn 3 — Cấm 1 bước với cặp phụ thuộc bất đối xứng:** Bộ cấm tối ưu từng lượt đơn lẻ đôi khi tốn 2 lượt cấm ở Ván 5 (ví dụ `Ashe` phụ thuộc `20/21` ván vào `Seraphine`, nhưng B1 có thể cấm `Ashe` rồi B2 vẫn cấm `Seraphine` thay vì cấm `Seraphine` trước để tiết kiệm 1 lượt cấm).
  - **Giới hạn 4 — Chưa có BO5 Game-Tree Planner:** Chờ evaluator đủ tin cậy trước khi tìm kiếm sâu nhiều ván.
  - **4 Hướng phát triển:** (1) Nhìn trước chuỗi cấm đa lượt (*multi-ban lookahead*) cho cặp phụ thuộc bất đối xứng; (2) Tín hiệu meta sớm từ Rank Cao thủ/Thách đấu; (3) Cửa sổ đo gia tốc ngắn hạn `7` ngày / `15–20` ván; (4) Mã hóa Patch Notes buff/nerf.
- **Lời thoại:**
  > "Về giới hạn, em nhìn nhận rất rõ 3 điểm. Thứ nhất, tương quan quan sát không đồng nghĩa nhân quả. Thứ hai là bài toán Cold-Start khi có bài đánh dị như Camille Hỗ trợ hay Mel Đường dưới mới xuất hiện 1–3 ván: số liệu toàn giải Worlds 2026 cho thấy 95% lượt chọn vẫn là tướng chuẩn và chỉ 2,64% là lệch vai trò, nên hệ thống chủ động giữ ngưỡng 5 trận để không phá vỡ 95% luồng chính, đồng thời mở sẵn nút `+ Mục tiêu` và Chọn tay để HLV can thiệp ngay từ ván đầu. Về tương lai, việc kéo tín hiệu tăng tốc sớm từ Rank Cao thủ và mã hóa Patch Notes sẽ giúp rút ngắn độ trễ này."

---

### Slide 16 — Kết luận & Cảm ơn *(30 giây)*
- **Trên slide:**
  - **Tóm tắt hành trình:** Ý tưởng Fearless BO5 → Gỡ 4 bẫy dữ liệu → 3 Kiểm định phản trực giác → Bước ngoặt ML (`55,17%` vs `67,61%`) → Hệ thống Gợi ý Lai (`Hybrid CB+CF`) tăng đều qua 4 chặng → Sản phẩm Web 8 trang (`88/88` tests PASS).
  - **Thông điệp chốt:** *Khoa học Dữ liệu không phải là ép mô hình cho ra con số đẹp, mà là để dữ liệu thật dẫn đường tới một thiết kế trung thực, giải thích được và hữu ích.*
  - **Xin chân thành cảm ơn Thầy và Hội đồng — Em sẵn sàng nhận câu hỏi phản biện!**
- **Lời thoại:**
  > "Khép lại câu chuyện, bài học lớn nhất em rút ra từ đồ án này là: Khoa học Dữ liệu không phải là chạy thật nhiều thuật toán rồi chọn con số đẹp nhất để khoe, mà là biết gỡ bẫy dữ liệu, dám chấp nhận khi dữ liệu chứng minh giả thuyết ban đầu sai, và dùng sự trung thực đó để thiết kế một hệ thống gợi ý minh bạch, kiểm chứng được. Em xin cảm ơn thầy đã lắng nghe và em rất mong nhận được các câu hỏi góp ý từ thầy ạ!"

---

## PHẦN II — KỊCH BẢN LIVE DEMO TRỰC TIẾP (2–3 PHÚT) & PHƯƠNG ÁN DỰ PHÒNG

### Chuẩn bị trước giờ bảo vệ (5 phút trước khi vào phòng)
1. Khởi chạy server cục bộ: `.\.venv\Scripts\python.exe -m uvicorn src.api.app:app --host 127.0.0.1 --port 8000` (mở sẵn trình duyệt tại `http://127.0.0.1:8000`).
2. Mở sẵn 3 tab: Tab 1 = **Pro Draft**, Tab 2 = **Rank Workspace**, Tab 3 = **Khám phá đấu giải / Đội tuyển**.

### 4 bước bấm tay mượt mà (đúng 2,5 phút)
1. **Tab 1 — Pro Draft (90 giây):**
   - Tạo nhanh phiên **T1 vs Gen.G** (chế độ `ALL`, mặc định bật xét lượt kế tiếp).
   - Bấm vài lượt Cấm & Chọn đầu, chỉ ngay vào thẻ gợi ý: mở panel **Hiểu lựa chọn** để thầy thấy bảng 9 thành phần điểm (chỉ rõ dòng **`Tương đồng & Lọc cộng tác (CB+CF)`**), dòng **Lượt sau dự kiến**, số ván đối đầu, khoảng **Wilson CI95** và **GD15**.
   - Demo nút **`+ Mục tiêu`** trên 1 vị trí để chứng minh cơ chế Human-in-the-loop (tướng mục tiêu lập tức được bảo vệ khỏi tự cấm và ưu tiên chọn).
   - Bấm **Tự draft ván** để chốt đủ 20 lượt → cuộn xuống chỉ ngay **khung Phân tích sau Cấm/Chọn** (tỷ lệ thắng tham khảo từ mô hình phút 0, nhận định lối đánh *Đánh sớm / Snowball* vs *Kéo dài / Câu Late*, nhóm đội hình K-Means và bảng 5 kèo đi đường), rồi bấm **Sang ván 2** để thấy **10 tướng ván 1 tự động bị khóa Fearless**.
2. **Tab 2 — Rank Workspace (30 giây):**
   - Chọn vị trí `bot`, bật sắp xếp theo **Cận dưới Wilson 95%** (giải thích nhanh tại sao `Corki 124/226` đứng trên `Anivia 4/6` dù WR thô thấp hơn — tránh bẫy cỡ mẫu nhỏ).
3. **Tab 3 — Khám phá & Hồ sơ Đội/Tướng (30 giây):**
   - Lướt nhanh trang Đội tuyển (`76/76` logo, lịch sử tuyển thủ) và Khám phá **`103.164` ván (`2014–2026`)** để khẳng định quy mô kho dữ liệu thật.

### Phương án dự phòng (nếu máy chiếu hoặc mạng trục trặc)
- Hệ thống chạy **100% cục bộ (`localhost:8000`) không cần Internet** (trừ trang Lịch thi đấu PandaScore). Nếu vì lý do nào đó không bật kịp server, mở ngay file Word [docs/BAO_CAO_DO_AN_CUOI_KY.docx](BAO_CAO_DO_AN_CUOI_KY.docx) kèm các hình 300 DPI trong `reports/figures/` và `reports/champion_scope/` để minh họa trực tiếp.

---

## PHẦN III — BỘ 15 CÂU HỎI PHẢN BIỆN Q&A KHÓ NHẤT & CÁCH TRẢ LỜI SẮC BÉN

### Nhóm A — Dữ liệu, Làm sạch & SQL/Pandas

**Câu 1: Tại sao giữ lại 525 trận Rank có chênh lệch vàng âm? Không phải dữ liệu bị lỗi hay ngoại lai sao?**
> **Trả lời:** Dạ không ạ. Trong thiết kế bảng `clean_ranked_10min`, mỗi trận đấu chỉ giữ đúng 1 dòng theo góc nhìn phe Xanh (`golddiffat10 = Blue_gold − Red_gold`). Vì vậy `525/1.009` trận có giá trị âm đơn giản là các trận phe Đỏ đang dẫn vàng lúc phút 10. Nếu lọc bỏ hoặc lấy trị tuyệt đối sẽ xóa mất một nửa thực tế và làm sai lệch hoàn toàn cả kiểm định phe Xanh lẫn mô hình Snowball.

**Câu 2: Trong 3.000 trận Pro có 569 trận thiếu chỉ số phút 10, tại sao em không dùng MICE điền vào rồi huấn luyện cho đủ 3.000 trận?**
> **Trả lời:** Dạ trong 569 trận đó, nguồn Oracle's Elixir bị thiếu **đồng loạt cả bộ 3 cột** kinh tế phút 10 (`golddiffat10`, `xpdiffat10`, `csdiffat10`) chứ không phải chỉ thiếu 1 trong 3 cột. MICE hoạt động xuất sắc (`MAE = 322,9g`) khi khuyết ngẫu nhiên 1 cột để suy ra từ 2 cột còn lại; nếu khuyết sạch cả 3 cột mà vẫn điền thì thực chất chỉ còn điền bằng giá trị trung bình gần 0, gây nhiễu nặng. Vì thế em dùng đúng `3.000` trận cho bài toán Draft/Phe và tách sạch đúng `2.431` trận có đủ phép đo cho bài toán phút 10.

**Câu 3: Tại sao em không dùng NoSQL (MongoDB/Neo4J) dù Chương 5 có giới thiệu?**
> **Trả lời:** Dạ dữ liệu của đồ án có cấu trúc quan hệ chặt chẽ (trận đấu – đội – tuyển thủ – tướng – kèo) với quy mô `3.000–20.000` ván. SQLite xử lý trọn vẹn các truy vấn `JOIN`, `CTE`, `Window Functions`, `EXISTS/EXCEPT` trong vài mili-giây và cho phép đóng gói toàn bộ CSDL vào một file duy nhất cực kỳ dễ tái lập. Cài thêm server NoSQL chỉ làm tăng độ phức tạp vận hành mà không giải quyết thêm vấn đề khoa học nào.

---

### Nhóm B — Thống kê & Kiểm định Giả thuyết

**Câu 4: Giải thích tại sao phe Xanh thắng `53,83%` ở Pro nhưng ở Rank lại chỉ thắng `45,49%`?**
> **Trả lời:** Dạ đây là sự khác biệt cơ chế giữa hai môi trường. Ở Pro Play, hai đội có trình độ tự do nhưng phe Xanh thường giữ quyền chọn trước tướng mạnh nhất meta (First Pick) và góc camera thuận lợi hơn cho đường dưới và hang Baron, tạo lợi thế thực `53,83%` (`p_holm = 0,000268`). Ngược lại, trong Solo Queue Rank, hệ thống ghép trận (Matchmaking) của Riot biết phe Xanh có lợi thế góc nhìn nên **chủ động xếp đội có MMR trung bình nhỉnh hơn sang phe Đỏ** để cân bằng; trong mẫu `1.009` ván KR/VN2 của em, sự bù trừ này nghiêng mạnh về phe Đỏ (`54,51%`, `p_holm = 0,0376`).

**Câu 5: Kiểm định 3 cho thấy ăn cả Sâu và Rồng thắng `75,27%` — vậy có thể kết luận cứ ép giao tranh ăn Sâu và Rồng là tăng tỷ lệ thắng không?**
> **Trả lời:** Dạ không được suy ra nhân quả tuyệt đối ạ. Đây là **tương quan quan sát**: những đội đang mạnh hơn và dẫn vàng ở đầu trận vốn đã dễ kiểm soát đồng thời cả hai hang mục tiêu hơn. Em ghi rõ giới hạn này trong báo cáo để tránh nhầm tương quan với nhân quả; đồng thời với Pro Play, vì nguồn không có timeline mục tiêu đúng phút 10 nên em báo cáo trung thực là `unavailable` chứ không suy diễn.

---

### Nhóm C — Học máy (Chương 4)

**Câu 6: Mô hình dự đoán từ đội hình phút 0 chỉ đạt Accuracy `55,17%`, thấp hơn cả mức nền `56,50%` — như vậy phần Học máy có bị coi là thất bại không?**
> **Trả lời:** Dạ không ạ, trái lại đây là một kết quả thực nghiệm rất trung thực và có ý nghĩa. Em đã kiểm chứng chặt chẽ không rò rỉ dữ liệu và cho thấy rõ: ở môi trường chuyên nghiệp, chỉ riêng đội hình lúc phút 0 chưa đủ để dự báo kết quả thắng thua (`AUC = 0,5628`), khác hẳn khi có dữ liệu kinh tế phút 10 (`AUC = 0,7413`, đạt `67,61%` với `SVM Linear`). Kết quả này cũng củng cố việc nhánh Gợi ý Cấm/Chọn của em được thiết kế đúng mục tiêu là **gợi ý chọn/cấm tướng theo ngữ cảnh** chứ không phải công cụ đoán thắng thua.

**Câu 7: Tại sao `SVM Linear` (`67,61%`) và `Bagging` (`0,7413`) lại ngang ngửa thậm chí nhỉnh hơn `XGBoost CUDA` (`67,18%`, `0,7413`)?**
> **Trả lời:** Dạ câu trả lời nằm ngay trên biểu đồ 3D Scatter (Hình 8): ba đặc trưng chi phối mạnh nhất lúc phút 10 (`golddiffat10`, `xpdiffat10`, `csdiffat10`) phân tách hai lớp Thắng/Thua gần như một **siêu phẳng tuyến tính** khá mượt. Trên dữ liệu ít chiều và tuyến tính mạnh, `SVM Linear` và `Bagging` khái quát hóa rất tốt mà không bị quá khớp vào nhiễu, còn các mô hình phức tạp hơn khó tạo thêm biên độ vượt trội. Ngoài ra, `Naive Bayes` bị Log-Loss rất cao (`0,9393`) chính là minh chứng sống cho việc 3 biến vàng–kinh nghiệm–lính tương quan rất chặt nên vi phạm giả định độc lập của Naive Bayes.

**Câu 8: Trong bài toán Hồi quy thời lượng trận đấu, tại sao $R^2$ chỉ đạt `4,63%`?**
> **Trả lời:** Dạ vì mô hình chỉ được phép nhìn thông số tại **phút thứ 10** để đoán thời điểm kết thúc trận (trung bình `32,4` phút). Trong 20+ phút còn lại, thời lượng phụ thuộc cực lớn vào các biến cố ngẫu nhiên chưa xảy ra như giao tranh Baron, Rồng Ngàn Tuổi hay sai lầm bắt lẻ. Dù $R^2$ thấp theo đúng bản chất bài toán, thí nghiệm Hồi quy vẫn minh họa rất đẹp hai nguyên lý cốt lõi của Chương 4: `Multiple Linear` vượt baseline trung bình, `Polynomial degree=2` bộc lộ rõ **overfitting** (`Train R²` tăng lên `0,0585` nhưng `Test R²` tụt xuống `0,0343`), và điều chuẩn **`Lasso (L1)`** loại bỏ bớt số hạng bậc hai nhiễu để kéo `Test R²` hồi phục về `0,0383`.

---

### Nhóm D — Hệ thống Gợi ý (Chương 6) & Pro Draft

**Câu 9: Tại sao ở Chương 6 `Popularity baseline` lại có `Recall@10 = 74,92%` cao hơn cả `Hybrid (71,20%)`?**
> **Trả lời:** Dạ đây là hiện tượng kinh điển trong đánh giá Hệ thống Gợi ý (Popularity Bias). Trong meta Esports, một nhóm nhỏ tướng cực hot chiếm tỷ lệ chọn rất lớn nên gợi ý theo độ phổ biến sẽ dễ "trúng" về mặt tổng lượt (Micro). Tuy nhiên, khi nhìn sang **Macro Recall@10 (trung bình đều theo từng vị tướng)** và **MRR@10 (thứ hạng của tướng đúng)**, bản chất lộ rõ ngay: `Popularity` chỉ đạt Macro `44,20%` vì bỏ rơi toàn bộ các tướng tầm trung/tướng tủ, trong khi **`Item-Item CF` đạt `49,83%`** và **`Hybrid (60% II-CF + 40% CB)` đạt MRR@10 cao nhất toàn bảng (`0,2607`)** — tức đưa đúng tướng lên đầu danh sách tốt hơn và cá nhân hóa công bằng hơn rất nhiều.

**Câu 10: Em đã thực sự đưa Collaborative Filtering vào web Pro Draft chưa hay chỉ chạy kịch bản thử nghiệm riêng?**
> **Trả lời:** Dạ em đã **tích hợp trực tiếp vào Web Pro Draft đang chạy** rồi ạ (`DraftAdvisor::content_scores`, phiên bản `hybrid_cb_item_cf_v1`, tỷ trọng `60% Item-Item CF + 40% Content-Based`). Khi benchmark trên `129` ván ALL 2026 trước khi chốt, việc thay Content-Based thuần bằng Hybrid CB+CF giúp tăng đồng loạt R@5 (`56,55% → 56,63%`), **Macro Top 5 (`38,92% → 39,09%`)**, **Pha 2 (`54,72% → 55,15%`)**, và mạnh nhất là **ghép cặp Bot/Sup (`70,29% → 71,55%`)**. Trên giao diện web ở bảng *Hiểu lựa chọn*, thầy sẽ thấy rõ nhãn **`Tương đồng & Lọc cộng tác (CB+CF)`**.

**Câu 11: Con số điểm gợi ý trên web (ví dụ `23,14` hay `13,76`) có phải là xác suất thắng không? Làm sao người dùng tin được?**
> **Trả lời:** Dạ tuyệt đối **không phải xác suất thắng** ạ. Đó là **điểm ưu tiên tổng hợp có thứ hạng** từ 9 tín hiệu lịch sử đã chuẩn hóa. Để người dùng không bao giờ hiểu nhầm hay bị "hộp đen", mỗi thẻ gợi ý đều tách bạch: điểm nền, điểm sau khi xét đội hình và lượt sau dự kiến, số ván đối đầu thực tế, khoảng tin cậy **Wilson 95%**, **GD15**, và gắn nhãn **`Ít mẫu`** đỏ/vàng mỗi khi $n < 5$.

**Câu 12: Làm sao em chắc chắn mình không "hardcode" sửa riêng cho mấy cặp như T1/Gen.G hay Kai'Sa/Zeri để lấy điểm đẹp?**
> **Trả lời:** Dạ toàn bộ mã nguồn của em tuân thủ kỷ luật **Zero-Hardcode**: không có bất kỳ câu lệnh `if champion == ...` hay bảng trọng số riêng theo tên tướng nào trong `draft_advisor.py`, `pick_continuation.py` hay `ban_planner.py`. Mọi trường hợp phát hiện khi kiểm thử (như `Kai'Sa/MF/Corki`, `Ashe/Seraphine`, `Zeri/Yuumi`) chỉ đóng vai trò ca tái hiện để tìm lỗi công thức gốc (như thiếu `archive_decay = 0,75`, lỗi mẫu số `row_anchor_weight`, hay vực rơi `0,00`), sau đó quy tắc mới được kiểm chứng lại trên toàn bộ **129 ván / 1.229 lượt / 111 tướng** (báo cả Micro lẫn Macro đều theo tướng) và khóa bằng **`88/88` bài test tự động**.

**Câu 13: Nếu ngày mai giải đấu đột nhiên xuất hiện một bài dị hoàn toàn mới như Camille Hỗ trợ hay Mel Đường dưới mới đánh 1–3 trận thì hệ thống có học kịp không?**
> **Trả lời:** Dạ hệ thống không cần retrain mô hình — chỉ cần nạp trận mới vào SQLite thì ngay từ trận thứ `1` (`candidate_min_games = 1`) tướng/cặp đó đã bắt đầu được ghi nhận. Tuy nhiên em thừa nhận thẳng thắn là ở giai đoạn `1–3` trận đầu, một mô hình thuần thống kê không thể phân biệt chắc giữa meta mới sắp bùng nổ với một bài thử nghiệm lẻ tẻ rồi biến mất. Số liệu Worlds 2026 cho thấy `95,9%` Bot và `95,0%` Sup vẫn là tướng chuẩn (chỉ `2,64%` lệch vai trò), nên em giữ ngưỡng thận trọng `min_games = 5` để bảo vệ ~95% lượt draft chính, đồng thời hỗ trợ **Human-in-the-loop** qua nút **`+ Mục tiêu`** và **Chọn tay** để HLV chủ động đẩy bài dị lên ưu tiên ngay lập tức.

**Câu 14: Hệ thống làm sao chống rò rỉ dữ liệu khi đánh giá trên 129 ván ALL 2026?**
> **Trả lời:** Dạ với mỗi ván trong 129 ván đánh giá, `DraftMetaSnapshot` chỉ nạp duy nhất các trận đã kết thúc **trước thời điểm diễn ra ván đó** (`date < cutoff`). Ngay cả Utility Matrix của Item-Item CF và hồ sơ cấm của từng đội tuyển cũng được xây lại nghiêm ngặt trên đúng phần lịch sử trước mốc đó (và loại đối thủ hiện tại ra khỏi hồ sơ cấm riêng). Vai trò cuối trận của ván đang test tuyệt đối không được đưa vào đầu vào suy luận, chỉ dùng ở bước chấm điểm sau cùng.

**Câu 15: Nếu có thêm 3 tháng phát triển nữa, em sẽ làm gì đầu tiên?**
> **Trả lời:** Dạ em sẽ ưu tiên hai hướng tác động thực tế cao nhất: (1) kết nối tín hiệu **tốc độ tăng trưởng lượt chọn/cấm trên patch mới từ kho Rank Cao thủ/Thách đấu** kết hợp cửa sổ ngắn `7` ngày để giải quyết bài toán độ trễ Cold-Start khi meta vừa đổi; và (2) mã hóa thêm dữ liệu **Patch Notes (buff/nerf)** làm đặc trưng đầu vào để hệ thống nhận diện sớm sự trỗi dậy của tướng ngay từ trận thứ 0 của phiên bản mới.

**Câu 16: Gợi ý Ban/Pick của em có tính tỷ lệ thắng đối đầu hay chỉ số vàng đi đường (`GD15`) vào công thức điểm không?**
> **Trả lời:** Dạ **CÓ dùng tỷ lệ thắng đối đầu (`matchup`, trọng số `0,5`)**, tỷ lệ thắng nền (`Wilson 95%`, `0,25`) và tỷ lệ thắng đi cùng đồng đội (`synergy`, `0,25`) — tất cả đều có làm trơn `n / (n + 10)` khi `n ≥ 5` để tránh 1–2 trận thắng `100%` làm lệch xếp hạng. Tuy nhiên em **KHÔNG cộng trực tiếp chỉ số vàng đi đường `GD10/GD15` vào điểm Ban/Pick**, vì nhiều tướng mạnh cuối trận (`Smolder`, `Zeri`, `Aphelios`) cố tình chịu thua vàng đầu trận rồi thắng giao tranh sau phút 25; cộng `GD15` sẽ gây thiên lệch về tướng đè đường sớm. Thay vào đó, `GD15` được **hiển thị minh bạch trên giao diện** để người dùng tự đối chiếu cạnh tỷ lệ thắng cả trận. Riêng 5 chỉ số lối chơi (`DPM, CSPM, WPM, dmg-taken, earned-gold-share`) tham gia gián tiếp qua nhánh Content-Based (`40%` của cột `content`) để đo độ giống phong cách tuyển thủ.
