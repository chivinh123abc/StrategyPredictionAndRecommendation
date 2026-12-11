# Chương 2: Chuẩn bị dữ liệu (`Chapter 2: Data Preparation`)

> **Nguồn tài liệu:** `docs/course_slides/Chapter 2_ Data Preparation.pdf` (Tổng cộng **54 slide**, từ Slide 1 đến Slide 54).

---

## Tổng quan & Bố cục chương (Slides 1–2)

Chương 2 trình bày quy trình chuẩn bị dữ liệu (`Data Preparation`) — giai đoạn nền tảng nằm ngay đầu quy trình Khoa học dữ liệu (`Data Science`), trước khi bước vào phân tích khám phá và xây dựng mô hình (Slide 1–2).

### Quy trình Khoa học dữ liệu minh họa trong slide (Slide 2)

```mermaid
flowchart TD
    A["DATA SCIENCE"] --> B["DATA COLLECTION AND CLEANING"]
    B --> C["EXPLORATORY DATA ANALYSIS"]
    C --> D["STATISTICAL MODELING AND MACHINE LEARNING"]
    D --> E["DATA VISUALIZATION"]
    E --> F(("DECISION MAKING"))
```

### Nội dung chính của Chương 2 (`Outlines`, Slide 2)

1. **Thu thập dữ liệu** (`Data Collection`) — Slides 3–13
2. **Làm sạch dữ liệu** (`Data Cleaning`) — Slides 14–31
3. **Chuẩn hóa dữ liệu** (`Data Normalization`) — Slides 32–39
4. **Giảm dữ liệu** (`Data Reduction`) — Slides 40–54

---

## 1. Thu thập dữ liệu (`Data Collection`) (Slides 3–13)

Mục tiêu thực hành: đưa dữ liệu vào Python và chuyển về đúng định dạng cần thiết (*"Getting data into Python and into the right formats"*, Slide 3).

### 1.1. Khái niệm & Đặc điểm dữ liệu nguồn (Slide 4)

- **Thu thập dữ liệu (`Collecting data`)** là quá trình tập hợp toàn bộ dữ liệu cần thiết từ các nguồn liên quan (*assembling all the data you need from relevant sources*).
- Dữ liệu tồn tại ở nhiều nguồn và có định dạng rất đa dạng: hình ảnh (`images`), văn bản (`text`), video (`video`), âm thanh (`audio`), dữ liệu từ mạng xã hội (`social networks`), các trang web trực tuyến (`online websites`), hoặc các nguồn dữ liệu khác.

### 1.2. Hai phương pháp thu thập dữ liệu (Slide 5)

| Phương pháp | Định nghĩa | Ví dụ / Nguồn cụ thể |
| :--- | :--- | :--- |
| **Thu thập dữ liệu sơ cấp** (`Primary Data Collection`) | Dữ liệu do chính nhà nghiên cứu trực tiếp thu thập lần đầu (*first-hand*) cho một mục đích cụ thể. | • Khảo sát & bảng hỏi (`Surveys & Questionnaires`)<br>• Phỏng vấn (`Interviews`)<br>• Thí nghiệm (`Experiments`)<br>• Quan sát trực tiếp (`Direct Observations`) |
| **Thu thập dữ liệu thứ cấp** (`Secondary Data Collection`) | Dữ liệu đã được người khác thu thập từ trước (*collected by someone else*). | • Báo cáo của chính phủ (`Government reports`)<br>• Cơ sở dữ liệu trực tuyến (`Online databases`)<br>• Bài báo & tạp chí nghiên cứu (`Research articles & journals`)<br>• Hồ sơ doanh nghiệp (`Company records`)<br>• Phân tích mạng xã hội (`Social media analytics`) |

### 1.3. Trình thu thập dữ liệu Web (`Web Crawler`) (Slides 6–9)

#### Khái niệm (Slide 6)
- **Web crawlers** còn được gọi là **`spiders`** hoặc **`robots`**. Chúng được dùng vì tài nguyên trên Web được phân tán rộng khắp trên các trang web phân bố toàn cầu (*dispensed widely across globally distributed sites*).

#### Hai loại dữ liệu chính trên Web phục vụ thuật toán khai phá (Slide 7)
1. **Thông tin nội dung Web (`Web content information`)**: các tài liệu web thực tế và các liên kết do người dùng tạo ra.
   - **Dữ liệu tài liệu (`Document Data`)**: trích xuất trực tiếp từ trang Web (văn bản `text`, hình ảnh `images`, đa phương tiện `multimedia`).
   - **Dữ liệu liên kết (`Linkage Data`)**: Web có thể được xem như một đồ thị khổng lồ (*massive graph*), trong đó:
     - **Đỉnh (`Nodes`)** = các trang Web (`Web pages`).
     - **Cạnh (`Edges`)** = các siêu liên kết (`hyperlinks`) nối giữa các trang đó.
2. **Dữ liệu sử dụng Web (`Web usage data`)**: các mẫu hành vi/hoạt động của người dùng thu nhận qua ứng dụng Web.
   - **Giao dịch Web, đánh giá và phản hồi người dùng (`Web transactions, ratings, and user feedback`)**: các tương tác như mua hàng (`purchases`), lượt thích (`likes`), đánh giá (`reviews`).
   - **Nhật ký Web (`Web logs`)**: hành vi duyệt web lưu trong nhật ký máy chủ (`server logs`), ghi nhận lượt truy cập (`visits`), lượt nhấp chuột (`clicks`), và lộ trình điều hướng (`navigation paths`).

#### Ứng dụng của Web Crawler (Slide 8)
Các ứng dụng trên Web chia làm hai hướng: **lấy nội dung làm trung tâm (`content-centric`)** hoặc **lấy hành vi sử dụng làm trung tâm (`usage-centric`)**:
- **Ứng dụng hướng nội dung (`Content-centric applications`)** — tìm kiếm (`search`), phân cụm (`clustering`), phân loại (`classification`):
  - Các ứng dụng khai phá dữ liệu (`Data mining applications`).
  - Thu thập web và khám phá tài nguyên (`Web crawling and resource discovery`).
  - Tìm kiếm trên Web (`Web search`).
  - Khai phá liên kết Web (`Web linkage mining`).
- **Ứng dụng hướng hành vi sử dụng (`Usage-centric applications`)** — khai phá hoạt động người dùng trên Web để suy luận:
  - Hệ thống gợi ý (`Recommender systems`).
  - Phân tích nhật ký Web (`Web log analysis`).

#### Thuật toán Crawler cơ bản (`A Basic Crawler Algorithm`, Slide 9)

```text
Algorithm BasicCrawler(Seed URLs: S, Selection Algorithm: A)
begin
    FrontierList = S;
    repeat
        Use algorithm A to select URL X ∈ FrontierSet;
        FrontierList = FrontierList - {X};
        Fetch URL X and add to repository;
        Add all relevant URLs in fetched document X to
            end of FrontierList;
    until termination criterion;
end
```

> **Ghi chú chi tiết (Slide 9):**
> - Đầu vào gồm tập URL hạt giống (`Seed URLs`) $S$ và thuật toán lựa chọn (`Selection Algorithm`) $\mathcal{A}$.
> - Khởi tạo danh sách biên `FrontierList = S`.
> - Trong vòng lặp `repeat ... until termination criterion`: chọn một URL $X$ từ tập biên (trong slide ghi `FrontierSet`, tương ứng `FrontierList`) bằng thuật toán $\mathcal{A}$, loại $X$ khỏi `FrontierList`, tải nội dung tại $X$ về kho lưu trữ (`repository`), rồi bổ sung toàn bộ các URL liên quan tìm thấy trong tài liệu $X$ vào cuối `FrontierList` cho đến khi thỏa điều kiện dừng (`termination criterion`).

### 1.4. Trích xuất dữ liệu Web (`Web Scraping`) & API (Slides 10–13)

#### Khái niệm & Cấu trúc HTML (Slide 10)
- **Web Scraping** là quá trình tự động trích xuất dữ liệu từ các trang web (*automatically extracting data from websites*).
- Ví dụ tài liệu HTML minh họa (Slide 10):

```html
<html>
    <head>
        <title>A web page</title>
    </head>
    <body>
        <p id="author">Joel Grus</p>
        <p id="subject">Data Science</p>
    </body>
</html>
```

#### Trích xuất HTML bằng `BeautifulSoup` và `requests` (Slide 11)
- Để lấy dữ liệu từ HTML (slide ghi tắt *"HTM"*), sử dụng thư viện **`BeautifulSoup`** — thư viện xây dựng cấu trúc cây (`tree`) từ các phần tử trên trang web và cung cấp giao diện đơn giản để truy cập chúng.
- Ví dụ mã nguồn Python (Slide 11):

```python
from bs4 import BeautifulSoup
import requests

# I put the relevant HTML file on GitHub. In order to fit
# the URL in the book I had to split it across two lines.
# Recall that whitespace-separated strings get concatenated.

url = ("https://raw.githubusercontent.com/"
       "joelgrus/data/master/getting-data.html")
html = requests.get(url).text
soup = BeautifulSoup(html, 'html5lib')
```

#### Bài tập thực hành Web Crawling (Slide 12)
- Thu thập (`crawl`) dữ liệu tuyển sinh từ trang `https://ptithcm.edu.vn/`:
  - Năm 2025
  - Các năm khác (`Other years`)

#### Sử dụng API (`Using APIs`, Slide 13)
- Nhiều trang web và dịch vụ web cung cấp **giao diện lập trình ứng dụng (`Application Programming Interfaces - APIs`)**, cho phép gửi yêu cầu lấy dữ liệu một cách tường minh theo định dạng có cấu trúc (`structured format`).
- Khi cần dữ liệu từ một trang cụ thể: tìm mục `developers` hoặc `API` của trang để xem hướng dẫn chi tiết, và tìm kiếm trên Web theo mẫu `"python __ api"` để tìm thư viện hỗ trợ.
- **Bài tập (`Exercise`)**: Thu thập dữ liệu bằng Twitter APIs (*Get data by Twitter APIs*).

---

## 2. Làm sạch dữ liệu (`Data Cleaning`) (Slides 14–31)

### 2.1. Tầm quan trọng & Hai khía cạnh cốt lõi (Slides 14–15)

- Làm sạch dữ liệu rất quan trọng vì quá trình thu thập dữ liệu thường phát sinh lỗi; có nhiều nguyên nhân gây ra giá trị bị thiếu (`missing values`) hoặc sai lệch trong quá trình thu thập (Slide 14).
- Hai khía cạnh quan trọng của làm sạch dữ liệu (Slide 15):
  1. **Xử lý giá trị bị thiếu (`Handling Missing Values`)**:
     - Nhiều giá trị trong tập dữ liệu có thể không xác định (`unknown`) và bị thiếu (`missing`).
     - Quá trình ước lượng/điền các giá trị bị thiếu được gọi là **suy diễn/điền khuyết (`imputation`)**.
  2. **Xử lý giá trị sai/không nhất quán (`Handling Incorrect Values`)**:
     - Khi thông tin đến từ nhiều nguồn khác nhau, dữ liệu có thể không nhất quán (`inconsistent`).
     - Loại bỏ các mâu thuẫn (`eliminating contradictions`) là một phần của quá trình phân tích.
     - Các điểm dữ liệu không tuân theo phân phối của phần dữ liệu còn lại thường là nhiễu dưới dạng **giá trị ngoại lai (`outliers`)**.

---

### 2.2. Xử lý giá trị bị thiếu (`Handling Missing Values`) (Slides 16–25)

Có **4 nhóm phương pháp** chính (Slide 16):
1. Phương pháp xóa (`Deletion Methods`)
2. Phương pháp điền khuyết đơn (`Single Imputation Methods`)
3. Phương pháp điền khuyết bội (`Multiple Imputation Methods`)
4. Phương pháp dựa trên mô hình / nâng cao (`Model-Based / Advanced Methods`)

#### Nhóm 1: Phương pháp xóa (`Deletion Methods`, Slide 17)
- **Xóa theo dòng (`Listwise Deletion`)**: loại bỏ toàn bộ các dòng (`rows`) có chứa giá trị bị thiếu.
- **Xóa theo cặp (`Pairwise Deletion`)**: sử dụng các cặp dữ liệu hiện có (thường dùng trong phân tích tương quan — *correlation analysis*).

Ví dụ bảng dữ liệu minh họa (Slide 17):

| ID | Math | Science | English |
| :---: | :---: | :---: | :---: |
| 1 | 80 | 70 | 90 |
| 2 | 90 | `NaN` | 85 |
| 3 | `NaN` | 85 | 88 |
| 4 | 75 | 80 | `NaN` |

*(Nhận xét minh họa từ bảng: nếu dùng Listwise Deletion sẽ xóa các dòng ID 2, 3, 4 và chỉ giữ lại ID 1; nếu dùng Pairwise Deletion để tính tương quan từng cặp môn thì Math–Science dùng ID 1 & 4, Math–English dùng ID 1 & 2, Science–English dùng ID 1 & 3.)*

#### Nhóm 2: Phương pháp điền khuyết đơn (`Single Imputation Methods`, Slides 18–23)

Gồm 5 kỹ thuật (Slide 18):
1. **Điền bằng trung bình / trung vị / yếu vị (`Mean / Median / Mode Imputation`)** (Slide 19)
   - **Ví dụ dữ liệu số**: Điểm kiểm tra của sinh viên `[85, 90, NaN, 88, 92]`.
     - Dùng **trung bình (`Mean`)**:
       $$\text{Mean} = \frac{85 + 90 + 88 + 92}{4} = 88.75$$
       $\Rightarrow$ Thay `NaN` bằng `88.75`.
     - Dùng **trung vị (`Median`)**: sắp xếp `[85, 88, 90, 92]` $\Rightarrow$ trung vị là $\frac{88+90}{2} = 89$ $\Rightarrow$ Thay `NaN` bằng `89`.
   - **Ví dụ dữ liệu phân loại (`categorical`)**: Màu sắc `[red, blue, NaN, red]`.
     - Dùng **yếu vị (`Mode`)**: giá trị xuất hiện nhiều nhất là `red` $\Rightarrow$ Thay `NaN` bằng `red`.

2. **Điền khuyết Hot Deck (`Hot Deck Imputation`)** — dùng giá trị của một bản ghi tương tự trong cùng tập dữ liệu (*use a similar record's value*) (Slide 20):
   - **Ví dụ**:

     | Name | Gender | Age |
     | :--- | :--- | :---: |
     | Anna | Female | 25 |
     | Bob | Male | 30 |
     | Emma | Female | `NaN` |

   - Emma có `Gender = Female` $\rightarrow$ chọn bản ghi tương tự là Anna (`Female`) $\rightarrow$ điền `Age = 25`.

3. **Điền khuyết Cold Deck (`Cold Deck Imputation`)** — dùng giá trị tham chiếu từ nguồn bên ngoài (*use external reference values*) (Slide 21):
   - **Ví dụ**: Tập dữ liệu bị thiếu giá trị lương (`salary`). Thay vì tính từ chính tập dữ liệu hiện tại, ta sử dụng **mức lương trung bình chính thức (`official average salary`)** từ báo cáo của chính phủ để điền vào các mục bị thiếu.

4. **Điền khuyết bằng hồi quy (`Regression Imputation`)** — dự đoán giá trị bị thiếu bằng mô hình hồi quy (*predict missing value using regression*) (Slide 22):
   - **Ví dụ**: Tập dữ liệu chiều cao và cân nặng:

     | Height (cm) | Weight (kg) |
     | :---: | :---: |
     | 170 | 65 |
     | 180 | 75 |
     | 175 | `NaN` |

   - Xây dựng mô hình hồi quy tuyến tính:
     $$\text{Weight} \approx a \cdot \text{Height} + b$$
   - Dự đoán cân nặng bị thiếu cho chiều cao $175\text{ cm}$: $\text{Weight} \approx 70\text{ kg}$.

5. **Kéo tiếp giá trị quan sát gần nhất (`Last Observation Carried Forward - LOCF`)** — dùng cho chuỗi thời gian (`time series`) (Slide 23):
   - **Ý tưởng**: Phổ biến trong dữ liệu chuỗi thời gian $\rightarrow$ điền giá trị thiếu bằng giá trị hợp lệ gần nhất trước đó (*last available value*).
   - **Ví dụ**:
     - Giá cổ phiếu (`Stock prices`): `[100, 102, NaN, NaN, 105]`
     - Sau khi áp dụng LOCF: `[100, 102, 102, 102, 105]`.

#### Nhóm 3: Phương pháp điền khuyết bội (`Multiple Imputation Methods`, Slide 24)
- **MICE (`Multiple Imputation by Chained Equations`)**: điền khuyết lặp (`iteratively imputes`) các giá trị bị thiếu cho từng biến bằng các mô hình hồi quy dựa trên các biến còn lại.
- **Điền khuyết bội Bayes (`Bayesian Multiple Imputation`)**.
- **Ví dụ dữ liệu minh họa** (Slide 24 — cùng bảng điểm 4 sinh viên với các giá trị thiếu nằm rải rác trên nhiều biến khác nhau):

| ID | Math | Science | English |
| :---: | :---: | :---: | :---: |
| 1 | 80 | 70 | 90 |
| 2 | 90 | `NaN` | 85 |
| 3 | `NaN` | 85 | 88 |
| 4 | 75 | 80 | `NaN` |

#### Nhóm 4: Phương pháp dựa trên mô hình / nâng cao (`Model-Based / Advanced Methods`, Slide 25)
- **Ước lượng hợp lý cực đại với thuật toán Kỳ vọng – Cực đại hóa (`Maximum Likelihood with Expectation–Maximization (EM) Algorithm`)**:
  - **Bước 1 (`Step 1`)**: Xác định hàm hợp lý (`likelihood`) của dữ liệu quan sát được (khi có một số giá trị bị thiếu).
  - **Bước 2 (`Step 2`)**: Lặp cho đến khi hội tụ (`Repeat until convergence`):
    - **Bước E (`E-step`)**: Ước lượng các giá trị bị thiếu dựa trên các ước lượng tham số hiện tại (*Estimate missing values given current parameter estimates*).
    - **Bước M (`M-step`)**: Cập nhật lại các tham số bằng hàm hợp lý của dữ liệu đã hoàn chỉnh (*Update parameters using completed-data likelihood*).
- **Các mô hình học máy (`Machine Learning Models`)**:
  - `k-Nearest Neighbors` (kNN)
  - `Random Forest`
  - ...

---

### 2.3. Ví dụ thực hành làm sạch dữ liệu bằng Python (`titanic.csv` & `data_clean.py`) (Slides 26–27)

#### Khảo sát dữ liệu ban đầu bằng Pandas (Slide 26)
```python
import pandas as pd
df = pd.read_csv('titanic.csv')
df.info() # check the data information using
df.duplicated() # check the duplicate rows
# Categorical columns
cat_col = [col for col in df.columns if df[col].dtype == 'object']
# Numerical columns
num_col = [col for col in df.columns if df[col].dtype != 'object']
# Check the total number of Unique Values in the Categorical Columns
df[cat_col].nunique()
```

#### Xóa/điền giá trị thiếu và phát hiện ngoại lai bằng Box Plot (Slide 27)
```python
# Dropping Observations with missing values
df.dropna(subset=[...], axis=0, inplace=True)

# Imputing the missing values from past observations
df.fillna(...)

# To check the outliers, we generally use a box plot that shows a variable’s median, quartiles, and potential outliers
import matplotlib.pyplot as plt
plt.boxplot(df3['Age'], vert=False)
plt.ylabel('Variable')
plt.xlabel('Age')
plt.title('Box Plot')
plt.show()
```
- **Ghi chú mã nguồn**: `Codes: data_clean.py`.
- **Biểu đồ hộp (`Box Plot`)** thể hiện trung vị (`median`), các tứ phân vị (`quartiles`) và các giá trị ngoại lai tiềm năng (`potential outliers`) của biến.

---

### 2.4. Xử lý giá trị sai / không nhất quán (`Handling Incorrect Values`) (Slides 28–31)

Ba hướng tiếp cận chính để xử lý dữ liệu sai hoặc không nhất quán (Slide 28):
1. Phát hiện bất nhất dữ liệu (`Detect data inconsistencies`)
2. Tri thức miền (`Domain knowledge`)
3. Hướng tiếp cận lấy dữ liệu làm trung tâm (`Data-centric approach`)

#### 1. Phát hiện bất nhất dữ liệu (`Detect data inconsistencies`, Slide 29)
Phát hiện các giá trị vi phạm quy tắc logic, thống kê hoặc định dạng (*violate logical, statistical, or format rules*):
- **Kiểm tra miền giá trị (`Range checks`)**: ví dụ `Age = 1500` (bất khả thi).
- **Kiểm tra định dạng (`Format checks`)**: ví dụ số điện thoại có chứa chữ cái (`phone number has letters`).
- **Kiểm tra chéo giữa các trường (`Cross-field validation`)**: ví dụ `EndDate < StartDate` là mâu thuẫn/không nhất quán.
- **Phát hiện thống kê (`Statistical detection`)**: các phương pháp phát hiện ngoại lai (`outlier detection methods`), ví dụ `height = 5m`.

#### 2. Tri thức miền (`Domain knowledge`, Slide 30)
Sử dụng kiến thức chuyên ngành để phát hiện và hiệu chỉnh các giá trị đáng ngờ (*detect and correct suspicious values*):
- Áp dụng các quy tắc rút ra từ ngữ cảnh thực tế (*rules derived from the real-world context*).
- Tham vấn chuyên gia (`consult experts`) để quyết định cách hiệu chỉnh các ngoại lai và bất nhất.

#### 3. Hướng tiếp cận lấy dữ liệu làm trung tâm (`Data-centric approach`, Slide 31)
Tập trung cải thiện chất lượng của chính dữ liệu (*Focus on improving the quality of data itself*):
- **Đường ống làm sạch (`Cleaning pipelines`)**: xây dựng quy trình có hệ thống để phát hiện và sửa lỗi.
- **Loại bỏ trùng lặp (`Deduplication`)**: xóa các bản ghi trùng nhau (`remove duplicate records`).
- **Chuẩn hóa đơn vị (`Standardization`)**: áp đặt đơn vị đo nhất quán (ví dụ `kg` vs. `lbs`, `USD` vs. `EUR`).
- **Kiểm tra tính nhất quán liên hệ thống (`Consistency checks across systems`)**.

---

## 3. Chuẩn hóa dữ liệu (`Data Normalization`) (Slides 32–39)

### 3.1. Khái niệm & Các phương pháp phổ biến (Slides 32–33)

- **Chuẩn hóa (`Normalization`)** là việc biến đổi giá trị của các đặc trưng (`features`) về một miền giá trị xác định (*transforming the values of features to a specific range*).
- Hai phương pháp chuẩn hóa phổ biến:
  1. **Chuẩn hóa Min–Max (`Min-Max normalization`)**
  2. **Chuẩn hóa theo độ lệch chuẩn / Z-Score (`Standardization` hoặc `Z-Score normalization`)**

---

### 3.2. Chuẩn hóa Min–Max (`Min-Max Normalization`) (Slides 34–36)

#### Công thức (Slide 34)
Cho $A$ là một thuộc tính số với $n$ giá trị quan sát $v_1, v_2, \dots, v_n$. Chuẩn hóa Min–Max thực hiện một **phép biến đổi tuyến tính (`linear transformation`)** trên dữ liệu gốc.
Giả sử $\min_A$ và $\max_A$ là giá trị nhỏ nhất và lớn nhất của thuộc tính $A$. Một giá trị $v_i$ của $A$ được ánh xạ sang $v'_i$ trong khoảng $[\text{new\_min}_A, \text{new\_max}_A]$ theo công thức:

$$v'_i = \frac{v_i - \min_A}{\max_A - \min_A}\bigl(\text{new\_max}_A - \text{new\_min}_A\bigr) + \text{new\_min}_A$$

#### Ví dụ tính toán (Slide 35)
- Thuộc tính `income` nằm trong khoảng từ \$12,000 đến \$98,000 ($\min_A = 12{,}000$, $\max_A = 98{,}000$).
- Chuẩn hóa giá trị $v_i = 73{,}600$ về khoảng $[0.0, 1.0]$ ($\text{new\_min}_A = 0.0$, $\text{new\_max}_A = 1.0$):
  $$v'_i = \frac{73{,}600 - 12{,}000}{98{,}000 - 12{,}000}(1.0 - 0.0) + 0.0 = \frac{61{,}600}{86{,}000} \approx 0.716$$

#### Ví dụ Python với `scikit-learn` (Slide 36)
```python
from sklearn.preprocessing import MinMaxScaler
data = [[-1, 2], [-0.5, 6], [0, 10], [1, 18]]
scaler = MinMaxScaler()
print(scaler.fit(data))
print(scaler.data_max_)
print(scaler.transform(data))
print(scaler.transform([[2, 2]]))
```

---

### 3.3. Chuẩn hóa Z-Score (`Z-Score Normalization` / `Zero-Mean Normalization`) (Slides 37–39)

#### Công thức & Trường hợp sử dụng (Slide 37)
Cho $A$ là một thuộc tính số với $n$ giá trị quan sát $v_1, v_2, \dots, v_n$.
Chuẩn hóa Z-score (còn gọi là **chuẩn hóa trung bình 0 — `zero-mean normalization`**) biến đổi các giá trị của $A$ dựa trên giá trị trung bình $\bar{A}$ (`mean`) và độ lệch chuẩn $\sigma_A$ (`standard deviation`) của $A$:

$$v'_i = \frac{v_i - \bar{A}}{\sigma_A}$$

- **Khi nào hữu ích?** Z-score normalization hữu ích khi:
  - Không biết trước giá trị cực tiểu và cực đại thực sự ($\min_A, \max_A$) của thuộc tính $A$, **hoặc**
  - Dữ liệu có chứa **giá trị ngoại lai (`outliers`)** gây chi phối/làm lệch chuẩn hóa Min–Max.

#### Ví dụ tính toán (Slide 38)
- Giả sử trung bình và độ lệch chuẩn của thuộc tính `income` lần lượt là \$54,000 ($\bar{A} = 54{,}000$) và \$16,000 ($\sigma_A = 16{,}000$).
- Với Z-score normalization, giá trị \$73,600 được biến đổi thành:
  $$v'_i = \frac{73{,}600 - 54{,}000}{16{,}000} = \frac{19{,}600}{16{,}000} = 1.225$$

#### Ví dụ Python với `scikit-learn` (Slide 39)
```python
from sklearn.preprocessing import StandardScaler
data = [[0, 0], [1, 1], [3, 2], [3, 3]]
scaler = StandardScaler()
print(scaler.fit(data))
print(scaler.mean_)
print(scaler.transform(data))
print(scaler.transform([[2, 2]]))
```

---

## 4. Giảm dữ liệu (`Data Reduction`) (Slides 40–54)

### 4.1. Khái niệm & 3 chiến lược giảm dữ liệu (Slides 40–41)

- **Giảm dữ liệu (`Data reduction`)** là kỹ thuật thu nhỏ kích thước tập dữ liệu trong khi vẫn bảo toàn các thông tin quan trọng nhất (*preserving the most important information*).
- Đặc biệt hữu ích khi tập dữ liệu có kích thước lớn hoặc có số chiều lớn (`large number of dimensions`) và ta muốn tìm một tập con nhỏ nhưng nắm bắt được phần lớn sự biến thiên (`variation`) của dữ liệu.
- **3 chiến lược (`3 strategies`)** (Slide 41):
  1. **Giảm số lượng bản ghi (`Numerosity reduction`)**: thay thế dung lượng dữ liệu gốc bằng các dạng biểu diễn thay thế nhỏ hơn.
     - Lấy mẫu (`Sampling`)
  2. **Giảm chiều dữ liệu (`Dimensionality reduction`)**: giảm số lượng biến ngẫu nhiên hoặc thuộc tính (`attributes`) cần xem xét.
     - Lựa chọn tập con đặc trưng (`Feature subset selection`)
     - Biến đổi Wavelet (`Wavelet transforms`) *(liệt kê trong tổng quan chiến lược ở Slide 41)*
     - Phân tích thành phần chính (`Principal Components Analysis - PCA`)
  3. **Nén dữ liệu (`Data compression`)** *(liệt kê trong tổng quan chiến lược ở Slide 41)*.

---

### 4.2. Giảm số lượng bản ghi (`Numerosity Reduction`): Lấy mẫu (`Sampling`) (Slides 42–47)

**Lấy mẫu (`Sampling`)** là việc chọn một tập con dữ liệu để làm việc thay vì sử dụng toàn bộ tập dữ liệu (Slide 46). Giả sử tập dữ liệu lớn $D$ gồm $N$ bộ/bản ghi (`tuples`). Các kỹ thuật lấy mẫu phổ biến gồm:

#### 1. Lấy mẫu ngẫu nhiên đơn không hoàn lại (`SRSWOR`) & có hoàn lại (`SRSWR`) (Slides 42–43)
- **Simple Random Sample Without Replacement (`SRSWOR`)** cỡ $s$: rút $s$ bản ghi trong số $N$ bản ghi của $D$ ($s < N$); mỗi bản ghi chỉ được chọn tối đa một lần.
- **Simple Random Sample With Replacement (`SRSWR`)** cỡ $s$: tương tự `SRSWOR`, ngoại trừ việc sau khi một bản ghi được rút ra, nó được đặt trở lại vào $D$ nên có thể bị rút lại nhiều lần.

**Minh họa từ sơ đồ Slide 43 ($N = 8$: `T1` đến `T8`, lấy mẫu $s = 4$):**

| Tập dữ liệu gốc $D$ | Mẫu `SRSWOR` ($s = 4$) | Mẫu `SRSWR` ($s = 4$) |
| :--- | :--- | :--- |
| `T1, T2, T3, T4, T5, T6, T7, T8` | `T5, T1, T8, T6` *(không lặp)* | `T4, T7, T4, T1` *(`T4` xuất hiện 2 lần)* |

#### 2. Lấy mẫu theo cụm (`Cluster Sample`) (Slides 44–45)
- **Định nghĩa (Slide 44)**: Nếu các bản ghi trong $D$ được nhóm thành $M$ **cụm (`clusters`) đôi một rời nhau (`mutually disjoint`)**, ta có thể lấy một mẫu ngẫu nhiên đơn (`SRS`) gồm $s$ cụm, với $s < M$.
- **Minh họa từ sơ đồ Slide 45 (`Cluster sample`, $s = 2$)**:
  - Dữ liệu gốc $D$ được chia thành các cụm rời nhau, mỗi cụm 100 bản ghi: Cụm 1 (`T1–T100`), Cụm 2 (`T101–T200`), Cụm 3 (`T201–T300`), ..., Cụm cuối (`T901–T1000`).
  - Chọn ngẫu nhiên $s = 2$ cụm hoàn chỉnh $\longrightarrow$ thu được cụm `T201–T300` (`T201, T202, T203, ..., T300`) và cụm `T701–...` (bắt đầu từ `T701`).

#### 3. Lấy mẫu phân tầng (`Stratified Sample`) (Slides 46–47)
- **Định nghĩa (Slide 46)**: Nếu $D$ được chia thành các phần đôi một rời nhau gọi là **tầng (`strata`)**, một mẫu phân tầng của $D$ được tạo ra bằng cách thực hiện `SRS` trong từng tầng.
  - *Ví dụ*: lấy mẫu phân tầng trên dữ liệu khách hàng, trong đó mỗi tầng tương ứng với một nhóm tuổi (`customer age group`).
- **Minh họa từ sơ đồ Slide 47 (`Stratified sample` theo thuộc tính `age`)**:

| Tầng (`age` stratum) | Bản ghi trong tập gốc $D$ (14 bản ghi) | Bản ghi trong mẫu phân tầng (7 bản ghi) |
| :--- | :--- | :--- |
| `youth` | `T38, T256, T307, T391` (4) | `T38, T391` (2) |
| `middle_aged` | `T96, T117, T138, T263, T290, T308, T326, T387` (8) | `T117, T138, T290, T326` (4) |
| `senior` | `T69, T284` (2) | `T69` (1) |

*(Ghi chú: tỷ lệ giữa các nhóm tuổi `4 : 8 : 2` trong tập gốc được bảo toàn đúng thành `2 : 4 : 1` trong tập mẫu — giữ nguyên đại diện cho cả nhóm ít mẫu như `senior`.)*

---

### 4.3. Giảm chiều dữ liệu (`Dimensionality Reduction`): Lựa chọn tập con đặc trưng (`Feature Subset Selection`) (Slides 48–52)

**Mục tiêu**: Giảm kích thước tập dữ liệu bằng cách loại bỏ các thuộc tính (chiều) **không liên quan (`irrelevant`)** hoặc **dư thừa (`redundant`)** (Slide 48).

Các phương pháp tham lam / kinh nghiệm (**`Greedy (heuristic) methods`**) cho lựa chọn tập con thuộc tính:

#### 1. Lựa chọn tiến từng bước (`Stepwise Forward Selection`, Slides 48–49)
- Bắt đầu từ **tập thuộc tính rỗng** (`{}`) làm tập rút gọn.
- Ở mỗi bước, xác định thuộc tính **tốt nhất** trong các thuộc tính gốc còn lại và thêm vào tập rút gọn.

#### 2. Loại bỏ lùi từng bước (`Stepwise Backward Elimination`, Slides 48–49)
- Bắt đầu từ **toàn bộ tập thuộc tính ban đầu**.
- Ở mỗi bước, loại bỏ thuộc tính **tệ nhất** còn lại trong tập.

**Bảng minh họa so sánh `Forward selection` và `Backward elimination` (Slide 49):**

| `Forward selection` | `Backward elimination` |
| :--- | :--- |
| **Initial attribute set:** $\{A_1, A_2, A_3, A_4, A_5, A_6\}$ | **Initial attribute set:** $\{A_1, A_2, A_3, A_4, A_5, A_6\}$ |
| **Initial reduced set:** $\{\}$ | $\Rightarrow \{A_1, A_3, A_4, A_5, A_6\}$ *(loại $A_2$)* |
| $\Rightarrow \{A_1\}$ *(thêm $A_1$)* | $\Rightarrow \{A_1, A_4, A_5, A_6\}$ *(loại $A_3$)* |
| $\Rightarrow \{A_1, A_4\}$ *(thêm $A_4$)* | $\Rightarrow$ **Reduced attribute set:** $\{A_1, A_4, A_6\}$ *(loại $A_5$)* |
| $\Rightarrow$ **Reduced attribute set:** $\{A_1, A_4, A_6\}$ *(thêm $A_6$)* | |

#### 3. Kết hợp lựa chọn tiến và loại bỏ lùi (`Combination of Forward Selection and Backward Elimination`, Slide 50)
- Kết hợp hai phương pháp trên sao cho tại mỗi bước, thủ tục vừa **chọn thuộc tính tốt nhất** vừa **loại bỏ thuộc tính tệ nhất** trong số các thuộc tính còn lại.

#### 4. Quy nạp cây quyết định (`Decision Tree Induction`, Slides 51–52)
- Xây dựng một cây quyết định (`tree`) từ tập dữ liệu cho trước (Slide 51).
- Mọi thuộc tính **không xuất hiện trong cây** được giả định là không liên quan (`irrelevant`). Tập các thuộc tính xuất hiện trong cây tạo thành tập con thuộc tính rút gọn (`reduced subset of attributes`).
- **Minh họa sơ đồ cây quyết định (Slide 52)**:
  - Tập thuộc tính ban đầu: $\{A_1, A_2, A_3, A_4, A_5, A_6\}$.

```mermaid
flowchart TD
    R["A4?"] -->|Y| L1["A1?"]
    R -->|N| R1["A6?"]
    L1 -->|Y| C1a(("Class 1"))
    L1 -->|N| C2a(("Class 2"))
    R1 -->|Y| C1b(("Class 1"))
    R1 -->|N| C2b(("Class 2"))
```

  - $\Rightarrow$ **Tập thuộc tính rút gọn (`Reduced attribute set`)**: $\{A_1, A_4, A_6\}$ (loại bỏ $A_2, A_3, A_5$).

---

### 4.4. Giảm chiều dữ liệu: Phân tích thành phần chính (`Principal Components Analysis - PCA`) (Slides 53–54)

#### Khái niệm & Thuật toán (Slide 53)
Giả sử dữ liệu cần giảm chiều gồm các bản ghi/vector dữ liệu được mô tả bởi $n$ thuộc tính (hay $n$ chiều).
- **PCA** tìm kiếm $k$ **vector trực giao (`orthogonal vectors`)** $n$-chiều có khả năng biểu diễn dữ liệu tốt nhất, với $k \le n$.
- **Thuật toán PCA gồm 5 bước**:
  1. **Chuẩn hóa dữ liệu (`Standardize the data`)**: rất quan trọng nếu các biến có thang đo khác nhau (*different scales*).
  2. **Tính ma trận hiệp phương sai (`covariance matrix`)** (hoặc **ma trận tương quan — `correlation matrix`**).
  3. **Tìm trị riêng (`eigenvalues`) và vector riêng (`eigenvectors`)**:
     - **Vector riêng (`Eigenvectors`)** = phương (hướng) của các thành phần chính (`directions of principal components`).
     - **Trị riêng (`Eigenvalues`)** = lượng phương sai được giải thích bởi mỗi thành phần (`amount of variance explained by each component`).
  4. **Sắp xếp các thành phần theo trị riêng giảm dần** (*largest first*).
  5. **Chọn top-$k$ thành phần đầu tiên** để tạo thành tập dữ liệu đã giảm chiều (`reduced dataset`).

#### Ví dụ Python với `scikit-learn` (Slide 54)
```python
from sklearn import datasets, decomposition

iris = datasets.load_iris()
X = iris.data

pca = decomposition.PCA(n_components=3)
pca.fit(X)
X = pca.transform(X)
```

---

## Kiến thức trọng tâm cần nhớ (Chương 2)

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
