# Akali bị ban ở lượt nào trong dữ liệu đấu giải/Worlds?

Ngày28/11/2026. Read-only query canonical tournament_matches, không thay điểm ban. Đếm theo **ban1..5 của mỗi đội**, không phải số thứ tự thao tác toàn cục.

## Phân bố lượt ban trong kho

| Scope | Số ván | Ban1 | Ban2 | Ban3 | Ban4 | Ban5 | Tổng ván ban Akali |
|---|---:|---:|---:|---:|---:|---:|---:|
| Toàn Pro, hai năm gộp |3.000|85|89|131|167|121|593|
| Worlds hai năm gộp |206|10|7|8|8|13|46|
| Worlds2025 |96|0|1|2|0|2|5|
| Worlds2026, gồm patch16.17 và16.20 |110|10|6|6|8|11|41|
| Worlds2026 riêng patch16.20 |98|8|5|3|8|11|35|

Ban1–3 thuộc pha đầu trước pick; ban4–5 thuộc pha sau với pick xen giữa. Riêng patch16.20:16/35ban ở pha đầu,19/35ở pha sau (54,29% số lần ban). Ban3 chỉ3/98ván trong scope, nhưng không được suy trực tiếp là ban3 sai; thứ tự1–3 cùng pha có thể thay đổi theo các ban đã xảy ra và đối tác bị loại.

Năm rất quan trọng: Worlds2025 trong kho chỉ5/96ván có ban Akali (5,21%), khác rõ Worlds2026 patch16.20 là35/98 (35,71%). Không gộp hai mùa để bác bỏ nhận định của user về một mùa cụ thể. Đây là số liệu trong kho, chưa xác nhận kho đầy đủ mọi ván của giải hoặc meta ngoài thời gian lưu.

## Gen.G/T1: ai ban và ban để chống ai?

Không được dùng việc Gen.G tự ban một tướng để suy trực tiếp giá trị T1 ban tướng đó chống Chovy.

| Worlds2026 trong kho | Số ván đội chơi | Số lần | Ban1 | Ban2 | Ban3 | Ban4 | Ban5 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Gen.G tự ban Akali |15|3|0|0|0|1|2|
| Đối thủ ban Akali khi gặp Gen.G |15|4|2|1|0|0|1|
| T1 tự ban Akali |13|3|0|2|0|0|1|
| Đối thủ ban Akali khi gặp T1 |13|2|0|0|0|1|1|

Gen.G tự ban3lần đều pha2:24/10gặp HLE ban5,04/11gặp LYON ban4,14/11gặp BLG ban5.

Nhưng đối thủ ban chống Gen.G có3/4lần ở pha1: LYON25/10ban2, LYON04/11hai ván ban1; IG07/11ban5. Vì vậy không thể kết luận Akali chỉ có tiền lệ đáng ban ở pha2 hoặc không được ban sớm chống Gen.G. Các mẫu theo đội rất nhỏ và phụ thuộc matchup/series.

## Liên hệ phiên user gửi

Trong phiên first_side=blue, lượt toàn cục5 là **ban3 của đội xanh**, không phải cột ban5 trong Pro. Cột ban5 Pro là lượt ban cuối của riêng đội, thuộc pha2. Trước đó chỉ nêu35ván ban trên patch chưa đủ để giải thích việc ưu tiên Akali ở đúng lượt toàn cục5.

Source v5 đang chấm pool loss bằng điểm recommender, trong đó draft_slot là **nhịp pick F1/S1** và self-cost lấy từ lịch lượt tới. Nó **chưa đưa phân bố lịch sử ban1..5 hoặc ban theo pha vào score**. Đây là khoảng trống phương pháp; hiện chưa có kiểm chứng ban3 tốt nhất. Tuy nhiên thêm slot/phase signal cũng cần baseline và xét pool còn hợp lệ, không nhân một tỷ lệ0từ mẫu đội nhỏ hoặc hardcode Akali.

Không thay thuật toán trong lần tra cứu này. Cần ưu tiên phân biệt pha và bối cảnh hơn là khẳng định ban3 ít thì tướng không nên ban ở ban3. Không suy nguyên nhân hoặc tối ưu chiến thuật chỉ từ tần suất.

## Minh chứng

[results.json](results.json) có tổng từng scope,46occurrences Worlds, team/opponent/side/date/patch/slot/phase và tách bans chống Gen.G/T1. [worlds_akali_bans.csv](worlds_akali_bans.csv) xuất toàn bộ46trường hợp, một dòng mỗi ban. [query.py](query.py) kiểm tra mỗi ván không có duplicate ban Akali, raw/clean occurrence tuples `(gameid,team,slot)` khớp và SHA256 DB giữ nguyên. Không cần chạy lại model/test sản phẩm vì không đổi source sản phẩm, DB/model hoặc config; không retrain/restartAPI/commit/push.

```powershell
.venv\Scripts\python.exe reports/akali_worlds_ban_slots_20261128/query.py
```

Giới hạn thứ tự: chưa xác minh VOD từng thao tác của Pro; không tự biến firstPick flag hoặc màu phe thành số lượt ban toàn cục của trận thật. Ngày/league/patch theo bản ghi DB. Ánh xạ lượt5→blue ban3 chỉ áp dụng lịch đã lưu của chính phiên user.
