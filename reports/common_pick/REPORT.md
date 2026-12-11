# Dự báo các lượt pick phổ biến

## Phương pháp

Áp dụng cùng công thức cho mọi tướng và năm vai trò. Giữ cách tính hiện diện theo vai trò và thêm một thành phần có trọng số bằng thành phần meta. Thành phần mới là số lượt pick đúng vai trò chia cho tổng số lượt ở vai trò đó, dùng trọng số thời gian của bản chụp. Khi đã biết đồng đội cùng đường dưới, dùng tần suất ghép với đồng đội đó, làm trơn bằng tần suất đúng vai trò. Công thức là `(số ván ghép có trọng số + 10 × tần suất vai trò) / (số ván của đồng đội có trọng số + 10)`. Mức 10 dùng lại tham số làm trơn của dự án. Điểm hiển thị là điểm ưu tiên, còn số ván trên giao diện là số đếm thực.

Định nghĩa nhóm phổ biến **chỉ để đánh giá**: trước từng ván, lấy năm tướng được chọn nhiều nhất theo từng vai trò trong cửa sổ dữ liệu của engine; giữ cả các tướng bằng số lượt ở hạng năm. Xét chọn trên toàn bộ ứng viên hợp lệ. Khi phân tầng, lấy vai trò thực để gán nhãn đích sau dự báo. Phép phát lại khóa những tướng đã dùng ở các ván trước của loạt và dùng các ván đã kết thúc trước ván đang xét. Hai phương pháp cùng dùng roster, patch, đầu vào, thiết lập ưu tiên đội mình và tắt planner hai lượt. Đo trùng tướng thực ở Top 1/Top 5. Mục tiêu là dự đoán hành vi draft phổ biến; số lần xuất hiện không chứng minh sức mạnh trong một kèo cụ thể.

## Đối chứng và dữ liệu

Chạy từ thư mục gốc bằng Python trong .venv.

```powershell
.venv/Scripts/python.exe reports/rolling_worlds/evaluate.py --common-pick --league LCK --year 2026
.venv/Scripts/python.exe reports/rolling_worlds/evaluate.py --common-pick --league WLDS --year 2026
```

LCK dùng patch cuối có loạt hợp lệ trong kho. WLDS dùng tất cả patch được ghi nhận. Các bảng có độ phủ pool, Top 1, Top 5, macro Top 5, nhóm phổ biến, nhóm ít mẫu và phân tầng theo lượt, pha, vai trò, patch, ván trong loạt. [LCK](2026/LCK/results.json) · [WLDS](2026/results.json).

## Miss Fortune và Nautilus

CSV Oracle’s Elixir 2026 ghi nhận hai ván WLDS. Ngày 15/10, Karmine Corp thua Cloud9 dùng Ezreal – Karma ở ván 1. Ngày 26/10, Team Secret Whales thua LØS dùng Ashe – Seraphine ở ván 2. Toàn mùa ở LCK có 14 ván và 9 thắng; tất cả giải có 122 ván và 57 thắng. Danh sách đối chiếu ghép bot và sup cùng gameid và cùng side, loại ván dưới 600 giây và bỏ vai trò có bản ghi trùng không phân giải được. [Các ván với Nautilus, 2025–2026](nautilus_games.csv).

Trong file phiên T1 – Gen.G đã tái hiện, lượt 18 ván 3, phạm vi ALL có 31 ván Nautilus hỗ trợ gần đây. Ghép với Kai’Sa 7 ván/5 thắng, Miss Fortune 3 ván/0 thắng, Corki 2 ván/2 thắng. Điểm riêng mới lần lượt là 23,29; 15,68; 19,07. Khi xét lượt sau dự kiến, điểm hai lượt tương ứng 18,25 với Ornn; 15,60 với Renekton; 17,41 với Jax. Các số đếm ghép chỉ đóng góp một thành phần trong điểm tổng.

## Kết quả và quyết định

Trong 190 ván, 1.834 lượt pick được đánh giá. Nhóm phổ biến có 873 lượt: Top 1 tăng 296 lên 302, Top 5 tăng 627 lên 635 (71,82% lên 72,74%). Riêng LCK tăng 245 lên 246/333 ở Top 5, WLDS tăng 382 lên 389/540. Toàn bộ lượt có Top 1 tăng 457 lên 465, Top 5 tăng 971 lên 981 và macro Top 5 tăng 30,24% lên 30,40%. Pool có tướng đích ở 1.689/1.834 lượt. Với 119 lượt ít mẫu, Top 5 giữ 12 lượt, Top 1 giảm 5 xuống 4. Suy giảm theo vị trí có đường giữa Worlds (Top 5 giảm 121 xuống 117) và đường trên LCK (72 xuống 68). Đây là kiểm chứng hồi cứu trên hai giải từng dùng phát triển hệ thống.

Web bật common_pick cho phiên mới. Phiên đã lưu dùng đúng chính sách lúc tạo. Ban giữ Contextual. Đã tái hiện bằng API web với cấu hình mới, planner hai lượt bật, chỉ lọc vị trí bot.

## Phạm vi ALL

Khi báo một cặp hoặc thay đổi điểm, đối chiếu cả phạm vi ALL và giải đang xét. Trong dữ liệu CSV đầy đủ của năm 2026, 43 nhãn giải có ít nhất một ván ghép được Nautilus hỗ trợ với tướng đường dưới, tổng cộng 2.074 ván sau lọc. Kai’Sa xuất hiện 231 lần (108 thắng); Corki 168 lần (67 thắng); Miss Fortune 122 lần (57 thắng). Đây là thống kê nguyên mùa. Mốc thời gian trong một phiên dự báo quyết định những ván nào có thể đóng góp vào điểm.

Trong kho Pro sạch năm 2026 có sáu nhãn giải LCK, LPL, LCP, MSI, EWC và WLDS. Khi kiểm tra common_pick trên ALL, tạo trạng thái từng loạt trong từng giải, lấy tối đa ba ván từ mỗi nhóm giải và patch có lịch sử draft hợp lệ, dùng seed cố định. Mỗi lượt được chấm với dữ liệu ALL có thể quan sát trước ván. Top 5 là độ khớp hành vi draft trên mẫu phân tầng; kết quả gộp tính theo số lượt được đo trong mẫu. Chạy `.venv/Scripts/python.exe reports/rolling_worlds/evaluate.py --common-pick --league ALL --year 2026`. [Kết quả theo giải, patch, pha, vai trò và độ phủ](2026/ALL/results.json) · [Chi tiết từng lượt](2026/ALL/replay.csv).

Đếm trên chính bảng người chơi của kho Pro sạch cho toàn mùa 2026: trong 340 ván Nautilus hỗ trợ có bot cùng đội xác định được, Miss Fortune 39 ván/22 thắng, Corki 33/12 và Kai’Sa 30/16. Cửa sổ gần của phiên T1 – Gen.G chỉ có 31 ván Nautilus hỗ trợ với cặp tương ứng 3/0, 2/2 và 7/5. Tần suất của nhóm ba tướng thay đổi giữa toàn CSV, kho giải Pro và cửa sổ của phiên. Thành phần gần của hệ thống dùng kho Pro; dữ liệu CSV lịch sử có trọng số riêng.
ALL 2026: 129 ván lấy mẫu theo giải và patch, 1.229 lượt, 111 tướng đích, 1.139 lượt có tướng đích trong pool. Top 5 toàn mẫu tăng 675 lên 680; macro Top 5 tăng 37,23% lên 37,36%. Trong 612 lượt pick phổ biến, Top 1 tăng 183 lên 187 và Top 5 tăng 451 lên 459 (73,69% lên 75,00%). Theo giải, Top 5 nhóm phổ biến tăng 3 lượt EWC, 2 LCK, 1 LCP, 2 LPL; MSI và WLDS giữ nguyên trong mẫu. Nhóm ít mẫu giữ 8/75. Số đo này thuộc mẫu phân tầng sáu giải, không đại diện cho toàn bộ các giải trong CSV thô.
