# Chương 4: Học máy (`Machine Learning`)

> **Nguồn:** `docs/course_slides/Chapter 4_ Machine Learning.pdf` (Tổng cộng **80 slides**, từ Slide 1 đến Slide 80).
> **Mục đích tài liệu:** Ghi chép đầy đủ, chi tiết toàn bộ nội dung lý thuyết, công thức toán học, ví dụ số, sơ đồ minh họa và mã nguồn Python/Scikit-Learn trong bài giảng Chương 4 — Học máy.

---

## 1. Khái niệm cơ bản (`Basic concepts`) (Slides 1–18)

### 1.1. Học máy là gì? (`Machine learning`) (Slides 1–3)

- Trong ứng dụng khoa học dữ liệu (`data science`), học máy (`machine learning`) được xem là phương tiện để:
  1. **Xây dựng mô hình nhằm hiểu dữ liệu hiện có** (*building models to help understand existing data*).
  2. **Sử dụng các mô hình đó để dự đoán dữ liệu chưa từng thấy** (*using these models to predict unseen data*). (Slide 3)

### 1.2. Phân loại Học máy (`Categories of Machine Learning`) (Slides 4–8)

Ở mức nền tảng nhất, học máy được chia thành **4 loại chính** (Slide 4):
1. **Học có giám sát** (`Supervised learning`)
2. **Học không giám sát** (`Unsupervised learning`)
3. **Học bán giám sát** (`Semi-supervised learning`)
4. **Học tăng cường** (`Reinforcement learning`)

#### a) Học có giám sát (`Supervised learning`) (Slide 5)
- **Định nghĩa:** Mô hình hóa mối quan hệ giữa các **đặc trưng của dữ liệu** (`features of data`) và **nhãn đi kèm với dữ liệu** (`label associated with the data`). Khi mô hình đã được xác định, nó có thể dùng để gán nhãn cho dữ liệu mới chưa biết nhãn.
- **Hai bài toán chính:**
  - **Phân loại (`Classification`):** Nhãn đầu ra là các phạm trù rời rạc (*discrete categories*).
  - **Hồi quy (`Regression`):** Nhãn đầu ra là các đại lượng liên tục (*continuous quantities*).
- **Quy trình 2 giai đoạn (Sơ đồ Slide 5):**
  1. **Huấn luyện (`Training`):** `Training data` + `Framework code` $\rightarrow$ `Training process` $\rightarrow$ `Trained model`.
  2. **Suy luận (`Inference`):** `Input` đi qua ranh giới API (`API boundary`) vào `Inference process` (sử dụng `Trained model`) $\rightarrow$ trả về `Outputs` qua `API boundary`.

#### b) Học không giám sát (`Unsupervised learning`) (Slide 6)
- **Định nghĩa:** Mô hình hóa các đặc trưng của tập dữ liệu **không tham chiếu đến bất kỳ nhãn nào** (*without reference to any label*).
- **Hai tác vụ phổ biến:**
  - **Thuật toán phân cụm (`Clustering algorithms`):** Xác định các nhóm dữ liệu riêng biệt (*distinct groups of data*).
  - **Thuật toán giảm chiều (`Dimensionality reduction algorithms`):** Tìm kiếm biểu diễn gọn hơn của dữ liệu (*more brief representations of the data*).
- **Minh họa (Slide 6):**
  - *Figure 1:* Mô hình ML gom các điểm dữ liệu tương tự vào 3 cụm (`CLUSTER 1` màu xanh dương, `CLUSTER 2` màu tím, `CLUSTER 3` màu vàng).
  - *Figure 2:* Các nhóm cụm với đường ranh giới tự nhiên (*natural demarcations*) bao quanh từng cụm.

#### c) Học bán giám sát (`Semi-supervised learning`) (Slide 7)
- **Định nghĩa:** Kết hợp giữa học có giám sát và học không giám sát bằng cách sử dụng **cả dữ liệu có nhãn (`labeled data`) và dữ liệu không nhãn (`unlabeled data`)** để xây dựng mô hình.

#### d) Học tăng cường (`Reinforcement learning`) (Slide 8)
- **Cơ chế hoạt động theo chu trình tương tác:**
  1. Tác tử (`agent`) quan sát trạng thái hiện tại (`current state`) của môi trường (`environment`).
  2. Dựa trên chính sách (`policy`), tác tử chọn và thực hiện một hành động (`action`).
  3. Môi trường phản hồi lại hành động đó và chuyển sang một trạng thái mới (`new state`).
  4. Tác tử nhận được một tín hiệu phần thưởng (`reward signal`), phản ánh giá trị của trạng thái mới.
  5. Thông tin phần thưởng được dùng để cập nhật chính sách (`policy`) của tác tử, làm tăng khả năng chọn các hành động từng mang lại phần thưởng dương trong quá khứ.
- **Sơ đồ vòng lặp (Slide 8):** `AGENT` $\xrightarrow{\text{ACTION}}$ `ENVIRONMENT` $\xrightarrow{\text{REWARD}}$ `AGENT`.

| Loại học máy | Dữ liệu đầu vào | Mục tiêu / Tác vụ tiêu biểu |
|---|---|---|
| `Supervised learning` (Slide 5) | Đặc trưng + Nhãn (`labeled data`) | `Classification` (nhãn rời rạc), `Regression` (nhãn liên tục) |
| `Unsupervised learning` (Slide 6) | Chỉ có đặc trưng (`unlabeled data`) | `Clustering`, `Dimensionality reduction` |
| `Semi-supervised learning` (Slide 7) | Cả dữ liệu có nhãn và không nhãn | Tận dụng lượng lớn dữ liệu chưa gán nhãn kết hợp một phần dữ liệu có nhãn |
| `Reinforcement learning` (Slide 8) | Tương tác `state` – `action` – `reward` | Học `policy` tối ưu để tối đa hóa phần thưởng từ môi trường |

---

### 1.3. Đánh giá mô hình (`Model evaluation`) (Slides 9–10)

- **Tập giữ lại (`Holdout sets`) (Slide 9):**
  - Tách và giữ lại một tập con dữ liệu khỏi quá trình huấn luyện mô hình, sau đó dùng tập giữ lại này để kiểm tra hiệu năng của mô hình.
- **Kiểm định chéo (`Cross-validation`) (Slides 9–10):**
  - Khi tập dữ liệu huấn luyện ban đầu **nhỏ**, thực hiện một chuỗi các lần huấn luyện (*sequence of fits*) trong đó **mỗi tập con của dữ liệu đều lần lượt đóng vai trò vừa là tập huấn luyện (`training set`) vừa là tập kiểm định (`validation set`)**.
  - **Minh họa kiểm định chéo 5 phần (*Figure 5-23. Visualization of five-fold cross-validation*, Slide 10):**
    - Dữ liệu được chia thành 5 phần (folds) bằng nhau và chạy qua 5 lượt (`trial 1` đến `trial 5`).
    - Ở mỗi lượt, đúng 1 phần ($20\%$) khác nhau được chọn làm `validation set`, 4 phần còn lại ($80\%$) dùng làm tập huấn luyện:
      - `trial 1`: Fold 5 làm `validation set`, Folds 1–4 làm `train`.
      - `trial 2`: Fold 4 làm `validation set`, các fold còn lại làm `train`.
      - `trial 3`: Fold 3 làm `validation set`, các fold còn lại làm `train`.
      - `trial 4`: Fold 2 làm `validation set`, các fold còn lại làm `train`.
      - `trial 5`: Fold 1 làm `validation set`, Folds 2–5 làm `train`.

---

### 1.4. Quá khớp, chưa khớp và Đánh đổi Độ lệch – Phương sai (`Overfitting`, `Underfitting`, `Bias–Variance Trade-off`) (Slides 11–17)

#### a) Quá khớp (`Overfitting`) và Chưa khớp (`Underfitting`) (Slides 11–12)
- **Quá khớp (`Overfitting`) (Slide 11):**
  - Tạo ra một mô hình hoạt động **rất tốt trên dữ liệu huấn luyện** nhưng **tổng quát hóa kém trên dữ liệu mới** (*performs well on the data you train it on but generalizes poorly to any new data*).
  - Hai ý ngắn được nêu trên Slide 11:
    - `Simple model` (hướng xử lý: ưu tiên mô hình đơn giản hơn để tránh khớp nhiễu).
    - `Small dataset` (nguyên nhân phổ biến: tập dữ liệu nhỏ khiến mô hình dễ học thuộc nhiễu).
- **Chưa khớp (`Underfitting`) (Slide 12):**
  - Tạo ra một mô hình hoạt động **không tốt ngay cả trên tập huấn luyện** (*doesn't perform well even on the training data*). Thông thường khi gặp hiện tượng này, ta nhận thấy mô hình chưa đủ tốt và tiếp tục tìm kiếm mô hình tốt hơn.

#### b) Độ lệch (`Bias`) và Phương sai (`Variance`) (Slides 13–14)
- **Độ lệch (`Bias`) (Slide 13):**
  - Là sai số giữa **giá trị dự đoán trung bình** của mô hình và **giá trị thực tế** (*the error between the average predicted value of the model and the actual value*):
    $$\text{Bias} = E\left[\hat{f}(x)\right] - f(x)$$
  - **Độ lệch cao (`High bias`):** Mô hình bị `underfit`, không nắm bắt được độ phức tạp của dữ liệu.
  - **Độ lệch thấp (`Low bias`):** Mô hình đủ linh hoạt để biểu diễn tốt dữ liệu.
- **Phương sai (`Variance`) (Slide 14):**
  - Đo lường mức độ **thay đổi dự đoán của mô hình** nếu huấn luyện nó trên các tập huấn luyện khác nhau (*measure how much a model's predictions would change if we trained it on different training sets*).
  - **Phương sai cao (`High variance`):** Dự đoán của mô hình dao động mạnh tùy thuộc vào tập dữ liệu huấn luyện.
  - **Phương sai thấp (`Low variance`):** Dự đoán ổn định qua các tập huấn luyện khác nhau.

#### c) Chọn mô hình tốt nhất và Đánh đổi `Bias–Variance` (Slides 15–17)
- **Tổng kết `Bias vs Variance` (Slide 15):**
  - `Bias`: Sai số xuất phát từ các giả định sai (mô hình **quá đơn giản**).
  - `Variance`: Sai số xuất phát từ việc quá nhạy cảm với dữ liệu huấn luyện (mô hình **quá phức tạp**).
  - **Mục tiêu chọn mô hình tốt nhất (`Selecting the Best Model`):** Tìm điểm cân bằng phù hợp trong đánh đổi độ lệch – phương sai (*bias–variance tradeoff*).
- **Minh họa định lượng bằng điểm $R^2$ (`R² score`) (Slides 16–17):**
  - **Ý nghĩa của $R^2$ (Slide 17):** Điểm $R^2$ đo lường mức độ hoạt động tốt của mô hình so với một mô hình đơn giản chỉ dự đoán giá trị trung bình của biến mục tiêu (*measures how well a model performs relative to a simple mean of the target values*).
  - **Mô hình độ lệch cao (`High-bias model: Underfits the data`, Slide 16):**
    - Dữ liệu thực tế phi tuyến/phức tạp nên mô hình đường thẳng (`straight-line model`) không mô tả tốt dữ liệu $\Rightarrow$ mô hình bị `underfit` (độ lệch cao).
    - Ví dụ số trên đồ thị Slide 16: `training score` $R^2 = 0.70$, `validation score` $R^2 = 0.74$.
  - **Mô hình phương sai cao (`High-variance model: Overfits the data`, Slide 17):**
    - Mô hình đa thức bậc rất cao khớp gần như hoàn hảo với điểm huấn luyện (màu xanh) nhưng dao động dữ dội ở ngoài các điểm huấn luyện và hoạt động tệ hại trên tập kiểm định (màu đỏ) $\Rightarrow$ mô hình bị `overfit` (phương sai cao).
    - Ví dụ số trên đồ thị Slide 17: `training score` $R^2 = 0.98$, `validation score` $R^2 = -1.8 \times 10^{9}$ (`-1.8e+09`).

---

### 1.5. Chọn mô hình tốt nhất trong thực tế: Tìm kiếm lưới (`Grid Search`) (Slide 18)

- Scikit-Learn cung cấp công cụ tự động kiểm định và chọn siêu tham số mô hình (Slide ghi module `grid_search`, trong mã nguồn sử dụng `sklearn.model_selection.GridSearchCV`).
- **Ví dụ mã nguồn trên tập `iris` với SVM (Slide 18):**

```python
from sklearn import svm, datasets
from sklearn.model_selection import GridSearchCV

iris = datasets.load_iris()
parameters = {'kernel': ('linear', 'rbf'), 'C': [1, 10]}
svc = svm.SVC()
clf = GridSearchCV(svc, parameters)
clf.fit(iris.data, iris.target)
sorted(clf.cv_results_.keys())
```

- Lưới tham số thử tất cả $2 \times 2 = 4$ tổ hợp (`kernel` $\in \{\text{'linear'}, \text{'rbf'}\}$, `C` $\in \{1, 10\}$) kèm kiểm định chéo, kết quả lưu trong `clf.cv_results_`.

---

## 2. Kỹ thuật đặc trưng (`Feature engineering`) (Slides 19–26)

### 2.1. Tổng quan (Slides 19–20)

- **Định nghĩa (`Feature engineering`):** Lấy các thông tin bạn có về bài toán và **biến đổi chúng thành các con số** để xây dựng **ma trận đặc trưng** (`feature matrix`). (Slide 20)
- **4 loại dữ liệu phổ biến cần xử lý đặc trưng (Slides 19–20):**
  1. Dữ liệu phân loại (`Categorical features` / `categorical data`)
  2. Dữ liệu văn bản (`Text features` / `textual data`)
  3. Dữ liệu hình ảnh (`Image features` / `images`)
  4. Đặc trưng dẫn xuất (`Derived features` / `derived data`)

---

### 2.2. Đặc trưng phân loại (`Categorical Features`) (Slides 21–22)

**Dữ liệu ví dụ:**
```python
data = [
    {'price': 850000, 'rooms': 4, 'neighborhood': 'Queen Anne'},
    {'price': 700000, 'rooms': 3, 'neighborhood': 'Fremont'},
    {'price': 650000, 'rooms': 3, 'neighborhood': 'Wallingford'},
    {'price': 600000, 'rooms': 2, 'neighborhood': 'Fremont'}
]
```

1. **Ánh xạ số trực tiếp (`Numerical mapping`) — KHÔNG NÊN DÙNG cho biến định danh (Slide 21):**
   - Ví dụ gán `{'Queen Anne': 1, 'Fremont': 2, 'Wallingford': 3}`.
   - **Vấn đề:** Các mô hình trong thư viện ML đặt giả định cơ bản rằng đặc trưng số phản ánh **đại lượng đại số** (*algebraic quantities*, có thứ tự và phép cộng/trừ như `Queen Anne < Fremont < Wallingford` hay `Wallingford - Fremont = Queen Anne`) $\Rightarrow$ **không hợp lý** (*not make much sense*).

2. **Mã hóa One-Hot (`One-hot encoding`) (Slide 22):**
   - Tạo thêm các cột nhị phân cho biết sự **có mặt (`1`)** hoặc **vắng mặt (`0`)** của từng hạng mục.
   - **Mã nguồn với `DictVectorizer`:**
     ```python
     from sklearn.feature_extraction import DictVectorizer
     vec = DictVectorizer(sparse=False, dtype=int)
     vec.fit_transform(data)
     ```
   - **Ma trận kết quả** (thứ tự cột: `neighborhood=Fremont`, `neighborhood=Queen Anne`, `neighborhood=Wallingford`, `price`, `rooms`):
     ```text
     array([[     0,      1,      0, 850000,      4],
            [     1,      0,      0, 700000,      3],
            [     0,      0,      1, 650000,      3],
            [     1,      0,      0, 600000,      2]], dtype=int64)
     ```

---

### 2.3. Đặc trưng văn bản (`Text Features`) (Slides 23–24)

**Tập mẫu văn bản:** `sample = ['problem of evil', 'evil queen', 'horizon problem']`

1. **Đếm từ (`Word counts`) với `CountVectorizer` (Slide 23):**
   - Lấy từng đoạn văn bản, đếm số lần xuất hiện của mỗi từ trong đó và đưa vào bảng.
   - Kết quả là một **ma trận thưa (`sparse matrix`)** ghi nhận tần suất xuất hiện của từng từ.
   - **Mã nguồn:**
     ```python
     from sklearn.feature_extraction.text import CountVectorizer
     import pandas as pd
     sample = ['problem of evil', 'evil queen', 'horizon problem']
     vec = CountVectorizer()
     X = vec.fit_transform(sample)
     pd.DataFrame(X.toarray(), columns=vec.get_feature_names())
     ```
   - **Bảng kết quả (`Out[8]`, Slide 23):**

     | Văn bản | `evil` | `horizon` | `of` | `problem` | `queen` |
     |---|---:|---:|---:|---:|---:|
     | `0` (`problem of evil`) | 1 | 0 | 1 | 1 | 0 |
     | `1` (`evil queen`) | 1 | 0 | 0 | 0 | 1 |
     | `2` (`horizon problem`) | 0 | 1 | 0 | 1 | 0 |

2. **TF–IDF (`Term frequency–inverse document frequency`) với `TfidfVectorizer` (Slide 24):**
   - Đánh trọng số cho số lần đếm từ dựa trên thước đo mức độ thường xuyên xuất hiện của từ đó trong toàn bộ tập tài liệu (*weights the word counts by a measure of how often they appear in the documents*) — từ xuất hiện ở ít văn bản hơn (như `of`, `queen`, `horizon`) sẽ có trọng số cao hơn từ lặp lại ở nhiều văn bản (như `evil`, `problem`).
   - **Mã nguồn:**
     ```python
     from sklearn.feature_extraction.text import TfidfVectorizer
     vec = TfidfVectorizer()
     X = vec.fit_transform(sample)
     pd.DataFrame(X.toarray(), columns=vec.get_feature_names())
     ```
   - **Bảng kết quả (`Out[9]`, Slide 24):**

     | Văn bản | `evil` | `horizon` | `of` | `problem` | `queen` |
     |---|---:|---:|---:|---:|---:|
     | `0` (`problem of evil`) | 0.517856 | 0.000000 | 0.680919 | 0.517856 | 0.000000 |
     | `1` (`evil queen`) | 0.605349 | 0.000000 | 0.000000 | 0.000000 | 0.795961 |
     | `2` (`horizon problem`) | 0.000000 | 0.795961 | 0.000000 | 0.605349 | 0.000000 |

---

### 2.4. Đặc trưng ảnh (`Image Features`) (Slide 25)

1. **Đặc trưng mức thấp (`Low-Level Features` — thủ công / `hand-crafted`):** Trích xuất trực tiếp từ các giá trị điểm ảnh (*pixel values*).
2. **Đặc trưng mức cao (`High-Level Features` — học sâu / `deep learning`):** Được học tự động bởi mạng nơ-ron tích chập (*neural networks — CNNs*).

---

### 2.5. Đặc trưng dẫn xuất (`Derived Features`) (Slide 26)

- Là loại đặc trưng hữu ích được **tính toán/dẫn xuất bằng toán học** từ các đặc trưng đầu vào sẵn có.
- **Ví dụ:** Từ đặc trưng đầu vào $x$, tạo các đặc trưng dẫn xuất đơn giản như $x^2, x^3$.

---

## 3. Học có giám sát (`Supervised learning`) (Slides 27–75)

Chương 4 trình bày 5 nhóm phương pháp học có giám sát chính (Slide 27):
1. `Naive Bayes Classification` (Slides 27–32)
2. `Linear Regression` (Slides 33–44)
3. `Support Vector Machines` (Slides 45–57)
4. `Decision Trees` (Slides 58–61)
5. `Ensemble learning methods` (Slides 62–75)

---

### 3.1. Phân loại Naive Bayes (`Naive Bayes Classification`) (Slides 27–32)

#### a) Cơ sở toán học: Định lý Bayes (Slide 28)
- Bộ phân loại Naive Bayes dựa trên **định lý Bayes (`Bayes theorem`)**, tìm xác suất hậu nghiệm của một nhãn $L$ khi quan sát tập đặc trưng `features`:
  $$P(L \mid \text{features}) = \frac{P(\text{features} \mid L)\, P(L)}{P(\text{features})}$$

#### b) Công thức phân loại văn bản Naive Bayes & Làm mịn (`Smoothing`) (Slide 29)
- Chọn lớp $c_{NB} \in C$ tối đa hóa tích giữa xác suất tiên nghiệm và các xác suất có điều kiện của từng từ tại mỗi vị trí trong văn bản (giả định độc lập có điều kiện giữa các từ):
  $$c_{NB} = \underset{c_j \in C}{\operatorname{argmax}}\; P(c_j) \prod_{i \in \text{positions}} P(w_i \mid c_j)$$
- **Ước lượng xác suất tiên nghiệm (`Prior`):**
  $$P(c_j) \leftarrow \frac{|\text{docs}_j|}{|\text{total \# documents}|}$$
- **Ước lượng khả năng (`Likelihood`) có làm mịn cộng-$\alpha$ (`additive smoothing`):**
  $$P(w_k \mid c_j) \leftarrow \frac{n_k + \alpha}{n + \alpha\,|\text{Vocabulary}|}$$
  trong đó:
  - $n_k$: số lần xuất hiện của từ $w_k$ trong tất cả các tài liệu thuộc lớp $c_j$;
  - $n$: tổng số từ (tính cả lặp) trong tất cả các tài liệu thuộc lớp $c_j$;
  - $|\text{Vocabulary}| = |V|$: kích thước tập từ vựng (số từ phân biệt trong tập huấn luyện);
  - $\alpha$: tham số làm mịn (với làm mịn cộng-1 / Laplace thì $\alpha = 1$).

#### c) Ví dụ tính tay phân tích cảm xúc với làm mịn cộng-1 (`add-1 smoothing`) (Slides 30–31)

**Bảng dữ liệu bài toán (Slide 30):**

| Tập | Nhãn (`Cat`) | Văn bản (`Documents`) |
|---|---|---|
| Training | `-` | `just plain boring` |
| Training | `-` | `entirely predictable and lacks energy` |
| Training | `-` | `no surprises and very few laughs` |
| Training | `+` | `very powerful` |
| Training | `+` | `the most fun film of the summer` |
| **Test** | **`?`** | **`predictable with no fun`** |

**4 bước giải chi tiết (Slide 31):**

1. **Tính xác suất tiên nghiệm (`Prior`) từ tập huấn luyện:**
   $$\hat{P}(c_j) = \frac{N_{c_j}}{N_{\text{total}}} \implies P(-) = \frac{3}{5}, \qquad P(+) = \frac{2}{5}$$
2. **Loại bỏ từ ngoài từ vựng — Drop `"with"`:**
   - Từ `"with"` không xuất hiện trong tập huấn luyện nên bị bỏ qua khi tính xác suất cho câu test $S = (\text{"predictable"}, \text{"no"}, \text{"fun"})$.
   - Thống kê tập huấn luyện: tổng số từ trong lớp `-` là $3 + 5 + 6 = 14$; tổng số từ trong lớp `+` là $2 + 7 = 9$; kích thước từ vựng phân biệt $|V| = 20$.
3. **Tính xác suất khả năng (`Likelihoods`) với làm mịn cộng-1 ($\alpha = 1$):**
   $$p(w_i \mid c) = \frac{\text{count}(w_i, c) + 1}{\left(\sum_{w \in V} \text{count}(w, c)\right) + |V|}$$
   - Với lớp `-` (mẫu số $14 + 20 = 34$):
     $$P(\text{"predictable"} \mid -) = \frac{1 + 1}{14 + 20} = \frac{2}{34}, \quad P(\text{"no"} \mid -) = \frac{1 + 1}{14 + 20} = \frac{2}{34}, \quad P(\text{"fun"} \mid -) = \frac{0 + 1}{14 + 20} = \frac{1}{34}$$
   - Với lớp `+` (mẫu số $9 + 20 = 29$):
     $$P(\text{"predictable"} \mid +) = \frac{0 + 1}{9 + 20} = \frac{1}{29}, \quad P(\text{"no"} \mid +) = \frac{0 + 1}{9 + 20} = \frac{1}{29}, \quad P(\text{"fun"} \mid +) = \frac{1 + 1}{9 + 20} = \frac{2}{29}$$
4. **Chấm điểm câu test (`Scoring the test set`):**
   $$P(-)P(S \mid -) = \frac{3}{5} \times \frac{2 \times 2 \times 1}{34^3} \approx 6.1 \times 10^{-5}$$
   $$P(+)P(S \mid +) = \frac{2}{5} \times \frac{1 \times 1 \times 2}{29^3} \approx 3.2 \times 10^{-5}$$
   - **Kết luận:** Vì $P(-)P(S \mid -) > P(+)P(S \mid +)$, mô hình phân loại câu test `"predictable with no fun"` thuộc nhãn **`-` (tiêu cực)**.

#### d) Ưu điểm của Naive Bayes (Slide 32)
- Cực kỳ nhanh trong cả hai pha huấn luyện (`training`) và dự đoán (`prediction`).
- Cung cấp trực tiếp dự đoán dạng xác suất (`probabilistic prediction`).
- Thường rất dễ diễn giải (`easily interpretable`).
- Có rất ít (hoặc không có) tham số cần tinh chỉnh (`tunable parameters`).
- $\Rightarrow$ **Lựa chọn tuyệt vời làm mô hình phân loại cơ sở ban đầu (`initial baseline classification`)**.

---

### 3.2. Hồi quy tuyến tính (`Linear Regression`) (Slides 33–44)

Nội dung gồm 3 phần (Slides 33–34, 40, 43):
1. Hồi quy tuyến tính đơn giản (`Simple Linear Regression`)
2. Hồi quy hàm cơ sở (`Basis Function Regression`)
3. Điều chuẩn (`Regularization`)

#### a) Hồi quy tuyến tính đơn giản (`Simple Linear Regression`) (Slides 34–39)
- **Dạng mô hình đường thẳng (Slide 35):**
  $$y = \beta x + \alpha$$
  trong đó $\beta$ là **hệ số góc (`slope`)** và $\alpha$ là **hệ số chặn (`intercept`)**.
- **Mục tiêu:** Ước lượng $\beta$ và $\alpha$ từ dữ liệu.
- **Hàm mất mát và nghiệm Bình phương tối thiểu (`Least Squares`, Slide 36):**
  - Dự đoán: $\hat{y}_i = \beta x_i + \alpha$.
  - Sai số từng điểm: $e_i = y_i - \hat{y}_i = y_i - (\beta x_i + \alpha)$.
  - **Tổng bình phương sai số (`Sum of Squared Errors` — SSE):**
    $$\text{SSE}(\alpha, \beta) = \sum_{i} \left(y_i - (\beta x_i + \alpha)\right)^2$$
  - **Nghiệm tối thiểu hóa SSE (`least_squares_fit`):**
    $$\beta = \text{corr}(x, y) \cdot \frac{\sigma_y}{\sigma_x}, \qquad \alpha = \bar{y} - \beta \bar{x}$$
  - **Mã nguồn Python cài đặt từ đầu (Slide 36):**
    ```python
    def predict(alpha, beta, x_i):
        return beta * x_i + alpha

    def error(alpha, beta, x_i, y_i):
        return y_i - predict(alpha, beta, x_i)

    def sum_of_squared_errors(alpha, beta, x, y):
        return sum(error(alpha, beta, x_i, y_i) ** 2 for x_i, y_i in zip(x, y))

    def least_squares_fit(x, y):
        beta = correlation(x, y) * standard_deviation(y) / standard_deviation(x)
        alpha = mean(y) - beta * mean(x)
        return alpha, beta
    ```
- **Đánh giá độ phù hợp mô hình bằng $R^2$ (`r_squared`, Slide 37):**
  - **Tổng bình phương toàn phần (`Total Sum of Squares` — SST):**
    $$\text{SST} = \sum_{i} (y_i - \bar{y})^2$$
  - **Hệ số xác định $R^2$:**
    $$R^2 = 1 - \frac{\text{SSE}}{\text{SST}} = 1 - \frac{\sum_{i} (y_i - \hat{y}_i)^2}{\sum_{i} (y_i - \bar{y})^2}$$
    *(Giá trị $R^2$ càng cao, mô hình khớp dữ liệu càng tốt.)*
  - **Mã nguồn Python (Slide 37):**
    ```python
    def de_mean(xs):
        x_bar = mean(xs)
        return [x - x_bar for x in xs]

    def total_sum_of_squares(y):
        return sum(v ** 2 for v in de_mean(y))

    def r_squared(alpha, beta, x, y):
        # The higher R2 is, the better our model fits the data
        return 1.0 - (sum_of_squared_errors(alpha, beta, x, y) / total_sum_of_squares(y))
    ```
- **Thực hành với Scikit-Learn (`LinearRegression`, Slide 38):**
  ```python
  rng = np.random.RandomState(1)
  x = 10 * rng.rand(50)
  y = 2 * x - 5 + rng.randn(50)
  plt.scatter(x, y)

  from sklearn.linear_model import LinearRegression
  model = LinearRegression(fit_intercept=True)
  model.fit(x[:, np.newaxis], y)
  xfit = np.linspace(0, 10, 1000)
  yfit = model.predict(xfit[:, np.newaxis])
  plt.scatter(x, y)
  plt.plot(xfit, yfit)
  ```
- **Hồi quy tuyến tính đa chiều (`Multidimensional linear models`, Slide 39):**
  - `LinearRegression` mở rộng cho nhiều biến đầu vào:
    $$y = a_0 + a_1 x_1 + a_2 x_2 + \cdots$$
  - Tương đương với việc khớp một **mặt phẳng (`plane`)** vào các điểm trong không gian 3 chiều, hoặc một **siêu phẳng (`hyper-plane`)** trong không gian nhiều chiều hơn.

#### b) Hồi quy hàm cơ sở (`Basis Function Regression`) (Slides 40–42)
- **Ý tưởng (Slide 41):** Tăng độ phức tạp cho mô hình tuyến tính bằng cách bổ sung các **đặc trưng phi tuyến** của dữ liệu đầu vào — tiêu biểu là **hàm cơ sở đa thức (`Polynomial basis functions`)**.
- **Ví dụ biến đổi với `PolynomialFeatures(2)` (Slide 42):**
  ```python
  import numpy as np
  from sklearn.preprocessing import PolynomialFeatures

  X = np.arange(6).reshape(3, 2)
  poly = PolynomialFeatures(2)
  poly.fit_transform(X)
  ```
  - **Đầu vào `X`:**
    $$\begin{bmatrix} 0 & 1 \\ 2 & 3 \\ 4 & 5 \end{bmatrix}$$
  - **Đầu ra `poly.fit_transform(X)`** tương ứng phép biến đổi $(X_1, X_2) \mapsto (1,\, X_1,\, X_2,\, X_1^2,\, X_1 X_2,\, X_2^2)$ *(lưu ý: văn bản trên Slide 42 có lỗi đánh máy nhỏ ghi `X1¹` thay vì $X_1^2$, nhưng kết quả số thực tế là $0^2=0,\; 2^2=4,\; 4^2=16$)*:
    ```text
    array([[ 1.,  0.,  1.,  0.,  0.,  1.],
           [ 1.,  2.,  3.,  4.,  6.,  9.],
           [ 1.,  4.,  5., 16., 20., 25.]])
    ```

#### c) Điều chuẩn (`Regularization`) (Slides 43–44)
- **Mục tiêu (Slide 44):** Phạt các giá trị quá lớn của tham số mô hình (*penalizing large values of the model parameters*, tài liệu minh họa tham chiếu `regulation.py`) để chống quá khớp.
- **1. Hồi quy Ridge (`Ridge regression` / `L2 regularization` / `Tikhonov regularization`):**
  - Phạt **tổng bình phương (chuẩn $L_2$)** của các hệ số mô hình:
    $$P = \alpha \sum_{n=1}^{N} \theta_n^2$$
    trong đó $\alpha$ là tham số tự do kiểm soát cường độ phạt (*controls the strength of the penalty*).
- **2. Điều chuẩn Lasso (`Lasso regularization` / `L1`):**
  - Phạt **tổng giá trị tuyệt đối (chuẩn $L_1$)** của các hệ số hồi quy:
    $$P = \alpha \sum_{n=1}^{N} |\theta_n|$$

---

### 3.3. Máy vector hỗ trợ (`Support Vector Machines` — SVM) (Slides 45–57)

#### a) Ý tưởng cốt lõi: Tối đa hóa lề (`Margin`) và Vector hỗ trợ (`Support Vectors`) (Slides 45–48)
- **Vấn đề của bộ phân loại phân biệt tuyến tính (`linear discriminative classifier`, Slide 46):**
  - Một bộ phân loại tuyến tính cố gắng vẽ một đường thẳng tách hai lớp dữ liệu.
  - **Vấn đề:** Có **nhiều hơn một** đường phân tách có thể phân loại hoàn hảo hai lớp trên tập huấn luyện; nhưng một điểm dữ liệu mới (ký hiệu dấu `X` đỏ trên hình Slide 46) có thể bị gán nhãn khác nhau tùy vào đường thẳng nào được chọn!
- **Giải pháp của SVM (Slides 47–48):**
  - Thay vì vẽ một đường có bề rộng bằng 0, SVM vẽ quanh mỗi đường phân tách một **lề (`margin`)** có bề rộng tối đa cho đến khi chạm điểm dữ liệu gần nhất. (Slide 47)
  - Đường phân tách **tối đa hóa bề rộng lề** được chọn làm mô hình tối ưu. (Slides 47–48)
  - Một vài điểm huấn luyện nằm **chạm đúng biên của lề** (được khoanh tròn trên hình Slide 48) được gọi là các **vector hỗ trợ (`support vectors`)**.

#### b) Cài đặt SVM tuyến tính trong Scikit-Learn (Slide 49)
```python
from sklearn import svm
from sklearn.datasets import make_blobs

# we create 40 separable points
X, y = make_blobs(n_samples=40, centers=2, random_state=6)

# fit the model, don't regularize for illustration purposes
clf = svm.SVC(kernel="linear", C=1000)
clf.fit(X, y)

# get support vectors
print(clf.support_vectors_)
# get indices of support vectors
print(clf.support_)
# get number of support vectors for each class
print(clf.n_support_)
```

#### c) Vượt ra ngoài biên tuyến tính: Phép biến đổi hạt nhân (`Kernel transformation`) (Slides 50–52)
- **Vấn đề (Slide 50):** Khi dữ liệu **không tách được tuyến tính** (*not linearly separable* — minh họa bằng 2 vòng tròn đồng tâm: cụm điểm vàng ở giữa và vòng tròn điểm đỏ bao quanh), không có đường thẳng nào trong mặt phẳng 2D tách được hai lớp.
- **Giải pháp (`Radial Basis Function` — RBF, Slide 51):**
  - Chiếu dữ liệu lên một **không gian chiều cao hơn** sao cho một bộ phân tách tuyến tính trở nên đủ để phân loại.
  - Sử dụng hàm cơ sở xuyên tâm (`Radial basis function`):
    $$r = \exp\left(-\sum_j x_j^2\right) \quad \text{(mã: } \texttt{r = np.exp(-(X ** 2).sum(1))} \text{)}$$
  - Với chiều bổ sung $r$ này, cụm điểm vàng ở tâm được đẩy lên cao ($r \approx 0.9\text{–}1.0$) trong khi vòng đỏ bên ngoài nằm thấp ($r \approx 0.2\text{–}0.5$) $\Rightarrow$ dữ liệu trở nên **tách được tuyến tính một cách tầm thường** trong không gian 3D (hình trái Slide 51), tương ứng với biên quyết định dạng vòng tròn khép kín và các vector hỗ trợ trên biên trong 2D (hình phải Slide 51).
- **Mã nguồn SVM với hạt nhân RBF (Slide 52):**
  ```python
  from sklearn import svm
  from sklearn.datasets import make_circles

  X, y = make_circles(100, factor=.1, noise=.1)
  clf = svm.SVC(kernel="rbf", C=1000)
  clf.fit(X, y)
  ```

#### d) Tinh chỉnh SVM: Làm mềm lề (`Softening margins`) và tham số `C` (Slides 53–55)
- **Vấn đề (Slide 53):** Nếu hai lớp dữ liệu có sự **chồng lấn (`overlap`)** với nhau, không tồn tại lề cứng tách tuyệt đối.
- **Cơ chế làm mềm lề (Slide 54):**
  - SVM "làm mềm" lề (*softens the margin*), tức là cho phép một số điểm dữ liệu lấn vào bên trong vùng lề nếu điều đó giúp đạt độ khớp tổng thể tốt hơn.
  - Độ cứng của lề được điều khiển bởi tham số điều chỉnh **`C`**:
    - **`C` rất lớn:** Lề **cứng (`hard`)**, các điểm không được phép nằm trong lề.
    - **`C` nhỏ hơn:** Lề **mềm (`softer`)**, bề rộng lề mở rộng và bao trùm lên một số điểm.
- **Minh họa (*Figure 5-63. The effect of the C parameter on the support vector fit*, Slide 55):**
  - Trái (`C = 10.0`): Lề rất hẹp, chỉ có 4 vector hỗ trợ nằm sát biên.
  - Phải (`C = 0.1`): Lề rộng hơn hẳn, có nhiều điểm nằm trong vùng lề trở thành vector hỗ trợ.

#### e) Ưu điểm và Nhược điểm của SVM (Slides 56–57)
- **Ưu điểm (Slide 56):**
  - Mô hình rất gọn nhẹ (`compact`), tiêu tốn rất ít bộ nhớ (chỉ cần lưu các support vectors).
  - Sau khi đã huấn luyện, pha dự đoán **rất nhanh**.
  - Hoạt động tốt với **dữ liệu nhiều chiều (`high-dimensional data`)**.
  - Kết hợp với phương pháp hạt nhân (`kernel methods`) giúp dễ dàng thích ứng với nhiều loại dữ liệu khác nhau.
- **Nhược điểm (Slide 57):**
  - Khi số lượng mẫu huấn luyện **lớn**, chi phí tính toán có thể trở nên **quá đắt đỏ (`prohibitive`)**.
  - Kết quả phụ thuộc rất mạnh vào việc chọn tham số làm mềm lề **`C`** phù hợp.
  - Kết quả **không có cách diễn giải xác suất trực tiếp** (*no direct probabilistic interpretation*). Có thể ước lượng xác suất thông qua kiểm định chéo nội bộ (tham số `probability` của `SVC`), nhưng bước ước lượng bổ sung này tốn kém chi phí tính toán.

---

### 3.4. Cây quyết định (`Decision Trees`) (Slides 58–61)

#### a) Khái niệm và Cấu trúc (Slide 59)
- **Cây quyết định (`Decision tree`)** sử dụng cấu trúc cây để biểu diễn các nhánh/đường đi quyết định khả dĩ và một kết quả đầu ra cho mỗi đường đi.
- Để xây dựng cây, cần quyết định **nên hỏi câu hỏi nào và theo thứ tự nào**.
- Lý tưởng nhất là chọn những câu hỏi mà câu trả lời cung cấp **nhiều thông tin nhất** về điều cây cần dự đoán.
- Khái niệm "mức độ thông tin" (*how much information*) được lượng hóa bằng **`Entropy`**.
- **Ví dụ sơ đồ cây quyết định (*Should I accept this new job offer?*, Slide 59):**
  - **Nút gốc (`Root node`) / Các nút quyết định (`Decision nodes`):**
    1. `Salary at least $50,000`?
       - `No` $\rightarrow$ `Decline offer` (**Nút lá / `Leaf node`**)
       - `Yes` $\rightarrow$ `Commute more than 1h`?
         - `Yes` $\rightarrow$ `Decline offer` (`Leaf node`)
         - `No` $\rightarrow$ `Offers free coffee`?
           - `Yes` $\rightarrow$ `Accept offer` (`Leaf node`)
           - `No` $\rightarrow$ `Decline offer` (`Leaf node`)

#### b) Thuật toán ID3 (`ID3 Algorithm`) (Slide 60)
1. Chọn thuộc tính $A$ là thuộc tính quyết định "tốt nhất" cho nút tiếp theo dựa trên **`Entropy`**.
2. Gán $A$ làm thuộc tính quyết định cho nút đó.
3. Với mỗi giá trị của $A$, tạo một nút con (`descendant`) mới.
4. Chia tập mẫu huấn luyện xuống các nút lá tương ứng theo giá trị của thuộc tính $A$.
5. Nếu tất cả các mẫu huấn luyện tại nút đã được phân loại hoàn hảo (cùng một giá trị thuộc tính đích) thì **dừng**, ngược lại **lặp lại đệ quy** trên các nút lá mới.

#### c) Cài đặt trong Scikit-Learn (Slide 61)
```python
from sklearn.datasets import load_iris
from sklearn.tree import DecisionTreeClassifier

iris = load_iris()
X = iris.data
y = iris.target
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3)

clf = DecisionTreeClassifier(random_state=0)
clf = clf.fit(X_train, y_train)
y_pred = clf.predict(X_test)
```

---

### 3.5. Phương pháp học kết hợp (`Ensemble learning methods`) (Slides 62–75)

#### a) Tổng quan (Slides 62–63)
- **Định nghĩa:** Phương pháp học kết hợp bao gồm một **tập hợp các bộ phân loại (`set of classifiers`)**, và các dự đoán của chúng được **tổng hợp lại** để xác định kết quả phổ biến/tốt nhất.
- **3 phương pháp phổ biến (Slide 63):**
  1. `Bagging`
  2. `Stacking`
  3. `Boosting`

#### b) `Bagging` và Rừng ngẫu nhiên (`Random Forest`) (Slides 64–68)

- **Nguyên lý `Bagging` (Slides 64–65):**
  - **Dữ liệu (`Bootstrapped samples`):** Lấy ngẫu nhiên các mẫu dữ liệu từ tập huấn luyện **có hoàn lại (`with replacement`)** để tạo nhiều tập con.
  - **Huấn luyện (`Train`):** Các mô hình cơ sở (`Base learners`) được huấn luyện **độc lập (`independently`)** trên các mẫu bootstrap khác nhau.
  - **Tổng hợp dự đoán:** Tùy bài toán, lấy **trung bình (`average`)** (hồi quy) hoặc **bỏ phiếu đa số (`majority`)** (phân loại) để thu được ước lượng chính xác hơn.
  - **Sơ đồ minh họa (Slide 65):** `Training data` $\rightarrow$ 3 tập `Bootstrapped samples` $\rightarrow$ `Learner 1` (`Yes`), `Learner 2` (`Yes`), `Learner 3` (`No`) $\rightarrow$ tổng hợp (`+`) $\rightarrow$ `Ensemble prediction`: `Yes`.
- **Mã nguồn `BaggingClassifier` (Slide 66):**
  ```python
  from sklearn.svm import SVC
  from sklearn.ensemble import BaggingClassifier
  from sklearn.datasets import make_classification

  X, y = make_classification(n_samples=100, n_features=4,
                             n_informative=2, n_redundant=0,
                             random_state=0, shuffle=False)
  clf = BaggingClassifier(estimator=SVC(),
                          n_estimators=10, random_state=0).fit(X, y)
  clf.predict([[0, 0, 0, 0]])
  ```

- **Rừng ngẫu nhiên (`Random Forest`) — Mở rộng của `Bagging` (Slides 67–68):**
  - **Dữ liệu:**
    - Chọn ngẫu nhiên các mẫu từ tập huấn luyện **có hoàn lại** để tạo mẫu huấn luyện cho từng cây.
    - Khoảng **một phần ba ($1/3$)** dữ liệu không được chọn vào mẫu huấn luyện được tách riêng làm dữ liệu kiểm tra, gọi là mẫu **ngoài túi (`out-of-bag` — `oob`)**.
  - **Lấy mẫu đặc trưng (`Feature bagging`):** Tạo các tập con đặc trưng ngẫu nhiên (*random subsets of features*).
  - **Huấn luyện & Dự đoán:**
    - Các cây quyết định được huấn luyện **độc lập** trên từng mẫu dữ liệu ngẫu nhiên với tập con đặc trưng ngẫu nhiên.
    - Bài toán **hồi quy (`regression`)**: lấy **trung bình** dự đoán của các cây quyết định riêng lẻ.
    - Bài toán **phân loại (`classification`)**: **bỏ phiếu đa số (`majority vote`)** quyết định lớp dự đoán.
    - Mẫu **`oob`** được dùng cho kiểm định chéo (*cross-validation*) để đánh giá và hoàn thiện dự đoán.
  - **Mã nguồn `RandomForestClassifier` (Slide 68):**
    ```python
    from sklearn import datasets
    from sklearn.model_selection import train_test_split
    from sklearn.ensemble import RandomForestClassifier

    iris = datasets.load_iris()
    X = iris.data
    y = iris.target
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3) # 70% training and 30% test

    clf = RandomForestClassifier(n_estimators=100, max_depth=15)
    clf.fit(X_train, y_train)
    y_pred = clf.predict(X_test)
    ```

#### c) `Stacking` (Slides 69–70)
- **Nguyên lý (Slide 69):**
  - Huấn luyện nhiều mô hình cơ sở (`base learners`) trên **cùng một tập dữ liệu**, nhưng sử dụng **các thuật toán huấn luyện khác nhau** cho từng mô hình.
  - Mỗi `base learner` tạo ra dự đoán trên tập dữ liệu chưa thấy.
  - Các dự đoán từ tầng đầu tiên này được gom lại làm đầu vào để huấn luyện một mô hình cuối cùng gọi là **siêu mô hình (`meta-model` / `Meta Learner`)**.
- **Sơ đồ kiến trúc (Slide 69):** `Data` $\rightarrow$ `Base Learner 1`, `Base Learner 2`, `Base Learner 3`, ..., `Base Learner n` $\xrightarrow{\text{Prediction } 1 \dots N}$ `Meta Learner` $\rightarrow$ `Final Prediction`.
- **Mã nguồn `StackingClassifier` (Slide 70):**
  ```python
  from sklearn.datasets import load_iris
  from sklearn.ensemble import RandomForestClassifier, StackingClassifier
  from sklearn.svm import LinearSVC
  from sklearn.linear_model import LogisticRegression
  from sklearn.preprocessing import StandardScaler
  from sklearn.pipeline import make_pipeline
  from sklearn.model_selection import train_test_split

  X, y = load_iris(return_X_y=True)
  estimators = [
      ('rf', RandomForestClassifier(n_estimators=10, random_state=42)),
      ('svr', make_pipeline(StandardScaler(), LinearSVC(random_state=42)))
  ]
  clf = StackingClassifier(
      estimators=estimators, final_estimator=LogisticRegression()
  )
  X_train, X_test, y_train, y_test = train_test_split(
      X, y, stratify=y, random_state=42
  )
  clf.fit(X_train, y_train).score(X_test, y_test)
  ```

#### d) `Boosting` (Slides 71–75)
- **Nguyên lý chung (Slides 71–72):**
  - **Dữ liệu:** Tập huấn luyện cho mỗi bộ phân loại được chọn dựa trên **hiệu năng của (các) bộ phân loại trước đó**. Các mẫu bị dự đoán **sai** bởi các bộ phân loại trước được chọn thường xuyên hơn (hoặc đánh trọng số lớn hơn) so với các mẫu dự đoán đúng.
  - **Huấn luyện:** Các bộ học yếu (`weak learners`) được huấn luyện **tuần tự (`sequentially`)**. Mô hình mới tập trung khắc phục những mẫu mà tổ hợp hiện tại đang hoạt động kém.
  - **Sơ đồ minh họa (Slide 72):** `Training data` $\rightarrow$ `Model #1` $\rightarrow$ tách `Incorrect predictions` & `Correct predictions` $\rightarrow$ tăng trọng số mẫu sai thành `Weighted data` $\rightarrow$ `Model #2` $\rightarrow$ lặp lại đến `Model #n`.
- **Hai phương pháp Boosting phổ biến (Slide 73):**
  1. **Adaptive Boosting (`AdaBoost`):** Khi tạo vòng lặp mới của tập dữ liệu để huấn luyện mô hình kế tiếp, AdaBoost **tăng trọng số (`adds weights`)** cho các mẫu bị mô hình trước phân loại sai, buộc mô hình sau ưu tiên học các mẫu đó.
  2. **Gradient Boosting:** Sử dụng **sai số dư (`residual errors`)** của mô hình trước làm **mục tiêu dự đoán (`target predictions`)** cho mô hình tiếp theo.
- **Mã nguồn `AdaBoostClassifier` (Slide 74):**
  ```python
  from sklearn.ensemble import AdaBoostClassifier
  from sklearn.datasets import make_classification

  X, y = make_classification(n_samples=1000, n_features=4,
                             n_informative=2, n_redundant=0,
                             random_state=0, shuffle=False)
  clf = AdaBoostClassifier(n_estimators=100, algorithm="SAMME", random_state=0)
  clf.fit(X, y)
  clf.predict([[0, 0, 0, 0]])
  ```
- **Mã nguồn `GradientBoostingClassifier` (Slide 75):**
  ```python
  from sklearn import datasets
  from sklearn.model_selection import train_test_split
  from sklearn.ensemble import GradientBoostingClassifier

  iris = datasets.load_iris()
  X = iris.data
  y = iris.target
  X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3)

  clf = GradientBoostingClassifier()
  clf.fit(X_train, y_train)
  y_pred = clf.predict(X_test)
  ```

#### e) Bảng so sánh 3 chiến lược Ensemble (Slides 63–75)

| Tiêu chí | `Bagging` (Slides 64–68) | `Stacking` (Slides 69–70) | `Boosting` (Slides 71–75) |
|---|---|---|---|
| Dữ liệu huấn luyện | Lấy mẫu `bootstrap` có hoàn lại | Cùng một tập dữ liệu cho các `base learners` | Điều chỉnh trọng số mẫu sai / học phần dư theo hiệu năng trước |
| Mô hình cơ sở | Thường đồng nhất (VD: nhiều cây quyết định, `SVC`) | **Khác thuật toán** (VD: `RandomForest` + `LinearSVC`) | Các bộ học yếu (`weak learners`) |
| Cách huấn luyện | **Độc lập** (song song) | Huấn luyện tầng 1 rồi huấn luyện tầng 2 | **Tuần tự** (`sequentially`) |
| Cách kết hợp | Trung bình (`average`) / Bỏ phiếu đa số (`majority vote`) | Mô hình cấp cao **`Meta Learner`** (VD: `LogisticRegression`) | Kết hợp cộng dồn/có trọng số các bộ học tuần tự |
| Đại diện tiêu biểu | `BaggingClassifier`, `RandomForest` (`feature bagging` + `oob`) | `StackingClassifier` | `AdaBoost` (`SAMME`), `GradientBoosting` |

---

## 4. Học không giám sát (`Unsupervised learning`) (Slides 76–80)

Chương 4 trình bày 2 thuật toán học không giám sát trọng tâm (Slide 76):
1. Phân tích thành phần chính (`Principal Component Analysis` — PCA)
2. Phân cụm `k-Means` (`k-Means Clustering`)

### 4.1. Phân tích thành phần chính (`Principal Component Analysis` — PCA) (Slides 76–78)

- **Định nghĩa (Slide 77):** PCA là một phương pháp học không giám sát **nhanh và linh hoạt** dùng cho **giảm chiều dữ liệu (`dimensionality reduction`)**.
- **Nguyên lý:**
  - Giả sử dữ liệu cần giảm chiều gồm các bộ/vector được mô tả bởi $n$ thuộc tính (hay $n$ chiều).
  - PCA tìm kiếm **$k$ vector trực giao (`orthogonal vectors`)** trong không gian $n$ chiều biểu diễn dữ liệu tốt nhất, với $k \le n$.
  - PCA "kết hợp" bản chất của các thuộc tính gốc bằng cách tạo ra một tập biến thay thế có số chiều nhỏ hơn.
- **Mã nguồn Scikit-Learn (Slide 78):**
  ```python
  from sklearn import datasets, decomposition

  iris = datasets.load_iris()
  X = iris.data

  pca = decomposition.PCA(n_components=3)
  pca.fit(X)
  X = pca.transform(X)
  ```

---

### 4.2. Phân cụm `k-Means` (`k-Means Clustering`) (Slides 79–80)

- **Định nghĩa (Slide 79):** Thuật toán `k-means` tìm kiếm một **số lượng cụm xác định trước ($k$)** trong một tập dữ liệu đa chiều không nhãn (*unlabeled multidimensional dataset*).
- **Hai giả định nền tảng (Slide 79):**
  1. **Tâm cụm (`cluster center`)** là **trung bình cộng (`arithmetic mean`)** của tất cả các điểm thuộc về cụm đó.
  2. Mỗi điểm dữ liệu **gần với tâm cụm của chính nó hơn** so với các tâm cụm khác.
- **Thuật toán lặp Kỳ vọng – Cực đại hóa (`Expectation–Maximization` — EM) (Slide 80):**
  1. **Khởi tạo:** Ước đoán ban đầu một số tâm cụm (*Guess some cluster centers*).
  2. **Lặp lại cho đến khi hội tụ (*Repeat until converged*):**
     - **a. Bước E (`E-Step`):** Gán mỗi điểm dữ liệu vào tâm cụm gần nhất (*assign points to the nearest cluster center*).
     - **b. Bước M (`M-Step`):** Cập nhật lại tọa độ từng tâm cụm bằng trung bình cộng các điểm thuộc cụm đó (*set the cluster centers to the mean*).
  - Trong điều kiện thông thường, mỗi vòng lặp của `E-Step` và `M-Step` sẽ luôn cho ra một ước lượng tốt hơn về đặc trưng của các cụm.

---

## Kiến thức trọng tâm cần nhớ (Chương 4)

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
