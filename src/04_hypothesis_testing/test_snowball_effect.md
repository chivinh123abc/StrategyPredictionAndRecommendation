# Kiểm định Snowball — cập nhật 27/11/2026

Module `test_snowball_effect.py` vận dụng khái niệm kiểm định Chương 1 (MH-03), dùng Welch t-test hai phía, Z-test hai tỷ lệ và Levene. Đây là nghiên cứu quan sát, không phải A/B ngẫu nhiên.

Đầu vào giữ nguyên DB chính: 3.000 trận Pro và 1.009 trận Rank cũ. Kho Rank đối đầu 2.029 trận là nguồn giải thích riêng; không tự gộp vào kiểm định hoặc model hiện tại. Pro dùng các trận có đủ hai phía và số đo phút 10; mỗi cohort chọn đội đang dẫn từ ngưỡng vàng bất kể màu phe. Rank cũng chuyển kết quả về đội đang dẫn, một quan sát mỗi trận.

Ở ngưỡng +2.000g, output đã chạy: Pro n=238, WR=84.03%, thời lượng 29.67 phút; Rank n=394, WR=86.04%, thời lượng 24.46 phút. Z=-0.6901, p=0.490138: chưa đủ bằng chứng khác biệt tỷ lệ thắng, không chứng minh tương đương. Welch t=11.4512, p=1.105565e-27: thời lượng Pro dài hơn trong mẫu 5.21 phút. Levene=57.3747, p=1.289441e-13: phương sai thời lượng khác nhau; std Pro=4.61, Rank=6.80 phút. Không dùng độ lệch chuẩn để đo kỷ luật thi đấu.

Hàm kết luận tự theo chiều dữ liệu. Không gán khác biệt cho đầu hàng, kỹ năng phòng thủ hoặc môi trường thi đấu khi chưa kiểm soát các yếu tố đó. P lớn không có nghĩa khác biệt do ngẫu nhiên hoặc hai môi trường bằng nhau. Khoảng 84–86% thắng cũng không phải bảo đảm chiến thắng.

Nhóm rỗng hoặc dưới hai mẫu trả `insufficient_samples`; phương sai suy biến trả `degenerate_data`. Z-test chỉ xuất p khi mỗi số thắng/thua kỳ vọng dưới pooled proportion đạt ít nhất 5; đây là guard xấp xỉ làm việc bảo thủ, không phải ngưỡng tối ưu. Không tự thay bằng một phép thử khác khi thiếu điều kiện.

Output: `data/processed/hypothesis_test_2_snowball.csv` chứa bốn tầng vàng và trạng thái; `hypothesis_test_2_snowball_tests.csv` chứa ba phép thử ở ngưỡng CLI. Trường p/stat/reject để trống khi không áp dụng được. Phân tầng là khám phá chưa hiệu chỉnh đa kiểm định; đội/người chơi lặp và patch confounding còn tồn tại.

```powershell
.\.venv\Scripts\python.exe src/04_hypothesis_testing/test_snowball_effect.py
.\.venv\Scripts\python.exe src/04_hypothesis_testing/test_snowball_effect.py --lead 1000000 --no-export
```

Nguồn kỹ thuật: [SciPy Welch](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.ttest_ind.html), [SciPy Levene](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.levene.html), [Z-test tỷ lệ](https://www.statsmodels.org/stable/generated/statsmodels.stats.proportion.proportions_ztest.html). Minh chứng sau sửa ở `reports/current_data_20261127/`; không retrain model để sửa kiểm định.
