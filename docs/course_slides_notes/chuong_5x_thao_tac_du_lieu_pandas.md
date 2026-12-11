# Chương 5x: Thao tác dữ liệu với Pandas (Data Manipulation - Pandas)

- **Nguồn slide gốc:** [Chapter 5x_ Data Manipulation - Pandas.pdf](../course_slides/Chapter%205x_%20Data%20Manipulation%20-%20Pandas.pdf) (70 trang; tiêu đề trong slide ghi *"Chapter 6: Data Manipulation"*, tương ứng nhánh `Data Manipulation with Pandas` của Chương 5 trong Đề cương Chương 0).

---

## Mục lục nội dung (Outlines — Slide 2)
1. Giới thiệu (Introduction)
2. Cấu trúc dữ liệu cơ bản trong Pandas (Basic data structures in pandas)
3. Các chức năng cơ bản thiết yếu (Essential basic functionality)
4. Đánh chỉ mục và chọn dữ liệu (Data Indexing and Selection)
5. Đánh chỉ mục phân cấp (Hierarchical Indexing / MultiIndex)
6. Tính toán trên dữ liệu trong Pandas (Operating on Data in Pandas — Ufuncs)
7. Xử lý dữ liệu thiếu (Handling Missing Data)
8. Kết hợp tập dữ liệu (Combining Datasets: `concat`, `merge`, `join`)
9. Tổng hợp và gom nhóm (Aggregation and Grouping: `groupby`)
10. Xoay bảng với `pivot()` và `pivot_table()`

---

## 1. Giới thiệu (Introduction — Slide 3)
- **Pandas** là thư viện Python dùng để làm việc với các tập dữ liệu (data sets).
- Cung cấp các hàm phục vụ **phân tích (analyzing)**, **làm sạch (cleaning)**, **khám phá (exploring)** và **thao tác dữ liệu (manipulating data)**.
- Quy ước import chuẩn:
```python
import numpy as np
import pandas as pd
```

---

## 2. Cấu trúc dữ liệu cơ bản trong Pandas (Basic data structures — Slides 4–5)
Pandas cung cấp 2 lớp (classes) cốt lõi:
1. **`Series`:** Mảng 1 chiều có gắn nhãn (one-dimensional labeled array), có thể chứa bất kỳ kiểu dữ liệu nào (số nguyên, chuỗi, đối tượng Python,...).
   - Tạo `Series` từ list (Pandas tự tạo `RangeIndex` mặc định `0, 1, 2,...`):
     ```python
     s = pd.Series([1, 3, 5, np.nan, 6])
     ```
2. **`DataFrame`:** Cấu trúc dữ liệu 2 chiều giống mảng 2D hoặc bảng gồm các hàng và cột.
   - Tạo `DataFrame` từ dictionary (key là nhãn cột, value là giá trị của cột):
     ```python
     df = pd.DataFrame({
         "AAA": [4, 5, 6, 7, 8, 9],
         "BBB": [10, 20, 30, 40, 50, 60],
         "CCC": [100, 50, -30, -50, -40, -80]
     })
     ```

---

## 3. Các chức năng cơ bản thiết yếu (Essential basic functionality — Slides 6–9)

### 3.1. Xem nhanh dữ liệu (`head`, `tail`) & Thuộc tính metadata (Slide 7)
- `s.head()` — xem 5 phần tử đầu tiên (mặc định).
- `df.tail(3)` — xem 3 dòng cuối cùng.
- **Thuộc tính & dữ liệu nền (Attributes and underlying data):**
  - `shape`: trả về kích thước các trục (tương thích `ndarray`), ví dụ `s.shape` → `(5,)`, `df.shape` → `(6, 3)`.
  - **Nhãn trục (Axis labels):**
    - `Series`: chỉ có 1 trục `index` → `s.index` (`RangeIndex(start=0, stop=5, step=1)`).
    - `DataFrame`: có `index` (hàng) và `columns` (cột) → `df.index`, `df.columns` (`Index(['AAA', 'BBB', 'CCC'], dtype='object')`).

### 3.2. Chuyển sang NumPy & Thống kê mô tả nhanh (Slide 8)
- `df.to_numpy()`: trả về biểu diễn mảng NumPy của dữ liệu nền (`[[4, 10, 100], ...]`).
- `df.describe()`: hiển thị bảng thống kê mô tả nhanh gồm 8 dòng:
  - `count` (số lượng), `mean` (trung bình), `std` (độ lệch chuẩn), `min`, `25%` (Q1), `50%` (trung vị/Q2), `75%` (Q3), `max`.

### 3.3. Sắp xếp (`sort_index`, `sort_values`) (Slide 9)
- `df.sort_index(axis=1, ascending=False)`: sắp xếp theo nhãn trục (ở đây `axis=1` sắp xếp tên cột giảm dần: `CCC`, `BBB`, `AAA`).
- `df.sort_values(by="BBB")`: sắp xếp các hàng theo giá trị của cột `"BBB"`.

---

## 4. Đánh chỉ mục và chọn dữ liệu (Data Indexing and Selection — Slides 10–17)

### 4.1. Chọn dữ liệu trong `Series` (Slides 11–13)
- **Series như một từ điển (Series as dictionary — Slide 11):**
  ```python
  data = pd.Series([0.25, 0.5, 0.75, 1.0], index=['a', 'b', 'c', 'd'])
  data['b']         # 0.5
  data.keys()       # Index(['a', 'b', 'c', 'd'], dtype='object')
  list(data.items()) # [('a', 0.25), ('b', 0.5), ('c', 0.75), ('d', 1.0)]
  ```
- **Series như mảng 1 chiều (Series as one-dimensional array — Slide 12):**
  - Cắt theo chỉ mục tường minh (*slicing by explicit index* — **bao gồm** mốc cuối): `data['a':'c']` → lấy `a, b, c`.
  - Cắt theo chỉ mục số nguyên ngầm định (*slicing by implicit integer index* — **không bao gồm** mốc cuối): `data[0:2]` → lấy `a, b`.
  - Lọc bằng mặt nạ logic (*masking*): `data[(data > 0.3) & (data < 0.8)]` → lấy `b, c`.
  - Chọn danh sách chỉ mục (*fancy indexing*): `data[['a', 'e']]`.
- **Các bộ chỉ mục `loc`, `iloc` (và `ix` lịch sử) (Slide 13):**
  - `loc`: luôn tham chiếu tới **chỉ mục tường minh (explicit index)** — cắt lát `loc[a:b]` **bao gồm** cả `b`.
    - Ví dụ `data = pd.Series(['a', 'b', 'c', 'd'], index=[2, 4, 6, 8])`: `data.loc[2]`, `data.loc[2:6]`.
  - `iloc`: luôn tham chiếu tới **chỉ mục kiểu Python ngầm định bắt đầu từ 0 (implicit Python-style index)** — cắt lát `iloc[1:3]` **không bao gồm** vị trí `3`.

### 4.2. Chọn dữ liệu trong `DataFrame` (Slides 14–17)
- **DataFrame như từ điển các Series (Slide 14):**
  ```python
  data = pd.DataFrame({'area': area, 'pop': pop})
  data['area']       # truy cập cột kiểu dictionary (khuyến nghị)
  data.area          # truy cập cột kiểu thuộc tính
  data['density'] = data['pop'] / data['area']  # tạo cột mới
  ```
- **DataFrame như mảng 2 chiều (Slides 15–16):**
  - `data.values`: mảng 2D NumPy chứa dữ liệu.
  - `data.T`: chuyển vị (*transpose*) — đổi hàng thành cột và ngược lại.
  - `data.iloc[:3, :2]`: cắt theo vị trí số nguyên (3 hàng đầu, 2 cột đầu).
  - `data.loc[:'New York', :'pop']`: cắt theo nhãn tường minh (bao gồm cả `'New York'` và `'pop'`).
- **Quy ước chỉ mục bổ sung (Additional indexing conventions — Slide 17):**
  - *Indexing* chọn theo **cột**, còn *slicing* và *masking* áp dụng theo **hàng**:
    - `data['Texas':'Florida']` (cắt hàng theo nhãn tường minh)
    - `data[1:4]` (cắt hàng theo vị trí ngầm định)
    - `data[data.density > 100]` (lọc hàng theo điều kiện logic)

---

## 5. Đánh chỉ mục phân cấp (Hierarchical Indexing / MultiIndex — Slides 18–24)
Đối tượng `MultiIndex` lưu trữ nhiều cấp nhãn trên cùng một trục của Pandas (Slide 18).

### 5.1. Các cách tạo `MultiIndex` (Slides 19–21)
1. **Từ danh sách tuple (`from_tuples`):**
   ```python
   tuples = list(zip(*arrays))
   index = pd.MultiIndex.from_tuples(tuples, names=["first", "second"])
   ```
2. **Từ tích Descartes các iterable (`from_product`):**
   ```python
   iterables = [["bar", "foo"], ["one", "two"]]
   index = pd.MultiIndex.from_product(iterables, names=["first", "second"])
   ```
3. **Từ một DataFrame (`from_frame`):**
   ```python
   index = pd.MultiIndex.from_frame(df)
   ```
4. **Truyền trực tiếp danh sách mảng vào constructor (Slide 20):**
   ```python
   arrays = [["bar", "bar", "foo", "foo"], ["one", "two", "one", "two"]]
   s = pd.Series(np.random.randn(4), index=arrays)
   df = pd.DataFrame(np.random.randn(4, 2), index=arrays)
   ```
5. **Từ dictionary có key là tuple (Slide 21):**
   - Pandas tự nhận diện khóa tuple làm `MultiIndex`.
   - Đặt tên cho các tầng chỉ mục: `pop.index.names = ['state', 'year']`.

### 5.2. Truy xuất dữ liệu trên `MultiIndex` (Slides 22–24)
- **Chỉ mục cơ bản — chọn theo nhãn một phần (partial label — Slide 22):**
  - `df.loc["bar"]` → trích ra bảng con gồm mọi hàng có cấp `first == "bar"`.
- **Chỉ mục nâng cao (Advanced indexing — Slides 23–24):**
  - Chọn chính xác 1 hàng đa cấp: `df.loc["bar", "one"]`.
  - Cắt theo phạm vi cấp ngoài: `df.loc["bar":"foo"]`.
  - Cắt theo phạm vi tuple đa cấp: `df.loc[("bar", "one"):("foo", "one")]` hoặc `df.loc[("bar", "one"):"foo"]`.

---

## 6. Tính toán trên dữ liệu trong Pandas (Operating on Data — Ufuncs — Slides 25–31)

### 6.1. Bảo toàn chỉ mục (Ufuncs: Index Preservation — Slide 26)
- Khi áp dụng hàm phổ quát NumPy (*ufunc*, ví dụ `np.sum(df / 4)`) lên `Series` hoặc `DataFrame`, kết quả trả về vẫn là đối tượng Pandas với **chỉ mục được bảo toàn**.

### 6.2. Căn chỉnh chỉ mục tự động (UFuncs: Index Alignment — Slides 27–30)
- **Trên `Series` (Slides 27–28):** Khi thực hiện phép toán hai ngôi (ví dụ `population / area`, `A + B`), Pandas tự căn chỉnh theo hợp các chỉ mục; nhãn nào chỉ có ở một bên sẽ cho kết quả **`NaN`**.
- **Trên `DataFrame` (Slides 29–30):** Căn chỉnh đồng thời cả **hàng (indices)** và **cột (columns)**.
- Dùng phương thức thay thế toán tử để chỉ định `fill_value` (ví dụ `df1.add(df2, fill_value=0)`).
- **Bảng ánh xạ toán tử Python sang phương thức Pandas (Table 3-1, Slide 30):**

| Toán tử Python | Phương thức Pandas |
|---|---|
| `+` | `add()` |
| `-` | `sub()`, `subtract()` |
| `*` | `mul()`, `multiply()` |
| `/` | `truediv()`, `div()`, `divide()` |
| `//` | `floordiv()` |
| `%` | `mod()` |
| `**` | `pow()` |

### 6.3. Phép toán giữa `DataFrame` và `Series` (Slide 31)
- Khi tính toán giữa `DataFrame` và `Series`, việc **căn chỉnh chỉ mục hàng và cột** vẫn được duy trì tương tự (theo mặc định trừ/cộng theo từng hàng, ví dụ `df1 - df1.iloc[0]` hay `df1.subtract(df1.loc['00'])`).

---

## 7. Xử lý dữ liệu thiếu (Handling Missing Data — Slides 32–38)

### 7.1. Biểu diễn giá trị thiếu trong Pandas (Slides 33–35)
1. **`None` (Pythonic missing data — Slide 33):**
   - Mảng NumPy chứa `None` có kiểu `dtype=object` (`np.array([1, None, 3, 4])`).
   - Hệ quả: các phép tổng hợp (`sum()`, `min()`,...) chạy **chậm** và **báo lỗi** khi gặp `None`.
2. **`NaN` (Missing numerical data — Slide 34):**
   - `np.nan` là giá trị **số thực dấu phẩy động (`float64`)** đặc biệt.
   - Mọi phép toán số học với `NaN` đều trả về `NaN` (`1 + np.nan` → `nan`; `vals2.sum()` → `nan`).
   - Có các hàm tổng hợp chuyên biệt bỏ qua giá trị thiếu (như `np.nansum`, `np.nanmin`, `np.nanmax` trong NumPy, hoặc các hàm của Pandas mặc định bỏ qua `NaN`).
3. **`NaN` và `None` trong Pandas — Ép kiểu tự động (Table 3-2, Slide 35):**
   - Khi có giá trị thiếu, Pandas tự động ép kiểu (*type-casting*), ví dụ `pd.Series([1, np.nan, 2, None])` tự ép thành `float64` với cả `None` lẫn `np.nan` chuyển thành `NaN`:

| Lớp kiểu dữ liệu (Typeclass) | Biến đổi khi chứa NA (Conversion when storing NAs) | Giá trị đại diện NA (NA sentinel value) |
|---|---|---|
| `floating` | Không đổi (No change) | `np.nan` |
| `object` | Không đổi (No change) | `None` hoặc `np.nan` |
| `integer` | Ép sang `float64` (Cast to `float64`) | `np.nan` |
| `boolean` | Ép sang `object` (Cast to `object`) | `None` hoặc `np.nan` |

### 7.2. Thao tác trên giá trị Null (Operating on Null Values — Slides 36–38)
1. **Phát hiện (Detecting — Slide 36):**
   - `isnull()` (trả mặt nạ True tại vị trí null) và `notnull()` (trả True tại vị trí không null).
   - Ví dụ: `data[data.isnull()]`, `data[data.notnull()]`.
2. **Loại bỏ (Dropping — Slide 37):**
   - `df.dropna()`: mặc định bỏ mọi hàng có ít nhất 1 `NaN` (`axis=0, how='any'`).
   - `df.dropna(axis='columns', how='all')`: chỉ bỏ cột nếu **toàn bộ** cột là `NaN`.
   - `df.dropna(axis='rows', thresh=3)`: giữ lại các hàng có **ít nhất 3 giá trị không rỗng**.
3. **Điền khuyết (Filling — Slide 38):**
   - `data.fillna(0)`: thay mọi `NA` bằng giá trị cố định `0`.
   - `data.ffill()`: điền tiến (*forward-fill*) — lấy giá trị hợp lệ liền trước điền xuống.
   - `data.bfill()`: điền lùi (*backward-fill*) — lấy giá trị hợp lệ liền sau điền ngược lên.

---

## 8. Kết hợp tập dữ liệu (Combining Datasets — Slides 39–53)

### 8.1. Nối đơn giản với `pd.concat()` (Slides 40–44)
- **Nối `Series` hoặc `DataFrame` (Slides 40–41):** `pd.concat([ser1, ser2])`, `pd.concat([df1, df2])` (mặc định nối theo hàng `axis=0`).
- **Chỉ mục trùng lặp (Duplicate indices — Slide 42):** `pd.concat` **giữ nguyên chỉ mục gốc** kể cả khi bị trùng.
- **Bỏ qua chỉ mục cũ (Ignoring the index — Slide 43):** `pd.concat([df1, df2], ignore_index=True)` → đánh lại chỉ mục mới `0, 1, 2, 3`.
- **Nối với phép giao/hợp cột (`join` — Slide 44):**
  - Mặc định (`join='outer'`): lấy hợp tất cả các cột, ô thiếu điền `NaN`.
  - `pd.concat([df5, df6], join='inner')`: chỉ giữ các **cột chung** giữa các DataFrame.

### 8.2. Gộp theo khóa với `pd.merge()` và `join()` (Slides 45–53)
- **Tự động nhận diện cột khóa chung (Slide 45):** `pd.merge(df1, df2)` tự tìm cột trùng tên (`employee`) để gộp.
- **Chỉ định rõ cột khóa (`on` — Slide 46):** `pd.merge(df1, df2, on='employee')`.
- **Gộp hai bảng có tên cột khóa khác nhau (`left_on`, `right_on` — Slide 47):**
  ```python
  df4 = pd.merge(df1, df3, left_on="employee", right_on="name")
  df4.drop("name", axis=1)  # xóa cột khóa trùng thừa
  ```
- **Gộp theo chỉ mục (`left_index`, `right_index` và `.join()` — Slides 48–49):**
  - `pd.merge(df1a, df2a, left_index=True, right_index=True)`
  - Cách viết gọn tương đương: `df1a.join(df2a)`.
- **Các phép toán tập hợp cho Join (`how` — Slides 50–53):**
  - `how='inner'` *(mặc định — Slide 50)*: chỉ giữ các khóa xuất hiện ở **cả hai** bảng.
  - `how='outer'` *(Slide 51)*: giữ **tất cả** khóa của cả hai bảng, thiếu điền `NaN`.
  - `how='left'` *(Slide 52)*: giữ toàn bộ khóa của **bảng trái**, khớp bảng phải (thiếu điền `NaN`).
  - `how='right'` *(Slide 53)*: giữ toàn bộ khóa của **bảng phải**, khớp bảng trái (thiếu điền `NaN`).

---

## 9. Tổng hợp và gom nhóm (Aggregation and Grouping — Slides 54–64)

### 9.1. Ví dụ dữ liệu `planets` & Tổng hợp đơn giản (Slides 55–57)
- Tải bộ dữ liệu từ Seaborn: `planets = sns.load_dataset('planets')` (kích thước `(1035, 6)`, gồm `method, number, orbital_period, mass, distance, year`).
- Tổng hợp toàn cục: `planets.dropna().describe()`.
- **Bảng các phương thức tổng hợp trong Pandas (Table 3-3, Slide 57):**

| Hàm tổng hợp | Mô tả (Description) |
|---|---|
| `count()` | Tổng số phần tử |
| `first()`, `last()` | Phần tử đầu tiên và cuối cùng |
| `mean()`, `median()` | Trung bình cộng và trung vị |
| `min()`, `max()` | Giá trị nhỏ nhất và lớn nhất |
| `std()`, `var()` | Độ lệch chuẩn và phương sai |
| `mad()` | Độ lệch tuyệt đối trung bình (Mean absolute deviation) |
| `prod()` | Tích của tất cả phần tử |
| `sum()` | Tổng của tất cả phần tử |

### 9.2. Cơ chế `GroupBy`: Split – Apply – Combine (Slides 58–64)
- **3 bước trực quan của `groupby` (Slide 58):**
  1. **Split:** Tách DataFrame đầu vào thành các nhóm nhỏ theo giá trị khóa (`key`: `A`, `B`, `C`).
  2. **Apply:** Áp dụng hàm tính toán (ví dụ `sum`) độc lập trên từng nhóm.
  3. **Combine:** Ghép kết quả từng nhóm lại thành bảng/Series đầu ra.
- **Truy cập cột trên đối tượng GroupBy (Slides 59–60):**
  - `planets.groupby('method')['orbital_period'].median()`
  - `planets.groupby('method')['year'].describe()`
- **4 phép toán nâng cao trên GroupBy (`aggregate`, `filter`, `transform`, `apply` — Slides 61–64):**
  1. **`aggregate()` (Slides 61–62):**
     - Tính nhiều phép tổng hợp cùng lúc: `df.groupby('key').aggregate(['min', 'median', 'max'])`.
     - Áp dụng hàm khác nhau cho từng cột qua dictionary: `df.groupby('key').aggregate({'data1': 'min', 'data2': 'max'})`.
  2. **`filter()` (Slide 63):**
     - Loại bỏ cả nhóm dựa trên điều kiện tính trên nhóm đó:
       ```python
       def filter_func(x):
           return x['data2'].std() > 4
       df.groupby('key').filter(filter_func)
       ```
  3. **`transform()` (Slide 64):**
     - Trả về phiên bản biến đổi của toàn bộ dữ liệu với **cùng hình dạng (same shape) như đầu vào** (ví dụ trừ trung bình từng nhóm — group centering):
       ```python
       df.groupby('key').transform(lambda x: x - x.mean())
       ```

---

## 10. Xoay bảng với `pivot()` và `pivot_table()` (Slides 65–70)

### 10.1. `pivot()` (Slides 66–67)
- Chuyển dữ liệu từ dạng **xếp chồng / bản ghi ("stacked" / "record" format)** sang dạng bảng ma trận (hàng là chỉ mục quan sát, cột là các biến duy nhất):
  ```python
  pivoted = df.pivot(index="date", columns="variable", values="value")
  ```
- **Giới hạn:** `pivot()` **chỉ hoạt động khi mỗi cặp `(index, columns)` là duy nhất** (không trùng lặp).

### 10.2. `pivot_table()` (Slides 68–70)
- Khi dữ liệu có **các cặp `(index, columns)` bị trùng lặp**, dùng `pivot_table()` để xoay bảng **kèm hàm tổng hợp dữ liệu số** (mặc định tính trung bình `mean`):
  ```python
  pd.pivot_table(df, values="D", index=["B"], columns=["C"])
  ```
- Hỗ trợ nhiều cột giá trị, nhiều tầng cột và tùy chỉnh `aggfunc`:
  ```python
  pd.pivot_table(df, values=["D", "E"], index=["B"], columns=["A", "C"], aggfunc="sum")
  ```

---

## Kiến thức trọng tâm cần nhớ (Chương 5x)
- Phân biệt rạch ròi **`loc`** (nhãn tường minh, cắt bao gồm điểm cuối) vs **`iloc`** (vị trí số nguyên bắt đầu từ `0`, cắt không bao gồm điểm cuối).
- Nắm chắc **căn chỉnh chỉ mục tự động (Index Alignment)** sinh `NaN` và cách dùng `fill_value`, `dropna(axis, how, thresh)`, `fillna`, `ffill`, `bfill`.
- Phân biệt **`pd.concat`** (ghép nối theo trục) vs **`pd.merge` / `.join`** (nối theo khóa giống SQL: `inner`, `outer`, `left`, `right`).
- Hiểu rõ mô hình **Split – Apply – Combine** của `groupby()` và sự khác nhau giữa `aggregate` (thu gọn mỗi nhóm thành 1 dòng), `filter` (giữ/bỏ cả nhóm) và `transform` (giữ nguyên kích thước bảng gốc).
- Phân biệt **`pivot()`** (không cho phép trùng khóa) với **`pivot_table()`** (cho phép trùng khóa nhờ có `aggfunc`).
