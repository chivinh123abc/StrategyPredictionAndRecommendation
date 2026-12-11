# Chương 3: Trực quan hóa dữ liệu (`Data Visualization`)

> **Nguồn tài liệu**: `Chapter 3_ Data Visualization.pdf` (Tổng cộng **55 slides**, từ Slide 1 đến Slide 55).
> **Phạm vi**: Khái niệm trực quan hóa dữ liệu, mẹo sử dụng `Matplotlib` & `Seaborn`, các loại biểu đồ cốt lõi (đường, cột, phân tán, hộp, thanh sai số, mật độ & đường đồng mức 2D, biểu đồ tần suất/phân khoảng/mật độ 1D), bố cục nhiều biểu đồ con (`Multiple Subplots`), văn bản và chú thích (`Text and Annotation`), và vẽ đồ thị 3 chiều (`Three-dimensional plotting`).

---

## 1. Tổng quan về Trực quan hóa dữ liệu & Mục lục (Slides 1–3)

### 1.1. Định nghĩa (`Data Visualization`) (Slides 1–2)
- **Trực quan hóa dữ liệu (`Data visualization`)** là việc biểu diễn dữ liệu thông qua các đồ họa phổ biến như biểu đồ (`charts`), đồ thị (`plots`), đồ họa thông tin (`infographics`), và thậm chí là hoạt ảnh (`animations`) `(Slide 2)`.
- **Mục tiêu cốt lõi**: Các hình ảnh trực quan này truyền đạt những mối quan hệ dữ liệu phức tạp (`complex data relationships`) và tri thức rút ra từ dữ liệu (`data-driven insights`) theo cách dễ hiểu đối với con người `(Slide 2)`.

### 1.2. Cấu trúc nội dung bài giảng (`Outlines`) (Slide 3)
Slide mục lục liệt kê 7 nhóm chủ đề chính `(Slide 3)`:
1. Mẹo chung khi dùng Matplotlib (`General Matplotlib Tips`) `(Slides 4–7)`
2. Biểu đồ đường đơn giản (`Simple Line Plots`) `(Slides 8–12)`
3. Biểu đồ phân tán đơn giản (`Simple Scatter Plots`) `(Slides 18–24)`
4. Biểu đồ hộp (`Box plot`) `(Slides 25–28)`
5. Trực quan hóa sai số (`Visualizing Errors`) `(Slides 29–33)`
6. Biểu đồ mật độ và đường đồng mức (`Density and Contour Plots`) `(Slides 34–37)`
7. Biểu đồ tần suất, phân khoảng và mật độ (`Histograms, Binnings, and Density`) `(Slides 38–43)`

Ngoài 7 mục trong `Outlines`, bài giảng thực tế còn trình bày bổ sung 4 phần quan trọng:
- **Biểu đồ cột (`Bar Charts`)** `(Slides 13–17)`
- **Nhiều biểu đồ con (`Multiple Subplots`)** `(Slides 44–47)`
- **Văn bản và chú thích (`Text and Annotation`)** `(Slides 48–51)`
- **Vẽ đồ thị 3 chiều (`Three-dimensional plotting`)** `(Slides 52–55)`

---

## 2. Mẹo chung khi sử dụng Matplotlib (`General Matplotlib Tips`) (Slides 4–7)

### 2.1. Vai trò & Cách nhập thư viện (Slides 4–5)
- Trực quan hóa dữ liệu là một phần nền tảng trong bộ công cụ của nhà khoa học dữ liệu (`data scientist's toolkit`) `(Slide 5)`.
- **`Matplotlib`** là công cụ phổ biến cho trực quan hóa dữ liệu trong Python `(Slide 5)`.
- Quy ước nhập thư viện chuẩn `(Slide 5)`:
  ```python
  import matplotlib.pyplot as plt
  ```
- Thư viện liên quan được giới thiệu kèm link tài liệu chính thức: **`Seaborn`** (`https://seaborn.pydata.org/`) — được xây dựng trên nền Matplotlib, rất mạnh cho biểu đồ thống kê như `kdeplot` `(Slide 5)`.

### 2.2. Dùng `show()` hay không dùng `show()`? Cách hiển thị biểu đồ (Slides 6–7)
Cách xem biểu đồ Matplotlib phụ thuộc vào ngữ cảnh thực thi (`context`) `(Slides 6–7)`:

1. **Vẽ từ tập tin script Python (`Plotting from a script`)** `(Slide 6)`:
   - Cần gọi tường minh `plt.show()` ở cuối để khởi chạy vòng lặp sự kiện đồ họa và mở cửa sổ hiển thị tất cả các hình đã tạo.
   ```python
   # ------- file: myplot.py ------
   import matplotlib.pyplot as plt
   import numpy as np

   x = np.linspace(0, 10, 100)
   plt.plot(x, np.sin(x))
   plt.plot(x, np.cos(x))
   plt.show()
   ```

2. **Vẽ trong IPython / Jupyter Notebook (`Plotting from an IPython notebook`)** `(Slide 7)`:
   - Dùng lệnh magic `%matplotlib inline` để nhúng trực tiếp hình ảnh tĩnh vào kết quả ô (cell) trong notebook mà không bắt buộc gọi `plt.show()`.
   - Đặt dấu chấm phẩy `;` ở cuối lệnh vẽ cuối cùng để ẩn dòng mô tả đối tượng trả về (ví dụ `[<matplotlib.lines.Line2D ...>]`).
   ```python
   # ------- file: myplot.py ------
   %matplotlib inline
   import numpy as np
   # Lưu ý thực hành: cần có `import matplotlib.pyplot as plt` ở ô này hoặc ô trước đó

   x = np.linspace(0, 10, 100)
   fig = plt.figure()
   plt.plot(x, np.sin(x), '-')
   plt.plot(x, np.cos(x), '--');
   ```
   *(Ghi chú: Slide 7 giữ nguyên dòng comment `# ------- file: myplot.py ------` từ Slide 6 và ngầm giả định `plt` đã được import trước đó trong notebook.)*

---

## 3. Biểu đồ đường đơn giản (`Simple Line Plots`) (Slides 8–12)

### 3.1. Khi nào sử dụng & Khi nào nên tránh (Slide 8)
- **Khi nào nên dùng**: Biểu đồ đường (`Line charts`) là lựa chọn tốt để thể hiện **xu hướng (`trend`)** của một hoặc nhiều đại lượng liên tục theo một biến thứ tự (như trục thời gian hoặc biến liên tục $x$) `(Slide 8)`.
- **Khi nào nên tránh**: Không dùng biểu đồ đường để nối các hạng mục rời rạc không có thứ tự tự nhiên (dễ gây hiểu nhầm rằng có sự nội suy liên tục giữa các hạng mục — hãy dùng `Bar Chart`), hoặc khi dữ liệu chỉ là các cặp điểm không sắp thứ tự muốn xem quan hệ phân tán (dùng `Scatter Plot`).

### 3.2. Vẽ một hàm đơn $y = f(x)$ (Slide 9)
- **Mã nguồn** `(Slide 9)`:
  ```python
  import matplotlib.pyplot as plt
  import numpy as np

  fig = plt.figure()
  x = np.linspace(0, 10, 1000)
  plt.plot(x, np.sin(x))
  plt.show()
  ```
- **Mô tả hình minh họa** `(Slide 9)`: Đồ thị hàm $y = \sin(x)$ trên đoạn $x \in [0, 10]$ với 1000 điểm chia đều tạo đường cong mượt màu xanh lam mặc định; trục tung hiển thị các mốc từ `-1.00` đến `1.00` (có khoảng lề nhỏ mặc định hai đầu).

### 3.3. Tùy chỉnh màu sắc và kiểu đường (`Line Colors and Styles`) (Slide 10)
- Gọi `plt.plot()` nhiều lần trên cùng một hình sẽ vẽ chồng nhiều đường lên cùng hệ trục.
- Dùng tham số `color` (màu sắc) và `linestyle` (kiểu đường như `'solid'`, `'dashed'`) để phân biệt các chuỗi dữ liệu `(Slide 10)`:
  ```python
  import numpy as np
  import matplotlib.pyplot as plt

  fig = plt.figure()
  x = np.linspace(0, 10, 1000)
  plt.plot(x, np.sin(x), color="red", linestyle='solid')
  plt.plot(x, np.cos(x), color="blue", linestyle='dashed')
  plt.show()
  ```
- **Mô tả hình minh họa** `(Slide 10)`: Hai sóng lượng giác trên cùng khung hình: $\sin(x)$ vẽ bằng đường nét liền màu đỏ (`red`, `solid`) và $\cos(x)$ vẽ bằng đường nét đứt màu xanh lam (`blue`, `dashed`).
- **Nguyên tắc mã hóa trực quan (`Visual Encoding`)**: Kết hợp cả **màu sắc (`hue`)** và **kiểu nét (`linestyle`)** giúp phân biệt các chuỗi dữ liệu ngay cả khi in trắng đen hoặc với người mù màu.

### 3.4. Điều chỉnh giới hạn trục (`Axes Limits`) (Slide 11)
- Dùng `plt.xlim(xmin, xmax)` và `plt.ylim(ymin, ymax)` để kiểm soát miền hiển thị của trục hoành và trục tung `(Slide 11)`:
  ```python
  import numpy as np
  import matplotlib.pyplot as plt

  fig = plt.figure()
  x = np.linspace(0, 10, 1000)
  plt.plot(x, np.sin(x), color="red", linestyle='solid')
  plt.plot(x, np.cos(x), color="blue", linestyle='dashed')
  plt.xlim(0, 15)
  plt.ylim(-1, 1)
  plt.show()
  ```
- **Mô tả hình minh họa** `(Slide 11)`: Hai đường $\sin(x)$ và $\cos(x)$ vẫn chỉ tồn tại trong $[0, 10]$, nhưng do `plt.xlim(0, 15)` nên khoảng $(10, 15]$ là vùng trống bên phải; đồng thời `plt.ylim(-1, 1)` ép khít đỉnh và đáy đồ thị chạm sát khung trên/dưới ở $y = \pm 1.00$.

### 3.5. Gắn nhãn cho biểu đồ (`Labeling Plots`) (Slide 12)
- Có thể viết tắt chuỗi định dạng kiểu đường + màu (ví dụ `'-g'` = nét liền màu xanh lá `green`, `':b'` = nét chấm màu xanh lam `blue`) và thêm `label` cho từng đường `(Slide 12)`.
- Các thành phần nhãn thiết yếu của một biểu đồ hoàn chỉnh:
  - `plt.title(...)`: Tiêu đề biểu đồ.
  - `plt.xlabel(...)`, `plt.ylabel(...)`: Nhãn trục X và trục Y.
  - `plt.legend()`: Hiển thị hộp chú giải dựa trên tham số `label` của từng chuỗi.
- **Mã nguồn** `(Slide 12)`:
  ```python
  import numpy as np
  import matplotlib.pyplot as plt

  fig = plt.figure()
  x = np.linspace(0, 10, 1000)
  plt.plot(x, np.sin(x), '-g', label='sin(x)')
  plt.plot(x, np.cos(x), ':b', label='cos(x)')
  plt.title("A Sine Cosine Curve")
  plt.xlabel("x")
  plt.ylabel("y")
  plt.legend()
  plt.show()
  ```
- **Mô tả hình minh họa** `(Slide 12)`: Biểu đồ tiêu đề `"A Sine Cosine Curve"`, trục hoành `"x"`, trục tung `"y"`, đường `sin(x)` nét liền xanh lá, đường `cos(x)` nét chấm xanh lam, hộp chú giải (`legend`) đặt ở góc dưới bên trái.

---

## 4. Biểu đồ cột (`Bar Charts`) (Slides 13–17)

### 4.1. Khi nào sử dụng & Khi nào nên tránh (Slide 13)
- **Khi nào nên dùng**: Biểu đồ cột (`Bar chart`) là lựa chọn phù hợp khi muốn thể hiện một đại lượng (`quantity`) biến thiên như thế nào giữa một tập các đối tượng rời rạc / phân loại (`discrete set of items`) `(Slide 13)`.
- **Nguyên tắc thiết kế & Khi nào nên tránh**:
  - Mã hóa giá trị bằng **chiều dài/chiều cao cột (`length`)** tính từ gốc 0 (trục Y nên bắt đầu từ `0` như trên Slides 14 & 16 để không bóp méo tỷ lệ so sánh).
  - Không dùng `Bar Chart` thay cho `Histogram` khi biến trục X là biến số liên tục cần khảo sát phân phối mật độ theo khoảng chia (`bins`).

### 4.2. Ví dụ 1: Số giải Oscar của các bộ phim ("My Favorite Movies") (Slides 14–15)
- **Mô tả hình minh họa** `(Slide 14)`: Biểu đồ cột đứng tiêu đề `"My Favorite Movies"`, trục tung `"# of Academy Awards"` (từ `0` đến hơn `10`), trục hoành gồm 5 bộ phim rời rạc với số giải lần lượt: `Annie Hall` (5), `Ben-Hur` (11), `Casablanca` (3), `Gandhi` (8), `West Side Story` (10). Tất cả các cột cùng màu xanh dương.
- **Mã nguồn** `(Slide 15)`:
  ```python
  import matplotlib.pyplot as plt

  movies = ["Annie Hall", "Ben-Hur", "Casablanca", "Gandhi", "West Side Story"]
  num_oscars = [5, 11, 3, 8, 10]

  plt.bar(movies, num_oscars)
  plt.ylabel("# of Academy Awards")
  plt.title("My Favorite Movies")
  plt.show()
  ```

### 4.3. Ví dụ 2: Đếm số mẫu theo loài trên tập Iris (`Iris dataset sklearn`) (Slides 16–17)
- **Mô tả hình minh họa** `(Slide 16)`: Biểu đồ cột tiêu đề `"Bar Chart of Iris Species Counts"`, trục hoành `"Iris Species"` (`setosa`, `versicolor`, `virginica`), trục tung `"Number of Samples"` (0–50). Ba cột có chiều cao bằng nhau tuyệt đối ở mức `50` với 3 màu khác nhau (`lightcoral`, `lightyellow`, `lightblue`), cho thấy tập dữ liệu Iris cân bằng lớp hoàn toàn (50 mẫu/loài).
- **Mã nguồn** `(Slide 17)`:
  ```python
  import matplotlib.pyplot as plt
  from sklearn.datasets import load_iris
  import numpy as np

  # Load Iris dataset
  iris = load_iris()
  y = iris.target
  target_names = iris.target_names

  # Count samples per species
  counts = np.bincount(y)

  # Plot bar chart
  plt.figure(figsize=(6, 4))
  plt.bar(target_names, counts, color=['lightcoral', 'lightyellow', 'lightblue'])
  plt.xlabel("Iris Species")
  plt.ylabel("Number of Samples")
  plt.title("Bar Chart of Iris Species Counts")
  # plt.grid(axis='y', alpha=0.7)
  plt.show()
  ```
- **Ghi chú thiết kế**:
  - `np.bincount(y)` đếm nhanh tần suất các nhãn lớp nguyên `0, 1, 2`.
  - `plt.figure(figsize=(6, 4))` chỉnh kích thước khung hình theo inch `(width, height)`.
  - Dòng comment `# plt.grid(axis='y', alpha=0.7)` gợi ý bật lưới ngang mờ theo trục Y để dễ dóng giá trị. Lưu ý màu `lightyellow` trên nền trắng có độ tương phản hơi thấp so với `lightcoral` và `lightblue`.

---

## 5. Biểu đồ phân tán đơn giản (`Simple Scatter Plots`) (Slides 18–24)

### 5.1. Mục đích, Cấu trúc trục & Nhận diện tương quan (Slides 18–19)
- **Khi nào nên dùng**: Biểu đồ phân tán (`Scatterplot`) là lựa chọn đúng đắn để trực quan hóa **mối quan hệ giữa hai biến (`relationship between two variables`)**, phát hiện **xu hướng (`trends`)**, **cụm dữ liệu (`clusters`)**, hoặc **điểm ngoại lệ (`outliers`)** `(Slide 18)`.
- **Quy ước trục tọa độ** `(Slide 19)`:
  - Trục hoành (`x-axis`): biểu diễn **biến độc lập (`independent variable`)**.
  - Trục tung (`y-axis`): biểu diễn **biến phụ thuộc (`dependent variable`)**.
  - Mỗi điểm trên biểu đồ tương ứng với một cặp giá trị `(x, y)`.
- **Ba hình minh họa các dạng tương quan** `(Slide 19)`:
  1. **Tương quan dương (`Positive Correlation`)**: Các điểm `x` màu xanh lam nghiêng đi lên từ trái sang phải ($X \in [0, 10]$ tăng kéo theo $Y$ tăng từ ~1–3 lên ~10–13).
  2. **Tương quan âm (`Negative Correlation`)**: Các điểm `x` màu đỏ nghiêng đi xuống từ trái sang phải ($X$ tăng kéo theo $Y$ giảm từ ~10 xuống ~0).
  3. **Không tương quan (`No Correlation`)**: Các điểm `x` màu xanh lá phân bố rải rác ngẫu nhiên trong khung $X \in [0, 10], Y \in [1.5, 9]$, không tạo đường xu hướng rõ rệt.
- **Khi nào nên tránh**: Khi tập dữ liệu có quá nhiều điểm chồng khít lên nhau (`overplotting`) khiến không nhìn thấy mật độ — lúc đó nên giảm `alpha` hoặc chuyển sang **2D Density Plot / Contour Plot** `(Slides 34–37)`.

### 5.2. So sánh hai cách vẽ: `plt.plot` vs `plt.scatter` (Slides 20–21)

| Tiêu chí | `plt.plot(x, y, 'o', ...)` `(Slide 20)` | `plt.scatter(x, y, marker='o', ...)` `(Slide 21)` |
|---|---|---|
| **Cách gọi** | Truyền ký tự marker `'o'` làm chuỗi định dạng vào `plt.plot` | Gọi hàm chuyên dụng `plt.scatter` với `marker='o'` |
| **Đặc điểm điểm vẽ** | Mọi điểm chia sẻ chung một kiểu màu/kích thước (hiệu năng cao hơn khi vẽ rất nhiều điểm giống hệt nhau) | Có thể kiểm soát độc lập kích thước (`s`), màu sắc (`c`), độ trong suốt (`alpha`) cho từng điểm hoặc từng nhóm |
| **Ví dụ trong slide** | 30 chấm tròn màu đen (`color='black'`) dọc theo đường $\sin(x)$ trên $[0, 10]$ | 30 chấm tròn màu xanh lam mặc định dọc theo đường $\sin(x)$ trên $[0, 10]$ |

- **Mã nguồn `plt.plot`** `(Slide 20)`:
  ```python
  import matplotlib.pyplot as plt
  import numpy as np

  x = np.linspace(0, 10, 30)
  y = np.sin(x)
  plt.plot(x, y, 'o', color='black')
  plt.show()
  ```
- **Mã nguồn `plt.scatter`** `(Slide 21)`:
  ```python
  import matplotlib.pyplot as plt
  import numpy as np

  x = np.linspace(0, 10, 30)
  y = np.sin(x)
  plt.scatter(x, y, marker='o')
  plt.show()
  ```

### 5.3. Khám phá đa chiều tập dữ liệu Iris bằng `plt.scatter` (Slides 22–24)
- **Ý tưởng mã hóa trực quan** `(Slide 22)`: Khi khám phá tập dữ liệu Iris (4 chiều đặc trưng + 1 nhãn loài), ta dùng:
  - Vị trí `(x, y)` để mã hóa 2 đặc trưng liên tục (ví dụ `sepal length` và `sepal width`, hoặc `petal length` và `petal width`).
  - Màu sắc (`color` / `hue`) để phân biệt loài hoa (`species`), kết hợp độ trong suốt `alpha=0.7` để quan sát vùng điểm chồng lấn.
- **Mã nguồn (Sepal Length vs Width)** `(Slide 22)`:
  ```python
  import matplotlib.pyplot as plt
  from sklearn.datasets import load_iris

  # Load Iris dataset
  iris = load_iris()
  X = iris.data[:, :2]  # only sepal length and sepal width
  y = iris.target
  target_names = iris.target_names

  # Create scatter plot
  plt.figure(figsize=(7, 5))
  for i, target_name in enumerate(target_names):
      plt.scatter(
          X[y == i, 0],  # sepal length
          X[y == i, 1],  # sepal width
          label=target_name,
          alpha=0.7
      )

  plt.xlabel("Sepal length (cm)")
  plt.ylabel("Sepal width (cm)")
  plt.title("Scatter Plot of Iris Sepal Length vs Width")
  plt.legend()
  plt.grid(True)
  plt.show()
  ```
- **Phân tích kết quả trực quan — Sepal vs. Petal** `(Slides 23–24)`:
  - **Sepal Length vs. Sepal Width** `(Slide 23)`:
    - Hình biểu diễn 3 nhóm màu: `setosa` (xanh lam), `versicolor` (cam), `virginica` (xanh lá) trên `Sepal length` (~4.3–7.9 cm) và `Sepal width` (~2.0–4.4 cm).
    - **Insight chính trên slide**: Chiều dài + chiều rộng đài hoa (`Sepal length + width`) đủ để **phân tách hoàn toàn `Setosa`** khỏi hai loài còn lại (nằm gọn ở vùng trên-trái). Tuy nhiên, **`Versicolor` và `Virginica` chồng lấn nặng (`overlap heavily`)** → không thể tách tốt hai loài này nếu chỉ dựa vào kích thước đài hoa.
  - **Petal Length vs. Petal Width** `(Slide 24)`:
    - Hình biểu diễn trên `Petal length` (1–7 cm) và `Petal width` (0.0–2.5 cm).
    - **Insight rút ra từ hình**: `setosa` (xanh lam) tách biệt hoàn toàn ở góc dưới-trái (`length` ~1.0–1.9 cm, `width` ~0.1–0.6 cm); `versicolor` (cam, ~3.0–5.1 cm / 1.0–1.7 cm) và `virginica` (xanh lá, ~4.5–6.9 cm / 1.4–2.5 cm) phân cụm rõ rệt hơn hẳn so với Sepal, chỉ còn một vùng biên chồng lấn rất nhỏ quanh `petal length` ~4.8–5.1 cm. Đây là minh họa kinh điển cho việc chọn đúng cặp đặc trưng (`feature selection`) thông qua trực quan hóa.

---

## 6. Biểu đồ hộp (`Box Plot`) (Slides 25–28)

### 6.1. Mục đích & Cấu tạo các thành phần (Slides 25–26)
- **Mục đích**: Biểu đồ hộp (`Box Plot`) hiển thị **phân phối của một tập dữ liệu (`distribution of a dataset`)** một cách cô đọng thông qua thống kê thứ tự (tứ phân vị), rất mạnh khi so sánh phân phối giữa nhiều nhóm `(Slide 25)`.
- **5 thành phần của một Box Plot điển hình** `(Slide 26)`:
  1. **Trung vị (`Median`, $Q_2$)**: Đường kẻ nằm bên trong hộp (mốc phân vị 50%).
  2. **Các tứ phân vị (`Quartiles`, $Q_1$ & $Q_3$)**: Hai cạnh biên của hộp (mốc 25% và 75%).
  3. **Khoảng tứ phân vị (`Interquartile Range`, $\text{IQR} = Q_3 - Q_1$)**: Chiều cao (với hộp dọc) hoặc chiều rộng (với hộp ngang) của hộp — chứa 50% dữ liệu ở vùng trung tâm.
  4. **Râu hộp (`Whiskers`)**: Các đoạn thẳng kéo dài ra ngoài hộp, bao phủ các điểm dữ liệu nằm trong phạm vi $1.5 \times \text{IQR}$ (tính từ $Q_1$ trở xuống và từ $Q_3$ trở lên).
  5. **Điểm ngoại lệ (`Outliers`)**: Các điểm dữ liệu nằm vượt ra ngoài hai đầu râu (`beyond the whiskers`), được vẽ tách biệt bằng chấm tròn rỗng.
- **Hình minh họa có chú thích tứ phân vị trên Slide 26**: `"Box Plot of sepal length (cm) by Iris Species (with Q1, Q2, Q3)"` hiển thị rõ giá trị từng loài:
  - `setosa`: $Q_1 = 4.80$, $Q_2 = 5.00$, $Q_3 = 5.20$ (phân phối hẹp nhất, không có ngoại lệ).
  - `versicolor`: $Q_1 = 5.60$, $Q_2 = 5.90$, $Q_3 = 6.30$ (không có ngoại lệ).
  - `virginica`: $Q_1 = 6.22$, $Q_2 = 6.50$, $Q_3 = 6.90$, xuất hiện **1 điểm ngoại lệ (`outlier`)** phía dưới râu tại khoảng $4.9\text{ cm}$.
- **Khi nào nên tránh**: Box Plot che giấu hình dạng chi tiết của phân phối (ví dụ phân phối hai đỉnh `bimodal` không thể nhìn thấy trên Box Plot — khi cần xem hình dạng đa đỉnh hãy dùng `Histogram` hoặc `Density/KDE Plot`).

### 6.2. Biểu đồ kết quả & Mã nguồn với Pandas + Matplotlib (Slides 27–28)
- **Mô tả hình minh họa** `(Slide 27)`: Biểu đồ `"Box Plot of Sepal Length by Iris Species"` vẽ hộp viền xanh lam, đường trung vị màu xanh lá, râu đen có nắp ngang, và một vòng tròn ngoại lệ ở loài `virginica` (~4.9 cm). Trực quan hóa rõ ràng thứ tự tăng dần về trung vị chiều dài đài hoa: `setosa` < `versicolor` < `virginica`.
- **Mã nguồn** `(Slide 28)`:
  ```python
  import matplotlib.pyplot as plt
  from sklearn.datasets import load_iris
  import pandas as pd

  # Load Iris dataset into a DataFrame
  iris = load_iris(as_frame=True)
  df = iris.frame  # pandas DataFrame

  # Create box plot for Sepal Length by Species
  plt.figure(figsize=(7, 5))
  df.boxplot(column="sepal length (cm)", by="target", grid=False)

  # Replace numeric target with species names
  plt.xticks([1, 2, 3], iris.target_names)

  plt.xlabel("Iris Species")
  plt.ylabel("Sepal Length (cm)")
  plt.title("Box Plot of Sepal Length by Iris Species")
  plt.show()
  ```
- **Mẹo lập trình**: Khi dùng `df.boxplot(..., by="target")` trên nhãn số `0, 1, 2`, Pandas đặt vị trí các cột hộp tại tọa độ X là `[1, 2, 3]`, vì vậy ta dùng `plt.xticks([1, 2, 3], iris.target_names)` để thay nhãn số bằng tên loài dễ đọc `(Slide 28)`.

---

## 7. Trực quan hóa sai số (`Visualizing Errors`) (Slides 29–33)

### 7.1. Khái niệm Thanh sai số (`Error bars`) (Slides 29–30)
- **Mục đích**: Thanh sai số (`Error bars`) thể hiện **độ bất định (`uncertainty`)** hoặc **độ biến thiên (`variability`)** trong dữ liệu `(Slide 30)`.
- **Đại lượng thường biểu diễn**:
  - Độ lệch chuẩn (`standard deviation` — SD)
  - Sai số chuẩn (`standard error` — SE)
  - Khoảng tin cậy (`confidence intervals` — CI)
- **Hình thái**: Là các đoạn thẳng nhỏ dọc hoặc ngang kéo dài ra từ một điểm dữ liệu đã vẽ `(Slide 30)`.

### 7.2. Thanh sai số rời rạc (`Basic Error bars` với `plt.errorbar`) (Slide 31)
- **Khi nào nên dùng**: Khi dữ liệu là các điểm đo rời rạc và muốn hiển thị biên độ sai số cụ thể tại từng điểm đo.
- **Mã nguồn** `(Slide 31)`:
  ```python
  import matplotlib.pyplot as plt
  import numpy as np

  x = np.linspace(0, 10, 50)
  y = np.sin(x)
  errors = np.linspace(0.05, 0.2, 50)
  # Lưu ý: trên slide gốc tham số viết `yerr=error` (thiếu 's'); khi chạy cần khớp tên biến `errors`
  plt.errorbar(x, y, yerr=errors, fmt='o', capsize=5, ecolor='red')
  plt.xlabel("X-axis")
  plt.ylabel("Y-axis")
  plt.title("Error Visualization")
  plt.grid(True, linestyle="--", alpha=0.6)
  plt.show()
  ```
- **Các tham số quan trọng**:
  - `yerr`: độ lớn sai số theo trục Y (tương tự có `xerr` cho trục X).
  - `fmt='o'`: kiểu hiển thị điểm dữ liệu (dấu chấm tròn).
  - `capsize=5`: độ rộng gạch ngang ở hai đầu thanh sai số.
  - `ecolor='red'`: màu của thanh sai số (tách biệt với màu xanh lam của điểm).
- **Mô tả hình minh họa** `(Slide 31)`: 50 điểm xanh lam theo đường $\sin(x)$ trên $[0, 10]$, mỗi điểm có thanh sai số dọc màu đỏ với hai nắp ngang; độ dài thanh sai số phình to dần từ `0.05` (ở $x=0$) đến `0.2` (ở $x=10$), nền có lưới nét đứt mờ (`alpha=0.6`).

### 7.3. Sai số liên tục bằng vùng tô bóng (`Continuous Error` với `plt.fill_between`) (Slides 32–33)
- **Khi nào nên dùng**: Thay vì vẽ nhiều thanh sai số rời rạc (dễ rối mắt khi mật độ điểm dày hoặc dữ liệu là chuỗi dự báo liên tục), ta dùng một **vùng tô bóng (`shaded region`)** biểu diễn khoảng tin cậy (`confidence interval`) bao phủ toàn bộ các giá trị $x$ `(Slide 32)`.
- **Mô tả hình minh họa** `(Slide 32)`: Biểu đồ `"Error Visualization"` gồm đường liền xanh lam (`Prediction`) chạy theo $\sin(x)$ và dải băng màu xanh lam nhạt bán trong suốt (`Uncertainty`) bao quanh đường dự báo, độ rộng dải tăng dần khi $x$ đi từ `0` đến `10`.
- **Mã nguồn** `(Slide 33)`:
  ```python
  import matplotlib.pyplot as plt
  import numpy as np

  x = np.linspace(0, 10, 50)
  y = np.sin(x)
  error = np.linspace(0.05, 0.2, 50)

  # Upper and lower bounds
  y_upper = y + error
  y_lower = y - error

  # Plot mean line
  plt.plot(x, y, label="Prediction", color="blue")

  # Fill between lower and upper (continuous error)
  plt.fill_between(x, y_lower, y_upper, color="blue", alpha=0.2, label="Uncertainty")

  plt.xlabel("X-axis")
  plt.ylabel("Y-axis")
  plt.title("Error Visualization")
  plt.legend()
  plt.grid(True, linestyle="--", alpha=0.6)
  plt.show()
  ```
- **Nguyên tắc thiết kế**: Dùng `alpha=0.2` cho vùng tô bóng để giữ nổi bật đường trung bình/dự báo chính (`Prediction`) và vẫn nhìn thấy lưới nền bên dưới.

---

## 8. Biểu đồ Mật độ và Đường đồng mức (`Density and Contour Plots`) (Slides 34–37)

### 8.1. Khái niệm chung (Slide 34)
- Dùng để hiển thị **dữ liệu ba chiều (3D: $x, y$ và giá trị/mật độ $z$) trên mặt phẳng hai chiều (2D)** thông qua các **đường đồng mức (`contours`)** hoặc các **vùng mã hóa màu sắc (`color-coded regions`)** `(Slide 34)`.
- Rất hữu ích thay cho 3D surface plot (vốn hay bị che khuất góc nhìn) hoặc thay cho scatter plot khi có quá nhiều điểm chồng lấp.

### 8.2. Biểu đồ Mật độ 2D (`2D Density Plot` / `2D KDE`) (Slides 35–36)
- **Đặc điểm** `(Slide 35)`:
  - Hiển thị **mật độ xác suất (`probability density`)** của dữ liệu trong không gian 2 chiều.
  - Vùng màu càng đậm (hoặc cường độ màu càng mạnh) tương ứng với mức độ tập trung điểm dữ liệu càng cao (`Darker / more intense regions = higher concentration of points`).
- **Mô tả hình minh họa** `(Slide 35)`: `"2D Density Plot of Iris Petal Length vs Width"` với thang màu xanh lam (`Blues`). Hình làm nổi bật hai vùng đậm rõ rệt dọc theo đường chéo tương quan dương:
  1. Vùng đậm nhỏ gọn ở góc dưới-trái (`petal length` ~1.5 cm, `petal width` ~0.2 cm) ứng với cụm `setosa`.
  2. Vùng kéo dài ở góc trên-phải (`petal length` ~4–6.5 cm, `petal width` ~1.2–2.5 cm) ứng với `versicolor` và `virginica`, có đỉnh đậm ở vùng giữa (~4.5 cm, ~1.4 cm).
- **Mã nguồn** `(Slide 36)`:
  ```python
  import matplotlib.pyplot as plt
  import seaborn as sns
  from sklearn.datasets import load_iris
  import pandas as pd

  # Load Iris dataset into a DataFrame
  iris = load_iris(as_frame=True)
  df = iris.frame

  # Density plot (2D KDE)
  plt.figure(figsize=(7, 5))
  sns.kdeplot(
      data=df, x="petal length (cm)", y="petal width (cm)",
      fill=True, cmap="Blues", thresh=0.05, levels=20
  )

  plt.title("2D Density Plot of Iris Petal Length vs Width")
  plt.xlabel("Petal length (cm)")
  plt.ylabel("Petal width (cm)")
  plt.show()
  ```
- **Giải thích tham số `sns.kdeplot`**:
  - `fill=True`: tô màu đặc các vùng mật độ.
  - `cmap="Blues"`: dùng bảng màu tuần tự (`sequential colormap`) đơn sắc xanh lam để ánh xạ cường độ mật độ từ nhạt đến đậm.
  - `thresh=0.05`: ngưỡng cắt — ẩn vùng mật độ cực thấp dưới 5% mật độ cực đại để tránh tô kín cả khung hình.
  - `levels=20`: chia mật độ thành 20 cấp bậc màu mượt mà.

### 8.3. Biểu đồ Đường đồng mức (`Contour Plot`) (Slide 37)
- **Đặc điểm** `(Slide 37)`:
  - Tương tự biểu đồ mật độ nhưng sử dụng **đường đồng mức (`contour lines`)** thay vì tô màu đặc (`filled colors`).
  - Mỗi đường đồng mức nối tất cả các điểm có **cùng mật độ (hoặc cùng giá trị)** (`equal density or value`).
- **Mã nguồn** `(Slide 37)`:
  ```python
  sns.kdeplot(
      data=df, x="petal length (cm)", y="petal width (cm)",
      levels=10, color="blue"  # contour lines
  )
  ```
- **Mô tả hình minh họa** `(Slide 37)`: `"2D Contour Plot of Iris Petal Length vs Width"` gồm 10 vòng đồng mức màu xanh lam đồng tâm quanh các tâm mật độ; nơi các đường nằm sát nhau biểu thị mật độ thay đổi dốc nhanh (như quanh cụm `setosa`).
- **So sánh nhanh**:
  - **2D Density Plot (`fill=True`)**: trực quan ngay lập tức vùng tập trung cao nhất bằng độ đậm màu; phù hợp khi trình bày một phân phối đơn lẻ.
  - **Contour Plot (`fill=False`)**: dễ chồng lên trên biểu đồ phân tán (`scatter plot`) hoặc chồng nhiều nhóm màu khác nhau mà không bị che khuất dữ liệu nền.

---

## 9. Biểu đồ tần suất, Phân khoảng và Mật độ (`Histograms, Binnings, and Density`) (Slides 38–43)

### 9.1. Biểu đồ tần suất (`Histograms`) (Slides 38–40)
- **Định nghĩa** `(Slide 39)`: Biểu đồ tần suất (`Histogram`) chia dữ liệu liên tục thành các khoảng (`intervals` / `bins`) và đếm số lượng quan sát (`observations`) rơi vào từng khoảng.
  - **Trục X (`X-axis`)**: các khoảng giá trị (`bins`).
  - **Trục Y (`Y-axis`)**: số đếm / tần suất (`count` / `frequency`) hoặc xác suất (`probability`).
- **Mô tả hình minh họa** `(Slide 39)`: `"Histogram of Iris Petal Length"` với trục X `"Petal Length (cm)"` (1–7) và trục Y `"Frequency"` (0 đến >30). Phân phối thể hiện rõ **hai cụm tách biệt (`bimodal`)**: một cột cao vọt (>30 mẫu) ở khoảng 1.3–1.7 cm (`setosa`), khoảng trống gần như không có dữ liệu từ 2.1–2.8 cm, và cụm phân phối rộng hơn từ 3.0–6.9 cm với đỉnh ~17 mẫu ở khoảng ~5 cm (`versicolor` + `virginica`).
- **Mã nguồn** `(Slide 40)`:
  ```python
  import matplotlib.pyplot as plt
  from sklearn.datasets import load_iris

  iris = load_iris()
  X = iris.data[:, 2]  # petal length

  plt.hist(X, bins=20, color="skyblue", edgecolor="black")
  plt.xlabel("Petal Length (cm)")
  plt.ylabel("Frequency")
  plt.title("Histogram of Iris Petal Length")
  plt.show()
  ```
- **Phân biệt `Histogram` vs. `Bar Chart`**:
  - `Bar Chart`: trục X là các **hạng mục rời rạc** (có khoảng cách giữa các cột, có thể đổi thứ tự cột).
  - `Histogram`: trục X là **biến số liên tục chia thành các khoảng liền kề** (các cột sát nhau, không được tự ý tráo thứ tự; thêm `edgecolor="black"` giúp phân ranh giới từng bin rõ hơn).

### 9.2. Phân khoảng (`Binning`) & Sự đánh đổi số lượng Bin (Slide 41)
- **Định nghĩa**: Phân khoảng (`Binning`) là quá trình chia dữ liệu liên tục thành các khoảng rời rạc (`discrete intervals` / `bins`) `(Slide 41)`.
- Histogram về bản chất chính là sự trực quan hóa của quá trình `binning` `(Slide 41)`.
- **Ảnh hưởng của số lượng bin (`Number of bins`)** — nguyên tắc chọn bin quan trọng `(Slide 41)`:
  - **Quá ít bin (`Too few bins`)** → đơn giản hóa quá mức (`oversimplified`), làm **mất chi tiết (`loss of detail`)** (có thể che mất cấu trúc đa đỉnh).
  - **Quá nhiều bin (`Too many bins`)** → quá nhiễu (`too noisy`), nhiều cột răng cưa rời rạc, **khó nhìn ra xu hướng phân phối tổng thể (`hard to see the trend`)**.

### 9.3. Biểu đồ Mật độ 1D (`1D Density` / `KDE`) (Slides 42–43)
- **Định nghĩa** `(Slide 42)`:
  - Biểu đồ mật độ (`Density`) là **phiên bản làm mượt của histogram (`smoothed version of a histogram`)**.
  - Thay vì đếm tần suất rời rạc theo từng bin, density ước lượng một **hàm mật độ xác suất liên tục (`continuous probability density function` — PDF)** (thường qua ước lượng mật độ hạt nhân `KDE` — `Kernel Density Estimation`).
- **Mô tả hình minh họa** `(Slide 42)`: `"Density Plot of Iris Petal Length"`, trục X `"Petal Length (cm)"` (trải rộng từ dưới `0` tới hơn `8` do hiệu ứng làm mượt hai đầu đuôi KDE), trục Y `"Density"` (`0.00`–`0.25`). Đường cong mượt tô màu xanh da trời nhạt cho thấy 2 đỉnh rõ ràng tại ~1.5 cm (mật độ ~0.20) và ~4.8 cm (mật độ ~0.25), với thung lũng thấp nhất quanh ~2.9 cm.
- **Mã nguồn** `(Slide 43)`:
  ```python
  import matplotlib.pyplot as plt
  import seaborn as sns
  import pandas as pd
  from sklearn.datasets import load_iris

  iris = load_iris()
  df = pd.DataFrame(iris.data, columns=iris.feature_names)

  sns.kdeplot(df["petal length (cm)"], fill=True, color="skyblue")
  plt.xlabel("Petal Length (cm)")
  plt.ylabel("Density")
  plt.title("Density Plot of Iris Petal Length")
  plt.show()
  ```
- **Lưu ý khi dùng 1D Density**: Tránh hiểu lầm miền giá trị âm ở đuôi trái (như `Petal Length < 0` trên Slide 42 chỉ là hiện tượng làm mượt của nhân Gaussian trong KDE, không có nghĩa dữ liệu thực có độ dài âm).

---

## 10. Nhiều biểu đồ con (`Multiple Subplots`) (Slides 44–47)

### 10.1. Mục đích & Tạo lưới với `plt.subplot()` (Slides 44–45)
- **Mục đích**: Rất hữu ích khi cần **so sánh các góc nhìn khác nhau của dữ liệu đặt cạnh nhau (`compare different views of data side by side`)** `(Slide 45)`.
- **`plt.subplot(nrows, ncols, index)`**: tạo từng biểu đồ con đơn lẻ nằm trong một lưới kích thước `nrows × ncols`, chỉ số `index` đánh từ `1` đến `nrows * ncols` theo thứ tự từng hàng (trái → phải, trên → dưới) `(Slide 45)`.
- **Mã nguồn** `(Slide 45)`:
  ```python
  import numpy as np
  import matplotlib.pyplot as plt

  for i in range(1, 7):
      plt.subplot(2, 3, i)
      plt.text(0.5, 0.5, str((2, 3, i)), fontsize=18, ha='center')

  plt.show()
  ```
- **Mô tả hình minh họa** `(Slide 45)`: Lưới 2 hàng × 3 cột gồm 6 khung vuông `[0.0, 1.0] × [0.0, 1.0]` in tọa độ vị trí `(2, 3, 1)` đến `(2, 3, 6)` ở chính giữa (`ha='center'`). Quan sát hình cho thấy khi không căn lề, các số tick giữa các ô sát nhau có thể bị dính nhẹ vào nhau.

### 10.2. Lưới biểu đồ hiện đại với `plt.subplots()` — Ví dụ 4 đặc trưng Iris (Slides 46–47)
- **Mô tả hình minh họa** `(Slide 46)`: Lưới 2×2 hiển thị đồng thời 4 biểu đồ `Histogram` (`bins=20`, `skyblue`, viền đen) cho 4 đặc trưng của Iris:
  1. `sepal length (cm)` (trên-trái): trải từ ~4.3 đến 7.9 cm, nhiều đỉnh địa phương quanh ~5.0 và ~6.3–6.5 cm.
  2. `sepal width (cm)` (trên-phải): gần dạng phân phối một đỉnh (`unimodal`), tập trung cao nhất quanh ~3.0 cm.
  3. `petal length (cm)` (dưới-trái): phân tách hai cụm rõ rệt (1–2 cm vs. 3–7 cm).
  4. `petal width (cm)` (dưới-phải): phân tách hai cụm tương tự (0.1–0.6 cm vs. 1.0–2.5 cm).
- **Mã nguồn (giao diện hướng đối tượng `fig, axes`)** `(Slide 47)`:
  ```python
  import matplotlib.pyplot as plt
  from sklearn.datasets import load_iris

  # Load Iris dataset
  iris = load_iris(as_frame=True)
  df = iris.frame
  features = df.columns[:4]  # 4 features
  print(features)

  # Create a 2x2 grid of subplots
  fig, axes = plt.subplots(2, 2, figsize=(10, 8))
  axes = axes.ravel()  # flatten 2D array of axes to 1D for easy iteration

  # Loop through features and draw histogram
  for i, feature in enumerate(features):
      print(i)
      axes[i].hist(df[feature], bins=20, color="skyblue", edgecolor="black")
      axes[i].set_title(feature)
      axes[i].set_xlabel("Value")
      axes[i].set_ylabel("Frequency")

  plt.tight_layout()
  plt.show()
  ```
- **Các thực hành tốt trong Slide 47**:
  - `axes.ravel()` làm phẳng mảng 2D `axes` thành 1D để duyệt vòng lặp `for` gọn gàng.
  - Dùng phương thức trên từng đối tượng `Axes`: `axes[i].set_title()`, `set_xlabel()`, `set_ylabel()`.
  - Gọi **`plt.tight_layout()`** trước `plt.show()` để tự động điều chỉnh khoảng trắng giữa các subplot, tránh chồng lấn nhãn trục và tiêu đề.

---

## 11. Văn bản và Chú thích (`Text and Annotation`) (Slides 48–51)

### 11.1. Hai hàm cốt lõi (Slides 48–49)
1. **`plt.text(x, y, "label")`**: ghi văn bản trực tiếp tại tọa độ `(x, y)` trên biểu đồ `(Slide 49)`.
2. **`plt.annotate("text", xy=(..), xytext=(..), arrowprops=...)`**: thêm văn bản kèm **mũi tên (`arrow`)** trỏ trực tiếp tới một điểm dữ liệu cụ thể cần nhấn mạnh `(Slide 49)`.

### 11.2. Ví dụ cơ bản & Mã nguồn (Slides 49–50)
- **Mô tả hình minh họa** `(Slide 49)`: Biểu đồ phân tán `"Text and Annotation in Pyplot"` gồm 5 điểm xanh lam `(1, 2), (2, 4), (3, 6), (4, 8), (5, 10)`:
  - Tại `(3, 6)` có dòng chữ màu đỏ `"This is (3,6)"` đặt bằng `plt.text`.
  - Có dòng chữ màu xanh lá `"Highest Point"` đặt tại `(2, 2.5)` kèm mũi tên xanh lá trỏ về điểm `(1, 2)`.
  - *(Ghi chú nhỏ về slide gốc: nhãn văn bản viết `"Highest Point"` nhưng tọa độ `xy=(1, 2)` trong code thực chất là điểm thấp nhất của dãy dữ liệu; điểm cao nhất là `(5, 10)`.)*
- **Mã nguồn** `(Slide 50)`:
  ```python
  import matplotlib.pyplot as plt

  # Sample data
  x = [1, 2, 3, 4, 5]
  y = [2, 4, 6, 8, 10]

  plt.figure(figsize=(7, 5))
  plt.scatter(x, y, color="blue")

  # Add title and axis labels
  plt.title("Text and Annotation in Pyplot")
  plt.xlabel("X values")
  plt.ylabel("Y values")

  # Add simple text near a point
  plt.text(3, 6, "This is (3,6)", fontsize=10, color="red")

  # Add annotation with an arrow pointing to the highest point
  plt.annotate(
      "Highest Point",
      xy=(1, 2), xycoords="data",          # arrow points to this point
      xytext=(2, 2.5), textcoords="data",  # text placed here
      arrowprops=dict(arrowstyle="->", color="green"),
      fontsize=10, color="green"
  )

  plt.show()
  ```
- **Ý nghĩa tham số chính của `plt.annotate`**:
  - `xy`: tọa độ đầu mũi tên (điểm đích).
  - `xytext`: tọa độ đặt văn bản chú thích.
  - `xycoords="data"`, `textcoords="data"`: xác định cả hai tọa độ đều tính theo hệ trục dữ liệu.
  - `arrowprops=dict(arrowstyle="->", color=...)`: tùy chỉnh kiểu dáng và màu mũi tên.

### 11.3. Ứng dụng thực tế: Chú thích các cụm loài hoa trên tập Iris (Slide 51)
- **Mô tả hình minh họa** `(Slide 51)`: Biểu đồ phân tán `"Iris Dataset (Petal Length vs Petal Width) with Annotations"` với 3 nhóm màu `setosa` (đỏ), `versicolor` (xanh lá), `virginica` (xanh dương) và hộp chú giải ở góc dưới-phải.
- Ba mũi tên chú thích màu đen trỏ trực tiếp vào tâm từng cụm:
  - `"Setosa Cluster"` → trỏ vào cụm đỏ góc dưới-trái.
  - `"Versicolor Cluster"` → trỏ vào cụm xanh lá ở trung tâm.
  - `"Virginica Cluster"` → trỏ vào cụm xanh dương góc trên-phải.
- **Giá trị thiết kế (`Storytelling / Direct Labeling`)**: Chú thích trực tiếp trên vùng dữ liệu giúp người xem nắm bắt ngay cấu trúc cụm và thông điệp chính mà không phải đảo mắt liên tục giữa biểu đồ và bảng chú giải (`legend`).

---

## 12. Vẽ đồ thị 3 chiều (`Three-dimensional plotting`) (Slides 52–55)

### 12.1. Vẽ đường và điểm 3D (`Three-Dimensional Points and Lines`) (Slides 52–53)
- Khởi tạo hệ trục 3 chiều trong Matplotlib bằng:
  ```python
  fig = plt.figure()
  ax = plt.axes(projection='3d')
  ```
- Hai hàm vẽ 3D cơ bản `(Slide 53)`:
  - `ax.plot3D(x, y, z, ...)`: vẽ đường cong liên tục trong không gian 3D.
  - `ax.scatter3D(x, y, z, c=...)`: vẽ các điểm phân tán trong không gian 3D, có thể mã hóa thêm màu sắc theo biến thứ tư (hoặc theo chính trục $z$ với `c=zline`).
- **Mã nguồn (Đường xoắn ốc 3D + Đám mây điểm nhiễu)** `(Slide 53)`:
  ```python
  import numpy as np
  import matplotlib.pyplot as plt

  fig = plt.figure()
  ax = plt.axes(projection='3d')

  zline = np.linspace(0, 15, 1000)
  xline = np.sin(zline)
  yline = np.cos(zline)
  ax.plot3D(xline, yline, zline, 'gray')

  xdata = np.sin(zline) + 0.1 * np.random.randn(1000)
  ydata = np.cos(zline) + 0.1 * np.random.randn(1000)
  ax.scatter3D(xdata, ydata, zline, c=zline)
  plt.show()
  ```
- **Mô tả hình minh họa** `(Slide 53)`: Hình lò xo xoắn ốc 3D (`helix`) đi lên theo trục $z \in [0, 15]$ trong miền $x, y \in [-1, 1]$; đường tâm màu xám mảnh được bao quanh bởi 1000 điểm nhiễu Gaussian tô màu liên tục theo cao độ $z$ (thang màu `viridis` chuyển từ tím ở đáy → xanh lam/xanh ngọc ở giữa → vàng sáng ở đỉnh).

### 12.2. Biểu đồ phân tán 3D trên tập Iris (`3D Scatter Plot of Iris Dataset`) (Slides 54–55)
- **Mô tả hình minh họa** `(Slide 54)`: `"3D Scatter Plot of Iris Dataset (Petal + Sepal)"` biểu diễn đồng thời **4 chiều thông tin**:
  - Trục X: `Petal length (cm)` (1–7)
  - Trục Y: `Petal width (cm)` (0.0–2.5)
  - Trục Z: `Sepal length (cm)` (4.5–8.0)
  - Màu sắc (`color`): loài hoa — `setosa` (đỏ), `versicolor` (xanh lá), `virginica` (xanh dương).
  - **Insight**: Bổ sung chiều thứ 3 (`Sepal length`) giúp thấy rõ sự tách biệt không gian của cả 3 cụm: `setosa` tách rời hoàn toàn ở góc thấp, `versicolor` ở tầng giữa và `virginica` vươn cao hơn ở phía xa.
- **Mã nguồn** `(Slide 55)`:
  ```python
  from sklearn.datasets import load_iris
  import matplotlib.pyplot as plt

  # Load iris dataset
  iris = load_iris()
  X = iris.data
  y = iris.target
  target_names = iris.target_names

  # Create 3D scatter plot
  fig = plt.figure(figsize=(8, 6))
  ax = plt.axes(projection='3d')

  # Plot each species in different colors
  colors = ['red', 'green', 'blue']
  for target, color in zip(range(3), colors):
      ax.scatter3D(
          X[y == target, 2],  # Petal length
          X[y == target, 3],  # Petal width
          X[y == target, 0],  # Sepal length
          label=target_names[target],
          c=color
      )

  # Axis labels
  ax.set_xlabel("Petal length (cm)")
  ax.set_ylabel("Petal width (cm)")
  ax.set_zlabel("Sepal length (cm)")
  ax.set_title("3D Scatter Plot of Iris Dataset (Petal + Sepal)")

  ax.legend()
  plt.show()
  ```
- **Lưu ý thiết kế & Khi nào nên tránh 3D Plot**: Biểu đồ 3D tĩnh trên màn hình 2D dễ gặp vấn đề về **phối cảnh (`perspective distortion`)** và **che khuất điểm (`occlusion`)**, khó đọc chính xác tọa độ từng điểm bằng mắt thường. Chỉ nên dùng khi thực sự cần quan sát cấu trúc không gian 3 biến (đặc biệt khi xoay tương tác được); trong báo cáo tĩnh, cân nhắc so sánh với `Multiple Subplots` (các cặp 2D) hoặc `Density / Contour Plots`.

---

## 13. Tổng hợp Nguyên tắc Thiết kế & Quy tắc Mã hóa Trực quan rút ra từ Chương 3

1. **Kênh mã hóa trực quan (`Visual Encoding Channels`) được sử dụng trong bài**:
   - **Vị trí (`Position`: `x`, `y`, `z`)**: Kênh chính xác nhất cho biến định lượng (Line, Scatter, Box, Histogram, 3D Scatter).
   - **Độ dài / Chiều cao (`Length / Height`)**: Dùng trong Bar Chart, Histogram, khoảng hộp IQR và thanh sai số Error Bars.
   - **Màu sắc phân loại (`Hue / Categorical Color`)**: Phân biệt nhóm/loài (`setosa`, `versicolor`, `virginica`) hoặc chuỗi đường (`sin`, `cos`).
   - **Cường độ màu / Bảng màu tuần tự (`Color Intensity / Sequential Colormap`)**: Mã hóa mật độ 2D (`cmap="Blues"`) hoặc cao độ trục Z (`c=zline`).
   - **Kiểu nét (`Line style`) & Dạng điểm (`Marker`)**: Hỗ trợ phân biệt chuỗi bổ sung cho màu sắc (`solid`, `dashed`, `':'`, `'o'`).
   - **Độ trong suốt (`Alpha / Opacity`)**: Xử lý chồng lấn điểm (`alpha=0.7` trong Scatter Iris), làm nền cho dải bất định (`alpha=0.2` trong `fill_between`) và lưới nền nhẹ (`alpha=0.6` trong `grid`).
   - **Văn bản & Mũi tên (`Text & Arrow Annotation`)**: Định hướng sự chú ý trực tiếp tới cụm hoặc điểm nổi bật.
2. **Đầy đủ thành phần ngữ cảnh**: Một biểu đồ tốt luôn có tiêu đề (`title`), nhãn trục kèm đơn vị (`xlabel`, `ylabel`, ví dụ `(cm)`), chú giải (`legend`) khi có nhiều nhóm, kích thước hợp lý (`figsize`), và bố cục không chồng chữ (`plt.tight_layout()`).
3. **Chọn tham số trung thực với dữ liệu**:
   - Điều chỉnh `xlim` / `ylim` hợp lý để không tạo khoảng trống thừa hoặc cắt xén mất ngữ cảnh `(Slide 11)`.
   - Cân bằng số lượng `bins` trong Histogram để không mất chi tiết (quá ít) và không nhiễu (quá nhiều) `(Slide 41)`.

---

## Kiến thức trọng tâm cần nhớ (Chương 3)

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
