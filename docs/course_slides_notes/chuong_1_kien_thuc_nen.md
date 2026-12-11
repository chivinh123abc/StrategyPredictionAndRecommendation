# Chương 1: Kiến thức nền tảng (`Chapter 1: Preliminaries`)

> **Nguồn tài liệu:** `Chapter 1_ Preliminaries.pdf` (tổng cộng 44 slides, từ Slide 1 đến Slide 44).

## Tổng quan nội dung chương (Slides 1–2)

Chương 1 cung cấp bức tranh tổng thể về Khoa học dữ liệu cùng ba nền tảng toán học cốt lõi phục vụ cho toàn bộ môn học (Slide 1–2):

1. **Giới thiệu (`Introduction`)** — Slides 3–4
2. **Ôn tập Đại số tuyến tính (`Linear Algebra Review`)** — Slides 5–14
3. **Ôn tập Xác suất (`Probability Review`)** — Slides 15–36
4. **Thống kê (`Statistics`)** — Slides 37–44

---

## 1. Giới thiệu (`Introduction`) (Slides 3–4)

### 1.1. Khái niệm và 3 trụ cột của Khoa học dữ liệu (Slide 3)

- **Khoa học dữ liệu (`Data Science`)** là một lĩnh vực liên ngành (`interdisciplinary field`) kết hợp các phương pháp khoa học, quy trình, thuật toán và hệ thống để rút trích tri thức và hiểu biết giá trị (`insights`) từ cả **dữ liệu có cấu trúc (`structured data`)** lẫn **dữ liệu phi cấu trúc (`unstructured data`)**.
- Ngành Khoa học dữ liệu dựa trên **3 nguồn tri thức chính**:
  1. **Toán học & Thống kê (`Mathematics & Statistics`)**
  2. **Khoa học máy tính & Công nghệ thông tin (`Computer Science & Information Technology`)**
  3. **Kiến thức chuyên ngành (`Domain Knowledge` / `Domain Expertise`)** — sự am hiểu sâu sắc về ngành nghề, lĩnh vực hoặc bài toán cụ thể.
- **Mô tả sơ đồ Venn trên Slide 3:** Ba vòng tròn giao nhau biểu diễn `COMPUTER SCIENCE & IT`, `MATHEMATICS & STATISTICS`, và `DOMAIN EXPERTISE` (hiểu sâu về lĩnh vực/bài toán cụ thể). Vùng giao nhau chung ở chính giữa của cả ba vòng tròn chính là **`DATA SCIENCE`**.

### 1.2. Vai trò của Nhà khoa học dữ liệu và Quy trình làm việc (Slide 4)

- **Nhà khoa học dữ liệu (`Data Scientist`)** là người biến dữ liệu thô, lộn xộn (`messy data`) thành những hiểu biết hữu ích (`insights`).
- **Mô tả sơ đồ quy trình (`Data Science` pipeline) trên Slide 4:** Một chuỗi bước tuần tự từ trên xuống dưới:
  1. **`DATA COLLECTION AND CLEANING`** (Thu thập và làm sạch dữ liệu)
  2. $\rightarrow$ **`EXPLORATORY DATA ANALYSIS`** (Phân tích dữ liệu khám phá — EDA)
  3. $\rightarrow$ **`STATISTICAL MODELING AND MACHINE LEARNING`** (Mô hình hóa thống kê và Học máy)
  4. $\rightarrow$ **`DATA VISUALIZATION`** (Trực quan hóa dữ liệu)
  5. $\rightarrow$ **`DECISION MAKING`** (Ra quyết định — nút kết thúc dạng hình tròn)

---

## 2. Ôn tập Đại số tuyến tính (`Linear Algebra Review`) (Slides 5–14)

**Đại số tuyến tính (`Linear Algebra`)** là nhánh toán học nghiên cứu về các **không gian vector (`vector spaces`)** (Slide 5).

### 2.1. Vector (`Vectors`) (Slides 6–7)

- **Định nghĩa (Slide 6):** Một dãy số có thứ tự $(a_1, a_2, \dots, a_n)$ được gọi là một bộ $n$ phần tử có thứ tự (`ordered n-tuple`), tức một **vector (`vector`)**.
- **Phép cộng vector (`Vector Addition`) (Slide 6):** Với hai vector cùng số chiều $n$:
  $$\vec{u} = (u_1, u_2, \dots, u_n), \qquad \vec{v} = (v_1, v_2, \dots, v_n)$$
  tổng của chúng được tính bằng cách cộng từng tọa độ tương ứng:
  $$\vec{u} + \vec{v} = (u_1 + v_1,\, u_2 + v_2,\, \dots,\, u_n + v_n)$$
- **Phép nhân vector với số vô hướng (`Scalar Multiplication`) (Slide 7):** Với vector $\vec{v} = (v_1, v_2, \dots, v_n)$ và số vô hướng $k$:
  $$k\vec{v} = (kv_1,\, kv_2,\, \dots,\, kv_n)$$

### 2.2. Ma trận (`Matrices`) (Slides 8–13)

#### Định nghĩa và biểu diễn trong Python (Slide 8)

- **Ma trận (`Matrix`)** là một tập hợp các số được bố trí theo hai chiều (hàng và cột).
- Dạng ma trận minh họa trên Slide 8 (ma trận vuông cấp $n \times n$):
  $$A = \begin{bmatrix} a_{11} & a_{12} & \cdots & a_{1n} \\ a_{21} & a_{22} & \cdots & a_{2n} \\ \cdots & \cdots & \cdots & \cdots \\ a_{n1} & a_{n2} & \cdots & a_{nn} \end{bmatrix}$$
- **Biểu diễn bằng Python (`lists of lists`):** Dùng danh sách lồng danh sách, trong đó mỗi danh sách con có cùng độ dài và biểu thị một **hàng (`row`)** của ma trận (Slide 8):

```python
A = [[1, 2, 3],   # A có 2 hàng và 3 cột (2 rows and 3 columns)
     [4, 5, 6]]

B = [[1, 2],      # B có 3 hàng và 2 cột (3 rows and 2 columns)
     [3, 4],
     [5, 6]]
```

#### Phép cộng ma trận (`Matrix Addition`) (Slide 9)

- Điều kiện: Hai ma trận $A$ và $B$ phải có **cùng kích thước**.
- Công thức: Cộng từng phần tử ở vị trí tương ứng. Nếu $A = [a_{ij}]$ và $B = [b_{ij}]$ thì:
  $$A + B = [a_{ij} + b_{ij}]$$

#### Phép nhân ma trận với vô hướng (`Scalar Multiplication`) (Slide 10)

- Với ma trận $A = [a_{ij}]$ bất kỳ và số vô hướng $k$, nhân từng phần tử của $A$ với $k$:
  $$kA = [k a_{ij}]$$

#### Phép nhân hai ma trận (`Matrix Multiplication`) (Slides 11–12)

- **Công thức tổng quát (Slide 11):** Cho ma trận $A$ kích thước $m \times n$ và ma trận $B$ kích thước $n \times k$. Tích $C = AB$ là ma trận kích thước $m \times k$:
  $$C = \begin{bmatrix} c_{11} & c_{12} & \dots & c_{1k} \\ c_{21} & c_{22} & \dots & c_{2k} \\ \vdots & \vdots & \ddots & \vdots \\ c_{m1} & c_{m2} & \dots & c_{mk} \end{bmatrix}, \qquad c_{ij} = \sum_{r=1}^{n} a_{ir} \cdot b_{rj}$$
  (Lưu ý điều kiện khả nhân: số cột của $A$ phải bằng số hàng của $B$, đều bằng $n$.)

- **Ví dụ số minh họa (Slide 12):** Cho hai ma trận:
  $$A = \begin{bmatrix} 1 & 1 & 3 \\ 2 & -1 & -2 \end{bmatrix} \quad (2 \times 3), \qquad B = \begin{bmatrix} 1 & -2 \\ -2 & 1 \\ 1 & 2 \end{bmatrix} \quad (3 \times 2)$$
  - Tính tích $AB$ (kích thước $2 \times 2$):
    $$AB = \begin{bmatrix} 1 & 1 & 3 \\ 2 & -1 & -2 \end{bmatrix} \begin{bmatrix} 1 & -2 \\ -2 & 1 \\ 1 & 2 \end{bmatrix} = \begin{bmatrix} 2 & 5 \\ 2 & -9 \end{bmatrix}$$
    - Chi tiết từng phần tử:
      - $c_{11} = 1(1) + 1(-2) + 3(1) = 2$
      - $c_{12} = 1(-2) + 1(1) + 3(2) = 5$
      - $c_{21} = 2(1) + (-1)(-2) + (-2)(1) = 2$
      - $c_{22} = 2(-2) + (-1)(1) + (-2)(2) = -9$
  - Tính tích $BA$ (kích thước $3 \times 3$):
    $$BA = \begin{bmatrix} 1 & -2 \\ -2 & 1 \\ 1 & 2 \end{bmatrix} \begin{bmatrix} 1 & 1 & 3 \\ 2 & -1 & -2 \end{bmatrix} = \begin{bmatrix} -3 & 3 & 7 \\ 0 & -3 & -8 \\ 5 & -1 & -1 \end{bmatrix}$$
    - Chi tiết từng phần tử:
      - Hàng 1: $1(1) + (-2)(2) = -3$, $\;1(1) + (-2)(-1) = 3$, $\;1(3) + (-2)(-2) = 7$
      - Hàng 2: $(-2)(1) + 1(2) = 0$, $\;(-2)(1) + 1(-1) = -3$, $\;(-2)(3) + 1(-2) = -8$
      - Hàng 3: $1(1) + 2(2) = 5$, $\;1(1) + 2(-1) = -1$, $\;1(3) + 2(-2) = -1$
  - **Nhận xét:** Ví dụ cho thấy phép nhân ma trận **không giao hoán** ($AB \neq BA$, thậm chí kết quả còn khác kích thước: $2 \times 2$ so với $3 \times 3$).

#### Chuyển vị của ma trận (`Transpose of a Matrix`) (Slide 13)

- **Định nghĩa:** Nếu $A$ là ma trận kích thước $m \times n$, thì **ma trận chuyển vị (`transpose`)** của $A$, ký hiệu $A^T$, là ma trận kích thước $n \times m$ mà các hàng của nó chính là các cột của $A$ theo đúng thứ tự ban đầu (tức $(A^T)_{ij} = a_{ji}$).

### 2.3. Bài tập thực hành Đại số tuyến tính (`Exercises`) (Slide 14)

Slide 14 yêu cầu viết chương trình Python thực hiện:
- **(a)** Cộng hai ma trận, nhân một ma trận với một số vô hướng, và nhân hai ma trận.
- **(b)** Tính ma trận chuyển vị của một ma trận.
- **Yêu cầu triển khai theo 2 cách cho mỗi bài:**
  1. Tự cài đặt trực tiếp dựa trên định nghĩa, định lý và cấu trúc toán học (Python thuần).
  2. Sử dụng thư viện Python (ví dụ: `numpy`).

---

## 3. Ôn tập Xác suất (`Probability Review`) (Slides 15–36)

### 3.1. Không gian mẫu và Biến cố (`Sample Spaces and Events`) (Slides 16–20)

- **Phép thử ngẫu nhiên (`Random Experiment`) (Slide 16):** Phép thử có thể tạo ra các kết quả khác nhau ngay cả khi được lặp lại trong những điều kiện hoàn toàn giống nhau.
- **Không gian mẫu (`Sample Space`), ký hiệu $S$ (Slide 16):** Tập hợp toàn bộ các kết quả có thể có của phép thử ngẫu nhiên. Phân thành 2 loại:
  - **Rời rạc (`Discrete`):** Gồm tập hữu hạn hoặc vô hạn đếm được các kết quả.
  - **Liên tục (`Continuous`):** Chứa một khoảng số thực (hữu hạn hoặc vô hạn).
- **Biến cố (`Event`), ký hiệu $E$ (Slide 16):** Một tập con của không gian mẫu ($E \subseteq S$).

#### Các phép toán và quan hệ giữa các biến cố (Slides 17–20)

| Khái niệm | Ký hiệu | Định nghĩa & Mô tả sơ đồ Venn trên Slide | Nguồn |
| :--- | :--- | :--- | :--- |
| **Hợp (`Union`)** | $E_1 \cup E_2$ hoặc $E_1 + E_2$ | Tập các kết quả thuộc ít nhất một trong hai biến cố $E_1, E_2$. Sơ đồ Venn tô vàng toàn bộ vùng của cả hai hình tròn $E_1$ và $E_2$ trong khung $S$. | Slide 17 |
| **Giao (`Intersection`)** | $E_1 \cap E_2$ hoặc $E_1 E_2$ | Tập các kết quả đồng thời thuộc cả $E_1$ và $E_2$. Sơ đồ Venn chỉ tô vàng phần chồng lấn ở giữa hai hình tròn $E_1$ và $E_2$. | Slide 18 |
| **Phần bù (`Complement`)** | $E'$ | Tập các kết quả thuộc $S$ nhưng không thuộc $E$. Sơ đồ Venn tô xanh lá hình bầu dục $E$ và tô vàng toàn bộ phần còn lại của khung chữ nhật biểu diễn $E'$. | Slide 19 |
| **Xung khắc (`Mutually Exclusive`)** | $E_1 \cap E_2 = \varnothing$ | Hai biến cố không thể đồng thời xảy ra (không có kết quả chung). Sơ đồ Venn vẽ hai hình $E_1$ (xanh lá) và $E_2$ (vàng) nằm hoàn toàn tách rời nhau trong $S$. | Slide 20 |

### 3.2. Quy tắc cộng xác suất (`Addition Rules`) (Slides 21–22)

- **Hai biến cố bất kỳ $E_1, E_2$ (Slide 21):**
  $$P(E_1 \cup E_2) = P(E_1) + P(E_2) - P(E_1 \cap E_2)$$
- **Ba biến cố bất kỳ $E_1, E_2, E_3$ (Slide 21):**
  $$P(E_1 \cup E_2 \cup E_3) = P(E_1) + P(E_2) + P(E_3) - P(E_1 \cap E_2) - P(E_1 \cap E_3) - P(E_2 \cap E_3) + P(E_1 \cap E_2 \cap E_3)$$
- **Hai biến cố xung khắc (Slide 22):** Nếu hai biến cố xung khắc (slide ghi câu dẫn với $A, B$ và viết công thức với $E_1, E_2$):
  $$P(E_1 \cup E_2) = P(E_1) + P(E_2)$$
- **Họ $k$ biến cố đôi một xung khắc (Slide 22):** Một tập hợp gồm $E_1, E_2, \dots, E_k$ gọi là xung khắc từng đôi nếu với mọi cặp $i \neq j$ đều có $E_i \cap E_j = \varnothing$. Khi đó:
  $$P(E_1 \cup E_2 \cup \dots \cup E_k) = P(E_1) + P(E_2) + \dots + P(E_k)$$

### 3.3. Xác suất có điều kiện, Quy tắc nhân và Xác suất toàn phần (Slides 23–24)

- **Xác suất có điều kiện (`Conditional Probability`) (Slide 23):** Xác suất xảy ra biến cố $B$ khi đã biết kết quả nằm trong biến cố $A$, ký hiệu $P(B \mid A)$:
  $$P(B \mid A) = \frac{P(A \cap B)}{P(A)}, \quad P(A) > 0$$
  $$P(A \mid B) = \frac{P(A \cap B)}{P(B)}, \quad P(B) > 0$$

- **Quy tắc nhân (`Multiplication Rule`) (Slide 24):** Từ định nghĩa xác suất có điều kiện $P(B \mid A) = \dfrac{P(A \cap B)}{P(A)}$ ($P(A) > 0$), với hai biến cố bất kỳ $A$ và $B$:
  $$P(A \cap B) = P(B \mid A) P(A) = P(A \mid B) P(B)$$

- **Quy tắc xác suất toàn phần (`Total Probability Rule`) (Slide 24):**
  - Với hai biến cố $A$ và $B$ bất kỳ (phân rã theo $A$ và phần bù $A'$):
    $$P(B) = P(B \cap A) + P(B \cap A') = P(B \mid A) P(A) + P(B \mid A') P(A')$$
  - Tổng quát cho $k$ tập hợp $E_1, E_2, \dots, E_k$ **đôi một xung khắc và đầy đủ (`mutually exclusive and exhaustive`)** (tức $E_i \cap E_j = \varnothing$ với $i \neq j$ và $\bigcup_{i=1}^k E_i = S$):
    $$P(B) = P(B \cap E_1) + P(B \cap E_2) + \dots + P(B \cap E_k) = P(B \mid E_1) P(E_1) + P(B \mid E_2) P(E_2) + \dots + P(B \mid E_k) P(E_k)$$

### 3.4. Tính độc lập (`Independence`) (Slide 25)

Hai biến cố $A$ và $B$ được gọi là **độc lập (`independent`)** nếu một trong ba điều kiện tương đương sau được thỏa mãn:
1. $P(A \mid B) = P(A)$
2. $P(B \mid A) = P(B)$
3. $P(A \cap B) = P(A) P(B)$

### 3.5. Định lý Bayes (`Bayes' Theorem`) (Slides 26–27)

- Với hai biến cố $A, B$ bất kỳ thỏa mãn $P(B) > 0$:
  $$P(A \mid B) = \frac{P(B \mid A) P(A)}{P(B)}$$
- **Cơ sở suy dẫn (Slide 26):** Xuất phát trực tiếp từ hai công thức xác suất có điều kiện:
  $$P(B \mid A) = \frac{P(A \cap B)}{P(A)} \; (P(A) > 0) \quad \text{và} \quad P(A \mid B) = \frac{P(A \cap B)}{P(B)} \; (P(B) > 0)$$
  thay $P(A \cap B) = P(B \mid A) P(A)$ vào công thức thứ hai thu được Định lý Bayes (nhấn mạnh lại trên Slide 27).

### 3.6. Biến ngẫu nhiên (`Random Variables`) (Slide 28)

- **Biến ngẫu nhiên (`Random Variable`):** Biến mà tập các giá trị có thể nhận của nó gắn liền với một **phân phối xác suất (`probability distribution`)**.
- **Biến ngẫu nhiên rời rạc (`Discrete Random Variable`):** Có miền giá trị hữu hạn hoặc vô hạn đếm được.
- **Biến ngẫu nhiên liên tục (`Continuous Random Variable`):** Có miền giá trị là một khoảng số thực (hữu hạn hoặc vô hạn).

### 3.7. Hàm mật độ xác suất (PDF) và Hàm phân phối tích lũy (CDF) (Slides 29, 35)

- **Hàm mật độ xác suất (`Probability Density Function` — PDF) (Slide 29):** Với biến ngẫu nhiên liên tục $X$, hàm $f(x)$ là PDF khi thỏa mãn 2 tính chất:
  1. Không âm (xác suất không thể mang giá trị âm):
     $$f(x) \ge 0$$
  2. Tổng xác suất trên toàn miền giá trị bằng $1$:
     $$\int_{-\infty}^{\infty} f(x)\,dx = 1$$
  - **Ý nghĩa trực quan:** Đường cong $f(x)$ cho thấy xác suất phân bổ ra sao theo $x$, và **tổng diện tích dưới đường cong bằng $1$**.
  - **Mô tả biểu đồ trên Slide 29:** Biểu đồ `Probability Density Function (Normal Distribution)` vẽ đường cong hình chuông đối xứng tại $x = 0$ trên đoạn $x \in [-4, 4]$, đạt đỉnh gần $f(0) \approx 0.40$ (phân phối chuẩn tắc), phần diện tích bên dưới đường cong được tô màu xanh nhạt tượng trưng cho tổng diện tích bằng $1$.

- **Hàm phân phối tích lũy (`Cumulative Distribution Function` — CDF) (Slide 35):** Với biến ngẫu nhiên liên tục $X$, CDF được định nghĩa là xác suất $X$ nhận giá trị không vượt quá $x$:
  $$F(x) = P(X \le x) = \int_{-\infty}^{x} f(u)\,du, \qquad -\infty < x < \infty$$

### 3.8. Kỳ vọng, Phương sai và Độ lệch chuẩn (`Mean and Variance`) (Slide 30)

Cho $X$ là biến ngẫu nhiên liên tục có hàm mật độ xác suất $f(x)$:

- **Kỳ vọng / Giá trị trung bình (`Mean` / `Expected Value`), ký hiệu $\mu$ hoặc $E(X)$:**
  $$\mu = E(X) = \int_{-\infty}^{\infty} x f(x)\,dx$$
- **Phương sai (`Variance`), ký hiệu $V(X)$ hoặc $\sigma^2$:**
  $$\sigma^2 = V(X) = \int_{-\infty}^{\infty} (x - \mu)^2 f(x)\,dx$$
- **Độ lệch chuẩn (`Standard Deviation`), ký hiệu $\sigma$:**
  $$\sigma = \sqrt{\sigma^2}$$

### 3.9. Phân phối đều liên tục (`Continuous Uniform Distribution`) (Slides 31–32)

- **Hàm mật độ xác suất (Slide 31):** Biến ngẫu nhiên liên tục $X$ có phân phối đều trên đoạn $[a, b]$ nếu PDF của nó là hằng số trên đoạn đó:
  $$f(x) = \frac{1}{b - a}, \qquad a \le x \le b$$
  (và $f(x) = 0$ với $x \notin [a, b]$).
- **Kỳ vọng và Phương sai (Slide 31):** Từ công thức $\mu = E(X) = \int_{-\infty}^{\infty} x f(x)\,dx$ và định nghĩa phương sai, ta thu được:
  $$\mu = E(X) = \frac{a + b}{2}, \qquad \sigma^2 = V(X) = \frac{(b - a)^2}{12}$$
  *(Kiểm chứng nhanh: $\int_a^b \frac{x}{b-a}\,dx = \frac{b^2 - a^2}{2(b-a)} = \frac{a+b}{2}$; và $\int_a^b \frac{(x - \frac{a+b}{2})^2}{b-a}\,dx = \frac{(b-a)^2}{12}$.)*
- **Hàm phân phối tích lũy CDF (Slide 32):** Thể hiện xác suất biến ngẫu nhiên nhỏ hơn hoặc bằng một giá trị $x$:
  $$F(x) = \begin{cases} 0 & \text{nếu } x < a \\ \dfrac{x - a}{b - a} & \text{nếu } a \le x < b \\ 1 & \text{nếu } b \le x \end{cases}$$

### 3.10. Phân phối chuẩn (`Normal Distribution`) và Phân phối chuẩn tắc (Slides 33–34)

- **Phân phối chuẩn / Phân phối Gauss (`Normal Distribution` / `Gaussian Distribution`) (Slide 33):**
  - Biến ngẫu nhiên liên tục $X$ tuân theo phân phối chuẩn với kỳ vọng $\mu$ và độ lệch chuẩn $\sigma$ có hàm mật độ xác suất:
    $$f(x) = \frac{1}{\sigma\sqrt{2\pi}} e^{-\frac{(x - \mu)^2}{2\sigma^2}}$$
  - Đường cong có dạng **hình chuông (`bell curve`)** và được xác định hoàn toàn bởi 2 tham số:
    - $\mu$: vị trí tâm (đỉnh đối xứng) của hình chuông.
    - $\sigma$: độ rộng (mức độ trải phẳng hay nhọn) của hình chuông.
  - **Mô tả biểu đồ trên Slide 33 (`Figure 6-2. Various normal pdfs`):** Đồ thị trên miền $x \in [-6, 6]$, $y \in [0, 0.8]$ so sánh 4 đường cong chuẩn:
    - $\mu = 0, \sigma = 1$ (nét liền xanh dương): tâm tại $0$, đỉnh cao $\approx 0.4$.
    - $\mu = 0, \sigma = 2$ (nét đứt xanh lá): tâm tại $0$, $\sigma$ lớn hơn nên chuông thấp và bè rộng hơn (đỉnh $\approx 0.2$).
    - $\mu = 0, \sigma = 0.5$ (nét chấm đỏ): tâm tại $0$, $\sigma$ nhỏ hơn nên chuông hẹp và cao nhọn hơn (đỉnh $\approx 0.8$).
    - $\mu = -1, \sigma = 1$ (nét chấm-gạch xanh ngọc): cùng hình dạng với đường $(\mu = 0, \sigma = 1)$ nhưng dịch chuyển sang trái về tâm $x = -1$.

- **Phân phối chuẩn tắc (`Standard Normal Distribution`) (Slide 34):**
  - Là phân phối chuẩn đặc biệt với $\mu = 0$ và $\sigma^2 = 1$, ký hiệu biến ngẫu nhiên là $Z$.
  - **Chuẩn hóa (`Standardization`):** Nếu $X$ tuân theo phân phối chuẩn với $E(X) = \mu$ và $V(X) = \sigma^2$, thì biến biến đổi:
    $$Z = \frac{X - \mu}{\sigma}$$
    là một biến ngẫu nhiên chuẩn tắc.

### 3.11. Định lý Giới hạn Trung tâm (`The Central Limit Theorem` — CLT) (Slide 36)

- Cho $x_1, \dots, x_n$ là các biến ngẫu nhiên (độc lập, cùng phân phối) có cùng kỳ vọng $\mu$ và độ lệch chuẩn $\sigma$. Khi cỡ mẫu $n$ đủ lớn, trung bình cộng của chúng:
  $$\bar{x} = \frac{1}{n}(x_1 + \dots + x_n)$$
  sẽ **xấp xỉ tuân theo phân phối chuẩn** với:
  - Kỳ vọng: $\mu$
  - Độ lệch chuẩn: $\dfrac{\sigma}{\sqrt{n}}$

---

## 4. Thống kê (`Statistics`) (Slides 37–44)

**Thống kê (`Statistics`)** là hệ thống các phương pháp toán học và kỹ thuật dùng để mô tả, phân tích và thấu hiểu dữ liệu (Slide 37).

### 4.1. Mô tả một tập dữ liệu đơn biến (`Describing a Single Set of Data`) (Slides 38–43)

Việc mô tả một tập dữ liệu gồm 2 trụ cột chính (Slide 38):
1. **Đo lường xu hướng trung tâm (`Measuring the Central Tendency`)**
2. **Đo lường độ phân tán (`Measuring the Dispersion of Data`)**

#### A. Đo lường xu hướng trung tâm (`Central Tendency`) (Slides 39–40)

- **Trung bình (`Mean` / `Average`) (Slide 39):** Tổng tất cả giá trị dữ liệu chia cho số lượng phần tử.
- **Trung vị (`Median`) (Slide 39):** Giá trị nằm ở giữa tập dữ liệu sau khi sắp xếp; là mốc mà $50\%$ dữ liệu nằm dưới nó.
  - Cách tính:
    1. Sắp xếp toàn bộ điểm dữ liệu theo thứ tự tăng (hoặc giảm) dần.
    2. Lấy phần tử chính giữa nếu số lượng lẻ; nếu số lượng chẵn thì lấy trung bình cộng của hai phần tử chính giữa.
  - **Ví dụ số trên Slide 39:**
    - Dãy 7 phần tử (lẻ): `1, 3, 3, 6, 7, 8, 9` $\Rightarrow \text{Median} = \mathbf{6}$.
    - Dãy 8 phần tử (chẵn): `1, 2, 3, 4, 5, 6, 8, 9` $\Rightarrow \text{Median} = (4 + 5) \div 2 = \mathbf{4.5}$.
- **Yếu vị (`Mode`) (Slide 39):** Giá trị (hoặc các giá trị) xuất hiện thường xuyên nhất trong tập dữ liệu.

- **Độ lệch phân phối (`Skewness`) và tương quan giữa Mean, Median, Mode (Slide 40):**
  - **Lệch dương / lệch phải (`Positively skewed`):** Giá trị `mode` nhỏ hơn `median` (thường $\text{Mode} < \text{Median} < \text{Mean}$).
  - **Lệch âm / lệch trái (`Negatively skewed`):** Giá trị `mode` lớn hơn `median` (thường $\text{Mean} < \text{Median} < \text{Mode}$).
  - **Mô tả biểu đồ trên Slide 40 (`Figure 2.1`):** Ba đồ thị so sánh vị trí Mean, Median, Mode:
    - `(a) Symmetric data` (Dữ liệu đối xứng): Hình chuông cân xứng, $\text{Mean} = \text{Median} = \text{Mode}$ hội tụ tại một đường thẳng đứng ở giữa.
    - `(b) Positively skewed data` (Dữ liệu lệch dương): Đỉnh dồn về trái, đuôi kéo dài sang phải; theo chiều tăng của trục hoành có thứ tự $\text{Mode} < \text{Median} < \text{Mean}$.
    - `(c) Negatively skewed data` (Dữ liệu lệch âm): Đỉnh dồn về phải, đuôi kéo dài sang trái; theo chiều tăng của trục hoành có thứ tự $\text{Mean} < \text{Median} < \text{Mode}$.

#### B. Đo lường độ phân tán (`Dispersion of Data`) (Slides 41–43)

Nhằm đánh giá mức độ dữ liệu trải rộng hay tập trung quanh tâm (Slide 41):

- **Khoảng biến thiên (`Data range`) (Slide 41):** Hiệu giữa giá trị lớn nhất và nhỏ nhất: $\text{max}() - \text{min}()$.
- **Phân vị (`Quantile`) (Slides 41–42):** Các điểm chia phân phối dữ liệu đã sắp xếp thành các đoạn liên tiếp có tỷ lệ phần tử bằng nhau:
  - **`2-quantile`:** $1$ điểm chia phân phối thành 2 nửa dưới và trên $\Rightarrow$ chính là **trung vị (`median`)**.
  - **`4-quantiles` (tứ phân vị — `quartiles`):** **$3$ điểm dữ liệu** ($Q_1, Q_2, Q_3$) chia phân phối thành 4 phần bằng nhau, mỗi phần ứng với $1/4$ ($25\%$) tập dữ liệu.
  - **`100-quantiles` (bách phân vị — `percentiles`):** **$99$ điểm dữ liệu** chia phân phối thành 100 phần liên tiếp bằng nhau.
  - **Mô tả biểu đồ trên Slide 42 (`Figure 2.2`):** Đường cong phân phối của một thuộc tính $X$ được chia thành 4 phần diện tích bằng nhau bởi 3 mốc $Q_1$ (`25th percentile`, vùng bên trái tô xám chiếm `25%`), $Q_2$ (`Median`, bách phân vị thứ 50), và $Q_3$ (`75th percentile`).
- **Phương sai (`Variance`, $\sigma^2$) và Độ lệch chuẩn (`Standard Deviation`, $\sigma$) (Slide 43):**
  - **Phương sai ($\sigma^2$):** Đo mức độ các con số trong tập dữ liệu lệch xa khỏi giá trị trung bình (`mean`) của cả tập.
  - **Độ lệch chuẩn ($\sigma$):** Bằng căn bậc hai của phương sai ($\sigma = \sqrt{\sigma^2}$), giữ cùng đơn vị đo với dữ liệu gốc.

### 4.2. Kiểm định giả thuyết thống kê (`Statistical Hypothesis Testing`) (Slide 44)

- **Mục tiêu:** Đánh giá xem một giả thuyết đề ra có khả năng đúng hay không dựa trên bằng chứng từ dữ liệu mẫu.
- **Hai giả thuyết đối chứng:**
  - **Giả thuyết không (`Null hypothesis`, $H_0$):** Trạng thái mặc định — thường phát biểu rằng "không có sự khác biệt" (`no difference`) hoặc "không có tác động" (`no effect`).
  - **Giả thuyết đối (`Alternative hypothesis`, $H_1$):** Giả thuyết cần so sánh đối chiếu với $H_0$.
- **Trị số $p$ (`p-value`):** Tính từ dữ liệu mẫu thông qua các phép kiểm định thống kê; biểu thị xác suất (quan sát được dữ liệu/thống kê kiểm định như mẫu) với giả định $H_0$ là đúng.
- **Quy tắc ra quyết định (mức ý nghĩa $\alpha = 5\%$):**
  - Nếu $\text{p-value} < 5\%$ ($0.05$): **Bác bỏ giả thuyết không (`reject the null`)**.
  - Ngược lại ($\text{p-value} \ge 5\%$): **Chấp nhận / chưa đủ cơ sở bác bỏ giả thuyết không** (slide diễn đạt ngắn gọn là `accept the null`).

---

## Kiến thức trọng tâm cần nhớ (Chương 1)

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
