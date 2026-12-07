# Workspace Rank trên UI — 27/11/2026

Theo yêu cầu người dùng, đã thêm **Rank · Đối đầu** bên cạnh **Đấu giải · Draft**. Workspace Rank dùng snapshot 2.029 trận hiện có; không gọi Riot, không retrain hoặc thay điểm Pro.

## Chức năng đã có

- Tổng quan tướng theo role từ observations gốc, gộp những đối thủ thực gặp. Không lấy trung bình các winrate kèo có cỡ mẫu khác nhau.
- Chọn đối thủ để xem các lựa chọn cùng role; chọn thêm tướng của bạn để tra kèo cụ thể. Các hàng giữ góc nhìn tướng cột trái.
- Lọc role, máy chủ, patch, queue, ngưỡng bậc và số trận. Chỉ có các nhóm thực trong snapshot, không tạo dữ liệu Diamond/Challenger giả.
- Sắp giảm dần theo số trận, winrate cả trận hoặc GD15. GD15 cần đủ số đo theo ngưỡng chọn. Ties theo n và tên; không có composite score mới.
- Chi tiết n/WR/Wilson CI95 và mean/CI/số đo của vàng, XP, CS phút10/15. Thiếu số đo hoặc không tính được CI giữ dấu “—”. Chọn min_games=1 vẫn cảnh báo n<5.
- Xuất CSV/JSON của bảng đang hiển thị, tối đa 30 hàng mặc định. JSON có filters, scope, eligible/returned rows, snapshot/source hashes; không có PUUID.
- Chuyển về Pro khôi phục các lượt draft đã lưu. Chế độ Rank có trạng thái nạp/lỗi/thử lại/thiếu snapshot/không có hàng đạt điều kiện; request cũ bị hủy khi đổi bộ lọc và không xuất bảng cũ lúc nạp/lỗi.

## Minh chứng giao diện

![Rank desktop](browser/rank-desktop.png)

[Ảnh mobile 390px](browser/rank-mobile.png), [JSON xuất từ UI](browser/rank-export.json), [CSV xuất từ UI](browser/rank-export.csv).

Ảnh desktop dùng filter KR/top/gặp Jayce. Các số lấy từ snapshot thực; ví dụ Olaf có 21 trận trong bộ lọc này, không phải tỷ lệ thắng được dự đoán hoặc trường hợp gán riêng trong code.

## Kiểm chứng thực tế

- **205/205 unit tests PASS**, 181,661 giây; gồm 9 test mới cho hướng kèo, gộp tổng quan, bộ lọc, missing, ngưỡng mẫu, sorting/limit, privacy, guard và input validation. [Log Python](python_tests.log).
- **TypeScript/Vite build PASS**. [Build log](build.log).
- **9 kịch bản Edge đã được kiểm chứng:** 5 luồng Pro cũ và 4 luồng Rank. Lượt đầu 8 pass/1 fail; test mobile sai giả định rằng tổng trận của một tướng phải dưới 5. Đã sửa test để tìm một *cặp đối đầu* thực có n<5 từ API; chạy lại mobile 1/1 PASS. Không thay số liệu/thuật toán để khớp test. [Lượt đầu](browser.log), [mobile sau sửa](browser_mobile.log).
- Browser kiểm tra đổi máy chủ/kèo, export JSON đúng filters/hash/source, CSV có n/CI, mobile không tràn ngang, empty/error/retry và giữ một lượt draft Pro sau khi chuyển mode.
- DB canonical, DB snapshot Rank và hai model giữ nguyên SHA-256 trước/sau kiểm chứng, xem [checks.json](checks.json). Snapshot vẫn có 2.029 trận và 20.290 observations.
- Đã xem trực tiếp ảnh desktop/mobile. Không chạy thêm model, collector hoặc tìm kiếm BO5. Không commit/push.

## Nơi triển khai và cách chạy

`src/07_recommender/rank_workspace.py` tái sử dụng `rank_matchup_tables.aggregate`; API `/api/rank/catalog` và `/api/rank/matchups` trong `src/api/app.py`. React ở `web/src/RankWorkspace.tsx`, thanh chuyển mode tại `App.tsx`. Config Rank đổi từ planned thành `descriptive_matchup_workspace`; full Rank draft chưa triển khai.

Chạy `start_ui.ps1` tại gốc dự án rồi chọn **Rank · Đối đầu**. Nếu API đang chạy bản cũ, cần khởi động lại. [Hướng dẫn đầy đủ](../../docs/UI_RANK.md).

## Giới hạn và báo cáo học phần

Đây là giao diện tra cứu và sắp thống kê, chưa chứng minh chọn chiến thuật tốt hơn hoặc tăng tỷ lệ thắng. WR là kết quả đội; role/gank/người chơi/patch có thể gây nhiễu. Snapshot một patch/cửa sổ ngắn, nhiều cặp ít mẫu. Hai hướng cùng kèo dùng chung trận, không được cộng thành mẫu độc lập. Ngưỡng bậc là snapshot gần trận, chưa xác minh rank lịch sử chính xác.

Không gộp Rank vào điểm Pro, không thêm model Rank hoặc triển khai full Rank draft/Fearless trong workspace này. Word 14 hình của đợt hoàn thiện trước vẫn giữ mốc đó; minh chứng UI mới nằm trong báo cáo và ảnh riêng này, chưa nhúng lại vào Word. Sổ kiến thức NV-25 là nơi mapping chức năng/method/output hiện hành.
