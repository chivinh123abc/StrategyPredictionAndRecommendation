# Tổng hợp toàn bộ kiến thức các slide môn Nhập môn Khoa học Dữ liệu

- **Phạm vi:** Trích xuất đầy đủ **404 / 404 slide** từ toàn bộ 8 tệp PDF trong thư mục [docs/course_slides/](../course_slides/) (0 slide bị bỏ sót).

- **Cấu trúc:** Mỗi chương có **1 file .md chi tiết toàn bộ từng slide** (công thức LaTeX, bảng, sơ đồ, ví dụ số, mã nguồn Python/SQL); tài liệu này là **bản tổng hợp mục lục và toàn bộ kiến thức trọng tâm** của cả 8 chương để tra cứu nhanh và ôn thi/bảo vệ đồ án.


---

## Danh mục các chương (Mỗi chương 1 file Markdown chi tiết)

| Chương | Số slide | File ghi chú chi tiết | Slide gốc PDF | Nội dung chính |
|---|---:|---|---|---|
| **Chương 0: Thông tin môn học (Course Info)** | 5 | [chuong_0_thong_tin_mon_hoc.md](chuong_0_thong_tin_mon_hoc.md) | [PDF](../course_slides/Chapter%200_%20Course%20Info.pdf) | Liên hệ giảng viên, tín chỉ, tỷ trọng chấm điểm (80% đồ án), đề cương 6 chương, 3 giáo trình chuẩn. |
| **Chương 1: Kiến thức nền (Preliminaries)** | 44 | [chuong_1_kien_thuc_nen.md](chuong_1_kien_thuc_nen.md) | [PDF](../course_slides/Chapter%201_%20Preliminaries.pdf) | Quy trình KHDL, Đại số tuyến tính (Vector, Ma trận), Xác suất (Bayes, PDF/CDF, Phân phối chuẩn, CLT), Thống kê & Kiểm định giả thuyết. |
| **Chương 2: Chuẩn bị dữ liệu (Data Preparation)** | 54 | [chuong_2_chuan_bi_du_lieu.md](chuong_2_chuan_bi_du_lieu.md) | [PDF](../course_slides/Chapter%202_%20Data%20Preparation.pdf) | Thu thập (Web Crawler, Scraping, API), Làm sạch (Missing values, Imputation, Outlier/Error), Chuẩn hóa (Min-Max, Z-Score), Giảm dữ liệu (Sampling, Feature selection, PCA). |
| **Chương 3: Trực quan hóa dữ liệu (Data Visualization)** | 55 | [chuong_3_truc_quan_hoa_du_lieu.md](chuong_3_truc_quan_hoa_du_lieu.md) | [PDF](../course_slides/Chapter%203_%20Data%20Visualization.pdf) | Matplotlib/Seaborn: Line, Bar, Scatter, Box Plot, Errorbar/Fill-between, 2D KDE/Contour, Histogram & 1D KDE, Subplots, Text/Annotation, 3D Plotting & hướng dẫn chọn biểu đồ. |
| **Chương 4: Học máy (Machine Learning)** | 80 | [chuong_4_hoc_may.md](chuong_4_hoc_may.md) | [PDF](../course_slides/Chapter%204_%20Machine%20Learning.pdf) | Supervised/Unsupervised/Semi/RL, Holdout & Cross-Validation, Bias–Variance & Overfitting, GridSearchCV, Feature Engineering, Naive Bayes, Linear/Polynomial Regression + Ridge/Lasso, SVM + Kernel, Decision Trees (ID3/Entropy), Ensemble (Bagging, Random Forest, Stacking, Boosting), PCA & k-Means. |
| **Chương 5: Cơ sở dữ liệu và SQL (Databases and SQL)** | 46 | [chuong_5_co_so_du_lieu_va_sql.md](chuong_5_co_so_du_lieu_va_sql.md) | [PDF](../course_slides/Chapter%205_%20Databases%20and%20SQL.pdf) | CSDL, DBMS, DDL/DML, Lược đồ University DB, DELETE/INSERT/UPDATE, SELECT/WHERE/FROM/JOIN/ORDER BY, Aggregation & GROUP BY/HAVING, Nested/Correlated Subqueries, NoSQL (Document, Key-Value, Column, Graph). |
| **Chương 5x: Thao tác dữ liệu với Pandas (Data Manipulation)** | 70 | [chuong_5x_thao_tac_du_lieu_pandas.md](chuong_5x_thao_tac_du_lieu_pandas.md) | [PDF](../course_slides/Chapter%205x_%20Data%20Manipulation%20-%20Pandas.pdf) | Series & DataFrame, head/tail/describe/sort, Indexing & loc/iloc, MultiIndex, Ufuncs & Index Alignment, Missing Data (None/NaN, dropna/fillna/ffill/bfill), concat/merge/join, GroupBy (Split-Apply-Combine), pivot & pivot_table. |
| **Chương 6: Hệ thống gợi ý (Recommendation Systems)** | 50 | [chuong_6_he_thong_goi_y.md](chuong_6_he_thong_goi_y.md) | [PDF](../course_slides/Chapter%206_%20Recommendation%20Systems.pdf) | Utility Matrix, Long Tail, Explicit vs Implicit, Content-Based (TF-IDF, User/Item Profiles, Cosine), Collaborative Filtering (User-User, Item-Item, Jaccard/Cosine/Pearson), Hybrid, Đánh giá (RMSE, Precision@10), Cold-Start/Sparsity & LSH. |

---

## Tổng hợp Kiến thức Trọng tâm từng Chương

### Chương 0: Thông tin môn học (Course Info) (5 slide) — [Xem chi tiết đầy đủ](chuong_0_thong_tin_mon_hoc.md)

- Toàn bộ môn học gồm **6 chương cốt lõi** (cùng phần thực hành Pandas `5x`), đánh giá nặng vào **đồ án nhóm (80% tổng điểm: 20% giữa kỳ + 60% cuối kỳ)**.
- Mọi nội dung kỹ thuật trong các chương sau đều bám sát 3 giáo trình chuẩn: *Data Science from Scratch*, *Python Data Science Handbook* và *Data Mining: The Textbook*.

### Chương 1: Kiến thức nền (Preliminaries) (44 slide) — [Xem chi tiết đầy đủ](chuong_1_kien_thuc_nen.md)

1. **Bản chất Khoa học dữ liệu (Slides 3–4):** Giao thoa của 3 mảng (**Toán & Thống kê**, **KHMT & CNTT**, **Kiến thức chuyên ngành**); quy trình 5 bước: Thu thập & làm sạch $\rightarrow$ EDA $\rightarrow$ Mô hình hóa & ML $\rightarrow$ Trực quan hóa $\rightarrow$ Ra quyết định.
2. **Đại số tuyến tính cốt lõi (Slides 6–14):**
   - Vector $\vec{u} + \vec{v} = (u_i + v_i)$, $k\vec{v} = (kv_i)$.
   - Ma trận: biểu diễn bằng `lists of lists` theo từng hàng trong Python; cộng ma trận cùng cỡ $A + B = [a_{ij} + b_{ij}]$; nhân vô hướng $kA = [ka_{ij}]$.
   - Nhân ma trận $A_{m \times n} B_{n \times k} = C_{m \times k}$ với $c_{ij} = \sum_{r=1}^{n} a_{ir} b_{rj}$; lưu ý $AB \neq BA$ nói chung.
   - Chuyển vị $A^T$ ($n \times m$) đổi cột của $A$ thành hàng giữ nguyên thứ tự.
3. **Các quy tắc xác suất thiết yếu (Slides 16–27):**
   - Hợp, giao, bù, xung khắc ($E_1 \cap E_2 = \varnothing$).
   - Quy tắc cộng: $P(E_1 \cup E_2) = P(E_1) + P(E_2) - P(E_1 \cap E_2)$ (bỏ số hạng giao khi xung khắc).
   - Xác suất có điều kiện: $P(B \mid A) = \dfrac{P(A \cap B)}{P(A)}$ ($P(A) > 0$).
   - Quy tắc nhân: $P(A \cap B) = P(B \mid A)P(A) = P(A \mid B)P(B)$.
   - Xác suất toàn phần: $P(B) = \sum_{i=1}^{k} P(B \mid E_i) P(E_i)$ với $\{E_i\}$ xung khắc và đầy đủ.
   - Độc lập: $P(A \cap B) = P(A)P(B) \Leftrightarrow P(A \mid B) = P(A) \Leftrightarrow P(B \mid A) = P(B)$.
   - Định lý Bayes: $P(A \mid B) = \dfrac{P(B \mid A)P(A)}{P(B)}$ ($P(B) > 0$).
4. **Biến ngẫu nhiên & Phân phối xác suất (Slides 28–36):**
   - PDF liên tục thỏa $f(x) \ge 0$ và $\int_{-\infty}^{\infty} f(x)\,dx = 1$; CDF là $F(x) = P(X \le x) = \int_{-\infty}^{x} f(u)\,du$.
   - Kỳ vọng $\mu = E(X) = \int_{-\infty}^{\infty} x f(x)\,dx$; phương sai $\sigma^2 = V(X) = \int_{-\infty}^{\infty} (x - \mu)^2 f(x)\,dx$; độ lệch chuẩn $\sigma = \sqrt{\sigma^2}$.
   - Phân phối đều liên tục trên $[a, b]$: $f(x) = \dfrac{1}{b-a}$, $E(X) = \dfrac{a+b}{2}$, $V(X) = \dfrac{(b-a)^2}{12}$, $F(x) = \dfrac{x-a}{b-a}$ trên $[a, b)$.
   - Phân phối chuẩn: $f(x) = \dfrac{1}{\sigma\sqrt{2\pi}} e^{-\frac{(x-\mu)^2}{2\sigma^2}}$; chuẩn hóa về chuẩn tắc $Z = \dfrac{X - \mu}{\sigma} \sim N(0, 1)$.
   - Định lý Giới hạn Trung tâm (CLT): với $n$ đủ lớn, $\bar{x} = \dfrac{1}{n}\sum_{i=1}^n x_i \approx N\!\left(\mu,\, \dfrac{\sigma^2}{n}\right)$ (độ lệch chuẩn $\sigma/\sqrt{n}$).
5. **Thống kê mô tả & Kiểm định giả thuyết (Slides 37–44):**
   - Xu hướng trung tâm: `mean`, `median`, `mode`; độ lệch phân phối: lệch dương ($\text{mode} < \text{median} < \text{mean}$), lệch âm ($\text{mean} < \text{median} < \text{mode}$), đối xứng ($\text{mean} = \text{median} = \text{mode}$).
   - Độ phân tán: `range` ($\max - \min$), `quantiles` (`2-quantile` = median, `quartiles` $Q_1, Q_2, Q_3$, `percentiles` gồm 99 mốc), phương sai ($\sigma^2$), độ lệch chuẩn ($\sigma$).
   - Kiểm định giả thuyết: đặt $H_0$ (mặc định, không khác biệt/không tác động) và $H_1$; tính `p-value` dưới giả định $H_0$ đúng; bác bỏ $H_0$ nếu $\text{p-value} < 5\%$, ngược lại giữ/chấp nhận $H_0$.

### Chương 2: Chuẩn bị dữ liệu (Data Preparation) (54 slide) — [Xem chi tiết đầy đủ](chuong_2_chuan_bi_du_lieu.md)

1. **Vị trí của Chuẩn bị dữ liệu trong Data Science (Slide 2)**: `Data Collection & Cleaning` $\rightarrow$ `Exploratory Data Analysis` $\rightarrow$ `Statistical Modeling & ML` $\rightarrow$ `Data Visualization` $\rightarrow$ `Decision Making`.
2. **Thu thập dữ liệu (`Data Collection`, Slides 4–13)**:
   - Phân biệt **sơ cấp (`Primary`)** (khảo sát, phỏng vấn, thí nghiệm, quan sát trực tiếp) và **thứ cấp (`Secondary`)** (báo cáo chính phủ, CSDL trực tuyến, bài báo, hồ sơ doanh nghiệp, MXH).
   - **Web Crawler (`spiders`/`robots`)**: thu thập 2 nhóm dữ liệu chính là **Web content** (Document + Linkage dạng đồ thị Node=Web page, Edge=hyperlink) và **Web usage** (transactions/ratings/feedback + server logs); hoạt động theo vòng lặp `FrontierList` với Seed URLs $S$ và thuật toán chọn $\mathcal{A}$.
   - **Web Scraping** (`requests` + `BeautifulSoup` với parser `html5lib`) và **APIs** (lấy dữ liệu có cấu trúc trực tiếp).
3. **Làm sạch dữ liệu (`Data Cleaning`, Slides 14–31)**:
   - **4 nhóm xử lý dữ liệu thiếu (`Missing Values`)**:
     - *Deletion*: `Listwise` (xóa dòng) vs. `Pairwise` (dùng cặp hợp lệ).
     - *Single Imputation*: `Mean/Median/Mode`, `Hot Deck` (bản ghi tương tự trong dữ liệu), `Cold Deck` (nguồn tham chiếu ngoài), `Regression` (dự đoán bằng hồi quy), `LOCF` (kéo giá trị gần nhất cho chuỗi thời gian).
     - *Multiple Imputation*: `MICE` (hồi quy lặp qua các biến), `Bayesian Multiple Imputation`.
     - *Model-Based / Advanced*: `Maximum Likelihood + EM` (lặp `E-step` ước lượng giá trị thiếu và `M-step` cập nhật tham số đến hội tụ), `kNN`, `Random Forest`.
   - **Xử lý dữ liệu sai / bất nhất (`Incorrect Values`)**: kiểm tra bất nhất (`range`, `format`, `cross-field`, thống kê/ngoại lai bằng `Box Plot`), áp dụng **tri thức miền (`Domain knowledge`)**, và xây dựng **quy trình hướng dữ liệu (`Data-centric`: cleaning pipelines, deduplication, unit standardization, cross-system consistency)**.
4. **Chuẩn hóa dữ liệu (`Data Normalization`, Slides 32–39)**:
   - **Min–Max Normalization** (`MinMaxScaler`, biến đổi tuyến tính về $[\text{new\_min}_A, \text{new\_max}_A]$):
     $$v'_i = \frac{v_i - \min_A}{\max_A - \min_A}\bigl(\text{new\_max}_A - \text{new\_min}_A\bigr) + \text{new\_min}_A$$
   - **Z-Score Normalization** (`StandardScaler`, zero-mean, tốt hơn khi không biết min/max thực hoặc có outliers):
     $$v'_i = \frac{v_i - \bar{A}}{\sigma_A}$$
5. **Giảm dữ liệu (`Data Reduction`, Slides 40–54)**:
   - **3 chiến lược**: `Numerosity reduction` (Sampling), `Dimensionality reduction` (Feature subset selection, Wavelet transforms, PCA), và `Data compression`.
   - **4 kiểu lấy mẫu (`Sampling`)**: `SRSWOR` (không hoàn lại), `SRSWR` (có hoàn lại), `Cluster sample` (chọn $s < M$ cụm rời nhau), `Stratified sample` (SRS trên từng tầng để bảo toàn tỷ lệ phân nhóm).
   - **4 phương pháp chọn tập con đặc trưng (`Feature Subset Selection`)**: `Stepwise forward selection`, `Stepwise backward elimination`, kết hợp Forward + Backward, và `Decision tree induction` (chỉ giữ thuộc tính xuất hiện trên cây).
   - **PCA (`decomposition.PCA`)**: tìm $k \le n$ vector trực giao biểu diễn dữ liệu tốt nhất qua 5 bước: *Chuẩn hóa $\rightarrow$ Ma trận hiệp phương sai/tương quan $\rightarrow$ Trị riêng (phương sai giải thích) & Vector riêng (hướng thành phần chính) $\rightarrow$ Sắp xếp giảm dần theo trị riêng $\rightarrow$ Chọn top-$k$ thành phần*.

### Chương 3: Trực quan hóa dữ liệu (Data Visualization) (55 slide) — [Xem chi tiết đầy đủ](chuong_3_truc_quan_hoa_du_lieu.md)

### 1. Môi trường & Quy trình vẽ Matplotlib / Seaborn
- Quy ước chuẩn: `import matplotlib.pyplot as plt` và `import seaborn as sns`.
- Trong **Python script**: bắt buộc gọi `plt.show()` để hiển thị `(Slide 6)`.
- Trong **IPython / Jupyter Notebook**: dùng `%matplotlib inline` và kết thúc bằng dấu `;` để gọn output `(Slide 7)`.
- Khi vẽ nhiều biểu đồ con: ưu tiên `fig, axes = plt.subplots(r, c, figsize=...)` + `axes.ravel()` + `plt.tight_layout()` thay vì gọi rời rạc `plt.subplot()` thiếu căn lề `(Slides 45–47)`.

### 2. Bảng hướng dẫn chọn biểu đồ nhanh (`Chart-Selection Guide`)

| Mục tiêu phân tích | Biểu đồ nên chọn | Hàm Python chính | Lưu ý / Khi nào tránh |
|---|---|---|---|
| **Xu hướng liên tục** (`trend`) theo $x$ / thời gian | **Line Plot** `(Slides 8–12)` | `plt.plot(x, y, color=..., linestyle=...)` | Tránh nối các hạng mục rời rạc không có thứ tự; nhớ đặt `title`, `xlabel`, `ylabel`, `legend`. |
| **So sánh đại lượng giữa các hạng mục rời rạc** | **Bar Chart** `(Slides 13–17)` | `plt.bar(categories, values)` | Trục giá trị bắt đầu từ 0; không dùng thay Histogram cho dữ liệu liên tục cần phân khoảng. |
| **Quan hệ 2 biến liên tục, tìm xu hướng / cụm / ngoại lệ** | **Scatter Plot** `(Slides 18–24)` | `plt.scatter(x, y, alpha=...)` hoặc `plt.plot(x, y, 'o')` | Trục X = biến độc lập, Y = biến phụ thuộc; nhận biết tương quan dương/âm/không tương quan; nếu quá dày điểm (overplotting) chuyển sang 2D Density/Contour. |
| **Tóm tắt phân phối & so sánh nhiều nhóm, tìm ngoại lệ** | **Box Plot** `(Slides 25–28)` | `df.boxplot(column=..., by=...)` | Đọc qua 5 thành phần: `Q1`, `Q2 (Median)`, `Q3`, `IQR = Q3 - Q1`, `Whiskers (1.5 × IQR)`, `Outliers`. Không thấy được phân phối đa đỉnh (`bimodal`). |
| **Độ bất định / biến thiên (SD, SE, CI) tại điểm rời rạc** | **Error Bar Plot** `(Slides 30–31)` | `plt.errorbar(x, y, yerr=..., fmt='o', capsize=...)` | Tránh dùng khi số điểm dày đặc gây rối mắt. |
| **Khoảng tin cậy / bất định liên tục dọc theo đường xu hướng** | **Shaded Error Band** `(Slides 32–33)` | `plt.plot(...)` + `plt.fill_between(x, y_low, y_high, alpha=0.2)` | Giữ `alpha` nhỏ (khoảng `0.2`) để đường chính nổi bật. |
| **Phân phối 1 biến liên tục (đếm tần suất theo khoảng)** | **Histogram** `(Slides 39–41)` | `plt.hist(X, bins=..., edgecolor="black")` | Cẩn thận chọn `bins`: quá ít → mất chi tiết; quá nhiều → nhiễu, khó thấy xu hướng. |
| **Phân phối 1 biến liên tục dạng mượt (ước lượng PDF)** | **1D Density Plot (KDE)** `(Slides 42–43)` | `sns.kdeplot(data, fill=True)` | Là bản làm mượt của Histogram; chú ý phần đuôi KDE có thể tràn ngoài biên thực tế của dữ liệu. |
| **Mật độ / giá trị 3D biểu diễn trên mặt phẳng 2D** | **2D Density Plot / Contour Plot** `(Slides 34–37)` | `sns.kdeplot(x=..., y=..., fill=True, cmap=..., thresh=..., levels=...)` / bỏ `fill=True` cho Contour | Density tô đậm = tập trung cao; Contour nối điểm cùng mật độ, dễ chồng lớp. |
| **So sánh song song nhiều góc nhìn / đặc trưng** | **Multiple Subplots** `(Slides 44–47)` | `plt.subplot(r, c, i)` / `plt.subplots(r, c)` | Luôn gọi `plt.tight_layout()` để tránh đè nhãn. |
| **Nhấn mạnh điểm dữ liệu / cụm cụ thể** | **Text & Annotation** `(Slides 48–51)` | `plt.text(x, y, ...)` / `plt.annotate(..., xy=..., xytext=..., arrowprops=...)` | Tránh lạm dụng quá nhiều chữ gây rối; chú thích đúng tọa độ điểm cần chỉ. |
| **Quan sát cấu trúc không gian 3 biến liên tục** | **3D Line / Scatter Plot** `(Slides 52–55)` | `ax = plt.axes(projection='3d')`, `ax.plot3D()`, `ax.scatter3D()` | Dễ bị che khuất và sai lệch phối cảnh trên ảnh tĩnh 2D; cân nhắc thay bằng nhiều biểu đồ 2D hoặc Contour nếu cần đọc số chính xác. |

### 3. Bài học phân tích dữ liệu nổi bật từ bộ dữ liệu Iris xuyên suốt Chương 3
- **Cân bằng lớp (`Bar Chart`, Slide 16)**: 3 loài `setosa`, `versicolor`, `virginica` đều có đúng `50` mẫu.
- **Khả năng phân tách đặc trưng (`Scatter Plot`, Slides 23–24)**: `Sepal length + width` chỉ tách hoàn toàn được `setosa`, còn `versicolor` và `virginica` chồng lấn nặng; ngược lại `Petal length + width` phân tách tốt cả 3 loài.
- **Phân phối & Ngoại lệ (`Box Plot`, Slides 26–27; `Histogram/KDE`, Slides 39, 42, 46)**: `Sepal length` tăng dần theo thứ tự `setosa` ($Q_2=5.00$) < `versicolor` ($Q_2=5.90$) < `virginica` ($Q_2=6.50$, có 1 ngoại lệ ~4.9 cm); `Petal length` và `Petal width` có phân phối hai cụm (`bimodal`) rõ nét do cụm `setosa` tách rời.
- **Mở rộng đa chiều (`2D Density/Contour`, Slides 35–37; `3D Scatter`, Slides 54–55)**: Dùng mật độ 2D hoặc kết hợp 3 đặc trưng + màu sắc trong không gian 3D giúp nhìn toàn diện cấu trúc phân cụm.

### Chương 4: Học máy (Machine Learning) (80 slide) — [Xem chi tiết đầy đủ](chuong_4_hoc_may.md)

1. **4 nhánh Học máy (Slides 3–8):**
   - `Supervised` (có nhãn: `Classification` nhãn rời rạc, `Regression` nhãn liên tục; quy trình `Training` $\rightarrow$ `Inference`).
   - `Unsupervised` (không nhãn: `Clustering`, `Dimensionality reduction`).
   - `Semi-supervised` (kết hợp dữ liệu có nhãn và không nhãn).
   - `Reinforcement learning` (`Agent` $\xrightarrow{\text{action}}$ `Environment` $\xrightarrow{\text{reward}}$ cập nhật `Policy`).

2. **Đánh giá mô hình, `Bias–Variance` và Tinh chỉnh (Slides 9–18):**
   - `Holdout sets` vs `k-fold Cross-validation` (dùng khi dữ liệu nhỏ để mọi tập con vừa làm `train` vừa làm `validation`, VD: 5-fold CV).
   - `Underfitting` $\leftrightarrow$ `High bias` (mô hình quá đơn giản, kém ngay trên tập train): $\text{Bias} = E[\hat{f}(x)] - f(x)$.
   - `Overfitting` $\leftrightarrow$ `High variance` (mô hình quá phức tạp / nhạy nhiễu, tốt trên train nhưng tổng quát hóa kém trên validation/test).
   - `GridSearchCV`: tự động duyệt lưới siêu tham số kết hợp kiểm định chéo.

3. **Kỹ thuật đặc trưng (`Feature engineering`, Slides 19–26):**
   - Biến phân loại: tránh `numerical mapping` tùy tiện $\rightarrow$ dùng **`One-hot encoding`** (`DictVectorizer`).
   - Văn bản: **`CountVectorizer`** (ma trận thưa đếm từ) và **`TfidfVectorizer`** (đánh trọng số theo tần suất xuất hiện trong tài liệu).
   - Ảnh: `Low-Level Features` (thủ công từ pixel) vs `High-Level Features` (học tự động bằng `CNNs`).
   - Dẫn xuất (`Derived features`): tạo đặc trưng phi tuyến như $x^2, x^3$.

4. **Các công thức cốt lõi cần thuộc:**
   - **Naive Bayes & Làm mịn cộng-$\alpha$ (Slides 28–31):**
     $$c_{NB} = \underset{c_j \in C}{\operatorname{argmax}}\; P(c_j) \prod_{i \in \text{positions}} P(w_i \mid c_j), \qquad P(w_k \mid c_j) = \frac{n_k + \alpha}{n + \alpha\,|V|}$$
   - **Hồi quy tuyến tính đơn giản & $R^2$ (Slides 35–37):**
     $$y = \beta x + \alpha, \qquad \beta = \text{corr}(x, y)\frac{\sigma_y}{\sigma_x}, \qquad \alpha = \bar{y} - \beta\bar{x}$$
     $$\text{SSE} = \sum_i (y_i - \hat{y}_i)^2, \qquad \text{SST} = \sum_i (y_i - \bar{y})^2, \qquad R^2 = 1 - \frac{\text{SSE}}{\text{SST}}$$
   - **Điều chuẩn (`Regularization`, Slide 44):**
     - **Ridge ($L_2$ / Tikhonov):** $P = \alpha \sum_{n=1}^{N} \theta_n^2$
     - **Lasso ($L_1$):** $P = \alpha \sum_{n=1}^{N} |\theta_n|$
   - **Hàm cơ sở xuyên tâm (`RBF`) trong SVM (Slide 51):** $r = \exp\left(-\sum_j x_j^2\right)$.

5. **Các mô hình Học có giám sát (Slides 27–75):**
   - **Naive Bayes:** nhanh, trả xác suất, dễ diễn giải, ít siêu tham số $\rightarrow$ `baseline` phân loại tốt.
   - **Linear Regression:** mở rộng đa chiều (mặt phẳng/siêu phẳng), thêm đặc trưng đa thức (`PolynomialFeatures`), kiểm soát quá khớp bằng Ridge ($L_2$) / Lasso ($L_1$).
   - **SVM:** tối đa hóa `margin` dựa trên `support vectors`; dùng `kernel` (như `rbf`) cho dữ liệu không tách tuyến tính; tham số `C` lớn = lề cứng, `C` nhỏ = lề mềm. Gọn nhẹ, mạnh ở chiều cao, nhưng chậm khi mẫu lớn và không cho xác suất trực tiếp.
   - **Decision Trees (`ID3`):** phân nhánh đệ quy bằng cách chọn thuộc tính tối ưu dựa trên `Entropy` cho đến khi các lá thuần nhất.
   - **Ensemble learning:**
     - `Bagging` (bootstrap có hoàn lại, huấn luyện độc lập) $\rightarrow$ `Random Forest` thêm `feature bagging` và kiểm định bằng `oob` ($\approx 1/3$).
     - `Stacking`: nhiều thuật toán khác nhau ở tầng cơ sở + `Meta Learner` tổng hợp.
     - `Boosting`: huấn luyện tuần tự bộ học yếu; `AdaBoost` tăng trọng số mẫu sai, `Gradient Boosting` dự đoán sai số dư (`residual errors`).

6. **Các mô hình Học không giám sát (Slides 76–80):**
   - **PCA:** giảm từ $n$ chiều xuống $k \le n$ chiều bằng $k$ vector trực giao biểu diễn dữ liệu tốt nhất.
   - **k-Means:** phân thành $k$ cụm dựa trên tâm cụm (trung bình cộng) và khoảng cách gần nhất, tối ưu lặp theo `EM` (`E-Step` gán điểm $\leftrightarrow$ `M-Step` cập nhật tâm cụm).

### Chương 5: Cơ sở dữ liệu và SQL (Databases and SQL) (46 slide) — [Xem chi tiết đầy đủ](chuong_5_co_so_du_lieu_va_sql.md)

### A. Khái niệm nền tảng & Ngôn ngữ SQL
- **DBMS vs. Database System**: DBMS là phần mềm quản trị; Database System = DBMS + dữ liệu (+ ứng dụng/giao diện).
- **DDL vs. DML**:
  - **DDL** (`create table`, ràng buộc) định nghĩa lược đồ và sinh **metadata** lưu trong **data dictionary** (schema, integrity constraints, authorization).
  - **DML** truy cập và cập nhật dữ liệu; SQL là **Declarative (non-procedural) DML** (chỉ nói *cần gì*, không nói *lấy thế nào*).
- **Ràng buộc toàn vẹn**: `primary key`, `foreign key ... references ...`, `not null` — SQL chặn mọi cập nhật vi phạm ràng buộc.
- **Thao tác cập nhật dữ liệu**:
  - `delete from r where P`: Khi có truy vấn con trên cùng bảng (như `salary < avg(salary)`), SQL tính giá trị và tìm đủ tập bộ cần xóa trước rồi mới xóa đồng loạt.
  - `insert into r values (...)` và `insert into r select ...`: Truy vấn `select` luôn được đánh giá hoàn chỉnh trước khi chèn.
  - `update r set ... where P`: Cẩn thận **thứ tự** khi viết nhiều lệnh `update` nối tiếp (ưu tiên dùng `case` khi nhiều nhánh điều kiện).

### B. Tóm tắt mệnh đề & toán tử SQL
- **Khung truy vấn chuẩn**: `select` (phép chiếu $\pi$) → `from` (tích Descartes $\times$) → `where` (phép chọn $\sigma$ trước gom nhóm) → `group by` → `having` (lọc **sau** gom nhóm) → `order by` (`asc` mặc định / `desc`).
- **Chi tiết quan trọng**:
  - Tên trong SQL **không phân biệt hoa thường**; kết quả truy vấn luôn là **một quan hệ** và **mặc định giữ trùng lặp** (`all`), dùng `distinct` để loại trùng.
  - `as` đổi tên thuộc tính hoặc quan hệ (tùy chọn từ khóa `as`), thiết yếu khi **tự kết nối (`self-join`)**.
  - `between a and b` bao gồm cả hai cận ($a \le x \le b$); hỗ trợ **so sánh bộ** `(a, b) = (c, d)`.
  - **Hàm tổng hợp** (`avg`, `min`, `max`, `sum`, `count`): Mọi thuộc tính trong `select` ngoài hàm tổng hợp **phải có mặt trong `group by`**.
- **Truy vấn lồng nhau (`Subqueries`)**:
  - Đặt được ở `from` (bảng dẫn xuất, có thể thay thế `having`), `where` (`in`, `exists`, `not exists`), và `select` (**scalar subquery** — chỉ được trả về tối đa 1 bộ, nếu >1 bộ sẽ gây **runtime error**).
  - **`exists`** kiểm tra khác rỗng ($r \neq \emptyset$); kết hợp biến tương quan (*correlation name*) tạo **correlated subquery**.
  - **`not exists` + `except`** biểu diễn điều kiện "tất cả" ($X - Y = \emptyset \iff X \subseteq Y$) — không thay thế được bằng `= all`.

### C. NoSQL (Beyond Basics)
- **Ưu thế phân tán**: High availability (nhờ replication), Scalability (dữ liệu tăng trưởng lớn), High performance.
- **Mô hình & truy vấn**: Không cần schema cứng (semi-structured, self-describing), truy vấn đơn giản (CRUD), có thể hỗ trợ versioning theo timestamp.
- **4 nhóm chính + hệ tiêu biểu**:
  1. **Document-based** (JSON): MongoDB, CouchDB.
  2. **Key-value**: Amazon DynamoDB.
  3. **Column-based / Wide column** (column families): Google BigTable.
  4. **Graph-based** (nodes, edges, path expressions): Neo4J, GraphBase.
  - *Bổ sung*: **Hybrid** (Cassandra = Key-value + Column-based; OrientDB), **Object (OO) databases**, **XML databases**.

### Chương 5x: Thao tác dữ liệu với Pandas (Data Manipulation) (70 slide) — [Xem chi tiết đầy đủ](chuong_5x_thao_tac_du_lieu_pandas.md)

- Phân biệt rạch ròi **`loc`** (nhãn tường minh, cắt bao gồm điểm cuối) vs **`iloc`** (vị trí số nguyên bắt đầu từ `0`, cắt không bao gồm điểm cuối).
- Nắm chắc **căn chỉnh chỉ mục tự động (Index Alignment)** sinh `NaN` và cách dùng `fill_value`, `dropna(axis, how, thresh)`, `fillna`, `ffill`, `bfill`.
- Phân biệt **`pd.concat`** (ghép nối theo trục) vs **`pd.merge` / `.join`** (nối theo khóa giống SQL: `inner`, `outer`, `left`, `right`).
- Hiểu rõ mô hình **Split – Apply – Combine** của `groupby()` và sự khác nhau giữa `aggregate` (thu gọn mỗi nhóm thành 1 dòng), `filter` (giữ/bỏ cả nhóm) và `transform` (giữ nguyên kích thước bảng gốc).
- Phân biệt **`pivot()`** (không cho phép trùng khóa) với **`pivot_table()`** (cho phép trùng khóa nhờ có `aggfunc`).

### Chương 6: Hệ thống gợi ý (Recommendation Systems) (50 slide) — [Xem chi tiết đầy đủ](chuong_6_he_thong_goi_y.md)

1. **Bản chất & Mô hình hóa (*Slides 3–9*)**:
   - Hệ thống gợi ý xuất ra danh sách mục **cá nhân hóa và có xếp hạng**; khác với *Search* (người dùng chủ động tìm), *Recommendation* chủ động đẩy mục tới người dùng.
   - **Utility Matrix**: ma trận biểu diễn mức độ ưa thích giữa `Users × Items`; mục tiêu là **dự đoán các ô trống**.
   - **The Long Tail**: nền tảng trực tuyến khai thác hàng trăm nghìn mục ở phần đuôi dài (vượt xa giới hạn hàng phổ biến của cửa hàng vật lý).
   - **Dữ liệu đầu vào**: phản hồi tường minh (*explicit ratings* — ít và dễ thiên lệch chọn mẫu) vs. phản hồi ngầm từ hành vi (*implicit behavior*: mua, xem, đọc).

2. **Content-Based Filtering (*Slides 11–22*)**:
   - Xây dựng **Item Profile** (vector đặc trưng: metadata, **TF-IDF** chọn top $n$ từ sau khi bỏ *stop words*, hoặc user *tags*) và **User Profile** (tổng/trung bình có trọng số các Item Profile đã thích, hoặc chuẩn hóa theo hiệu với $\bar{r}_x$).
   - Dự đoán bằng **Cosine Similarity**:
     $$u(x, i) = \cos(x, i) = \frac{x \cdot i}{\|x\| \cdot \|i\|}$$
   - **Mạnh**: không cần dữ liệu người khác, không bị *first-rater* (gợi ý được mục mới/ít phổ biến), hỗ trợ gu độc đáo, giải thích được.
   - **Yếu**: khó trích xuất đặc trưng (ảnh/nhạc/phim), khó với **người dùng mới**, **overspecialization** (thiếu đa dạng, không tận dụng đánh giá cộng đồng).

3. **Collaborative Filtering (*Slides 24–42*)**:
   - **Độ đo tương đồng**:
     - *Jaccard*: $J(A, B) = \frac{|A \cap B|}{|A \cup B|}$ → bỏ qua giá trị điểm số.
     - *Cosine thô* (điền `0` vào ô trống): $\cos(r_x, r_y) = \frac{r_x \cdot r_y}{\|r_x\|\cdot\|r_y\|}$ → phản trực giác vì `0` bị coi như điểm rất thấp.
     - *Mean-centered / Pearson correlation* (chuẩn mực nhất, trên tập giao $S_{xy}$):
       $$\operatorname{sim}(x, y) = \frac{\sum_{s \in S_{xy}} (r_{xs} - \bar{r}_x)(r_{ys} - \bar{r}_y)}{\sqrt{\sum_{s \in S_{xy}} (r_{xs} - \bar{r}_x)^2} \sqrt{\sum_{s \in S_{xy}} (r_{ys} - \bar{r}_y)^2}}$$
   - **Dự đoán rating**:
     - *User-User CF*: $r_{xi} = \frac{1}{k}\sum_{y \in N} r_{yi}$ hoặc trung bình có trọng số $r_{xi} = \frac{\sum_{y \in N} s_{xy} r_{yi}}{\sum_{y \in N} s_{xy}}$.
     - *Item-Item CF*: $r_{xi} = \frac{\sum_{j \in N(i; x)} s_{ij} r_{xj}}{\sum_{j \in N(i; x)} s_{ij}}$.
   - **Thực tiễn**: **Item-Item CF thường tốt hơn User-User CF** vì đặc tính mục hàng đơn giản và ổn định hơn sở thích đa dạng của con người.
   - **Mạnh**: dùng cho mọi loại mục, không cần chọn đặc trưng.
   - **Yếu**: **Cold Start**, **Sparsity**, **First rater** (mục mới/kén người xem), **Popularity bias**.

4. **Hybrid Methods (*Slide 43*)**:
   - Kết hợp nhiều mô hình (ví dụ mô hình tuyến tính), hoặc kết hợp CF với Content-Based: dùng **Item profiles** giải quyết *new item* và **Demographics** giải quyết *new user*.

5. **Đánh giá, Tối ưu tốc độ & Kinh nghiệm dữ liệu (*Slides 44–50*)**:
   - Đánh giá bằng cách ẩn một phần rating đã biết làm **Test Data Set**; dùng **RMSE** và **Precision@10**.
   - Lưu ý giới hạn của độ đo sai số thuần túy: bỏ qua **Diversity**, **Context**, **Order**, và RMSE phạt sai số trên cả các mục đánh giá thấp.
   - Tăng tốc runtime cho CF: **LSH**, **Clustering**, **Dimensionality reduction**.
   - Quy tắc vàng thực tiễn: **tận dụng toàn bộ dữ liệu**, **phương pháp đơn giản trên dữ liệu lớn thường tốt nhất**, và chủ động **bổ sung dữ liệu ngoài** (như thể loại IMDB).
