# SỔ TAY GIẢI NGỐ KIẾN THỨC LẠ & CHỐNG BỊ HỎI XOÁY KHI BẢO VỆ

> **Mục đích:** Giúp bạn **hiểu tận gốc bằng tiếng Việt đời thường** mọi thuật ngữ chuyên môn có mặt trong [BAO_CAO_DO_AN_CUOI_KY.docx](file:///d:/Chivinh/2026_MonHoc/Nhập%20môn%20khoa%20học%20dữ%20liệu/Project/docs/BAO_CAO_DO_AN_CUOI_KY.docx) và trên Web App — không cần xóa kiến thức hay trong báo cáo, mà **biến chúng thành vũ khí của chính mình**.
>
> **Cách học nhanh trong 1 ngày:**
> - **File nộp báo cáo chính thức:** [BAO_CAO_DO_AN_CUOI_KY.docx](file:///d:/Chivinh/2026_MonHoc/Nhập%20môn%20khoa%20học%20dữ%20liệu/Project/docs/BAO_CAO_DO_AN_CUOI_KY.docx) (điền Tên/MSSV ở bìa).
> - **Bộ 3 file học để đi bảo vệ:** (1) [BAO_CAO_DO_AN_CUOI_KY.md](file:///d:/Chivinh/2026_MonHoc/Nhập%20môn%20khoa%20học%20dữ%20liệu/Project/docs/BAO_CAO_DO_AN_CUOI_KY.md) → (2) File Sổ tay này → (3) [SLIDE_THUYET_TRINH_VA_QA_1_NGUOI.md](file:///d:/Chivinh/2026_MonHoc/Nhập%20môn%20khoa%20học%20dữ%20liệu/Project/docs/SLIDE_THUYET_TRINH_VA_QA_1_NGUOI.md).
> - Đọc mỗi mục bên dưới theo đúng 3 nhịp: **(1) Hiểu trong 1 câu đời thường** → **(2) Dùng ở đâu & con số thật** → **(3) Nếu thầy hỏi xoáy thì trả lời sao (15–20 giây)**.

---

## TÓM TẮT 12 CON SỐ SỐNG CÒN CẦN THUỘC LÒNG TRƯỚC KHI VÀO PHÒNG

1. **Dữ liệu sạch:** `3.000` ván Pro chuẩn hóa 6 giải lớn (`2.431` đủ phút 10, bỏ không điền `0` vào `569` ván thiếu) + **kho lưu trữ lịch sử `103.164` ván Pro (`2014–2026`, `2.485` đội, `284` patch)**, `1.009` ván Rank phút 10 (giữ `525` vàng âm), **`4.455` ván kèo Rank (`44.550` lượt đối đầu trên 4 máy chủ `KR, NA1, EUW1, VN2`, `2.448` cặp `≥ 5` ván = `61,74%`)**, `173` tướng, `76` đội chính.
2. **Chương 2 (Chuẩn bị dữ liệu):** Lấy mẫu phân tầng giảm sai lệch **18 lần** (`0,0430 → 0,0024`); điền khuyết **MICE tốt nhất (`322,9` vàng)** vs kNN (`458,8`), Mean (`932,4`).
3. **Kiểm định 1 (Lợi thế Phe Xanh):** Pro **`53,83%`** (`p = 0,00027`) **trái ngược hoàn toàn** với Rank **`45,49%`** (`p = 0,0376`).
4. **Kiểm định 2 (Snowball `≥ +1.000` vàng):** Tỷ lệ thắng hòa (`Pro 77,08%` vs `Rank 80,37%`, `p = 0,115`), nhưng Pro kéo dài hơn **`+6,6` phút** (`31,5` vs `25,0` phút).
5. **Kiểm định 3 (Mục tiêu Rank `1.009` ván):** Không ăn gì `32,61%` → Ăn cả Sâu Hư Không & Rồng 1 tăng lên **`75,27%`**.
6. **Học máy Phút 0 vs Phút 10:** Phút 0 chỉ đạt **`55,17%`** (thấp hơn nền `56,50%`, AUC `0,5628`); Phút 10 đạt **`67,61%`** (`SVM Linear`, Log-Loss `0,5995`, `Bagging/XGBoost` AUC **`0,7413`**).
7. **Bẫy Naive Bayes:** `Log-Loss` vọt lên **`0,9393`** do Vàng–Kinh nghiệm–Lính tương quan mạnh, vi phạm giả định độc lập.
8. **Bias–Variance & Hồi quy & K-Means:** Cây quyết định tối ưu ở **`depth = 4`**; Hồi quy thời lượng `RMSE = 5,18` phút (`R² = 0,0463`, Lasso L1 sửa Overfitting của Đa thức bậc 2); `K-Means (k=4) + PCA` giữ **`66,68%`** phương sai trên `6.000` đội hình.
9. **Chương 6 (299 ván / 2.990 truy vấn):** Mô hình Lai **Hybrid (`60% Item-Item CF + 40% CB`)** đạt **#1 `MRR@10 = 0,2607`**, `Macro Recall = 49,30%` vượt `Popularity` (`44,20%`) `+5,1%`.
10. **4 vòng cải tiến Pro Draft (`129` ván 2026 / `1.229` lượt):** `Top-5` tăng **`54,60% → 56,63%`**, `Ghép cặp Đường dưới` tăng **`66,95% → 71,55%`**, `Trung bình đều theo tướng` tăng **`37,99% → 39,09%`**.
11. **Phân tích sau Cấm/Chọn:** Hồi quy Logistic học trực tiếp trên `2.800` ván Pro (không gán tay, không `clip`), tổng ưu thế sớm/late hai đội chuẩn hóa đúng `100%`, cửa sổ lịch sử linh hoạt `60 / 120 / 180` ngày (`128 / 594 / 923` ván).
12. **Giới hạn Cold-Start CKTG 2026 (`110` ván):** `95,9%` Bot chuẩn, `95,0%` Hỗ trợ chuẩn, chỉ `2,64%` (`29/1.100`) lựa chọn lệch vai trò → dùng `Human-in-the-loop` (`+ Mục tiêu` / Chọn tay) bù cho giai đoạn `1–3` ván đầu.

---

## PHẦN 1 — THỐNG KÊ & XỬ LÝ MẪU NHỎ (CHƯƠNG 1)

### 1. `p-value` và mức ý nghĩa $\alpha = 0,05$
- **Hiểu đời thường:** `p-value` là *xác suất chuyện mình thấy chỉ là ăn may ngẫu nhiên*. `p` càng nhỏ thì khả năng ăn may càng thấp. Lấy mốc `0,05` (5%) nghĩa là: nếu khả năng ăn may dưới 5%, ta đủ tin để kết luận sự chênh lệch là **có thật**.
- **Trong đồ án:** Phe Xanh Đấu giải thắng `53,83%` có `p = 0,00027` (cơ hội ăn may chỉ 0,027% → chắc chắn có lợi thế). Ngược lại, tỷ lệ thắng khi dẫn `≥ 1.000` vàng giữa Pro (`77,08%`) và Rank (`80,37%`) có `p = 0,115 > 0,05` → chưa đủ bằng chứng nói hai bên khác nhau.
- **Thầy hỏi xoáy:** *"Tại sao Rank `80,37%` cao hơn Pro `77,08%` tận 3% mà em lại kết luận không khác biệt?"*
  - **Đáp:** *"Thưa thầy, chênh `3,3%` trên cỡ mẫu khoảng 650–950 ván vẫn nằm trong biên dao động ngẫu nhiên (`p = 0,115 > 0,05`). Điểm khác biệt thật sự nằm ở **thời lượng trận**: Pro kéo dài hơn tận `+6,6` phút với `p = 1,21 × 10⁻⁸⁶`."*

### 2. Hiệu chỉnh đa kiểm định `Holm-Bonferroni` *(rất hay bị hỏi!)*
- **Hiểu đời thường:** Nếu bạn tung đồng xu thử 1 lần mà ra mặt ngửa liên tiếp thì đáng tin, nhưng nếu bạn thử **cùng lúc 10 giải đấu** rồi chọn giải đẹp nhất để khoe thì rất dễ "trúng ảo" do thử nhiều lần. `Holm-Bonferroni` là bộ lọc **siết chặt ngưỡng `p`** lại theo thứ tự từ bé đến lớn khi chạy nhiều kiểm định cùng lúc, để tránh báo động giả.
- **Trong đồ án:** Kiểm định 1 chạy đồng thời trên nhiều giải (`LCP, LCK, MSI...`) và 2 cụm máy chủ (`KR, VN2`), nên em dùng `Holm-Bonferroni` để `p` sau hiệu chỉnh mới là kết luận cuối cùng.
- **Thầy hỏi xoáy:** *"Khác gì Bonferroni thường?"*
  - **Đáp:** *"Bonferroni thường chia đều $\alpha / m$ cho mọi kiểm định nên hơi quá gắt (dễ bỏ sót phát hiện thật). Holm-Bonferroni xếp các `p` từ nhỏ đến lớn rồi nhân bậc thang (`m, m-1, ...`), vừa kiểm soát sai lầm loại I (báo động giả) vừa ít mất lực kiểm định hơn ạ."*

### 3. `Z-test` (kiểm định tỷ lệ) vs `Welch's t-test` (kiểm định trung bình)
- **Hiểu đời thường:**
  - `Z-test` dùng cho biến **đúng/sai (0/1)** như *Thắng hay Thua* (so tỷ lệ `%`).
  - `Welch's t-test` dùng cho biến **số đo liên tục** như *thời lượng trận đấu (phút)* khi so 2 nhóm có **độ phân tán (phương sai) và cỡ mẫu khác nhau**.
- **Trong đồ án:** So tỷ lệ thắng Phe Xanh (`53,83%` vs `50%`) và tỷ lệ thắng snowball (`77,08%` vs `80,37%`) dùng `Z-test`; so thời lượng trận Pro (`31,5` phút) vs Rank (`25,0` phút) dùng `Welch's t-test`.
- **Thầy hỏi xoáy:** *"Tại sao dùng Welch's t-test mà không dùng Student's t-test?"*
  - **Đáp:** *"Vì Student's t-test giả định phương sai hai nhóm bằng nhau, trong khi thời lượng trận Rank và Pro có độ phân tán khác nhau (Rank có đầu hàng sớm nên phân bố lệch và rộng hơn). Welch's t-test không đòi giả định đó nên an toàn hơn ạ."*

### 4. Độ lệch (`Skewness`) & Định lý Giới hạn Trung tâm (`CLT`)
- **Hiểu đời thường:**
  - **Skewness:** Đo xem biểu đồ có bị "kéo đuôi" sang trái hay phải không (`0` là đối xứng, dương là lệch phải). Thời lượng trận có vài trận kéo dài 50–55 phút nên bị lệch phải (`+0,81`).
  - **CLT:** Dù dữ liệu gốc có méo/lệch cỡ nào, chỉ cần bạn lặp lại việc bốc mẫu cỡ đủ lớn (`n = 30`) rồi lấy **trung bình của từng mẫu**, thì các con số trung bình đó sẽ xếp thành hình chuông chuẩn đối xứng.
- **Trong đồ án:** Lấy mẫu lặp `1.000` lần (`n = 30`) trên `2.431` ván Pro → độ lệch rơi từ `+0,81` xuống `+0,05`, sai số chuẩn thực nghiệm `0,96` phút khớp sát lý thuyết `0,95` phút.
- **Thầy hỏi xoáy:** *"Kiểm chứng CLT để làm gì, có thừa không?"*
  - **Đáp:** *"Không thừa ạ: nó là cơ sở toán học để yên tâm áp dụng các kiểm định dựa trên phân phối chuẩn (như Z-test, Welch t-test, khoảng tin cậy) ở Bước 3 dù biến thời lượng gốc bị lệch phải."*

### 5. Khoảng tin cậy `Wilson 95%` (vì sao không dùng tỷ lệ thắng thô?)
- **Hiểu đời thường:** Thắng `1/1` ván thì tỷ lệ thắng thô là `100%`, còn thắng `75/100` ván là `75%`. Bạn tin cái nào hơn? Chắc chắn là `75/100`! Khoảng tin cậy `Wilson 95%` tự động cho khoảng rất rộng (và cận dưới rất thấp) khi số trận ít, và thu hẹp lại khi số trận nhiều — đồng thời **không bao giờ bị vọt ra ngoài `[0%, 100%]`** như công thức cộng trừ chuẩn thông thường khi tỷ lệ gần `0%` hoặc `100%`.
- **Trong đồ án:** Dùng để vẽ thanh sai số ở Bước 3, hiển thị trên trang Tra cứu Xếp hạng, và dùng cận dưới Wilson trong chấm điểm Ban/Pick.
- **Thầy hỏi xoáy:** *"Sao không dùng công thức Wald ($p \pm 1,96 \sqrt{p(1-p)/n}$) cho gọn?"*
  - **Đáp:** *"Công thức Wald bị hỏng khi cỡ mẫu nhỏ hoặc tỷ lệ thắng chạm `0%` / `100%` (ra sai số bằng 0 hoặc vượt quá `100%`). Khoảng Wilson giữ luôn kết quả nằm gọn trong `[0, 1]` và phản ánh đúng độ bất định của mẫu nhỏ ạ."*

### 6. Làm trơn `Empirical-Bayes` (`n / (n + 10)` và `(thắng + 5) / (tổng + 10)`) *(cực hay bị hỏi!)*
- **Hiểu đời thường:** Tưởng tượng trước khi xem dữ liệu một kèo đấu, bạn tạm bỏ sẵn **10 ván giả định hòa 50–50** (5 thắng, 5 thua) vào giỏ.
  - Nếu kèo mới có `1` ván thắng → `(1 + 5) / (1 + 10) = 54,5%` (kéo sát về `50%`, không bị ảo `100%`).
  - Nếu kèo có `100` ván thắng `65` → `(65 + 5) / (100 + 10) = 63,6%` (gần như giữ nguyên dữ liệu thật `65%`).
  - Hệ số co `n / (n + 10)` cũng cùng ý nghĩa: `n = 1` chỉ nhận `9%` trọng số, `n = 10` nhận `50%`, `n = 90` nhận `90%`.
- **Trong đồ án:** Dùng để làm trơn tỷ lệ thắng kèo đối đầu/đồng đội trong Ban/Pick (chỉ kích hoạt từ `5` ván) và làm trơn đặc trưng kèo 1v1, tỷ lệ thắng tướng trong Phân tích sau Cấm/Chọn.
- **Thầy hỏi xoáy:** *"Con số `10` trong `n/(n+10)` là gì? Có phải em bịa đại không?"*
  - **Đáp:** *"Đó là siêu tham số sức mạnh niềm tin tiên nghiệm (prior strength — tương đương 10 ván nền 50/50). Nó là hằng số điều chuẩn toàn cục áp dụng đồng nhất cho cả `173` tướng để chống nhiễu mẫu nhỏ; mức `10` ván vừa đủ kéo các kèo `1–3` ván về gần `50%` mà vẫn để các kèo `20–50` ván phản ánh sát thực tế."*

---

## PHẦN 2 — CHUẨN BỊ DỮ LIỆU, GIẢM CHIỀU & CHỐNG RÒ RỈ (CHƯƠNG 2)

### 7. Lấy mẫu phân tầng (`Stratified Sampling`) & Sai lệch phân bố `TVD`
- **Hiểu đời thường:** Nếu một trường có 6 khoa mà bạn bốc ngẫu nhiên 10% sinh viên (`SRSWOR`), rất dễ có khoa bị bốc hụt, khoa bị bốc dư. **Lấy mẫu phân tầng** là chia riêng từng khoa (từng giải đấu) rồi bốc đúng 10% ở mỗi khoa. **TVD** (*Total Variation Distance*) đơn giản là tổng mức lệch tỷ lệ `%` giữa mẫu bốc ra với tập gốc (`0` là khớp tuyệt đối).
- **Trong đồ án:** Lặp `200` lần trên `3.000` ván: TVD giảm từ `0,0430` xuống `0,0024` (**nhỏ hơn 18 lần**). Nhờ đó tập kiểm thử `129` ván năm 2026 của hệ thống gợi ý được lấy phân tầng theo giải và phiên bản.
- **Thầy hỏi xoáy:** *"Nếu không lấy phân tầng thì tập test 129 ván bị sao?"*
  - **Đáp:** *"Nếu bốc ngẫu nhiên hoàn toàn, tập test dễ bị lệch sang các giải đánh nhiều (như LPL) và thiếu giải quốc tế hoặc các phiên bản gần cuối năm, khiến điểm đánh giá không đại diện cho toàn bộ mùa 2026 ạ."*

### 8. Điền khuyết `MICE` vs `kNN` vs `Mean / Median` *(bẫy hỏi xoáy kinh điển!)*
- **Hiểu đời thường:**
  - `Mean / Median`: Lấy trung bình/trung vị cả cột đắp vào ô thiếu → nhanh nhưng ngây thơ vì không thèm nhìn các cột khác.
  - `kNN`: Tìm `k` trận giống trận này nhất (theo các cột còn lại) rồi lấy trung bình của chúng.
  - `MICE` (*Multiple Imputation by Chained Equations*): Dùng chính các cột còn lại (như chênh kinh nghiệm, chênh lính) chạy **hồi quy lặp qua lại** để đoán ô vàng bị thiếu.
- **Trong đồ án:** Che thử `15%` (`1.100` ô) trên `2.431` ván đầy đủ: `MICE` sai số nhỏ nhất (`322,9` vàng) vs `kNN` (`458,8`), `Median` (`931,4`), `Mean` (`932,4`).
- **Thầy hỏi xoáy:** *"MICE tốt thế (`322,9` vàng), tại sao em không dùng MICE điền cho `569` ván Pro bị thiếu dữ liệu phút 10 luôn?"*
  - **Đáp (cực ăn điểm!):** *"Thưa thầy, MICE chỉ đoán chính xác khi vẫn còn 2 trong 3 cột liên quan (ví dụ thiếu vàng nhưng còn kinh nghiệm và lính). Nhưng `569` ván Pro bị khuyết đó là **trống đồng loạt cả 3 cột phút 10** (do nguồn giải không ghi nhận timeline), nên nếu điền MICE hay Mean thì cũng chỉ sinh ra con số giả quanh `0`. Em chọn cách trung thực: giữ đủ `3.000` ván cho Ban/Pick và tách đúng `2.431` ván có đo đạc thật cho bài toán phút 10 ạ."*

### 9. Chọn đặc trưng `Forward Selection` & `Backward Elimination`
- **Hiểu đời thường:**
  - `Forward` (Chọn tiến): Bắt đầu từ 0 biến, mỗi bước nhặt thêm 1 biến giúp mô hình tốt lên nhiều nhất, tới khi thêm nữa không khá hơn thì dừng.
  - `Backward` (Loại lùi): Ném tất cả biến vào trước, mỗi bước vứt đi 1 biến vô dụng nhất, tới khi vứt nữa bị tụt điểm thì dừng.
- **Trong đồ án:** Cả hai hướng đi ngược chiều nhau nhưng **đều chốt đúng 3 biến giống hệt nhau**: `chênh vàng, chênh kinh nghiệm, chênh lính phút 10`.

### 10. Rò rỉ dữ liệu (`Data Leakage`) & Mã hóa mở rộng theo thời gian (`Expanding Encoding`) *(CỰC HAY BỊ HỎI!)*
- **Hiểu đời thường:**
  - **Data Leakage** giống như *xem trước đề thi*: nếu bạn tính "tỷ lệ thắng của tướng Orianna trên cả năm 2026" rồi đem đi dự đoán một trận tháng 3/2026, là bạn đã lén dùng kết quả của tháng 4–11 (tương lai) để đoán tháng 3 → điểm test sẽ bị đẹp ảo!
  - **Expanding Encoding** là cách chống gian lận: khi tính đặc trưng cho trận ở ngày `T`, hệ thống **chỉ được phép cộng dồn các trận có ngày `< T`** (cửa sổ quá khứ phình to dần theo dòng thời gian).
- **Trong đồ án:** Áp dụng xuyên suốt cả Bước 4 (huấn luyện Học máy phút 0 & phút 10) lẫn Bước 5 (Hồi quy Logistic cho Phân tích sau Cấm/Chọn trên `2.800` ván và benchmark `129` ván).
- **Thầy hỏi xoáy:** *"Ngoài thời gian, đồ án em còn bẫy rò rỉ nào nữa không?"*
  - **Đáp:** *"Dạ còn 2 bẫy nữa ạ: (1) Rò rỉ theo mã trận — mỗi trận có 10 dòng tuyển thủ, nếu chia train/test theo dòng thì cùng 1 trận rơi vào cả 2 tập, nên em phải gom theo trận và dùng `GroupKFold`; (2) Rò rỉ đối thủ ở bước cấm — khi tính thói quen cấm của T1 gặp Gen.G, em loại bỏ các ván T1 gặp chính Gen.G khỏi phần thống kê riêng của đội."*

### 11. Chuẩn hóa `Min-Max / Z-Score` & Giảm chiều `PCA` (`66,68%` phương sai là gì?)
- **Hiểu đời thường:**
  - **Z-Score** (`(x − trung bình) / độ lệch chuẩn`): Đưa các đại lượng khác đơn vị (như Máu ~600, Giáp ~30, Tốc chạy ~335) về cùng thang đo quanh `0` để không có cột nào "đè bẹp" cột khác chỉ vì con số to hơn.
  - **PCA** (*Principal Component Analysis*): Giống như chụp ảnh một vật thể 5 chiều (5 chỉ số tướng) xuống một mặt phẳng 2D theo góc chiếu giữ được nhiều hình khối nhất. **`66,68%` phương sai giải thích** (`PC1 = 46,90% + PC2 = 19,78%`) nghĩa là chỉ cần 2 trục chiếu đó đã giữ lại được gần 2/3 tổng sự khác biệt của cả 5 chỉ số gốc.
- **Trong đồ án:** Dùng `Z-Score` + `PCA` để chiếu `6.000` đội hình (5 chỉ số gốc Data Dragon) lên mặt phẳng 2D vẽ cùng 4 cụm `K-Means` (Hình 15).

---

## PHẦN 3 — HỌC MÁY & ĐÁNH GIÁ MÔ HÌNH (CHƯƠNG 4 + POST-DRAFT)

### 12. `Accuracy` vs `ROC-AUC` vs `F1-Score`
- **Hiểu đời thường:**
  - **Accuracy:** Đoán đúng tổng cộng bao nhiêu `%` trận. Dễ bị đánh lừa nếu 1 bên thắng áp đảo (ví dụ Phe Xanh thắng `56,5%`, chỉ cần nhắm mắt đoán Xanh thắng suốt đã được `56,5%` Accuracy!).
  - **ROC-AUC** (`0,5` là tung đồng xu, `1,0` là hoàn hảo): Lấy ngẫu nhiên 1 trận Thắng và 1 trận Thua, xác suất mô hình chấm điểm trận Thắng **cao hơn** trận Thua là bao nhiêu. Không phụ thuộc ngưỡng cắt `0,5`.
  - **F1-Score:** Trung bình điều hòa giữa *độ chuẩn xác (Precision)* và *độ phủ (Recall)* của lớp dương.
- **Trong đồ án:** Mô hình Phút 0 chỉ đạt `Accuracy = 55,17%` (thấp hơn cả nhắm mắt đoán Xanh `56,50%`) và `ROC-AUC = 0,5628` (gần tung đồng xu). Còn mô hình Phút 10 nhảy lên `67,61%` và `ROC-AUC = 0,7413`.

### 13. `Log-Loss`, `Brier Score`, `Calibration` — và TẠI SAO `Naive Bayes` bị `Log-Loss = 0,9393`? *(CÂU HỎI 10 ĐIỂM!)*
- **Hiểu đời thường:**
  - **Log-Loss & Brier Score:** Phạt mô hình "chém gió quá tự tin". Nếu trận thật ra Thua mà bạn đoán `55% Thắng` thì phạt nhẹ, nhưng nếu bạn mạnh miệng đoán `99% Thắng` thì **Log-Loss phạt cực nặng**. (Càng nhỏ càng tốt; đoán bừa `50/50` luôn có `Log-Loss = 0,693` và `Brier = 0,25`.)
  - **Calibration (Hiệu chỉnh xác suất):** Trong số các trận mô hình bảo *"70% thắng"*, ngoài đời có đúng khoảng 70% trận thắng thật không? Đường Calibration càng bám sát đường chéo 45° thì xác suất càng trung thực.
- **Thầy hỏi xoáy:** *"Nhìn bảng 9 thuật toán, Naive Bayes có ROC-AUC `0,7348` đâu có tệ, sao Log-Loss của nó lại vọt lên `0,9393` (tệ hơn cả đoán bừa `0,693`)?"*
  - **Đáp (trả lời trúng tim đen!):** *"Thưa thầy, vì Naive Bayes giả định các đặc trưng **độc lập nhau hoàn toàn**, trong khi ở Hình 4 (Heatmap) ta thấy chênh lệch Vàng, Kinh nghiệm và Lính phút 10 tương quan rất chặt với nhau. Do đếm trùng thông tin 3 lần, Naive Bayes nhân xác suất thành quá cực đoan (toàn đẩy về sát `0%` hoặc `99%`). Thứ tự xếp hạng vẫn ổn nên AUC cao, nhưng mỗi lần đoán sai bị Log-Loss phạt rất nặng lên `0,9393` ạ!"*

### 14. `5-Fold GroupKFold CV` & `GridSearchCV`
- **Hiểu đời thường:**
  - **5-Fold CV:** Chia dữ liệu huấn luyện thành 5 phần, lần lượt lấy 4 phần để học và 1 phần để thi thử, xoay vòng 5 lần lấy trung bình → kết quả ổn định, không ăn may 1 lần chia.
  - Tại sao là **GroupKFold**? Vì `Group` khóa chặt các dòng thuộc cùng một `gameid` (mã trận) phải đi cùng nhau, không xé lẻ 1 trận sang cả 2 bên.
  - **GridSearchCV:** Thử tự động tất cả các tổ hợp siêu tham số (ví dụ `depth = 2, 3, 4, 5, 6`) bằng 5-Fold CV để chọn cấu hình tốt nhất trên tập huấn luyện, **tuyệt đối không chạm vào tập test**.

### 15. Đánh đổi `Bias–Variance` (`Underfitting` vs `Overfitting`)
- **Hiểu đời thường:**
  - **Bias cao (Underfitting — học vẹt chưa tới):** Cây quyết định nông quá (`depth = 1–2`), mô hình quá đơn giản nên học dở và thi cũng dở.
  - **Variance cao (Overfitting — học tủ thuộc lòng):** Cây sâu quá (`depth ≥ 8`), nhớ từng ván trong tập học nên điểm tập học vọt lên cao, nhưng gặp đề mới (tập test) lại tụt dốc.
  - Điểm vàng cân bằng trong đồ án là **`depth = 4`** (Hình 14).

### 16. Hồi quy Tuyến tính, Đa thức bậc 2, `Ridge (L2)`, `Lasso (L1)` & $R^2$ / `RMSE`
- **Hiểu đời thường:**
  - **RMSE** (`5,18` phút): Sai số trung bình thực tế theo đúng đơn vị gốc (phút).
  - **$R^2$** (`0,0463` tức `4,63%`): Mô hình giải thích được bao nhiêu `%` biến động của thời lượng trận đấu so với việc cứ đoán bằng trung bình `32,4` phút.
  - **Đa thức bậc 2** thêm các hạng tử bình phương và nhân chéo (`vàng²`, `vàng × kinh nghiệm`) → nhiều biến quá nên bị Overfitting ($R^2$ train `0,0585` mà test tụt còn `0,0343`).
  - **Ridge (L2)** phạt bình phương trọng số (thu nhỏ dần các biến yếu nhưng không về 0); **Lasso (L1)** phạt trị tuyệt đối (ép hẳn trọng số các biến nhiễu về đúng `0` để loại bỏ) → kéo $R^2$ test hồi phục lên `0,0383`.
- **Thầy hỏi xoáy:** *"$R^2$ có `0,0463` thấp vậy thì mô hình hồi quy vô dụng à?"*
  - **Đáp:** *"Thưa thầy, kết quả này hoàn toàn có ý nghĩa về mặt thực chứng ạ: nó chứng minh tại mốc phút 10, chỉ số kinh tế chỉ giải thích được chưa đầy `5%` thời lượng cả trận, vì 95% còn lại phụ thuộc vào các pha Baron, Rồng Ngàn Tuổi và giao tranh sau phút 20. Quan trọng là qua thí nghiệm này em kiểm chứng rõ hiện tượng Overfitting của Đa thức bậc 2 và tác dụng chọn lọc biến của Lasso L1."*

### 17. Tóm tắt 9 thuật toán phân loại — mỗi cái đúng 1 câu!
Nếu thầy chỉ bất kỳ tên nào trong bảng Bước 4, nhớ đúng 1 câu bản chất:
1. **Naive Bayes (`GaussianNB`):** Dùng định lý Bayes, giả định các cột độc lập và tuân theo phân phối chuẩn.
2. **Decision Tree (Entropy):** Chia dữ liệu bằng các câu hỏi rẽ nhánh *Nếu–Thì*, chọn câu hỏi làm giảm độ hỗn loạn (`Entropy`) nhiều nhất.
3. **SVM Linear:** Tìm một **mặt phẳng thẳng** chia 2 lớp Thắng/Thua sao cho lề an toàn (*margin*) rộng nhất → hợp hoàn hảo với đám mây 3D ở Hình 9 nên đạt #1 (`67,61%`, Log-Loss `0,5995`).
4. **SVM RBF:** Dùng hàm hạt nhân (*kernel*) uốn cong không gian để vẽ ranh giới cong phi tuyến.
5. **Bagging:** Tạo nhiều bản sao dữ liệu bằng cách bốc có hoàn lại (*bootstrap*), huấn luyện nhiều cây độc lập rồi **bỏ phiếu số đông** → giảm Variance (`ROC-AUC = 0,7413`).
6. **Random Forest:** Chính là Bagging + ở mỗi nút chia chỉ xét ngẫu nhiên một tập con cột để các cây bớt giống nhau.
7. **AdaBoost:** Huấn luyện các cây yếu **nối tiếp nhau**, cây sau tập trung tăng trọng số vào những trận cây trước đoán sai.
8. **Gradient Boosting / XGBoost:** Cũng nối tiếp, nhưng mỗi cây mới được huấn luyện để đoán đúng **phần sai số (gradient)** còn sót lại của tổng các cây trước; `XGBoost` tối ưu thêm điều chuẩn và chạy song song rất nhanh.
9. **Stacking:** Cho 3 mô hình khác họ (`Naive Bayes + SVM + Random Forest`) cùng đoán, rồi dùng một mô hình cấp 2 (`Logistic Regression`) học cách phối hợp câu trả lời của cả 3.

### 18. Hồi quy Logistic (`Logistic Regression`) trong khung Phân tích sau Cấm/Chọn
- **Hiểu đời thường:** Dù có chữ "Hồi quy" nhưng thực chất là **mô hình phân loại ra xác suất `0%–100%`**: nó nhân từng đặc trưng với trọng số học được từ dữ liệu, cộng lại thành điểm *log-odds*, rồi đưa qua đường cong chữ S (**Sigmoid**) để ra xác suất thắng mượt mà, không cần tự tay cắt ngưỡng hay gán trọng số thủ công.
- **Trong đồ án:** Huấn luyện trên `2.800` ván Đấu giải theo thời gian (chống rò rỉ), học ra từ dữ liệu:
  - Hệ số gốc (`intercept = +0,1868`, tức nền `54,66%` nghiêng Phe Xanh — khớp tự nhiên với Kiểm định 1!).
  - 3 trọng số đều dương: `kèo 1v1 (+0,6154)`, `WR gần đây 10 tướng (+0,9467)`, `phối hợp cặp Mid–Rừng & Bot–Hỗ trợ (+0,5756)`.
- **Thầy hỏi xoáy:** *"Bước 4 em vừa bảo dự đoán thắng thua phút 0 chỉ được `55,17%`, sao lên Web sau Ban/Pick vẫn hiện tỷ lệ thắng?"*
  - **Đáp:** *"Thưa thầy, trên Web em tách rất rõ 2 thứ: (1) Phần gợi ý Ban/Pick vẫn **không** dùng dự đoán thắng thua để chọn tướng; (2) Sau khi chốt xong cả 10 tướng, người xem cần một **chỉ báo tham khảo nhanh theo đúng cửa sổ meta đang chọn (`60/120/180` ngày)** để biết đội nào đang có ưu thế trên giấy, kèm gợi ý nên đánh sớm hay câu late và 5 kèo đi đường. Em còn gắn luôn dòng chú thích đối chiếu với mô hình đóng băng `55,17%` ngay bên dưới để nhắc người dùng không quá tin tuyệt đối vào con số phút 0 ạ."*

### 19. Phân cụm không giám sát `K-Means` (`k = 4`)
- **Hiểu đời thường:** Không có nhãn đáp án sẵn. Máy tự thả `k = 4` tâm cụm vào không gian dữ liệu, gom các đội hình giống nhau về tâm gần nhất, cập nhật lại tâm, lặp đi lặp lại tới khi 4 nhóm ổn định.
- **Trong đồ án:** Gom `6.000` đội hình Pro bằng 5 chỉ số gốc chuẩn hóa của Riot (`Tầm đánh, Máu, Giáp, Sát thương, Tốc chạy`) thành 4 nhóm cấu trúc khách quan (ví dụ: *Đội hình cận chiến dày máu* vs *Đội hình tầm đánh xa cấu rỉa*), không chấm điểm cảm tính.

---

## PHẦN 4 — SQL & PANDAS NÂNG CAO (CHƯƠNG 5 & 5x)

### 20. `Self-JOIN` & `Intra-team JOIN`
- **Hiểu đời thường:** Ghép một bảng với **chính nó** (đặt 2 bí danh `p1` và `p2`).
  - Tìm **kèo 1v1 đối đầu:** `p1.gameid = p2.gameid AND p1.position = p2.position AND p1.side = 'Blue' AND p2.side = 'Red'`.
  - Tìm **cặp Đường dưới cùng đội (`Intra-team JOIN`):** `p1.gameid = p2.gameid AND p1.side = p2.side AND p1.position = 'bot' AND p2.position = 'sup'`.
- **Trong đồ án:** Tìm ra kèo đường trên phổ biến nhất `Ambessa vs Rumble` (`80` ván) và cặp Đường dưới thắng cao nhất `Varus + Poppy` (`76,5%`, `13/17` ván).

### 21. `CTE`, `Subquery (Scalar / Correlated)`, `EXISTS / NOT EXISTS / EXCEPT`
- **Hiểu đời thường:**
  - **CTE (`WITH ... AS`):** Tạo một bảng tạm có tên rõ ràng ở đầu câu lệnh cho dễ đọc, thay vì viết lồng 3–4 tầng ngoặc rối mắt.
  - **Correlated Subquery (Truy vấn lồng tương quan):** Câu truy vấn con chạy đối chiếu theo từng dòng của câu cha (ví dụ: tìm `12` đội có tỷ lệ thắng cao hơn **trung bình của chính giải đấu mà đội đó thi đấu**).
  - **`EXISTS`:** Kiểm tra có tồn tại hay không (tìm `16` đội đánh cả giải quốc nội lẫn CKTG).
  - **`NOT EXISTS`:** Phủ định tồn tại (tìm `9` tướng được chọn `≥ 3` ván nhưng chưa từng bị cấm).
  - **`EXCEPT`:** Phép trừ tập hợp A − B (tìm `6` tướng chỉ xuất hiện ở CKTG mà vắng bóng ở LCK).

### 22. `Window Function` (`RANK() OVER (PARTITION BY ... ORDER BY ...)`)
- **Hiểu đời thường:** `GROUP BY` gom 100 dòng tuyển thủ thành 5 dòng (1 dòng/vị trí) làm mất tên từng người; còn **Window Function** chia cửa sổ theo từng vị trí (`PARTITION BY position`) rồi đánh số thứ hạng (`RANK()`) mà **vẫn giữ nguyên từng dòng tuyển thủ**.
- **Trong đồ án:** Xếp hạng tuyển thủ đi đường tốt nhất ở từng vị trí (`Peyz +382g`, `Xun +193g` phút 10).

### 23. Pandas `MultiIndex`, `pivot_table`, `groupby.transform` vs `groupby.filter`
- **Hiểu đời thường:**
  - `MultiIndex`: Bảng có chỉ mục 2 cấp (ví dụ `(Giải đấu, Vị trí)`).
  - `pivot_table`: Xoay bảng dọc thành bảng chéo 2 chiều (giống Pivot Table trong Excel).
  - `groupby.transform`: Tính giá trị theo nhóm rồi **gắn trả lại đúng số dòng ban đầu** (dùng để chuẩn hóa Z-Score tướng trong từng vị trí).
  - `groupby.filter`: Giữ hoặc bỏ **cả một nhóm** dựa trên điều kiện (ví dụ chỉ giữ những vị trí/tướng có ít nhất `5` ván).

---

## PHẦN 5 — HỆ THỐNG GỢI Ý & THIẾT KẾ WEB THỰC TẾ (CHƯƠNG 6)

### 24. Sở thích ngầm (`Implicit Preference`) với công thức $\log(1 + \text{số trận})$
- **Hiểu đời thường:** Trong Liên Minh không có chuyện tuyển thủ chấm sao "1 đến 5 sao" cho tướng (sở thích tường minh — *Explicit*), nên ta suy ra sở thích từ **số lần họ chọn tướng đó** (*Implicit*). Lấy `log(1 + picks)` để nén độ chênh: khác biệt giữa đánh `0` trận và `5` trận là rất lớn (biết chơi hay không), nhưng giữa `40` trận và `80` trận không có nghĩa là thích gấp đôi.

### 25. `Content-Based (Cosine)` vs `User-User CF` vs `Item-Item CF (Pearson)` vs `Hybrid (60/40)`
- **Hiểu đời thường (lấy ví dụ dễ nhớ ngay!):**
  - **Content-Based (Gợi ý theo nội dung):** Nhìn *tính cách của tướng* (5 chỉ số: sát thương, lính, cắm mắt, chống chịu, tỷ lệ vàng). Tuyển thủ hay đánh tướng sát thương cao, nhiều lính → gợi ý tướng khác có vector 5 chỉ số gần giống nhất (đo bằng **độ tương đồng Cosine** — góc giữa 2 mũi tên, càng gần `1` càng cùng hướng). *Ưu:* không sợ tuyển thủ mới; *Nhược:* không hiểu các cặp "tướng tủ" theo thói quen thi đấu (`Recall@10 = 49,36%`).
  - **User-User CF (Lọc cộng tác theo tuyển thủ):** *"Faker và Chovy có bể tướng giống nhau; Chovy đánh Aurora rất nhiều mà Faker chưa đánh → gợi ý Aurora cho Faker."*
  - **Item-Item CF (Lọc cộng tác theo tướng):** *"Những người hay chơi Orianna thì cũng rất hay chơi Azir/Viktor → ai chơi Orianna thì gợi ý Azir/Viktor."* (Đo tương quan giữa 2 tướng bằng **Pearson** — trừ đi trung bình mỗi người để tránh lệch giữa người đánh nhiều trận và ít trận). Ổn định hơn User-User vì số tướng ít đổi hơn phong độ tuyển thủ (`Macro Recall = 49,83%`).
  - **Hybrid (`60% Item-Item CF + 40% Content-Based`):** Kết hợp cả hai để vừa nắm bể tướng tinh tế (CF), vừa không bị "mù" khi gặp tuyển thủ mới (CB) → đạt **#1 `MRR@10 = 0,2607`**.

### 26. `Recall@K`, `Precision@K`, `MRR@K`, `Macro Recall@K` & `Masked RMSE` *(CÂU HỎI XOÁY KINH ĐIỂN!)*
- **Hiểu đời thường:**
  - **Recall@5 / @10 (Top-K Hit Rate):** Tướng mà tuyển thủ thực sự chọn có nằm trong danh sách 5 (hoặc 10) gợi ý của mình không?
  - **Precision@K:** Trong K gợi ý đưa ra, bao nhiêu phần trăm là trúng (vì mỗi lượt chỉ có 1 đáp án đúng nên `Precision@10 = Recall@10 / 10`).
  - **MRR@K (*Mean Reciprocal Rank*):** Không chỉ xem có trúng trong Top K không, mà khen nặng nếu **xếp đúng ở hạng 1** (`1/1 = 1,0` điểm), hạng 2 chỉ còn `1/2 = 0,5`, hạng 5 còn `1/5 = 0,2`. MRR cao nghĩa là **gợi ý đúng nằm sát đầu bảng**.
  - **Macro Recall@K (Trung bình đều theo tướng):** Tính tỷ lệ trúng riêng cho từng vị tướng rồi cộng chia đều — tướng hiếm `5` trận có tiếng nói ngang tướng hot `100` trận! Đây là thước đo chống **Popularity Bias** (bệnh lười cứ gợi ý mấy con hot nhất).
  - **Masked RMSE:** Giấu đi một số ô đã biết trong bảng tuyển thủ–tướng, bắt mô hình đoán lại giá trị `log(1 + picks)` rồi đo sai số căn bậc hai trung bình.
- **Thầy hỏi xoáy:** *"Ở Bảng Chương 6, Gợi ý theo độ phổ biến (`Popularity`) có Recall@10 tận `74,92%`, cao hơn cả Hybrid (`71,20%`), sao em không dùng luôn Popularity cho khỏe?"*
  - **Đáp (trả lời cực sắc!):** *"Thưa thầy, đây là hiện tượng **Popularity Bias** rất điển hình trong Hệ thống Gợi ý ạ. Nếu chỉ đoán 10 tướng hot nhất mùa cho mọi tuyển thủ, ta dễ ăn điểm ở các lượt chọn đại trà, nhưng lại bỏ quên hoàn toàn tướng tủ và các tướng tầm trung — thể hiện rõ ở **Macro Recall@10** của Popularity chỉ có `44,20%`, thua Hybrid (`49,30%`) tới `+5,1%`. Hơn nữa, **MRR@10** của Hybrid (`0,2607`) cao nhất, tức là đưa đúng tướng cần chọn lên đầu danh sách tốt hơn; và đặc biệt trong thể thức **Fearless BO5** sang Ván 4–5 khi 30–40 tướng hot bị khóa hết thì Popularity sẽ suy yếu rất nhanh ạ."*

### 27. Suy giảm theo thời gian (`Time Decay` — bán rã `21` ngày & hệ số năm `0,75`)
- **Hiểu đời thường:** Liên Minh cập nhật phiên bản 2 tuần một lần nên trận đánh tuần trước giá trị hơn trận 2 tháng trước. **Bán rã `21` ngày** nghĩa là cứ lùi lại `21` ngày thì trọng số của ván đấu giảm đi một nửa (`0,5`). Tương tự, với dữ liệu ghép cặp nhiều mùa, mỗi năm cũ hơn nhân thêm hệ số `0,75` để luôn ưu tiên meta gần nhất nhưng vẫn giữ ký ức dài hạn cho Ván 4–5 Fearless.

### 28. Nhìn trước 1 lượt chọn (`Lookahead: 70% lượt này + 30% lượt sau`)
- **Hiểu đời thường:** Giống chơi cờ vua, chọn 1 quân không chỉ xem nước hiện tại mà phải nhìn xem nước kế tiếp còn đối tác ăn ý hay không.
  - Ví dụ ở Ván 4–5 Fearless, nếu chọn `Jhin` nhưng các Hỗ trợ đi kèm tốt nhất (`Nautilus, Leona`) đã bị khóa hoặc cấm sạch, thì điểm cặp sẽ tụt xuống; ngược lại các cặp còn nguyên vẹn như `Zeri + Yuumi` hay `Aphelios + Thresh` được cộng `30%` điểm từ đối tác tốt nhất còn mở (có tính thêm số lượt đối thủ được cấm/chọn xen giữa để xem phương án dự phòng thứ 2–3).
- **Trong đồ án:** Giúp tỷ lệ trúng lượt ghép cặp Đường dưới nhảy từ `66,95%` lên `71,55%` trên `129` ván năm 2026.

### 29. `Cold-Start`, `Meta Drift` & `Human-in-the-loop`
- **Hiểu đời thường:**
  - **Cold-Start (Khởi đầu lạnh):** Khi một tướng mới ra mắt, tuyển thủ tân binh, hoặc lối chơi dị (ví dụ pháp sư đi Đường dưới) mới có `0–3` ván → hệ thống thống kê chưa đủ mẫu để tin cậy.
  - **Meta Drift (Trôi dạt meta):** Quy luật game thay đổi theo từng bản vá (patch) khiến mô hình học từ dữ liệu cũ (như mô hình phút 0 đóng băng) dần lạc hậu. Đó là lý do trên Web em thêm cửa sổ linh hoạt `60 / 120 / 180` ngày!
  - **Human-in-the-loop (Con người phối hợp cùng hệ thống):** AI là trợ lý chứ không thay thế HLV. Khi gặp bài dị `1–3` ván đầu, HLV dùng nút **`+ Mục tiêu`** hoặc **Chọn tay gán vị trí tự do** để đưa ngay ý đồ chiến thuật vào bàn draft.

### 30. Tương quan ≠ Nhân quả (`Correlation ≠ Causation`)
- **Hiểu đời thường:** Thấy các trận ăn cả Rồng 1 + 3 Sâu Hư Không thắng tới `75,27%` **không** có nghĩa là cứ liều mạng ăn Rồng/Sâu là tự động thắng 75%. Rất có thể vì **đội đó vốn đánh mạnh hơn từ đầu** nên vừa dễ ăn mục tiêu, vừa dễ thắng trận.
- **Lá chắn vàng:** Chủ động nói câu *"đây là mối liên hệ thống kê quan sát được, không khẳng định quan hệ nhân quả tuyệt đối"* ngay khi trình bày Kiểm định 3 và tỷ lệ thắng kèo sẽ ghi điểm tư duy khoa học cực cao với giảng viên!

---

## PHẦN 6 — CÂU HỎI THỰC TẾ VỀ DỮ LIỆU, LOGIC GỢI Ý & HIỆU NĂNG WEB

### 31. Tại sao trong dự án có tới 2 tập dữ liệu Rank (`1.009` ván và `4.455` ván)?
- **Hiểu đời thường:** Hai tập phục vụ hai câu hỏi có **cấu trúc cột khác nhau**, không trộn lẫn và không bỏ phí trận nào:
  - Tập **`1.009` ván** (`lol_live_data.db`, `KR: 459`, `VN2: 550`) lưu thông số **cấp cả trận ở phút 10** kèm *thời lượng trận, Sâu Hư Không, Rồng đầu tiên* → dùng cho **3 Kiểm định giả thuyết**.
  - Tập **`4.455` ván đóng băng (`44.550` lượt đối đầu)** (`ranked_evidence_report_20261212.db`, `KR: 1.294`, `NA1: 1.248`, `EUW1: 1.137`, `VN2: 776`) lưu chi tiết **kèo 1v1 từng đường** ở phút 10 và phút 15 (`2.448` cặp đạt `n ≥ 5`, độ phủ `61,74%`) → dùng cho **Trang Tra cứu Xếp hạng**, khung **"Hiểu lựa chọn"** và **Bảng 5 đường sau Cấm/Chọn**.
- **Thầy hỏi xoáy:** *"Dữ liệu Rank `4.455` ván có cộng vào điểm gợi ý Ban/Pick Đấu giải không?"*
  - **Đáp:** *"Dạ không ạ. Ở Bước 3 em đã chứng minh Đấu giải và Xếp hạng có quy luật trái chiều (Phe Xanh `53,83%` vs `45,49%`, thời lượng lệch `6,6` phút), nên dữ liệu Rank chỉ hiển thị song song để tham khảo kèo 1v1, tuyệt đối không làm méo điểm gợi ý Đấu giải."*

### 32. Làm sao kiểm chứng hệ thống không bị "hardcode" (gán cứng theo tên tướng)?
- **Hiểu đời thường:** Mọi công thức (từ trọng số thời gian `21` ngày, làm trơn `n/(n+10)`, nhìn trước 1 lượt `70/30` cho tới Hồi quy Logistic sau Ban/Pick) đều viết **tổng quát 100% cho cả `173` vị tướng**, không có dòng `if champion == ...` nào.
- **Ví dụ thực tế:** Khi `Karma` bị đối thủ lấy mất, hệ thống tự động gợi ý `Ezreal + Leona` không phải vì gán tay, mà vì trong dữ liệu Pro thật đây là cặp `#1` năm 2025 (`449` ván), `#3` năm 2026 (`239` ván, `56,1%` WR) và ở CKTG 2026 các đội hàng đầu như `Gen.G (Ruler + Duro)`, `BLG (Viper + ON)` đánh thắng tới `3/4` ván (`12/15` ván trong 180 ngày gần nhất).

### 33. Hệ thống tối ưu hiệu năng Web thế nào trên dữ liệu lớn (`13` năm CSV + `44.550` dòng Rank)?
- **Hiểu đời thường:** Có 3 kỹ thuật kỹ thuật phần mềm thuần túy giúp Web chạy mượt (`~0,2–0,6` giây/lượt) mà **không thay đổi bất kỳ điểm số hay bỏ bớt 1 vị tướng nào**:
  1. **Bộ đệm đĩa có kiểm tra phiên bản (`.season_pairs_cache.pkl`):** Đếm sẵn tần suất cặp tướng từ 13 file CSV (`2014–2026`, `~913 MB`) và tự tính lại nếu file CSV gốc thay đổi — đưa lượt chuyển từ Ban 6 → Pick 1 từ `~23 giây` xuống `~0,5 giây`.
  2. **Tra cứu theo chỉ mục (`groupby.indices`):** Thay vì cắt sẵn `13.442` bảng con cho toàn bộ `44.550` dòng Rank ngay lúc Pick 1 (`~5,2 giây`), hệ thống lập mục lục đủ `100%` `13.442` cặp (`~15 ms`) rồi chỉ rút đúng những cặp có tướng trên bàn ra tính.
  3. **Cache bảng tổng kết ván đã chốt xong:** Các lượt Ban/Pick ở Ván 2–5 **vẫn tính mới 100% theo luật Fearless**, chỉ lưu đệm bảng tổng kết 10 tướng của các ván cũ đã đấu xong để không tốn công tính lặp vô ích trên mỗi cú click.

### 34. Hạn chế thực tế của bộ gợi ý cấm 1 bước (`Ashe + Seraphine` ở Ván 5) & Hướng mở rộng
- **Hiểu đời thường:** Trong `60` ngày (`128` ván), `Ashe` phụ thuộc tới **`20/21` ván (`95,2%`)** vào `Seraphine` (nền `18,8%`, chỉ `3` lượt cấm), còn `Seraphine` có nền tới **`41,4%`** (`29` lượt cấm). Nếu cấm `Seraphine` ngay B1 thì `Ashe` rớt rất sâu (tiết kiệm được 1 lượt cấm). Nhưng bộ cấm hiện tại chỉ tối ưu từng lượt đơn lẻ (`làm yếu địch − tự hại bể tướng mình`), nên ở Ván 5 đôi khi chọn cấm `Ashe` ở B1 rồi vẫn cấm `Seraphine` ở B2.
- **Hướng phát triển (rất ghi điểm khi bảo vệ):** Bổ sung **nhìn trước chuỗi cấm đa lượt (`multi-ban lookahead`)** xét độ phụ thuộc bất đối xứng giữa 2 tướng trong cặp — để tự động ưu tiên cấm "tướng trụ cột" vô hiệu hóa cả cặp trong 1 lượt cấm duy nhất.

---

## 5 LUẬT VÀNG CHỐNG BỊ HỎI XOÁY KHI ĐỨNG TRƯỚC HỘI ĐỒNG

1. **Đừng bao giờ đoán mò hay bịa số:** Nếu quên con số lẻ sau dấu phẩy, nói tròn hợp lý kèm khung rõ ràng (*"khoảng hơn 56% trong Top 5 trên 129 ván kiểm chứng, chi tiết chính xác nằm ở Bảng Mục 5.3 trong báo cáo ạ"*).
2. **Dùng công thức 3 bước khi bị hỏi câu khó:**
   - *(1) Chốt thẳng câu trả lời Có/Không hoặc bản chất trong 1 câu.*
   - *(2) Đưa đúng 1 con số chứng minh từ đồ án.*
   - *(3) Nêu giới hạn trung thực hoặc hướng mở rộng.*
3. **Không bao giờ nhận vơ phần mở rộng thành bài học hay ngược lại:** Nhớ rõ Chương 1–6 là cái gì (`Z-test, MICE, 9 mô hình ML, SQL/Pandas, CB/CF/Hybrid`), còn mở rộng thực tế là cái gì (`Holm-Bonferroni, Wilson 95%, Empirical-Bayes, XGBoost GPU, Fearless Lookahead, Web 8 trang`).
4. **Phân tách rạch ròi 2 nhánh:** Nhánh Học máy Chương 4 thử đoán thắng/thua (phút 0 `55,17%` vs phút 10 `67,61%`); nhánh Gợi ý Chương 6 giải bài toán chọn/cấm tướng phù hợp (Top-5 `56,63%`). Khung Phân tích sau Cấm/Chọn chỉ chạy **sau khi chốt đủ 20 lượt** để hỗ trợ đọc lối đánh.
5. **Nếu thầy hỏi một công thức toán vi mô mà bạn không thuộc lòng từng ký hiệu:** Bình tĩnh trả lời đúng **ý nghĩa trực giác + vai trò của nó trong bài toán**, rồi nói: *"Công thức chi tiết em đã cài đặt chuẩn hóa trong mã nguồn và trình bày trong báo cáo; bản chất của nó trong bài toán này là..."* — giảng viên môn *Nhập môn KHDL* đánh giá **tư duy hiểu bản chất và biết khi nào dùng cái gì**, không đánh đố học thuộc công thức!
