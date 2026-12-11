# Chương 5: Cơ sở dữ liệu và SQL (Databases and SQL)

> **Nguồn tài liệu:** Slide bài giảng môn *Nhập môn Khoa học Dữ liệu* — `Chapter 5_ Databases and SQL.pdf` (tổng cộng **46 trang / 46 slides**, từ Slide 1 đến Slide 46).

---

## Tổng quan nội dung chương (Slides 1–3)

Chương 5 trình bày nền tảng về cơ sở dữ liệu quan hệ, ngôn ngữ truy vấn có cấu trúc **SQL (Structured Query Language)** và mở rộng sang hệ thống **NoSQL** (Slide 1–2):

1. **Phần cơ bản (`Basics`)** *(Slides 3–41)*:
   - Khái niệm cơ sở dữ liệu, DDL, DML, SQL và định nghĩa bảng (`create table`, ràng buộc toàn vẹn).
   - Thao tác cập nhật cơ sở dữ liệu (`delete`, `insert`, `update`).
   - Truy vấn cơ bản (`Queries`): `select`, `from`, `where`, đổi tên (`as`), sắp xếp (`order by`), vị từ (`between`, so sánh bộ), hàm tổng hợp (`avg`, `min`, `max`, `sum`, `count`), `group by`, `having`.
   - Truy vấn lồng nhau (`Subqueries`): lồng trong `from`, `where`, `select`; `exists` / `not exists` (truy vấn con tương quan — *correlated subquery*), phép trừ tập hợp `except`, và truy vấn con vô hướng (*scalar subquery*).
2. **Phần mở rộng (`Beyond basics`)** *(Slides 42–46)*:
   - *Query Optimization* *(được liệt kê trong dàn ý ở Slide 2, tuy nhiên bộ slide không có trang chi tiết riêng mà đi thẳng vào phần NoSQL từ Slide 43)*.
   - **NoSQL**: Đặc trưng phân tán, mô hình dữ liệu, phân loại và các hệ quản trị tiêu biểu.

---

## Phần I: Kiến thức cơ bản (Basics) *(Slides 3–41)*

### 1. Cơ sở dữ liệu là gì? (What is a database?) *(Slide 4)*

- **Cơ sở dữ liệu (`Database`)**: Tập hợp các dữ liệu có liên quan với nhau (*a collection of related data*).
- **Dữ liệu (`Data`)**: Các sự kiện đã biết có thể được ghi nhận lại và mang một ý nghĩa ngầm định (*known facts that can be recorded and have an implicit meaning*).
- **Hệ quản trị cơ sở dữ liệu (`Database Management System – DBMS`)**: Một gói phần mềm / hệ thống hỗ trợ việc khởi tạo và bảo trì cơ sở dữ liệu trên máy tính (*facilitate the creation and maintenance of a computerized database*).
- **Hệ cơ sở dữ liệu (`Database System`)**: Bao gồm phần mềm **DBMS** kết hợp với **bản thân dữ liệu**; đôi khi còn bao gồm cả các chương trình ứng dụng (*application programs*) và giao diện (*interfaces*).

---

### 2. Ngôn ngữ định nghĩa dữ liệu — DDL (`Data Definition Language`) *(Slide 5)*

- **Định nghĩa**: Ký pháp đặc tả dùng để định nghĩa lược đồ cơ sở dữ liệu (*database schema*).
- **Ví dụ tạo bảng `instructor`**:
  ```sql
  create table instructor (
      ID        char(5),
      name      varchar(20),
      dept_name varchar(20),
      salary    numeric(8,2))
  ```
- **Trình biên dịch DDL (`DDL compiler`)**: Sinh ra một tập các khuôn mẫu bảng (*table templates*) được lưu trữ trong **từ điển dữ liệu (`data dictionary`)**.
- **Từ điển dữ liệu (`Data dictionary`)**: Chứa **siêu dữ liệu (`metadata` — dữ liệu về dữ liệu)**, bao gồm:
  - Lược đồ cơ sở dữ liệu (*Database schema*).
  - Các ràng buộc toàn vẹn (*Integrity constraints*), ví dụ: **Khóa chính (`Primary key`)** (`ID` định danh duy nhất mỗi giảng viên).
  - Phân quyền (*Authorization*): Ai được phép truy cập vào dữ liệu nào (*Who can access what*).

---

### 3. Ngôn ngữ thao tác dữ liệu — DML (`Data Manipulation Language`) *(Slide 6)*

- **Định nghĩa**: Ngôn ngữ dùng để truy cập (*accessing*) và cập nhật (*updating*) dữ liệu được tổ chức theo mô hình dữ liệu phù hợp.
  - DML còn được gọi là **ngôn ngữ truy vấn (`query language`)**.
- **Hai loại DML cơ bản**:
  1. **DML thủ tục (`Procedural DML`)**: Yêu cầu người dùng chỉ rõ **cần dữ liệu gì (*what*)** và **cách lấy dữ liệu đó như thế nào (*how*)**.
  2. **DML khai báo (`Declarative DML`)** *(còn gọi là **DML phi thủ tục — `non-procedural DML`**)*: Chỉ yêu cầu người dùng chỉ rõ **cần dữ liệu gì (*what*)** mà **không cần chỉ rõ cách thức truy xuất (*how*)**.
- **Nhận xét**:
  - Declarative DML thường dễ học và dễ sử dụng hơn Procedural DML.
  - Phần của DML liên quan đến việc truy xuất thông tin (*information retrieval*) được gọi là **ngôn ngữ truy vấn (`query language`)**.

---

### 4. Ngôn ngữ truy vấn có cấu trúc — SQL (`Structured Query Language`) *(Slide 7)*

- Một truy vấn SQL nhận đầu vào là **một hoặc nhiều bảng** (*several tables, possibly only one*) và **luôn trả về duy nhất một bảng** (*always returns a single table*).
- **Ví dụ**: Tìm tất cả giảng viên thuộc khoa `'Comp. Sci.'`:
  ```sql
  select name
  from instructor
  where dept_name = 'Comp. Sci.'
  ```
- **Cách các chương trình ứng dụng (*application programs*) truy cập cơ sở dữ liệu**:
  1. Mở rộng ngôn ngữ lập trình để cho phép nhúng SQL (**`embedded SQL`**).
  2. Thông qua giao diện lập trình ứng dụng (**API** — *Application Program Interface*, ví dụ: **`ODBC` / `JDBC`**) cho phép gửi các câu truy vấn SQL tới cơ sở dữ liệu.

---

### 5. Cấu trúc tạo bảng (`Create Table Construct`) và Ràng buộc toàn vẹn *(Slides 8–11)*

#### 5.1. Cú pháp tổng quát của `create table` *(Slide 8)*

Một quan hệ (*relation* / bảng) trong SQL được định nghĩa bằng lệnh `create table`:

```sql
create table r (
    A1 D1,
    A2 D2,
    ...,
    An Dn,
    (integrity-constraint1),
    ...,
    (integrity-constraintk)
)
```

Trong đó:
- `r`: Tên quan hệ (tên bảng).
- `A_i`: Tên thuộc tính (*attribute name*) trong lược đồ của quan hệ `r`.
- `D_i`: Kiểu dữ liệu (*data type*) của các giá trị thuộc miền giá trị (*domain*) của thuộc tính `A_i` (ví dụ: `char(5)`, `varchar(20)`, `numeric(8,2)`).

**Ví dụ** *(Slide 8)*:
```sql
create table instructor (
    ID        char(5),
    name      varchar(20),
    dept_name varchar(20),
    salary    numeric(8,2))
```

#### 5.2. Các ràng buộc toàn vẹn trong `create table` (`Integrity Constraints`) *(Slide 9)*

Các loại ràng buộc toàn vẹn chính:
- **`primary key (A_1, ..., A_n)`**: Khóa chính — định danh duy nhất mỗi bộ (*tuple*) và không nhận giá trị `null`.
- **`foreign key (A_m, ..., A_n) references r`**: Khóa ngoại — đảm bảo giá trị tham chiếu phải tồn tại trong quan hệ `r`.
- **`not null`**: Thuộc tính không được phép chứa giá trị rỗng (`null`).

> **Nguyên tắc**: SQL tự động ngăn chặn mọi thao tác cập nhật cơ sở dữ liệu vi phạm bất kỳ ràng buộc toàn vẹn nào (*SQL prevents any update to the database that violates an integrity constraint*) *(Slide 9)*.

**Ví dụ đầy đủ cho bảng `instructor`** *(Slide 9)*:
```sql
create table instructor (
    ID        char(5),
    name      varchar(20) not null,
    dept_name varchar(20),
    salary    numeric(8,2),
    primary key (ID),
    foreign key (dept_name) references department);
```

#### 5.3. Một số định nghĩa bảng khác (`student`, `takes`) *(Slide 11)*

```sql
create table student (
    ID        varchar(5),
    name      varchar(20) not null,
    dept_name varchar(20),
    tot_cred  numeric(3,0),
    primary key (ID),
    foreign key (dept_name) references department);

create table takes (
    ID        varchar(5),
    course_id varchar(8),
    sec_id    varchar(8),
    semester  varchar(6),
    year      numeric(4,0),
    grade     varchar(2),
    primary key (ID, course_id, sec_id, semester, year),
    foreign key (ID) references student,
    foreign key (course_id, sec_id, semester, year) references section);
```
*(Chú ý: Bảng `takes` minh họa **khóa chính tổ hợp — composite primary key** gồm 5 thuộc tính và **khóa ngoại tổ hợp — composite foreign key** tham chiếu đến bảng `section`.)*

#### 5.4. Lược đồ cơ sở dữ liệu Đại học mẫu (*University Database Schema*) *(Slides 8–10, 14)*

Sơ đồ lược đồ cơ sở dữ liệu mẫu gồm **11 quan hệ** được dùng xuyên suốt toàn bộ ví dụ của Chương 5 (trích đoạn 3 bảng `student`, `department`, `instructor` ở Slides 8–9; sơ đồ đầy đủ ở **Slide 10** và lặp lại ở **Slide 14**):

| Quan hệ (`Relation`) | Khóa chính (`Primary Key`) | Các thuộc tính khác | Khóa ngoại (`Foreign Keys`) |
| :--- | :--- | :--- | :--- |
| `classroom` | `(building, room_number)` | `capacity` | — |
| `department` | `(dept_name)` | `building`, `budget` | — |
| `course` | `(course_id)` | `title`, `dept_name`, `credits` | `dept_name` → `department(dept_name)` |
| `instructor` | `(ID)` | `name`, `dept_name`, `salary` | `dept_name` → `department(dept_name)` |
| `section` | `(course_id, sec_id, semester, year)` | `building`, `room_number`, `time_slot_id` | `course_id` → `course(course_id)`; `(building, room_number)` → `classroom(building, room_number)`; `time_slot_id` → `time_slot(time_slot_id)` |
| `teaches` | `(ID, course_id, sec_id, semester, year)` | — | `ID` → `instructor(ID)`; `(course_id, sec_id, semester, year)` → `section(course_id, sec_id, semester, year)` |
| `student` | `(ID)` | `name`, `dept_name`, `tot_cred` | `dept_name` → `department(dept_name)` |
| `takes` | `(ID, course_id, sec_id, semester, year)` | `grade` | `ID` → `student(ID)`; `(course_id, sec_id, semester, year)` → `section(course_id, sec_id, semester, year)` |
| `advisor` | `(s_id)` | `i_id` | `s_id` → `student(ID)`; `i_id` → `instructor(ID)` |
| `time_slot` | `(time_slot_id, day, start_time)` | `end_time` | — |
| `prereq` | `(course_id, prereq_id)` | — | `course_id` → `course(course_id)`; `prereq_id` → `course(course_id)` |

```mermaid
flowchart LR
    takes -->|"ID"| student
    takes -->|"course_id, sec_id, semester, year"| section
    teaches -->|"ID"| instructor
    teaches -->|"course_id, sec_id, semester, year"| section
    section -->|"course_id"| course
    section -->|"building, room_number"| classroom
    section -->|"time_slot_id"| time_slot
    prereq -->|"course_id, prereq_id"| course
    course -->|"dept_name"| department
    student -->|"dept_name"| department
    instructor -->|"dept_name"| department
    advisor -->|"s_id"| student
    advisor -->|"i_id"| instructor
```

---

### 6. Thay đổi dữ liệu trong cơ sở dữ liệu (`Modification of the Database`) *(Slides 12–19)*

Ba nhóm thao tác thay đổi dữ liệu trong quan hệ *(Slide 12)*:
1. **Xóa bộ (`Deletion`)**: Xóa các bộ (*tuples*) khỏi một quan hệ cho trước.
2. **Chèn bộ (`Insertion`)**: Chèn các bộ mới vào một quan hệ cho trước.
3. **Cập nhật giá trị (`Updating`)**: Cập nhật giá trị trong một số bộ của một quan hệ cho trước.

#### 6.1. Phép xóa (`Deletion`) *(Slides 13, 15)*

- **Xóa tất cả giảng viên** *(Slide 13)*:
  ```sql
  delete from instructor
  ```
- **Xóa tất cả giảng viên thuộc khoa Finance** *(Slide 13)*:
  ```sql
  delete from instructor
  where dept_name = 'Finance';
  ```
- **Xóa tất cả giảng viên thuộc các khoa đặt tại tòa nhà `'Watson'`** *(dùng truy vấn con `in`, Slide 13)*:
  ```sql
  delete from instructor
  where dept_name in (select dept_name
                      from department
                      where building = 'Watson');
  ```
- **Xóa tất cả giảng viên có lương thấp hơn lương trung bình của toàn bộ giảng viên** *(Slide 15)*:
  ```sql
  delete from instructor
  where salary < (select avg (salary)
                  from instructor);
  ```
  - **Cơ chế xử lý trong SQL (`Solution used in SQL`)** *(Slide 15)*:
    1. **Bước 1**: Tính `avg(salary)` trước và xác định toàn bộ tập các bộ cần xóa.
    2. **Bước 2**: Xóa tất cả các bộ đã tìm được ở bước 1 (**không** tính lại `avg` và **không** kiểm tra lại điều kiện sau mỗi bộ bị xóa).

#### 6.2. Phép chèn (`Insertion`) *(Slides 16–17)*

- **Chèn một bộ mới vào bảng `course`** *(Slide 16)*:
  ```sql
  insert into course
      values ('CS-437', 'Database Systems', 'Comp. Sci.', 4);
  ```
- **Hoặc tương đương bằng cách chỉ rõ tên các cột** *(Slide 16)*:
  ```sql
  insert into course (course_id, title, dept_name, credits)
      values ('CS-437', 'Database Systems', 'Comp. Sci.', 4);
  ```
- **Chèn một bộ mới vào `student` với giá trị `tot_cred` là `null`** *(Slide 16)*:
  ```sql
  insert into student
      values ('3003', 'Green', 'Finance', null);
  ```
- **Chèn từ kết quả của truy vấn `select`** *(Slide 17)*: Chuyển mỗi sinh viên khoa `'Music'` đã tích lũy hơn 144 tín chỉ thành giảng viên khoa `'Music'` với mức lương \$18,000:
  ```sql
  insert into instructor
      select ID, name, dept_name, 18000
      from student
      where dept_name = 'Music' and total_cred > 144;
  ```
  *(Lưu ý: Slide 17 viết tên cột `total_cred`, trong lược đồ bảng `student` ở Slide 10–11 cột này có tên `tot_cred`.)*
- **Ngữ nghĩa thực thi quan trọng** *(Slide 17)*:
  - Câu lệnh `select ... from ... where ...` được **đánh giá hoàn tất toàn bộ** trước khi bất kỳ dòng kết quả nào được chèn vào quan hệ đích.
  - Nếu không làm vậy, những câu lệnh như:
    ```sql
    insert into table1 select * from table1
    ```
    sẽ gây ra vấn đề (vòng lặp vô hạn do đọc lại chính các bộ vừa chèn).

#### 6.3. Phép cập nhật (`Updates`) *(Slides 18–19)*

- **Tăng 5% lương cho tất cả giảng viên** *(Slide 18)*:
  ```sql
  update instructor
      set salary = salary * 1.05
  ```
- **Tăng 5% lương cho những giảng viên có lương dưới 70,000** *(Slide 18)*:
  ```sql
  update instructor
      set salary = salary * 1.05
      where salary < 70000;
  ```
- **Tăng 5% lương cho những giảng viên có lương thấp hơn mức trung bình** *(Slide 18)*:
  ```sql
  update instructor
      set salary = salary * 1.05
      where salary < (select avg (salary) from instructor);
  ```
- **Cập nhật theo nhiều mức điều kiện — Thứ tự thực hiện rất quan trọng** *(Slide 19)*:
  Yêu cầu: Tăng 3% lương cho giảng viên có lương trên \$100,000 và tăng 5% cho tất cả các giảng viên còn lại:
  ```sql
  update instructor
      set salary = salary * 1.03
      where salary > 100000;
  update instructor
      set salary = salary * 1.05
      where salary <= 100000;
  ```
  - **Thứ tự (`order`) là cực kỳ quan trọng**: Nếu chạy câu lệnh `<= 100000` trước, một giảng viên có lương gần \$100,000 (ví dụ \$96,000) sau khi tăng 5% sẽ vượt \$100,000 và lại bị tăng thêm 3% ở câu lệnh sau.
  - Slide 19 lưu ý có thể viết tốt hơn bằng câu lệnh **`case`** *(slide ghi chú "next slide" nhưng bộ slide chuyển trực tiếp sang cấu trúc truy vấn cơ bản ở Slide 20)*.

---

### 7. Cấu trúc truy vấn cơ bản (`Basic Query Structure`) *(Slides 20–30)*

#### 7.1. Dạng tổng quát *(Slide 20)*

Một câu truy vấn SQL điển hình có dạng:

```sql
select A1, A2, ..., An
from r1, r2, ..., rm
where P
```

- $A_i$: đại diện cho một **thuộc tính** (*attribute*).
- $r_i$ *(Slide 20 ký hiệu ở mục giải thích là $R_i$)*: đại diện cho một **quan hệ** (*relation*).
- $P$: là một **vị từ điều kiện** (*predicate*).
- **Kết quả của một câu truy vấn SQL luôn là một quan hệ (*relation*)**.

#### 7.2. Mệnh đề `select` (`The select Clause`) *(Slides 21–24)*

- **Chức năng** *(Slide 21)*: Liệt kê các thuộc tính mong muốn xuất hiện trong kết quả truy vấn.
  - Tương ứng với **phép chiếu (`projection` — $\pi$)** trong đại số quan hệ (*relational algebra*).
- **Ví dụ** *(Slide 21)*: Tìm tên tất cả giảng viên:
  ```sql
  select name
  from instructor
  ```
- **Quy ước chữ hoa / chữ thường** *(Slide 21)*:
  - Tên trong SQL **không phân biệt hoa thường (`case insensitive`)**: `Name` ≡ `NAME` ≡ `name`.
  - Một số người dùng viết chữ in hoa cho các từ khóa SQL thay cho chữ in đậm trong slide.
- **Xử lý trùng lặp (`Duplicates`: `distinct` và `all`)** *(Slide 22)*:
  - SQL **cho phép các dòng trùng lặp** cả trong quan hệ lẫn trong kết quả truy vấn.
    ```sql
    select dept_name
    from instructor
    ```
    *Kết quả minh họa trên Slide 22 (12 dòng, còn trùng lặp)*: `Comp. Sci.`, `Finance`, `Music`, `Physics`, `History`, `Physics`, `Comp. Sci.`, `History`, `Finance`, `Biology`, `Comp. Sci.`, `Elec. Eng.`.
  - Dùng từ khóa **`distinct`** ngay sau `select` để **loại bỏ trùng lặp**:
    ```sql
    select distinct dept_name
    from instructor
    ```
  - Dùng từ khóa **`all`** để **chỉ định tường minh không loại bỏ trùng lặp**:
    ```sql
    select all dept_name
    from instructor
    ```
- **Dấu sao (`*`) và Hằng số (`Literal`)** *(Slide 23)*:
  - Dấu `*` biểu thị "tất cả các thuộc tính" (*all attributes*):
    ```sql
    select *
    from instructor
    ```
  - Thuộc tính có thể là một **hằng số (`literal`) không cần mệnh đề `from`**:
    ```sql
    select '437'
    ```
    → Trả về bảng gồm **1 cột và 1 dòng** mang giá trị `"437"`. Có thể đặt tên cột bằng `as`:
    ```sql
    select '437' as FOO
    ```
  - Thuộc tính là một **hằng số có mệnh đề `from`**:
    ```sql
    select 'A'
    from instructor
    ```
    → Trả về bảng gồm **1 cột và $N$ dòng** ($N$ là số bộ của bảng `instructor`), mỗi dòng mang giá trị `"A"`.
- **Biểu thức số học (`Arithmetic Expressions`) và Đặt lại tên cột** *(Slide 24)*:
  - Mệnh đề `select` có thể chứa biểu thức số học gồm `+`, `-`, `*`, `/` trên hằng số hoặc thuộc tính của bộ:
    ```sql
    select ID, name, salary/12
    from instructor
    ```
  - Đổi tên cột kết quả bằng mệnh đề `as`:
    ```sql
    select ID, name, salary/12 as monthly_salary
    ```

#### 7.3. Mệnh đề `where` (`The where Clause`) *(Slide 25)*

- **Chức năng**: Chỉ định các điều kiện mà kết quả phải thỏa mãn.
  - Tương ứng với **vị từ chọn (`selection predicate` — $\sigma$)** trong đại số quan hệ.
- **Ví dụ 1**: Tìm giảng viên khoa `'Comp. Sci.'`:
  ```sql
  select name
  from instructor
  where dept_name = 'Comp. Sci.'
  ```
- **Toán tử logic (`logical connectives`)**: `and`, `or`, `not`.
- **Toán tử so sánh (`comparison operators`)**: `<`, `<=`, `>`, `>=`, `=`, `<>` (khác).
- Phép so sánh có thể áp dụng trên kết quả của các biểu thức số học.
- **Ví dụ 2**: Tìm giảng viên khoa `'Comp. Sci.'` có lương `> 70000`:
  ```sql
  select name
  from instructor
  where dept_name = 'Comp. Sci.' and salary > 70000
  ```
  *Kết quả minh họa trên Slide 25*:

  | `name` |
  | :--- |
  | Katz |
  | Brandt |

#### 7.4. Mệnh đề `from` (`The from Clause`) và Kết nối nhiều bảng *(Slides 26–27)*

- **Chức năng** *(Slide 26)*: Liệt kê các quan hệ tham gia vào truy vấn.
  - Tương ứng với **tích Descartes (`Cartesian product` — $\times$)** trong đại số quan hệ.
- **Ví dụ tích Descartes `instructor` $\times$ `teaches`** *(Slide 26)*:
  ```sql
  select *
  from instructor, teaches
  ```
  - Sinh ra mọi cặp có thể giữa một bộ của `instructor` và một bộ của `teaches`, kèm toàn bộ thuộc tính của cả hai bảng.
  - Với các thuộc tính trùng tên (ví dụ `ID`), tên thuộc tính trong bảng kết quả được phân biệt bằng tên quan hệ đi trước (ví dụ `instructor.ID`).
  - Bản thân tích Descartes ít hữu ích khi đứng một mình, nhưng rất hữu ích khi **kết hợp với điều kiện lọc ở mệnh đề `where`** (thực hiện kết nối bảng — *join*).
- **Ví dụ kết nối bảng (`instructor` và `teaches`)** *(Slide 27)*:
  1. Tìm tên tất cả giảng viên đã từng dạy ít nhất một môn học kèm `course_id`:
     ```sql
     select name, course_id
     from instructor, teaches
     where instructor.ID = teaches.ID
     ```
     *Bảng kết quả minh họa trên Slide 27 (15 dòng)*:

     | `name` | `course_id` |
     | :--- | :--- |
     | Srinivasan | CS-101 |
     | Srinivasan | CS-315 |
     | Srinivasan | CS-347 |
     | Wu | FIN-201 |
     | Mozart | MU-199 |
     | Einstein | PHY-101 |
     | El Said | HIS-351 |
     | Katz | CS-101 |
     | Katz | CS-319 |
     | Crick | BIO-101 |
     | Crick | BIO-301 |
     | Brandt | CS-190 |
     | Brandt | CS-190 |
     | Brandt | CS-319 |
     | Kim | EE-181 |

  2. Tìm tên các giảng viên thuộc khoa `'Art'` đã từng dạy môn học kèm `course_id`:
     ```sql
     select name, course_id
     from instructor, teaches
     where instructor.ID = teaches.ID
       and instructor.dept_name = 'Art'
     ```

#### 7.5. Phép đổi tên (`The Rename Operation`) và Tự kết nối (`Self-Join`) *(Slide 28)*

- Cú pháp dùng mệnh đề `as`:
  ```sql
  old-name as new-name
  ```
- `as` có thể xuất hiện ở cả hai mệnh đề **`select`** và **`from`**:
  ```sql
  select name, course_id
  from instructor as I, teaches as T
  where I.ID = T.ID
  ```
- **Ví dụ tự kết nối (`Self-Join`)**: Tìm tên tất cả giảng viên có lương cao hơn *ít nhất một* giảng viên nào đó thuộc khoa `'Comp. Sci.'`:
  ```sql
  select distinct T.name
  from instructor as T, instructor as S
  where T.salary > S.salary and S.dept_name = 'Comp. Sci.'
  ```
- **Từ khóa `as` là tùy chọn** (có thể lược bỏ): `instructor as T` ≡ `instructor T`.

#### 7.6. Sắp xếp kết quả hiển thị (`Ordering the Display of Tuples`) *(Slide 29)*

- Dùng mệnh đề **`order by`** để sắp xếp các bộ trong kết quả.
- Có thể chỉ định **`desc`** (giảm dần — *descending*) hoặc **`asc`** (tăng dần — *ascending*) cho từng thuộc tính; **mặc định là tăng dần (`asc`)**.
- **Ví dụ sắp xếp giảm dần theo tên**:
  ```sql
  select dept_name, name
  from instructor
  order by name desc
  ```
- **Sắp xếp theo nhiều thuộc tính** (ưu tiên theo `dept_name`, nếu trùng thì sắp theo `name`):
  ```sql
  select dept_name, name
  from instructor
  order by dept_name, name
  ```

#### 7.7. Một số vị từ mở rộng trong mệnh đề `where` (`Where Clause Predicates`) *(Slide 30)*

1. **Toán tử so sánh khoảng `between`**: Bao gồm cả hai đầu mút ($\ge$ và $\le$).
   - Ví dụ: Tìm tên tất cả giảng viên có lương từ \$90,000 đến \$100,000 ($\ge \$90,000$ và $\le \$100,000$):
     ```sql
     select name
     from instructor
     where salary between 90000 and 100000
     ```
     Tương đương với:
     ```sql
     select name
     from instructor
     where salary <= 100000 and salary >= 90000
     ```
2. **So sánh bộ (`Tuple comparison`)**: So sánh đồng thời nhiều thuộc tính dưới dạng bộ:
   ```sql
   select name, course_id
   from instructor, teaches
   where (instructor.ID, dept_name) = (teaches.ID, 'Biology');
   ```
   Tương đương với:
   ```sql
   select name, course_id
   from instructor, teaches
   where instructor.ID = teaches.ID and dept_name = 'Biology';
   ```
   *(Lưu ý: Slide 30 có lỗi chính tả thừa một dấu `)` ở cuối dòng `where` của câu tương đương thứ hai.)*

---

### 8. Hàm tổng hợp (`Aggregate Functions`), `group by` và `having` *(Slides 31–35)*

#### 8.1. Các hàm tổng hợp cơ bản *(Slide 31)*

Các hàm tổng hợp hoạt động trên một **đa tập (`multiset`)** các giá trị của một cột trong quan hệ và trả về **một giá trị duy nhất**:
- **`avg`**: Giá trị trung bình (*average value*).
- **`min`**: Giá trị nhỏ nhất (*minimum value*).
- **`max`**: Giá trị lớn nhất (*maximum value*).
- **`sum`**: Tổng các giá trị (*sum of values*).
- **`count`**: Số lượng giá trị (*number of values*).

#### 8.2. Ví dụ về hàm tổng hợp *(Slide 32)*

- Tìm lương trung bình của giảng viên khoa Khoa học Máy tính (`'Comp. Sci.'`):
  ```sql
  select avg (salary)
  from instructor
  where dept_name = 'Comp. Sci.';
  ```
- Tìm tổng số giảng viên (không tính trùng) giảng dạy ít nhất một khóa học trong học kỳ Spring 2018:
  ```sql
  select count (distinct ID)
  from teaches
  where semester = 'Spring' and year = 2018;
  ```
- Tìm tổng số bộ (số dòng) trong quan hệ `course`:
  ```sql
  select count (*)
  from course;
  ```

#### 8.3. Gom nhóm bằng `group by` *(Slides 33–34)*

- **Ví dụ** *(Slide 33)*: Tìm lương trung bình của giảng viên trong **từng khoa**:
  ```sql
  select dept_name, avg (salary) as avg_salary
  from instructor
  group by dept_name;
  ```

  *Minh họa dữ liệu đầu vào (`instructor` — 12 bộ) và đầu ra sau `group by` (7 khoa) trên Slide 33*:

  | Bảng `instructor` (`ID`, `name`, `dept_name`, `salary`) | Kết quả (`dept_name`, `avg_salary`) |
  | :--- | :--- |
  | `76766` · Crick · **Biology** · 72000 | **Biology** → `72000` |
  | `45565` · Katz · **Comp. Sci.** · 75000<br>`10101` · Srinivasan · **Comp. Sci.** · 65000<br>`83821` · Brandt · **Comp. Sci.** · 92000 | **Comp. Sci.** → `77333` |
  | `98345` · Kim · **Elec. Eng.** · 80000 | **Elec. Eng.** → `80000` |
  | `12121` · Wu · **Finance** · 90000<br>`76543` · Singh · **Finance** · 80000 | **Finance** → `85000` |
  | `32343` · El Said · **History** · 60000<br>`58583` · Califieri · **History** · 62000 | **History** → `61000` |
  | `15151` · Mozart · **Music** · 40000 | **Music** → `40000` |
  | `33456` · Gold · **Physics** · 87000<br>`22222` · Einstein · **Physics** · 95000 | **Physics** → `91000` |

- **Quy tắc bắt buộc khi dùng `group by`** *(Slide 34)*:
  - Mọi thuộc tính xuất hiện trong mệnh đề `select` **nằm ngoài các hàm tổng hợp** **bắt buộc phải xuất hiện trong danh sách `group by`**.
  - Ví dụ **truy vấn sai (lỗi)**:
    ```sql
    /* erroneous query */
    select dept_name, ID, avg (salary)
    from instructor
    group by dept_name;
    ```
    *(Sai vì `ID` xuất hiện ở `select` ngoài hàm tổng hợp nhưng không có trong `group by`.)*

#### 8.4. Mệnh đề `having` (`Having Clause`) *(Slide 35)*

- **Ví dụ**: Tìm tên và lương trung bình của tất cả các khoa có lương trung bình lớn hơn 42,000:
  ```sql
  select dept_name, avg (salary) as avg_salary
  from instructor
  group by dept_name
  having avg (salary) > 42000;
  ```
- **Phân biệt cốt lõi giữa `where` và `having`**:
  - Các vị từ trong mệnh đề **`where`** được áp dụng **TRƯỚC khi tạo nhóm** (*before forming groups*).
  - Các vị từ trong mệnh đề **`having`** được áp dụng **SAU khi tạo nhóm** (*after the formation of groups*).

---

### 9. Truy vấn lồng nhau (`Nested Subqueries`) *(Slides 36–41)*

#### 9.1. Khái niệm và 3 vị trí lồng truy vấn *(Slide 36)*

Một **truy vấn con (`subquery`)** là một biểu thức `select-from-where` được lồng bên trong một câu truy vấn khác. Trong cấu trúc `select A1, ..., An from r1, ..., rm where P`, việc lồng có thể thực hiện tại:
1. **Mệnh đề `from`**: Bất kỳ quan hệ $r_i$ nào cũng có thể được thay bằng một truy vấn con hợp lệ.
2. **Mệnh đề `where`**: Vị từ $P$ có thể thay bằng biểu thức dạng `B <operation> (subquery)` (với `B` là một thuộc tính, `<operation>` là toán tử như `in`, so sánh, hoặc kiểm tra `exists`).
3. **Mệnh đề `select`**: Thuộc tính $A_i$ có thể thay bằng một truy vấn con **trả về đúng một giá trị đơn** (*single value* — scalar subquery).

#### 9.2. Kiểm tra quan hệ rỗng: `exists` và `not exists` *(Slides 37–39)*

- **Định nghĩa** *(Slide 37)*: Cấu trúc `exists` trả về giá trị **`true`** nếu truy vấn con đối số là **khác rỗng (`nonempty`)**:
  - $\text{exists } r \iff r \neq \emptyset$
  - $\text{not exists } r \iff r = \emptyset$
- **Sử dụng `exists` và Truy vấn con tương quan (`Correlated Subquery`)** *(Slide 38)*:
  - Bài toán: Tìm tất cả các môn học được dạy ở **cả** học kỳ Fall 2017 **và** học kỳ Spring 2018:
    ```sql
    select course_id
    from section as S
    where semester = 'Fall' and year = 2017 and
          exists (select *
                  from section as T
                  where semester = 'Spring' and year = 2018
                    and S.course_id = T.course_id);
    ```
  - **Tên tương quan (`Correlation name`)**: Biến `S` ở truy vấn ngoài (*outer query*).
  - **Truy vấn con tương quan (`Correlated subquery`)**: Truy vấn bên trong (*inner query*) có tham chiếu tới biến tương quan `S` của truy vấn ngoài.
- **Sử dụng `not exists` kết hợp `except` (Phép chia quan hệ / kiểm tra tập con)** *(Slide 39)*:
  - Bài toán: Tìm tất cả sinh viên đã học **tất cả** các môn học do khoa `'Biology'` mở:
    ```sql
    select distinct S.ID, S.name
    from student as S
    where not exists ( (select course_id
                        from course
                        where dept_name = 'Biology')
                       except
                       (select T.course_id
                        from takes as T
                        where S.ID = T.ID));
    ```
  - **Giải thích logic**:
    - Truy vấn con thứ nhất ($X$): Liệt kê tất cả môn học thuộc khoa Biology.
    - Truy vấn con thứ hai ($Y$): Liệt kê tất cả môn học mà sinh viên `S` cụ thể đã đăng ký học.
    - Sử dụng tính chất tập hợp:
      $$X - Y = \emptyset \iff X \subseteq Y$$
      Nếu hiệu tập hợp `X except Y` rỗng (`not exists`), nghĩa là không tồn tại môn Biology nào mà sinh viên `S` chưa học.
  - **Lưu ý quan trọng**: **Không thể** viết câu truy vấn này bằng toán tử `= all` và các biến thể của nó *(Slide 39)*.

#### 9.3. Truy vấn con trong mệnh đề `from` (`Subqueries in the From Clause`) *(Slide 40)*

- SQL cho phép dùng biểu thức truy vấn con như một bảng dẫn xuất trong mệnh đề `from`.
- **Ví dụ**: Tìm lương giảng viên trung bình của các khoa có mức lương trung bình lớn hơn \$42,000 (**không cần dùng `having`**):
  ```sql
  select dept_name, avg_salary
  from ( select dept_name, avg (salary) as avg_salary
         from instructor
         group by dept_name)
  where avg_salary > 42000;
  ```
- **Cách viết tương đương (đặt tên cho bảng dẫn xuất và danh sách cột bằng `as`)**:
  ```sql
  select dept_name, avg_salary
  from ( select dept_name, avg (salary)
         from instructor
         group by dept_name)
       as dept_avg (dept_name, avg_salary)
  where avg_salary > 42000;
  ```

#### 9.4. Truy vấn con vô hướng (`Scalar Subquery`) *(Slide 41)*

- **Định nghĩa**: Truy vấn con được đặt ở nơi kỳ vọng **một giá trị đơn duy nhất** (*where a single value is expected*, ví dụ ngay trong mệnh đề `select`).
- **Ví dụ**: Liệt kê **tất cả** các khoa kèm theo số lượng giảng viên của từng khoa (kể cả khoa có 0 giảng viên):
  ```sql
  select dept_name,
      ( select count(*)
        from instructor
        where department.dept_name = instructor.dept_name)
      as num_instructors
  from department;
  ```
- **Cảnh báo lỗi thời gian chạy (`Runtime error`)**: Nếu truy vấn con vô hướng trả về **nhiều hơn một bộ kết quả** (*more than one result tuple*), hệ thống sẽ báo lỗi khi thực thi (*runtime error*).

---

## Phần II: Kiến thức mở rộng (Beyond basics) — NoSQL *(Slides 42–46)*

### 10. Đặc trưng của hệ thống NoSQL *(Slide 43)*

#### 10.1. Đặc trưng liên quan đến cơ sở dữ liệu phân tán và hệ thống phân tán (`Distributed Databases & Systems`)
1. **Tính sẵn sàng cao (`High availability`)**: Hệ thống NoSQL chú trọng tính sẵn sàng cao, do đó **sao chép dữ liệu (`replication`)** là cơ chế vốn có trong nhiều hệ thống NoSQL.
2. **Khả năng mở rộng (`Scalability`)**: Đặc trưng thiết yếu vì nhiều ứng dụng dùng NoSQL có khối lượng dữ liệu tăng trưởng liên tục (*keeps growing in volume*).
3. **Hiệu năng cao (`High performance`)**: Là một yêu cầu bắt buộc đối với các hệ thống NoSQL.

#### 10.2. Đặc trưng liên quan đến mô hình dữ liệu và ngôn ngữ truy vấn (`Data Models & Query Languages`)
1. **Không yêu cầu lược đồ cứng (`Not Requiring a Schema`)**: Cho phép lưu trữ dữ liệu bán cấu trúc (*semi-structured*), tự mô tả (*self-describing data*).
2. **Ngôn ngữ truy vấn kém mạnh mẽ hơn SQL (`Less Powerful Query Languages`)**: Thường chỉ cung cấp một tập các hàm và thao tác cơ bản **CRUD** (*Create, Read, Update, Delete*).
3. **Quản lý phiên bản (`Versioning`)**: Một số hệ thống NoSQL hỗ trợ lưu trữ nhiều phiên bản của cùng một mục dữ liệu kèm theo dấu thời gian (*timestamps*) khi phiên bản đó được tạo.

---

### 11. Phân loại các hệ thống NoSQL *(Slides 44–45)*

Các hệ thống NoSQL được chia thành **4 nhóm chính (`four major categories`)** cùng một số nhóm bổ sung:

#### 11.1. Bốn nhóm chính
1. **NoSQL hướng tài liệu (`Document-based NOSQL systems`)** *(Slide 44)*: Lưu trữ dữ liệu dưới dạng các tài liệu (*documents*) sử dụng các định dạng phổ biến như **JSON**.
2. **NoSQL khóa–giá trị (`NOSQL key-value stores`)** *(Slide 44)*: Mô hình dữ liệu đơn giản, tập trung vào việc truy cập cực nhanh tới giá trị (*value*) gắn với khóa (*key*).
3. **NoSQL hướng cột / cột rộng (`Column-based or wide column NOSQL systems`)** *(Slide 44)*: Phân hoạch bảng theo cột thành các **họ cột (`column families`)**, trong đó mỗi `column family` được lưu trong các tệp riêng biệt.
4. **NoSQL hướng đồ thị (`Graph-based NOSQL systems`)** *(Slide 45)*: Dữ liệu được biểu diễn dưới dạng đồ thị (*graphs*); các nút liên quan (*related nodes*) được tìm thấy bằng cách duyệt qua các cạnh (*edges*) sử dụng **biểu thức đường đi (`path expressions`)**.

#### 11.2. Các nhóm bổ sung *(Slide 45)*
- **NoSQL lai (`Hybrid NOSQL systems`)**: Kết hợp đặc trưng của hai hoặc nhiều hơn trong 4 nhóm chính nêu trên.
- **Cơ sở dữ liệu hướng đối tượng (`Object databases / OO databases`)**: Lưu trữ bền vững các đối tượng (*persistent objects*) trong bộ nhớ thứ cấp (*secondary storage*) và cho phép chia sẻ chúng giữa nhiều chương trình và ứng dụng.
- **Cơ sở dữ liệu XML (`XML databases`)**: Chuyên lưu trữ dữ liệu bán cấu trúc (*semistructured data*) định dạng XML.

---

### 12. Các ví dụ hệ thống NoSQL tiêu biểu *(Slide 46)*

| Hệ thống | Nhà phát triển / Ghi chú | Nhóm phân loại |
| :--- | :--- | :--- |
| **BigTable** | Hệ thống NoSQL độc quyền của Google (*Google's proprietary NOSQL system*) | Column-based / Wide column store |
| **DynamoDB** | Amazon | Key-value data store |
| **Cassandra** | Facebook | Hybrid: kết hợp **Key-value store** và **Column-based** |
| **MongoDB** & **CouchDB** | — | Document stores (hướng tài liệu) |
| **Neo4J** & **GraphBase** | — | Graph-based NOSQL systems (hướng đồ thị) |
| **OrientDB** | Kết hợp nhiều khái niệm (*combines several concepts*) | Hybrid NOSQL |
| **Object / Native XML DBMS** | Cơ sở dữ liệu phân loại theo mô hình đối tượng hoặc mô hình XML gốc | Object databases / XML databases |

---

## Kiến thức trọng tâm cần nhớ (Chương 5)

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
