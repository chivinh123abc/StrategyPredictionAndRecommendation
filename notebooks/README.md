> **Minh chứng Chương 6:** đã bổ sung content-based item/user profiles + cosine; đã kiểm chứng (16 tests, notebook 6 cell mã, CLI/engine PASS). Xem [hướng dẫn](../docs/CHUONG_6_CONTENT_BASED.md).

# Thư Mục Notebooks Thử Nghiệm

| Thứ tự | Notebook | Nội dung dùng để trình bày |
|---|---|---|
| 00 | [Chuẩn bị dữ liệu](00_chuan_bi_du_lieu.ipynb) | Khóa trùng và số dòng trước/sau từ SQLite, chọn mẫu Pro phút 10, chuẩn hóa snapshot Rank, ví dụ JSON lịch. |
| 01 | [Khám phá dữ liệu](01_kham_pha_du_lieu_EDA.ipynb) | Phân tích và trực quan hóa sau làm sạch. |
| 02 | [Hệ gợi ý](02_content_based_recommender.ipynb) | Hồ sơ tướng, tuyển thủ và độ tương đồng. |

Từ thư mục gốc, mở bằng `make notebook` và chọn kernel Python của `.venv`. Notebook 00 dùng SQL ở chế độ chỉ đọc. Các hàm xử lý thực tế được import từ `src/` để kết quả trình bày và ứng dụng dùng cùng quy tắc.

Nơi lưu trữ các tệp Jupyter Notebook (`.ipynb`) dùng để:
- Thử nghiệm nhanh các thuật toán và phân tích sơ bộ.
- Tạo báo cáo trực quan sinh động theo từng chương học phần.
