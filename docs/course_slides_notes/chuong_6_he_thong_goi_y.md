# Chương 6: Hệ thống gợi ý (Recommendation Systems)

> **Nguồn tài liệu:** `Chapter 6_ Recommendation Systems.pdf` (50 slides — tham khảo từ Stanford CS246: *Mining Massive Datasets*, `https://web.stanford.edu/class/cs246/`) *(Slides 1, 3)*.

---

## Mục lục nội dung chương *(Slide 2)*

1. Giới thiệu về hệ thống gợi ý (*Introduction to recommender systems*)
2. Mô hình cho hệ thống gợi ý (*A Model for Recommendation Systems*)
3. Lọc dựa trên nội dung (*Content-based filtering*)
4. Lọc cộng tác (*Collaborative filtering*)
5. Phương pháp lai (*Hybrid Methods*)
6. Nhận xét & kinh nghiệm thực tiễn: Đánh giá, Độ đo sai số, Độ phức tạp và Dữ liệu (*Remarks & Practical Tips*)
7. Kiến thức trọng tâm cần nhớ (Chương 6)

---

## 1. Giới thiệu về hệ thống gợi ý (*Introduction to recommender systems*) *(Slides 3–4)*

### 1.1. Định nghĩa và vai trò *(Slide 3)*

- **Hệ thống gợi ý** (*Recommender Systems — RSs*) là các hệ thống đề xuất cho người dùng những **danh sách mục được cá nhân hóa và có xếp hạng** (*personalized and ranked lists of items*).
- **Các loại mục (*Items*)**: sản phẩm thương mại điện tử (*products*), trang web (*web sites*), bài blog (*blogs*), tin tức (*news items*), phim ảnh, video, bài hát, v.v.
- **Phân biệt Tìm kiếm (*Search*) và Gợi ý (*Recommendations*)** *(Sơ đồ Slide 3)*:
  - **Tìm kiếm (*Search*)**: luồng đi từ **Người dùng → Kho mục (*Items*)** (người dùng chủ động truy vấn tìm thứ mình cần).
  - **Gợi ý (*Recommendations*)**: luồng đi từ **Kho mục (*Items*) → Người dùng** (hệ thống chủ động đề xuất các mục phù hợp cho người dùng).
- **Ví dụ thực tế điển hình** *(Slide 3)*: **Amazon** (`amazon.com`), **Netflix**, **Google News**, **YouTube**.

### 1.2. Hai nhóm phương pháp chính *(Slide 4)*

1. **Hệ thống dựa trên nội dung (*Content-based systems*)**:
   - Phân tích **các thuộc tính của mục được gợi ý** (*properties of the items recommended*).
   - *Ví dụ*: Nếu một người dùng Netflix đã xem nhiều phim cao bồi (*cowboy movies*), hệ thống sẽ gợi ý một bộ phim khác được phân loại trong cơ sở dữ liệu thuộc thể loại `"cowboy"`.
2. **Hệ thống lọc cộng tác (*Collaborative filtering systems*)**:
   - Gợi ý các mục dựa trên **độ đo tương đồng giữa các người dùng và/hoặc giữa các mục** (*similarity measures between users and/or items*).
   - Các mục được gợi ý cho một người dùng là những mục được ưa thích bởi **những người dùng tương đồng** (*similar users*).

---

## 2. Mô hình cho hệ thống gợi ý (*A Model for Recommendation Systems*) *(Slides 5–9)*

### 2.1. Ma trận tiện ích (*The Utility Matrix*) *(Slides 6–7)*

- **Hai lớp thực thể (*Two classes of entities*)** *(Slide 6)*:
  - **Người dùng** (*users*)
  - **Mục / Sản phẩm** (*items*)
- Người dùng có sở thích (*preferences*) đối với một số mục nhất định, và các sở thích này cần được khai thác/rút trích từ dữ liệu.
- Dữ liệu được biểu diễn dưới dạng **ma trận tiện ích (*utility matrix*)**: với mỗi cặp `(user, item)`, giá trị trong ô biểu thị **mức độ ưa thích của người dùng đó đối với mục đó** (*the degree of preference of that user for that item*).
- **Mục tiêu cốt lõi của hệ thống gợi ý** *(Slide 7)*: **Dự đoán các ô trống (*blanks*) trong ma trận tiện ích** (các mục mà người dùng chưa đánh giá).

#### Ví dụ minh họa ma trận tiện ích phim ảnh *(Slide 7)*

- Thang điểm đánh giá: từ **1 đến 5** (5 là mức đánh giá cao nhất). Ô trống biểu thị người dùng chưa đánh giá bộ phim đó.
- Các bộ phim:
  - `HP1`, `HP2`, `HP3`: *Harry Potter* phần I, II, III.
  - `TW`: *Twilight*.
  - `SW1`, `SW2`, `SW3`: *Star Wars* tập 1, 2, 3.
- Người dùng: ký hiệu bằng các chữ cái in hoa `A`, `B`, `C`, `D`.

| User \ Movie | HP1 | HP2 | HP3 | TW | SW1 | SW2 | SW3 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A** | 4 | | | 5 | 1 | | |
| **B** | 5 | 5 | 4 | | | | |
| **C** | | | | 2 | 4 | 5 | |
| **D** | | 3 | | | | | 3 |

### 2.2. Hiện tượng Đuôi dài (*The Long Tail*) *(Slide 8)*

- **Gợi ý trong thế giới vật lý (*physical world*)** khá đơn giản do giới hạn không gian trưng bày/in ấn:
  - Hiệu sách chỉ trưng bày những cuốn sách phổ biến nhất (*most popular*).
  - Tờ báo chỉ in những bài viết mà tòa soạn tin rằng nhiều người quan tâm nhất.
- **So sánh tổ chức vật lý và trực tuyến (*Physical vs. Online institutions*)**:
  - Các cửa hàng vật lý chỉ cung cấp nhóm sản phẩm phổ biến nằm **bên trái đường phân cách thẳng đứng** (phần "đầu" — *popular items*).
  - Các nền tảng trực tuyến cung cấp **toàn bộ dải sản phẩm**: cả phần phổ biến lẫn **phần đuôi dài (*the tail*)** gồm rất nhiều mục kén người dùng hơn.
- **Minh họa thực nghiệm trên slide** *(Nguồn: Erik Brynjolfsson & Jeffrey Hu (MIT), Michael Smith (Carnegie Mellon); Barnes & Noble; Netflix; RealNetworks)*:
  - Biểu đồ phân bố **số lượt phát trung bình mỗi tháng trên Rhapsody** (trục tung: 0 đến 6.100) theo **thứ hạng độ phổ biến của bài hát** (trục hoành: 0 đến 500.000 bài).
  - Từ hạng `0` đến `39.000` (bên trái vạch đứng): *Songs available at both Wal-Mart and Rhapsody* (bài hát phổ biến có ở cả siêu thị vật lý Wal-Mart và nền tảng trực tuyến Rhapsody).
  - Từ hạng `39.000` đến `500.000` (bên phải vạch đứng): *Songs available only on Rhapsody* (phần **Long Tail** — nơi hệ thống gợi ý đóng vai trò tối quan trọng để kết nối người dùng với đúng mục phù hợp).

### 2.3. Thu thập dữ liệu để điền ma trận tiện ích (*Populating the Utility Matrix*) *(Slide 9)*

Việc thu thập dữ liệu để xây dựng ma trận tiện ích thường rất khó. Có **hai cách tiếp cận tổng quát** để khám phá mức độ đánh giá của người dùng với các mục:

1. **Yêu cầu người dùng trực tiếp chấm điểm (*Ask users to rate items* — phản hồi tường minh / *explicit feedback*)**:
   - *Hạn chế*: Hiệu quả bị giới hạn vì nhìn chung người dùng **ngại cung cấp phản hồi** (*unwilling to provide responses*), và dữ liệu thu được từ những người chịu chấm điểm có thể bị **thiên lệch (*biased*)** do chính đặc điểm tự chọn của nhóm người sẵn sàng đánh giá.
2. **Suy diễn từ hành vi người dùng (*Make inferences from users' behavior* — phản hồi ngầm / *implicit feedback*)**:
   - *Ví dụ*: Nếu người dùng mua một sản phẩm trên Amazon, xem thông tin chi tiết sản phẩm, xem một video trên YouTube, hoặc đọc một bài báo tin tức, ta có thể suy luận rằng người dùng đó **"thích" (*"like"*)** mục này.

---

## 3. Gợi ý dựa trên nội dung (*Content-Based Recommendations*) *(Slides 10–22)*

### 3.1. Ý tưởng chính và cơ chế hoạt động *(Slides 11–12)*

- **Bản chất** *(Slide 11)*: Tập trung vào **thuộc tính của các mục (*properties of items*)**. Độ tương đồng giữa các mục được xác định bằng cách đo độ tương đồng giữa các thuộc tính của chúng.
- **Ý tưởng chính (*Main idea*)**: Gợi ý cho khách hàng $x$ những mục **tương tự với các mục mà $x$ đã đánh giá cao trước đó**.
- **Ví dụ** *(Slide 11)*:
  - *Gợi ý phim*: Gợi ý các phim có cùng diễn viên (*actor(s)*), đạo diễn (*director*), thể loại (*genre*), …
  - *Website, blog, tin tức*: Gợi ý các trang khác có nội dung *"tương tự"*.
- **Quy trình trực quan 4 bước** *(Sơ đồ Slide 12)*:
  1. **Likes**: Người dùng thích các mục nhất định (ví dụ: hình tròn đỏ, hình tam giác đỏ) → xác định **Hồ sơ mục (*Item profiles*)**.
  2. **Build**: Từ các hồ sơ mục đã thích, xây dựng **Hồ sơ người dùng (*User profile*)** (ví dụ: `{Red, Circles, Triangles}`).
  3. **Match**: Đối sánh hồ sơ người dùng với các mục ứng viên khác (ví dụ: lục giác đỏ, hình tròn xanh lá, hình vuông xanh dương, hình vuông xanh lá).
  4. **Recommend**: Gợi ý những mục khớp nhất quay trở lại cho người dùng.

### 3.2. Hồ sơ mục (*Item Profiles*) và trích xuất đặc trưng *(Slides 13–15)*

#### Khái niệm Hồ sơ mục *(Slide 13)*

- **Hồ sơ mục (*Item Profiles*)**: tập hợp các bản ghi biểu diễn những đặc trưng quan trọng của mục đó.
- Hồ sơ được biểu diễn dưới dạng một **tập hợp hoặc vector các đặc trưng (*set / vector of features*)**:
  - *Phim ảnh*: tác giả/biên kịch (*author*), tiêu đề (*title*), diễn viên (*actor*), đạo diễn (*director*), thể loại, …
  - *Văn bản (*Text*)*: tập hợp các từ "quan trọng" (*"important" words*) trong tài liệu.
- **Cách chọn đặc trưng quan trọng cho văn bản**: Heuristic phổ biến trong khai phá văn bản (*text mining*) là **TF-IDF** (*Term Frequency $\times$ Inverse Document Frequency*):
  $$\text{TF-IDF}(t, d) = \text{TF}(t, d) \times \text{IDF}(t)$$
  *(Ghi chú: Slide 13 nêu định nghĩa khái niệm `Term frequency * Inverse Doc Frequency`; một từ càng xuất hiện nhiều trong tài liệu $d$ nhưng ít xuất hiện ở các tài liệu khác trong tập thì điểm TF-IDF càng cao).*

#### Khám phá đặc trưng của tài liệu văn bản (*Discovering Features of Documents*) *(Slide 14)*

Quy trình chuẩn gồm 4 bước:
1. Loại bỏ **từ dừng (*stop words*)** (như *the, is, a, of, ...*).
2. Tính điểm **TF.IDF** cho từng từ trong tài liệu.
3. Chọn **$n$ từ có điểm TF.IDF cao nhất** làm tập đặc trưng đại diện cho tài liệu.
4. Để đo độ tương đồng giữa hai tài liệu, sử dụng các độ đo khoảng cách tự nhiên:
   - **Khoảng cách Jaccard (*Jaccard distance*)** (trên tập từ đặc trưng)
   - **Khoảng cách Cosine (*Cosine distance*)** (trên vector trọng số TF-IDF)

#### Thu thập đặc trưng mục từ thẻ gắn nhãn (*Obtaining Item Features From Tags*) *(Slide 15)*

- Với các mục khó trích xuất đặc trưng tự động (như ảnh, nhạc, phim), có thể thu thập đặc trưng bằng cách **mời người dùng gắn thẻ (*tag*)** — nhập các từ hoặc cụm từ mô tả mục đó.
- **Vấn đề của cách tiếp cận gắn thẻ (*Tagging*)**:
  - Chỉ hoạt động hiệu quả nếu **người dùng sẵn sàng bỏ công tạo thẻ**.
  - Cần có **đủ lượng thẻ lớn** để các thẻ gắn sai/nhiễu ngẫu nhiên (*occasional erroneous tags*) không làm sai lệch hệ thống quá nhiều.

### 3.3. Hồ sơ người dùng (*User Profiles*) *(Slides 16–18)*

#### Cách xây dựng Hồ sơ người dùng *(Slide 16)*

Giả sử người dùng đã đánh giá các mục có hồ sơ là $i_1, \dots, i_n$:
- **Cách đơn giản (*Simple*)**: lấy **trung bình (hoặc trung bình có trọng số)** của các hồ sơ mục đã được đánh giá (*(weighted) average of rated item profiles*).
- **Biến thể (*Variation*)**: **chuẩn hóa trọng số bằng hiệu so với điểm đánh giá trung bình của người dùng** (*normalize weights by difference from average rating of user*), tức là dùng trọng số $(r_{x,i} - \bar{r}_x)$ để phân biệt rõ mục người dùng thích hơn mức trung bình (trọng số dương) và ghét hơn mức trung bình (trọng số âm).
- **Các phép tổng hợp tinh vi hơn (*Other sophisticated aggregations*)**: các phương pháp học máy/phân loại khác trên hồ sơ mục.

#### Ví dụ tính toán Hồ sơ người dùng *(Slides 17–18)*

**Đề bài *(Slide 17)*:**
Người dùng `U1` đánh giá 3 bộ phim `M1`, `M2`, `M3` với điểm số như sau:

| User | M1 | M2 | M3 |
| :--- | :---: | :---: | :---: |
| **U1** | 7 | 4 | 10 |

Hồ sơ nhị phân của 3 bộ phim theo 5 thể loại (`Fantasy`, `Action`, `Cartoon`, `Drama`, `Comedy`):

| Movie | Fantasy | Action | Cartoon | Drama | Comedy |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **M1** | 0 | 0 | 1 | 0 | 1 |
| **M2** | 0 | 0 | 0 | 1 | 0 |
| **M3** | 1 | 0 | 0 | 0 | 1 |

**Lời giải *(Slide 18)*:**
- **Bước 1**: Nhân vector đặc trưng của từng phim với điểm đánh giá của `U1` dành cho phim đó:

| Movie (trọng số $r$) | Fantasy | Action | Cartoon | Drama | Comedy |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **M1** ($\times 7$) | 0 | 0 | 7 | 0 | 7 |
| **M2** ($\times 4$) | 0 | 0 | 0 | 4 | 0 |
| **M3** ($\times 10$) | 10 | 0 | 0 | 0 | 10 |

- **Bước 2**: Cộng tổng theo từng cột thuộc tính để thu được vector **User profile** của `U1`:

| User profile | Fantasy | Action | Cartoon | Drama | Comedy |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **U1** *(slide ghi nhầm nhãn hàng là `M1`)* | **10** | **0** | **7** | **4** | **17** |

### 3.4. Dự đoán và gợi ý mục theo nội dung *(Slides 19–20)*

#### Công thức dự đoán bằng Cosine Similarity *(Slide 19)*

Heuristic dự đoán: sử dụng **Độ tương đồng Cosine (*Cosine similarity*)** giữa hồ sơ người dùng $x$ và hồ sơ mục $i$:

$$u(x, i) = \cos(x, i) = \frac{x \cdot i}{\|x\| \cdot \|i\|}$$

Trong đó:
- $x \cdot i = \sum_{k} x_k i_k$ là tích vô hướng của hai vector.
- $\|x\| = \sqrt{\sum_k x_k^2}$ và $\|i\| = \sqrt{\sum_k i_k^2}$ là chuẩn Euclid ($L_2$-norm) của hai vector.

#### Ví dụ tính toán gợi ý ứng viên `M4` và `M5` *(Slide 20)*

Xét hai bộ phim ứng viên mới `M4` và `M5`:

| Candidate Movie | Fantasy | Action | Cartoon | Drama | Comedy |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **M4** | 1 | 0 | 0 | 0 | 1 |
| **M5** | 0 | 1 | 0 | 1 | 0 |

Hồ sơ người dùng `U1` (trên slide 20 bảng dưới vẫn giữ nhãn copy-paste `M1`) dạng thô và dạng chuẩn hóa theo tổng trọng số ($10 + 0 + 7 + 4 + 17 = 38$):

| Dạng hồ sơ `U1` | Fantasy | Action | Cartoon | Drama | Comedy |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Thô (weighted sum)** | 10 | 0 | 7 | 4 | 17 |
| **Chuẩn hóa ($/38$)** | 0.26 | 0 | 0.18 | 0.11 | 0.45 |

*(Hoàn thiện phép tính độ tương đồng Cosine từ dữ liệu Slide 20)*:
- Lưu ý: vì $\cos(c \cdot x, i) = \cos(x, i)$ với mọi hằng số $c > 0$, dùng vector thô hay vector đã chuẩn hóa đều cho cùng kết quả Cosine.
- Với $x = (10, 0, 7, 4, 17)$: $\|x\| = \sqrt{10^2 + 0^2 + 7^2 + 4^2 + 17^2} = \sqrt{454} \approx 21.307$.
- Với `M4` $= (1, 0, 0, 0, 1)$: $\|i_{M4}\| = \sqrt{2}$, $x \cdot i_{M4} = 10 + 17 = 27$:
  $$u(U1, M4) = \frac{27}{\sqrt{454} \cdot \sqrt{2}} = \frac{27}{\sqrt{908}} \approx 0.896$$
- Với `M5` $= (0, 1, 0, 1, 0)$: $\|i_{M5}\| = \sqrt{2}$, $x \cdot i_{M5} = 0 + 4 = 4$:
  $$u(U1, M5) = \frac{4}{\sqrt{454} \cdot \sqrt{2}} = \frac{4}{\sqrt{908}} \approx 0.133$$
- **Kết luận**: Hệ thống ưu tiên gợi ý **`M4`** (Fantasy + Comedy) mạnh hơn hẳn **`M5`** (Action + Drama).

### 3.5. Ưu điểm và Nhược điểm của Content-Based *(Slides 21–22)*

| Ưu điểm (*Pros*) *(Slide 21)* | Nhược điểm (*Cons*) *(Slide 22)* |
| :--- | :--- |
| **`+` Không cần dữ liệu từ người dùng khác** (*No need for data on other users*): không gặp vấn đề *cold-start* hay độ thưa (*sparsity*) liên người dùng. | **`–` Khó tìm và trích xuất đặc trưng phù hợp** (*Finding the appropriate features is hard*): đặc biệt với hình ảnh (*images*), phim ảnh (*movies*), âm nhạc (*music*). |
| **`+` Gợi ý tốt cho người dùng có gu đặc thù** (*Able to recommend to users with unique tastes*). | **`–` Khó gợi ý cho người dùng mới** (*Recommendations for new users*): chưa có lịch sử đánh giá thì làm sao xây dựng *user profile*? (*User cold-start*). |
| **`+` Có thể gợi ý mục mới và mục ít phổ biến** (*new & unpopular items*): **không gặp vấn đề người đánh giá đầu tiên (*No first-rater problem*)**. | **`–` Chuyên biệt hóa quá mức (*Overspecialization*)**: không bao giờ gợi ý các mục nằm ngoài hồ sơ nội dung hiện tại của người dùng; khó nắm bắt việc con người có nhiều sở thích đa dạng (*multiple interests*); **không khai thác được đánh giá chất lượng từ cộng đồng người dùng khác** (*unable to exploit quality judgments of other users*). |
| **`+` Có khả năng giải thích (*Able to provide explanations*)**: có thể liệt kê trực tiếp các đặc trưng nội dung khiến mục đó được gợi ý. | |

---

## 4. Lọc cộng tác (*Collaborative Filtering — CF*) *(Slides 23–42)*

### 4.1. Tổng quan *(Slides 23–24)*

- **Ý tưởng cốt lõi** *(Slide 24)*: Tìm những người dùng tương đồng (*similar users*) và gợi ý các mục mà họ thích.
- **Hai biến thể chính (*Two flavors*)** *(Slide 24)*:
  1. **Lọc cộng tác theo người dùng (*User-user collaborative filtering*)**
  2. **Lọc cộng tác theo mục (*Item-Item collaborative filtering*)**

---

### 4.2. Lọc cộng tác User-User (*User-user collaborative filtering*) *(Slides 25–34)*

#### Quy trình tổng quát *(Slide 25)*

Xét một người dùng $x$:
1. Tìm tập $N$ gồm các người dùng khác có lịch sử đánh giá **"tương đồng"** với đánh giá của $x$.
2. Ước lượng điểm đánh giá của $x$ dựa trên điểm đánh giá của các người dùng trong tập $N$.

*Sơ đồ minh họa 3 bước với Mr.A (Slide 25)*:
- **(1)** Đưa sở thích (*preference*) của Mr.A vào hệ thống để so sánh tương đồng (*similar*) với sở thích người dùng khác.
- **(2)** Tìm kiếm trong cơ sở dữ liệu (*database search*) nhóm người dùng có sở thích tương đồng (*users having similar preference*) và xem họ ưa thích (*prefer*) những mục nào.
- **(3)** Đề xuất (*recommendation*) các mục đó (*recommended items*) cho Mr.A.

#### Cách tìm người dùng "tương đồng" (*Finding "Similar" Users*) *(Slide 26)*

- Biểu diễn mỗi người dùng bằng **hàng tương ứng của họ trong ma trận tiện ích** (*rows in the utility matrix*).
- Hai người dùng tương đồng nếu hai vector hàng của họ tương đồng.
- **Ba độ đo tương đồng (*Similarity Metrics*)**:
  1. Độ đo tương đồng **Jaccard** (*Jaccard similarity measure*)
  2. Độ đo tương đồng **Cosine** (*Cosine similarity measure*)
  3. Hệ số tương quan **Pearson** (*Pearson correlation coefficient*)

#### (a) Độ đo Jaccard (*Jaccard similarity measure*) *(Slide 27)*

- Cho $r_x$ là vector đánh giá của người dùng $x$.
- *Ví dụ*: $r_x = [1, \_, \_, 1, 3]$ và $r_y = [1, \_, 2, 2, \_]$.
- Chuyển thành **tập hợp các chỉ số mục đã đánh giá** (*as sets*): $r_x = \{1, 4, 5\}$, $r_y = \{1, 3, 4\}$.
- Công thức:
  $$J(A, B) = \frac{|A \cap B|}{|A \cup B|}$$
  *(Với ví dụ trên: $J(r_x, r_y) = \frac{|\{1, 4\}|}{|\{1, 3, 4, 5\}|} = \frac{2}{4} = 0.5$).*
- **Nhược điểm (*Problem*)**: **Bỏ qua hoàn toàn giá trị điểm đánh giá** (*Ignores the value of the rating*) — đánh giá 1 sao và 5 sao bị coi như nhau.

#### (b) Độ đo Cosine (*Cosine similarity measure*) *(Slides 28–29)*

- Biểu diễn $r_x, r_y$ như các **điểm/vector trong không gian** bằng cách thay các ô trống bằng `0` (*as points*):
  - $r_x = [1, \_, \_, 1, 3] \rightarrow \{1, 0, 0, 1, 3\}$
  - $r_y = [1, \_, 2, 2, \_] \rightarrow \{1, 0, 2, 2, 0\}$
- Công thức:
  $$\operatorname{sim}(x, y) = \cos(r_x, r_y) = \frac{r_x \cdot r_y}{\|r_x\| \cdot \|r_y\|}$$
- **Nhược điểm (*Problem*)**: Cách biểu diễn điền 0 cho ô trống dẫn đến **kết quả phản trực giác (*unintuitive results*)**, bởi giá trị `0` bị hiểu ngầm là đánh giá cực kỳ tiêu cực (còn thấp hơn 1 sao) thay vì "chưa có thông tin".

#### Bài toán kiểm chứng trên ma trận phim A–D *(Slide 29)*

Xét lại ma trận tiện ích:

| User \ Movie | HP1 | HP2 | HP3 | TW | SW1 | SW2 | SW3 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A** | 4 | | | 5 | 1 | | |
| **B** | 5 | 5 | 4 | | | | |
| **C** | | | | 2 | 4 | 5 | |
| **D** | | 3 | | | | | 3 |

- **Kỳ vọng trực giác**: Ta muốn $\operatorname{sim}(A, B) > \operatorname{sim}(A, C)$ rõ rệt (thậm chí $\operatorname{sim}(A, C) < 0$), vì `A` và `B` cùng thích `HP1` (4 và 5), trong khi `A` và `C` trái ngược nhau hoàn toàn ở `TW` (5 vs 2) và `SW1` (1 vs 4).
- **Tính thử bằng Jaccard và Cosine thô** *(giải cho câu hỏi trên Slide 29)*:
  - *Theo Jaccard*: $J(A, B) = \frac{1}{5} = 0.20 < J(A, C) = \frac{2}{4} = 0.50$ → **sai hoàn toàn trực giác**!
  - *Theo Cosine thô (điền 0)*:
    - $\cos(A, B) = \frac{4 \cdot 5}{\sqrt{4^2 + 5^2 + 1^2}\sqrt{5^2 + 5^2 + 4^2}} = \frac{20}{\sqrt{42}\sqrt{66}} = \frac{20}{\sqrt{2772}} \approx 0.380$.
    - $\cos(A, C) = \frac{5 \cdot 2 + 1 \cdot 4}{\sqrt{4^2 + 5^2 + 1^2}\sqrt{2^2 + 4^2 + 5^2}} = \frac{14}{\sqrt{42}\sqrt{45}} = \frac{14}{\sqrt{1890}} \approx 0.322$.
    - Tuy $0.380 > 0.322$, hai giá trị lại **rất gần nhau** và $\cos(A, C)$ vẫn **dương lớn (+0.322)** dù `A` và `C` có sở thích đối nghịch.

#### (c) Chuẩn hóa trừ trung bình (*Mean-Centered Utility Matrix*) *(Slides 30–31)*

- **Cách làm** *(Slide 30)*: Với mỗi hàng (mỗi người dùng), tính trung bình cộng các đánh giá đã có rồi **trừ đi giá trị trung bình đó** khỏi từng ô đã đánh giá (giữ nguyên các ô trống):
  - $\bar{r}_A = \frac{4 + 5 + 1}{3} = \frac{10}{3}$
  - $\bar{r}_B = \frac{5 + 5 + 4}{3} = \frac{14}{3}$
  - $\bar{r}_C = \frac{2 + 4 + 5}{3} = \frac{11}{3}$
  - $\bar{r}_D = \frac{3 + 3}{2} = 3$

Ma trận tiện ích sau khi trừ trung bình (*Mean-centered utility matrix*) *(Slides 30–31)*:

| User \ Movie | HP1 | HP2 | HP3 | TW | SW1 | SW2 | SW3 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A** | $2/3$ | | | $5/3$ | $-7/3$ | | |
| **B** | $1/3$ | $1/3$ | $-2/3$ | | | | |
| **C** | | | | $-5/3$ | $1/3$ | $4/3$ | |
| **D** | | $0$ | | | | | $0$ |

- **Ý nghĩa của các giá trị sau chuẩn hóa** *(Slide 30)*:
  - **`0`**: biểu thị **không có thông tin / trung tính** (*means no information*), nhờ đó thay ô trống bằng `0` không còn gây sai lệch trực giác.
  - **Giá trị âm (*Negative rating*)**: giúp những người xem có đánh giá trái ngược nhau tạo ra **các vector ngược hướng nhau** (*vectors in opposite directions*), dẫn đến độ tương đồng âm.

- **Tính lại $\operatorname{sim}(A, B)$ và $\operatorname{sim}(A, C)$ bằng Centered Cosine** *(giải cho câu hỏi trên Slide 31)*:
  - $\|A'\| = \frac{\sqrt{2^2 + 5^2 + (-7)^2}}{3} = \frac{\sqrt{78}}{3}$, $\|B'\| = \frac{\sqrt{1^2 + 1^2 + (-2)^2}}{3} = \frac{\sqrt{6}}{3}$, $\|C'\| = \frac{\sqrt{(-5)^2 + 1^2 + 4^2}}{3} = \frac{\sqrt{42}}{3}$.
  - $$\operatorname{sim}(A, B) = \frac{(2/3)(1/3)}{(\sqrt{78}/3)(\sqrt{6}/3)} = \frac{2}{\sqrt{468}} \approx +0.0925$$
  - $$\operatorname{sim}(A, C) = \frac{(5/3)(-5/3) + (-7/3)(1/3)}{(\sqrt{78}/3)(\sqrt{42}/3)} = \frac{-32}{\sqrt{3276}} \approx -0.5590$$
  - **Nhận xét**: Lúc này $\operatorname{sim}(A, B) \approx +0.0925 > 0 > \operatorname{sim}(A, C) \approx -0.5590$, phản ánh chính xác trực giác (`A` giống `B` và ngược gu với `C`).

#### (d) Trừ trung bình trên các mục trùng lặp & Hệ số tương quan Pearson *(Slides 32–33)*

**Quy trình *Overlapping-item mean centering*** *(Slide 32)*:
Xét ví dụ $r_x = \{1, 0, 0, 1, 3\}$ và $r_y = \{1, 0, 2, 2, 0\}$ (trong đó các số `0` đại diện cho ô trống/giá trị thiếu):
1. Với mỗi người dùng, tính trung bình các đánh giá hiện có (**bỏ qua giá trị thiếu**):
   - $\text{mean}(r_x) = \frac{1 + 1 + 3}{3} = \frac{5}{3}$
   - $\text{mean}(r_y) = \frac{1 + 2 + 2}{3} = \frac{5}{3}$
2. Trừ trung bình này khỏi từng điểm đã đánh giá (**không làm gì với giá trị thiếu**):
   - $r_x = \{-2/3,\ 0,\ 0,\ -2/3,\ 4/3\}$ *(Lưu ý đính chính: trên Slide 32 bị thiếu dấu trừ nên hiển thị `{ 2/3, 0, 0, 2/3, 4/3 }`, trong khi phép tính đúng là $1 - 5/3 = -2/3$).*
   - $r_y = \{-2/3,\ 0,\ 1/3,\ 1/3,\ 0\}$
3. Chỉ giữ lại **các mục mà cả hai người dùng cùng đánh giá** (mục 1 và mục 4):
   - $r_x = \{-2/3,\ -2/3\}$ *(slide ghi `{ 2/3, 2/3 }` theo lỗi thiếu dấu ở bước 2)*
   - $r_y = \{-2/3,\ 1/3\}$
4. Tính độ tương đồng Cosine giữa hai vector rút gọn này:
   - *(Với số liệu đúng sau khi đính chính dấu)*: $\cos(r_x, r_y) = \frac{(-2/3)(-2/3) + (-2/3)(1/3)}{\sqrt{(-2/3)^2 + (-2/3)^2}\sqrt{(-2/3)^2 + (1/3)^2}} = \frac{2/9}{\sqrt{8/9}\sqrt{5/9}} = \frac{2}{\sqrt{40}} \approx +0.316$. *(Nếu giữ nguyên lỗi in thiếu dấu trên slide sẽ ra $-0.316$).*

**Công thức Hệ số tương quan Pearson (*Pearson correlation coefficient*)** *(Slide 33)*:

Gọi $S_{xy}$ là **tập các mục được đánh giá bởi cả người dùng $x$ và người dùng $y$** (*items rated by both users $x$ and $y$*):

$$\operatorname{sim}(x, y) = \frac{\sum_{s \in S_{xy}} (r_{xs} - \bar{r}_x)(r_{ys} - \bar{r}_y)}{\sqrt{\sum_{s \in S_{xy}} (r_{xs} - \bar{r}_x)^2} \sqrt{\sum_{s \in S_{xy}} (r_{ys} - \bar{r}_y)^2}}$$

*(Bản chất đây chính là Cosine similarity của hai vector đã trừ trung bình $\bar{r}_x, \bar{r}_y$ và chỉ xét trên tập mục giao $S_{xy}$.)*

#### Dự đoán điểm đánh giá trong User-User CF (*Rating predictions*) *(Slide 34)*

- Gọi $r_x$ là vector đánh giá của người dùng $x$.
- Gọi $N$ là tập gồm **$k$ người dùng tương đồng nhất với $x$ mà đã đánh giá mục $i$**.
- Hai công thức dự đoán điểm đánh giá $r_{xi}$ của người dùng $x$ cho mục $i$:
  1. **Trung bình cộng đơn giản** (*Rate $i$ as the mean of what $k$-people-like-me rated $i$*):
     $$r_{xi} = \frac{1}{k} \sum_{y \in N} r_{yi}$$
  2. **Trung bình có trọng số theo độ tương đồng** (*Rate $i$ as the weighted mean of what $k$-people-like-me rated $i$*):
     $$r_{xi} = \frac{\sum_{y \in N} s_{xy} \cdot r_{yi}}{\sum_{y \in N} s_{xy}}$$
     *(trong đó $s_{xy} = \operatorname{sim}(x, y)$ là độ tương đồng giữa người dùng $x$ và lân cận $y$).*

---

### 4.3. Lọc cộng tác Item-Item (*Item-Item collaborative filtering*) *(Slides 35–41)*

#### Khái niệm và công thức dự đoán *(Slide 35)*

- **Ý tưởng**:
  - Với mục $i$, tìm **các mục tương đồng khác** (*similar items*).
  - Ước lượng điểm đánh giá cho mục $i$ dựa trên các đánh giá của chính người dùng đó cho những mục tương đồng.
  - Có thể dùng **cùng các độ đo tương đồng và hàm dự đoán** như trong mô hình User-User.
  - Trực giác: *"Đánh giá mục $i$ bằng trung bình các đánh giá của tôi dành cho các mục khác, có trọng số theo độ tương đồng của chúng với $i$"* (*"Rate $i$ as the mean of my ratings for other items, weighted by their similarity to $i$"*).
- **Công thức dự đoán**:
  $$r_{xi} = \frac{\sum_{j \in N(i; x)} s_{ij} \cdot r_{xj}}{\sum_{j \in N(i; x)} s_{ij}}$$
  Trong đó:
  - $s_{ij}$: độ tương đồng giữa mục $i$ và mục $j$.
  - $r_{xj}$: điểm đánh giá của người dùng $x$ đối với mục $j$.
  - $N(i; x)$: tập các mục **đã được người dùng $x$ đánh giá** và **tương đồng nhất với mục $i$**.

#### Ví dụ tính toán chi tiết Item-Item CF với $|N| = 2$ *(Slides 36–40)*

**Bước 1 — Ma trận đánh giá ban đầu và mục tiêu dự đoán** *(Slides 36–37)*:
Ma trận gồm **6 bộ phim** (hàng 1 đến 6) và **12 người dùng** (cột 12 đến 1, thang điểm 1–5; ô trống = chưa biết).
**Yêu cầu *(Slide 37)***: Ước lượng điểm đánh giá của **bộ phim 1** bởi **người dùng 5** (`?`), chọn số lân cận $|N| = 2$.

| Movie \ User | 12 | 11 | 10 | 9 | 8 | 7 | 6 | **5** | 4 | 3 | 2 | 1 | Trung bình $m_i$ |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| **Movie 1** | | 4 | | 5 | | | 5 | **`?`** | | 3 | | 1 | $18/5 = 3.6$ |
| **Movie 2** | 3 | 1 | 2 | | | 4 | | | 4 | 5 | | | $19/6 \approx 3.17$ |
| **Movie 3** | | 5 | 3 | 4 | | 3 | | **2** | 1 | | 4 | 2 | $24/8 = 3.0$ |
| **Movie 4** | | 2 | | | 4 | | | **5** | | 4 | 2 | | $17/5 = 3.4$ |
| **Movie 5** | 5 | 2 | | | | | 2 | **4** | 3 | 4 | | | $20/6 \approx 3.33$ |
| **Movie 6** | | 4 | | | 2 | | | **3** | | 3 | | 1 | $13/5 = 2.6$ |

**Bước 2 — Chọn lân cận và chuẩn hóa trừ trung bình (Pearson correlation)** *(Slide 38)*:
- Các ứng viên lân cận phải là những bộ phim **đã được người dùng 5 đánh giá**: gồm các phim `{3, 4, 5, 6}` (loại phim 2 vì user 5 chưa xem).
- Sử dụng **Pearson correlation** làm độ đo tương đồng:
  1. Trừ điểm đánh giá trung bình $m_i$ của từng bộ phim $i$ khỏi các ô đã đánh giá trên hàng $i$.
  2. Tính độ tương đồng Cosine giữa các hàng (trên các người dùng cùng đánh giá cả hai phim).
- Ma trận sau khi trừ trung bình $m_i$ (trích các hàng chính được highlight trên Slide 38 — Movie 1, Movie 3 và Movie 6):

| Movie \ User | 12 | 11 | 10 | 9 | 8 | 7 | 6 | **5** | 4 | 3 | 2 | 1 |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| **Movie 1** ($m_1 = 18/5$) | | $2/5$ | | $7/5$ | | | $7/5$ | **`?`** | | $-3/5$ | | $-13/5$ |
| **Movie 3** ($m_3 = 3$) | | $2$ | $0$ | $1$ | | $0$ | | **$-1$** | $-2$ | | $1$ | $-1$ |
| **Movie 6** ($m_6 = 13/5$) | | $7/5$ | | | $-3/5$ | | | **$2/5$** | | $2/5$ | | $-8/5$ |

**Bước 3 — Tính trọng số tương đồng $s_{1, m}$ và chọn $|N| = 2$ lân cận tốt nhất** *(Slide 39)*:
- Tính Pearson trên các người dùng cùng đánh giá (khớp chính xác con số trên Slide 39):
  - **Movie 1 & Movie 3** (người dùng chung: `11, 9, 1`):
    $$s_{1,3} = \frac{\left(\frac{2}{5}\right)(2) + \left(\frac{7}{5}\right)(1) + \left(-\frac{13}{5}\right)(-1)}{\sqrt{\left(\frac{2}{5}\right)^2 + \left(\frac{7}{5}\right)^2 + \left(-\frac{13}{5}\right)^2}\sqrt{2^2 + 1^2 + (-1)^2}} = \frac{4.8}{\sqrt{8.88}\sqrt{6}} = \frac{4.8}{\sqrt{53.28}} \approx \mathbf{0.658}$$
  - **Movie 1 & Movie 6** (người dùng chung: `11, 3, 1`):
    $$s_{1,6} = \frac{\left(\frac{2}{5}\right)\left(\frac{7}{5}\right) + \left(-\frac{3}{5}\right)\left(\frac{2}{5}\right) + \left(-\frac{13}{5}\right)\left(-\frac{8}{5}\right)}{\sqrt{\left(\frac{2}{5}\right)^2 + \left(-\frac{3}{5}\right)^2 + \left(-\frac{13}{5}\right)^2}\sqrt{\left(\frac{7}{5}\right)^2 + \left(\frac{2}{5}\right)^2 + \left(-\frac{8}{5}\right)^2}} = \frac{4.48}{\sqrt{7.28}\sqrt{4.68}} = \frac{4.48}{\sqrt{34.0704}} \approx \mathbf{0.768}$$
- Kết quả trên Slide 39: $\operatorname{sim}(1, 1) = 1.00$, và 2 phim lân cận nhất được user 5 đánh giá là **Movie 3** ($s_{1,3} = 0.658$) và **Movie 6** ($s_{1,6} = 0.768$).

**Bước 4 — Dự đoán bằng trung bình có trọng số** *(Slide 40)*:
Áp dụng công thức $r_{ix} = \frac{\sum_{j \in N(i; x)} s_{ij} \cdot r_{jx}}{\sum s_{ij}}$ với $r_{3,5} = 2$ và $r_{6,5} = 3$:

$$r_{1,5} = \frac{0.658 \times 2 + 0.768 \times 3}{0.658 + 0.768} = \frac{1.316 + 2.304}{1.426} = \frac{3.620}{1.426} \approx \mathbf{2.54}$$

*(Ghi chú trình bày trên Slide 40: công thức phía dưới slide tính rõ $r_{1,5} = 2.54$, trong khi ô màu đỏ trên bảng hiển thị làm tròn/giá trị phiên bản cũ là `2.6`.)*

---

### 4.4. So sánh thực tiễn: Item-Item vs. User-User *(Slide 41)*

- Trong thực tế, **Item-Item CF thường hoạt động tốt hơn User-User CF**.
- **Lý do**:
  - **Mục hàng đơn giản hơn, còn người dùng có nhiều sở thích khác nhau** (*Items are simpler, users have multiple tastes*).
  - **Con người phức tạp hơn đồ vật** (*People are more complex than objects*) — ví dụ một bộ phim thường thuộc một vài thể loại nhất quán, trong khi một người có thể đồng thời thích cả phim hành động, hoạt hình lẫn tài liệu, khiến độ tương đồng giữa hai bộ phim ổn định và đáng tin cậy hơn độ tương đồng giữa hai người dùng.

---

### 4.5. Ưu điểm và Nhược điểm của Collaborative Filtering *(Slide 42)*

| Nhóm | Đặc điểm & Phân tích chi tiết |
| :--- | :--- |
| **`+` Ưu điểm (*Pros*)** | **Hoạt động cho mọi loại mục (*Works for any kind of item*)**: **không cần chọn hay trích xuất đặc trưng** (*No feature selection needed*) — khác hẳn Content-Based, CF dùng được ngay cho phim, nhạc, ảnh mà không cần gán nhãn đặc trưng thủ công. |
| **`–` Khởi động lạnh (*Cold Start*)** | Cần có **đủ lượng người dùng trong hệ thống** mới có thể tìm được người dùng/mục tương đồng phù hợp (*Need enough users in the system to find a match*). |
| **`–` Độ thưa dữ liệu (*Sparsity*)** | Ma trận người dùng / đánh giá rất thưa (*user/ratings matrix is sparse*), khiến việc **tìm các người dùng đã cùng đánh giá chung một tập mục** trở nên rất khó (*Hard to find users that have rated the same items*). |
| **`–` Vấn đề người đánh giá đầu tiên (*First rater*)** | **Không thể gợi ý một mục chưa từng được đánh giá trước đó** (*Cannot recommend an item that has not been previously rated*), đặc biệt ảnh hưởng đến **mục mới (*New items*)** và **mục kén người dùng / hiếm (*Esoteric items*)**. |
| **`–` Thiên lệch độ phổ biến (*Popularity bias*)** | Không thể gợi ý tốt cho người có **gu độc đáo (*unique taste*)**; hệ thống có xu hướng luôn đề xuất **các mục phổ biến (*popular items*)**. |

---

## 5. Phương pháp lai (*Hybrid Methods*) *(Slide 43)*

Để khắc phục nhược điểm riêng lẻ của từng nhóm phương pháp (như *cold-start*, *first-rater*, *overspecialization*), các hệ thống thực tế thường kết hợp chúng theo hai hướng chính:

1. **Triển khai từ hai bộ gợi ý khác nhau trở lên rồi kết hợp các dự đoán** (*Implement two or more different recommenders and combine predictions*):
   - Ví dụ: kết hợp bằng một **mô hình tuyến tính (*linear model*)** (tổng có trọng số đầu ra từ nhiều bộ gợi ý).
2. **Bổ sung phương pháp Content-Based vào Collaborative Filtering** (*Add content-based methods to collaborative filtering*):
   - Dùng **Hồ sơ mục (*Item profiles*)** để xử lý **vấn đề mục mới (*new item problem* / *first-rater*)**.
   - Dùng **Thông tin nhân khẩu học (*Demographics*)** (tuổi, giới tính, khu vực, ...) để xử lý **vấn đề người dùng mới (*new user problem* / *user cold-start*)**.

---

## 6. Nhận xét & Kinh nghiệm thực tiễn (*Remarks & Practical Tips*) *(Slides 44–50)*

Phần này bao gồm 3 trụ cột thực hành: **Đánh giá (*Evaluation*)**, **Độ đo sai số (*Error metrics*)**, và **Độ phức tạp / Tốc độ (*Complexity / Speed*)** *(Slide 44)* cùng lời khuyên về **Dữ liệu (*Add Data*)**.

### 6.1. Cách thiết lập đánh giá (*Evaluation*) *(Slides 45–46)*

- **Tập dữ liệu gốc** *(Slide 45)*: Xét ma trận tiện ích 10 người dùng × 6 bộ phim với các đánh giá đã biết (ô trống là chưa đánh giá):

| User \ Movie | M1 | M2 | M3 | M4 | M5 | M6 |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: |
| **U1** | 1 | 3 | 4 | | | |
| **U2** | | 3 | 5 | | | 5 |
| **U3** | | | 4 | 5 | | 5 |
| **U4** | | | 3 | | | |
| **U5** | | | 3 | | | |
| **U6** | 2 | | | 2 | | 2 |
| **U7** | | | | | 5 | |
| **U8** | | 2 | 1 | | | 1 |
| **U9** | | 3 | | | 3 | |
| **U10** | 1 | | | | | |

- **Phương pháp tách tập kiểm thử (*Test Data Set*)** *(Slide 46)*:
  - Che/ẩn đi một phần các đánh giá đã biết (trên slide 46 là vùng màu xanh dương ở góc dưới phải: `U6-M4 (2)`, `U6-M6 (2)`, `U7-M5 (5)`, `U8-M6 (1)`, `U9-M5 (3)` bị biến thành `?`) để làm **Tập kiểm thử (*Test Data Set*)**.
  - Dùng phần dữ liệu còn lại để dự đoán các ô `?`, sau đó so sánh giá trị dự đoán với điểm đánh giá thật đã bị ẩn.

### 6.2. Độ đo đánh giá dự đoán (*Evaluating Predictions*) *(Slide 47)*

So sánh các dự đoán với các đánh giá đã biết thông qua:
1. **Sai số toàn phương trung bình gốc (*Root-Mean-Square Error — RMSE*)**:
   $$\text{RMSE} = \sqrt{\frac{1}{|T|} \sum_{(x, i) \in T} \left(\hat{r}_{xi} - r_{xi}\right)^2}$$
   *(trong đó $T$ là tập kiểm thử, $r_{xi}$ là đánh giá thật và $\hat{r}_{xi}$ là đánh giá dự đoán; slide 47 gọi tên RMSE).*
2. **Độ chính xác tại top 10 (*Precision at top 10 — Precision@10*)**:
   - Tỷ lệ phần trăm các mục phù hợp/liên quan nằm trong top 10 gợi ý (*`% of relevant items in top 10`*):
     $$\text{Precision@10} = \frac{\text{Số mục phù hợp trong top 10 gợi ý}}{10}$$

### 6.3. Hạn chế của các độ đo sai số (*Problems with Error Measures*) *(Slide 48)*

- **Tập trung quá hẹp vào độ chính xác (*Narrow focus on accuracy*) đôi khi bỏ lỡ điều quan trọng thực sự**:
  - **Độ đa dạng của gợi ý (*Prediction Diversity*)**: gợi ý toàn phim giống hệt nhau có thể đạt sai số thấp nhưng trải nghiệm kém.
  - **Ngữ cảnh của gợi ý (*Prediction Context*)**: thời điểm, tâm trạng, thiết bị, người xem cùng...
  - **Thứ tự của các dự đoán (*Order of predictions*)**: xếp đúng mục hay nhất lên vị trí #1 quan trọng hơn nhiều so với vị trí #10.
- **Trong thực tế, ta chỉ quan tâm dự đoán chính xác các đánh giá cao (*high ratings*)**:
  - **RMSE có thể phạt nặng** một phương pháp dự đoán rất tốt các mục được chấm điểm cao nhưng lại dự đoán kém ở các mục điểm thấp (*RMSE might penalize a method that does well for high ratings and badly for others*), dù những mục điểm thấp vốn sẽ không bao giờ được gợi ý cho người dùng.

### 6.4. Độ phức tạp và tăng tốc Collaborative Filtering (*Complexity / Speed*) *(Slide 49)*

- **Vấn đề**: Tính toán Collaborative Filtering trực tiếp theo thời gian thực (*at runtime*) **quá tốn kém (*Too expensive to do at runtime*)** khi số lượng người dùng và mục rất lớn.
- **Giải pháp tăng tốc** (*"We already know how to do this!"*):
  1. **Tìm kiếm lân cận gần trong không gian nhiều chiều bằng LSH** (*Near-neighbor search in high dimensions — Locality-Sensitive Hashing*).
  2. **Phân cụm (*Clustering*)** (gom nhóm người dùng/mục trước để thu hẹp không gian tìm kiếm).
  3. **Giảm chiều dữ liệu (*Dimensionality reduction*)** (rút gọn số chiều ma trận thưa, giảm chi phí tính toán độ tương đồng).

### 6.5. Mẹo thực tế: Bổ sung dữ liệu (*Tip: Add Data*) *(Slide 50)*

- **Tận dụng toàn bộ dữ liệu hiện có (*Leverage all the data*)**:
  - Đừng cố cắt giảm kích thước dữ liệu chỉ để chạy được các thuật toán phức tạp/cầu kỳ (*Don't try to reduce data size in an effort to make fancy algorithms work*).
  - **Các phương pháp đơn giản chạy trên dữ liệu lớn thường cho kết quả tốt nhất** (*Simple methods on large data do best*).
- **Bổ sung thêm dữ liệu bên ngoài (*Add more data*)**:
  - *Ví dụ*: bổ sung thêm dữ liệu thể loại phim từ **IMDB** (*add IMDB data on genres*).

---

## Kiến thức trọng tâm cần nhớ (Chương 6)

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
