# AP bot và cơ hội chọn đầu draft — 27/11/2026

## Kết luận và thay đổi

Bot là vị trí trong đội hình, không phải lớp xạ thủ hay loại sát thương. Engine đã dùng role quan sát để sinh ứng viên; trong toàn bộ corpus Pro có Mel 47, Ziggs 171, Cassiopeia 19 và Seraphine 9 lượt bot. Các số này không phải số mẫu tại mọi bộ lọc. UI trước đây ghi “Xạ thủ” và tự xếp theo role phổ biến nhất nên dễ làm người dùng hiểu sai hoặc đưa AP bot về mid. Đã đổi nhãn thành “Đường dưới”, bổ sung chỉ định vị trí khi chọn tay; API giữ role do người dùng chọn nếu hợp lệ. Rank cũng dùng nhãn vị trí này, không loại pháp sư khỏi bot.

Việc pháp sư được chọn bot không đồng nghĩa hệ thống đã đánh giá cân bằng sát thương AD/AP. Schema Pro chỉ có sát thương tổng, DPM và các chỉ số liên quan; chưa có tách sát thương vật lý/phép. Không suy tỷ lệ đó từ lớp tướng hoặc DPM tổng, không nhận điểm đội hình hiện tại là phép đo cân bằng sát thương đã kiểm chứng.

## Đối chiếu Gen.G–LYON

Trong `LOLTMNT02_488033` ngày 04/11/2026, dữ liệu có Gen.G Blue, ban Lucian, Ashe bot và Seraphine sup; LYON có Mel bot và Pyke sup. **Gen.G có firstPick=0, LYON firstPick=1.** Do đó ví dụ này cho thấy cần phân biệt màu phe với quyền chọn đầu. Xem [đối chiếu trận](https://chaincc.lol/free/games/LOLTMNT02_488033). Bộ dữ liệu còn có một ván Ashe–Seraphine ở series ngày 25/10 nhưng không có ban Lucian; không gộp hai ván thành một ví dụ.

Chưa đối chiếu từng thao tác bằng VOD, nên báo cáo không xác nhận “pick ngay Ashe–Seraphine” theo thứ tự thực tế chỉ từ các cột pick1..5. Cũng chưa có bằng chứng nhân quả rằng cặp này giúp nắm thế trận. Không gán Tier 1 thủ công hoặc sửa score cho tên cặp này.

Ở lịch draft hiện tại, bên chọn trước có một pick đầu rồi bên chọn sau có hai pick liên tiếp. Khi muốn lấy một cặp, phải xét số pick còn trong khối, các tướng đã ban/chọn/Fearless, role còn trống và lịch sử ghép cặp. Ban một tướng trong ví dụ không đủ chứng minh đó là quyết định tối ưu ở mọi trận.

## Phần giải thích mới

`src/07_recommender/draft_opportunities.py` cung cấp `opening_context` cho các lượt pick Phase 1: quyền chọn trước, F/S slot, số pick liên tiếp, số pick/ban của đối thủ trước khối kế tiếp, các tướng có presence lịch sử cao còn hợp lệ và tối đa ba cặp bot–sup còn khả dụng. Cặp cần n tối thiểu theo policy hiện có và effective lift >= 1; xếp theo số trận quan sát. Có một nửa cặp thì xét đúng role đã chọn. AP bot được xử lý bằng cùng điều kiện như các bot khác.

Presence không phải nhãn Tier 1. Tần suất và association của cặp không xác nhận cơ chế phối hợp, quyền chủ động đường hoặc tăng tỷ lệ thắng. Số pick liên tiếp chỉ cho biết có đủ lượt để hoàn tất cặp ngay hay phải chờ, không mô phỏng quyết định tương lai của đối thủ. Phần này **không đổi ranking, raw score hoặc pair reservation tier** của recommender.

Baseline trước sửa gồm 30 trạng thái mở đầu của sáu ván Gen.G–LYON, dùng lịch sử trận đã kết thúc trước khi series tương ứng bắt đầu. `before.json` được giữ nguyên; `after.json` phục vụ so sánh. Ví dụ ở S1 của ván 488033, top 5 baseline gồm Rumble/JarvanIV/Jayce/Ambessa/Seraphine; chưa tự lấy lại Ashe trong top 5. Chức năng mới không được trình bày như một bản sửa đã chứng minh chọn cặp tốt hơn. Muốn đổi ưu tiên chọn cặp cần đánh giá riêng trên nhiều trạng thái có cutoff, thay vì fit một ván minh họa.

## Tái lập và minh chứng

VERIFIED: 213 unittest PASS (170,644 giây); TypeScript/Vite build PASS; 12/12 kịch bản Edge PASS (3 AP bot/context, 5 Pro, 4 Rank, 2,5 phút). Cả 30 trạng thái giữ nguyên ranking/score, hash canonical DB/snapshot Rank/hai model không đổi. Đã kiểm tra ảnh AP bot và các liên kết nội bộ của tài liệu quản trị/report; không có link thiếu trong nhóm kiểm tra. Server test cổng 8367 đã dừng sau kiểm chứng.

```powershell
.venv\Scripts\python.exe reports/ap_bot_priority_20261127/verify.py
.venv\Scripts\python.exe -m uvicorn src.api.app:app --host 127.0.0.1 --port 8367
.venv\Scripts\python.exe reports/ap_bot_priority_20261127/verify.py --browser
```

Kết quả chính thức được ghi ở [checks.json](checks.json), `python_tests.log`, `build.log`, `browser.log`; ảnh tại `browser/`. Script so sánh đầy đủ các hàng ranking/score baseline và hash canonical DB, snapshot Rank, hai model. Không retrain hoặc sửa dữ liệu. `before.json` không được ghi đè khi tái lập.

API identity có thêm phiên bản context: phiên lưu từ bản cũ có thể bị từ chối do khác identity và cần tạo phiên mới. Không có thay đổi schema DB. Word của mốc trước chưa xuất lại; tài liệu và minh chứng đợt này được lưu riêng.
