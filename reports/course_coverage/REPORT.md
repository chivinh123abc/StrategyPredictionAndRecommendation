# Báo cáo Rà soát & Bổ sung Kiến thức Toàn bộ Môn học (Chương 1–6 & 5x)

- **Ngày thực hiện:** `08/12/2026`
- **Cơ sở đối chiếu:** Toàn bộ 404 slide của 8 tệp PDF trong `docs/course_slides/` (đã trích xuất đầy đủ tại [docs/course_slides_notes/TONG_HOP_TAT_CA_CHUONG.md](../../docs/course_slides_notes/TONG_HOP_TAT_CA_CHUONG.md)).
- **Nguyên tắc:** Giữ nguyên luồng Pro Draft / API / Web và 2 mô hình `.pkl` hiện hành; bổ sung các kiến thức môn học **phù hợp tự nhiên với dữ liệu LMHT** bằng các module độc lập, chạy thật trên kho sạch `lol_live_data.db`, có đối chứng chống rò rỉ dữ liệu, và chỉ rõ những mục **không phù hợp / không nhồi gượng**.

---

## 1. Ma trận rà soát tổng thể theo từng chương

| Chương | Kiến thức **ĐÃ DÙNG từ trước** | Kiến thức **VỪA BỔ SUNG & ĐÃ CHẠY (08/12/2026)** | Kiến thức **KHÔNG phù hợp (không nhồi gượng)** |
|---|---|---|---|
| **Chương 1:** Preliminaries *(44 slide)* | Vector/Ma trận (`content_based.py`, `cluster_archetypes.py`), Xác suất có điều kiện/Bayes (`draft_meta.py`), Thống kê mô tả, Kiểm định giả thuyết (`src/04_hypothesis_testing/`) | **Skewness & Định lý Giới hạn Trung tâm (CLT)** trên dữ liệu thời lượng/kinh tế Pro (`course_methods_audit.py` + `fig_ch3_errorbars_clt.png`) | *(Đã phủ toàn bộ nội dung cốt lõi)* |
| **Chương 2:** Data Preparation *(54 slide)* | Thu thập qua API (`Riot`, `PandaScore`, `Oracle's Elixir`), Làm sạch (`analysis_data.py`, `cleaner.py`: missing, range/cross-field, IQR/Z-score), Chuẩn hóa **Min-Max** & **Z-Score**, **PCA** | **Sampling (`SRSWOR` vs `Stratified`)**, **Imputation đối chứng (`Mean`, `Median`, `kNN`, `MICE`)**, **Feature Subset Selection (`Forward Selection` & `Backward Elimination`)** (`course_methods_audit.py`) | Web Crawler HTML / Scraping `ptithcm.edu.vn` / Twitter API (đã có API chính thức Riot/PandaScore/Oracle sạch và đúng phạm vi) |
| **Chương 3:** Data Visualization *(55 slide)* | Heatmap (`fig1`), Histogram + 1D KDE (`fig2`), Box Plot (`fig3`), Scatter + hồi quy (`fig4`), Grouped Bar (`fig5`), Line/ROC (`fig6`), Subplots (`team_clusters.png`) | **Error Bars & Continuous CI95 Band** (`plt.errorbar`, `plt.fill_between`), **2D KDE & Contour Plot + Text/Arrow Annotations** (`plt.annotate`), **3D Scatter Plot** (`projection='3d'`) (`plot_advanced_course_figures.py`) | *(Đã phủ trọn bộ 10 nhóm biểu đồ của Chương 3)* |
| **Chương 4:** Machine Learning *(80 slide)* | Holdout split theo thời gian/trận, `XGBoost CUDA` *(MR-07)*, `K-Means` + `PCA` (`cluster_archetypes.py`), Feature engineering (cơ bản) | **Đối chứng trọn bộ 9 mô hình phân loại Chương 4** (`Naive Bayes`, `Decision Tree Entropy`, `SVM Linear/RBF`, `Bagging`, `Random Forest`, `AdaBoost`, `Gradient Boosting`, `Stacking`), **`5-fold GroupKFold CV`**, **`GridSearchCV`**, **Đường cong Bias–Variance** (`fig_ch4_bias_variance.png`), **Bài toán Hồi quy (`Linear`, `Polynomial deg=2`, `Ridge L2`, `Lasso L1`)** (`course_ml_benchmark.py`) | Image Features CNNs (dữ liệu dạng bảng trận đấu, không phải bài toán thị giác máy tính); Reinforcement Learning (chỉ có log quan sát offline, không có game simulator) |
| **Chương 5:** Databases & SQL *(46 slide)* | `CREATE TABLE`, `PRIMARY KEY`, `INSERT/UPDATE/DELETE`, `SELECT/WHERE/FROM`, Self/Intra-team/`LEFT`/`FULL OUTER JOIN`, `GROUP BY/HAVING`, CTEs, Window Functions (`queries.sql`) | **4 truy vấn SQL mở rộng** dùng đúng **`EXISTS`**, **`NOT EXISTS`**, **`EXCEPT`**, **Correlated Subquery** & **Scalar Subquery** (`course_methods_audit.py`) | Triển khai máy chủ NoSQL (`MongoDB`/`Neo4J`) — dữ liệu 3.000–20.000 ván dạng bảng quan hệ, SQLite đủ gọn nhẹ và nhất quán |
| **Chương 5x:** Pandas *(70 slide)* | `Series`/`DataFrame`, `head`/`describe`/`sort`, `loc`/`iloc`, `dropna`/`fillna`, `concat`/`merge`, `groupby` | **`MultiIndex` (`league`, `year`)**, **`pivot_table()` (`league × side`)**, **`groupby().filter()`** & **`groupby().transform()`** (chuẩn hóa vàng & sát thương tương đối theo từng vị trí) (`course_methods_audit.py`) | *(Đã phủ toàn bộ 10 mục của Chương 5x)* |
| **Chương 6:** Recommender Systems *(50 slide)* | Content-Based (`content_based.py`: Item Profile, User Profile từ hành vi ngầm, Min-Max, Cosine Similarity, Precision@10) | **Collaborative Filtering chuẩn giáo trình** (`collaborative_filtering.py`, `evaluate_cf_vs_cb.py`): **Utility Matrix**, **User-User CF**, **Item-Item CF** (Pearson / Mean-Centered Cosine), **Hybrid (`CB + Item-Item CF`)**, đánh giá **Precision@10, Recall@5/10, MRR@10, Macro Recall@10, Masked RMSE/MAE** | LSH (Locality-Sensitive Hashing) — chỉ cần thiết ở quy mô hàng triệu user/item; tập tuyển thủ/tướng LMHT quy mô vài trăm thực thể nên tính ma trận chính xác trực tiếp trong <1 giây |

---

## 2. Kết quả thực nghiệm đã chạy (dữ liệu sạch `lol_live_data.db`)

### 2.1. Chương 1, 2, 5 & 5x ([ch1_ch2_ch5_results.json](ch1_ch2_ch5_results.json))
- **Chương 1 — CLT trên thời lượng ván Pro (`gamelength_min`, `N = 2.431` ván):** tổng thể lệch phải mạnh (`skewness = +0,8096`, `mean = 32,42` phút, `std = 5,20`), nhưng phân phối trung bình mẫu (`n = 30`, `1.000` lần lặp) hội tụ chuẩn gần như đối xứng (`skewness = 0,0505`, trung bình `32,41`, sai số chuẩn thực nghiệm `0,9621` khớp sát lý thuyết $\sigma/\sqrt{30} = 0,9500$).
- **Chương 2 — Lấy mẫu (`10%`, `200` lần lặp trên `3.000` ván):** `Stratified Sampling` theo giải giảm sai lệch phân bố (Total Variation Distance) xuống **gấp 18 lần** so với `SRSWOR` (`0,04297` → **`0,00235`**).
- **Chương 2 — Điền khuyết đối chứng (`1.100` ô bị che ngẫu nhiên `15%` trên 3 cột kinh tế phút 10):**

| Phương pháp Imputation | Std MAE | Std RMSE | MAE `golddiffat10` | RMSE `golddiffat10` |
|---|---:|---:|---:|---:|
| `Mean Imputation` | 0,7757 | 0,9815 | 932,40 | 1.225,91 |
| `Median Imputation` | 0,7738 | 0,9799 | 931,44 | 1.224,85 |
| `kNN Imputation (k=5)` | 0,5577 | 0,7284 | 458,76 | 593,22 |
| **`Iterative / MICE Imputation`** | **0,3912** | **0,5064** | **322,93** | **408,97** |

- **Chương 2 — Chọn tập đặc trưng (`5-fold CV ROC-AUC` trên `2.431` ván):** cả **`Forward Selection`** lẫn **`Backward Elimination`** đều hội tụ độc lập vào đúng 3 đặc trưng mạnh nhất: `['golddiffat10', 'xpdiffat10', 'csdiffat10']`.
- **Chương 5 — SQL nâng cao (`EXISTS`, `NOT EXISTS`, `EXCEPT`, Correlated + Scalar Subquery):** `16` đội thi đấu cả giải quốc nội lẫn Worlds (`EXISTS`), `9` tướng được chọn `≥ 3` trận nhưng chưa từng bị cấm (`NOT EXISTS`), `6` tướng xuất hiện ở Worlds nhưng không có ở LCK (`EXCEPT`), `12` đội có tỷ lệ thắng cao hơn trung bình giải kèm so sánh thời lượng trung bình toàn kho (`Correlated + Scalar Subquery`).

### 2.2. Chương 3 — 3 biểu đồ 300 DPI mới
- [fig_ch3_errorbars_clt.png](../figures/fig_ch3_errorbars_clt.png): Error Bars + Continuous 95% Wilson CI Band (Pro vs Rank) và phân phối CLT + Normal PDF lý thuyết.
- [fig_ch3_2d_kde_contour.png](../figures/fig_ch3_2d_kde_contour.png): 2D KDE Density & Contour `(golddiffat10, xpdiffat10)` theo Thắng/Thua kèm chú thích mũi tên (`plt.annotate`).
- [fig_ch3_3d_scatter.png](../figures/fig_ch3_3d_scatter.png): Biểu đồ 3D Scatter `(golddiffat10, xpdiffat10, csdiffat10)`.

### 2.3. Chương 4 — Đối chứng Phân loại & Hồi quy ([ch4_ml_benchmark.json](ch4_ml_benchmark.json))
- **Phân loại kết quả trận phút 10 (cùng tập `split_groups` chống rò rỉ với `snowball_model.py`, `GridSearchCV` chọn `DT depth=4`, `SVM RBF C=0.1`):**

| Mô hình Chương 4 | 5-Fold GroupKFold AUC | Test Accuracy | Test F1 | Test ROC-AUC | Test Log-Loss |
|---|---:|---:|---:|---:|---:|
| **Bagging (DecisionTree)** | 0,7466 | 66,52% | 0,6647 | **0,7413** | 0,6000 |
| **SVM (Linear, C=1.0)** | **0,7502** | **67,61%** | 0,6768 | 0,7406 | **0,5995** |
| Random Forest (100 trees) | 0,7466 | 66,52% | 0,6652 | 0,7387 | 0,6022 |
| Stacking (NB + SVM + RF → LogReg) | 0,7488 | 67,39% | 0,6706 | 0,7384 | 0,6042 |
| Gradient Boosting | 0,7429 | 67,25% | 0,6725 | 0,7383 | 0,6018 |
| Naive Bayes (`GaussianNB`) | 0,7465 | 66,67% | 0,6498 | 0,7348 | 0,9393 |
| SVM (RBF, C=0.1) | 0,7438 | **67,61%** | **0,6773** | 0,7300 | 0,6118 |
| AdaBoost | 0,7457 | 65,50% | 0,6550 | 0,7297 | 0,6073 |
| Decision Tree (Entropy, depth=4) | 0,7390 | 66,08% | 0,6491 | 0,7279 | 0,6107 |
| *Đối chiếu: XGBoost CUDA (MR-07)* | *—* | *67,18%* | *—* | *0,7413* | *—* |

- **Đường cong Bias–Variance:** [fig_ch4_bias_variance.png](../figures/fig_ch4_bias_variance.png) minh họa trực quan vùng Underfitting (`depth=1–2`), điểm tối ưu (`depth=4`) và vùng Overfitting (`depth ≥ 8`).
- **Hồi quy dự đoán thời lượng trận đấu (`duration_min`, chia theo thời gian 80/20 trên `2.431` ván Pro):**
  - `Baseline (Mean)`: Test $R^2 = -0,0002$, RMSE `5,305` phút.
  - **`Multiple Linear Regression (6 features)`**: Test $R^2 = \mathbf{0,0463}$, RMSE **`5,180`** phút, MAE **`4,026`** phút.
  - `Polynomial (deg=2)`: Train $R^2$ tăng lên `0,0585` nhưng Test $R^2$ giảm xuống `0,0343` (minh họa rõ overfitting đa thức); **`Lasso (L1)`** thu hồi khái quát hóa lên `0,0383` bằng cách ép về `0` các hệ số bậc hai nhiễu.

### 2.4. Chương 6 — Đối chứng Recommender (`CF` vs `CB` vs `Hybrid`, [ch6_cf_evaluation.json](ch6_cf_evaluation.json))
Chạy trên **đúng 299 ván / 2.990 truy vấn validation theo thời gian** của `evaluate_content_based.py`:

| Phương pháp Chương 6 | Recall@5 | Recall@10 | Precision@10 | MRR@10 | Macro Recall@10 (đều theo tướng) |
|---|---:|---:|---:|---:|---:|
| Popularity baseline | **46,52%** | **74,92%** | **0,0749** | 0,2582 | 44,20% |
| Content-Based (`content_based.py`) | 29,90% | 49,36% | 0,0494 | 0,1645 | 36,65% |
| **User-User CF** *(MỚI)* | 44,05% | 69,50% | 0,0695 | 0,2551 | 47,16% |
| **Item-Item CF** *(MỚI)* | 44,62% | 69,70% | 0,0697 | 0,2586 | **49,83%** |
| **Hybrid (`CB + Item-Item CF`)** *(MỚI)* | 44,75% | 71,20% | 0,0712 | **0,2607** | 49,30% |

- **Masked Utility Matrix RMSE (`log(1+picks)`) trên cả 5 vai trò:** cả **User-User CF** (`0,468–0,519`) lẫn **Item-Item CF** (`0,553–0,656`, độ phủ `97%–100%`) đều giảm sai số rõ rệt so với baseline trung bình toàn cục (`0,652–0,722`).
- **Kết luận đúng sách giáo khoa Chương 6:** `Item-Item CF` vượt `User-User CF` về Recall/MRR/Macro Recall@10; kết hợp **Hybrid (`CB + Item-Item CF`)** xử lý tốt nhóm cold-start và đạt **MRR@10 cao nhất (`0,2607`)**, đồng thời vượt xa Popularity về trung bình đều theo tướng (**`49,30%–49,83%`** vs `44,20%`).
- **Tích hợp trực tiếp vào Web Pro Draft (`DraftAdvisor::content_scores`, `HYBRID_CF_WEIGHT = 0.60`, `hybrid_cb_item_cf_v1`, 10/12/2026):** đối chứng trên toàn bộ **129 ván ALL 2026 (`1.229` lượt pick, `111` tướng)** so với `Content-Based` thuần (`CURR_CB` → `HIST_HYB60`): R@1 giữ `22,05%`, R@5 tăng `56,55% → 56,63%`, MRR@5 tăng `34,19% → 34,20%`, **Macro Top 5 tăng `38,92% → 39,09%`**, **Pha 2 tăng `54,72% → 55,15%`**, **Bot/Sup tăng `70,29% → 71,55%`**, `WLDS` MRR@5 tăng `35,52% → 35,60%` (`53/53` unit tests + `35/35` API tests PASS, `web/dist` build 0 lỗi).

---

## 3. Lệnh tái lập
```powershell
.\.venv\Scripts\python.exe src/02_preprocessing/course_methods_audit.py
.\.venv\Scripts\python.exe src/05_visualization/plot_advanced_course_figures.py
.\.venv\Scripts\python.exe src/06_machine_learning/course_ml_benchmark.py
.\.venv\Scripts\python.exe src/07_recommender/evaluate_cf_vs_cb.py
.\.venv\Scripts\python.exe -m unittest tests/test_course_methods.py -v
```
