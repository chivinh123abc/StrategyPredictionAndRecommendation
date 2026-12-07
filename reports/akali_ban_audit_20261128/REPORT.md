# Vì sao Akali đứng đầu lượt ban5 — 28/11/2026

Phạm vi: đúng phiên user đã gửi, ALL/as_of28/11/2026, T1–Gen.G, ván2 trước lượt5 với10Fearless locks. Chỉ audit dữ liệu/công thức đang chạy v5, không đổi điểm để khớp nhận định hoặc sửa riêng Akali.

## Ban thực tế trong kho

| Scope | Số ván | Ván ban Akali | Tỷ lệ raw |
|---|---:|---:|---:|
| Cửa sổ ALL đang dùng,17/09–14/11/2026 |128|52|40,625%|
| Patch16.20 trong cửa sổ |98|35|35,714%|
|20ván cuối theo ngày trong kho,10–14/11 |20|11|55%|
|10ván cuối,12–14/11 |10|6|60%|
|Worlds trong cửa sổ ALL |110|41|37,273%|
|Toàn corpus Pro |3.000|593|19,767%|

Đếm một lần/gameid nếu Akali có ở bất kỳ ban1..5 của một trong hai đội, không đếm team rows thành hai ván. Set52gameid trên cleaned snapshot đã đối chiếu khớp **bảng SQLite gốc** bằng truy vấn read-only. Vì vậy nhận định “ban gần0” không khớp với dữ liệu đang cấp cho chính phiên ALL này. Điều đó không xác nhận dữ liệu kho phản ánh mọi giải hoặc meta live.

Ví dụ raw: `LOLTMNT02_487406`,14/11/2026, leagueWLDs, Gen.G ban Akali ở ban5. Các bản ghi LCP trong20ván cuối cũng góp vào thống kê ALL; không nhận last20 là20ván chỉ của Worlds/LCK. Trong cửa sổ ALL này không có ván LCK, nên tỷ lệ cho subset LCK là null, **không phải0%**. Nếu chọn snapshot LCK riêng, anchor/cửa sổ sẽ khác.

Nguồn dừng14/11/2026, trong khi requested_as_of28/11; staleness14ngày. Cửa sổ60ngày được neo vào ngày dữ liệu cuối của patch đích, không phải tự sinh thêm trận tới ngày user chọn. Không dùng những số trên để khẳng định meta sau14/11.

## Điểm ban không phải tần suất bị ban

Meta có time decay: Akali ban_rate≈41,785%, presence(pick hoặc ban)≈54,459%. Recommender dùng presence cùng slot/historical/mastery/content để tạo điểm chọn theo từng đội. BanPlanner đo mất utility top3pool của địch trừ chi phí tự cấm; không lấy phần trăm ban làm score trực tiếp.

Trạng thái này không có pick hiện tại, pair loss của Akali bằng0. Pool mid địch Chovy: trước `[Akali,Galio,Locke]`, sau banAkali `[Galio,Locke,Viktor]`. Pool mid mình Faker: trước `[Akali,Locke,Galio]`, sau `[Locke,Galio,Viktor]`. Cassiopeia/Syndra đã khóa Fearless, Orianna đã ban, nên đây là pool thay thế cụ thể của lượt5.

| Thành phần, theo đơn vị điểm UI (=raw×100) | Giá trị |
|---|---:|
| Mất utility địch /5 |0,509522|
| Chi phí tự cấm /5 |0,391023|
| Ưu tiên ban ròng |**0,118499**|
| Galio cùng lượt |0,110815|

Akali nhỉnh hơn Galio khoảng0,007684điểm, không phải một chênh lệch lớn hay xác suất thắng cao.

Do các pool thay cùng endpoint bằng Viktor, các hạng tử meta/historical chung triệt tiêu trong **chênh lệch ròng ở đúng trạng thái này**. Audit khai triển công thức hiện tại và xác minh tổng bằng rawban score:

| Tín hiệu đóng góp ròng, đơn vị điểm UI | Giá trị |
|---|---:|
| Mastery: tần suất dùng trong hồ sơ Chovy/Faker |+0,073343|
| Draft slot: nhịp chọn quan sát S1/F1 |+0,046261|
| Content: cosine hồ sơ |−0,001105|
| Meta presence |0|
| Historical result |0|
| Tổng |**0,118499**|

Đây là nguyên nhân trực tiếp Akali top1 ở lượt này: **chênh lệch bể tướng/người chơi và slot trong heuristic**, không phải model chứng minh đây là ban tối ưu hoặc chỉ vì banrate cao. Mastery ở đây là tần suất lịch sử, không phải điểm kỹ năng được đo độc lập. Dù banrate không thấp trong kho, các tín hiệu này chưa đủ để nhận “ban đúng chiến thuật”. Không suy hiệu ứng nhân quả hoặc tỷ lệ thắng từ score.

## Minh chứng và tái lập

[results.json](results.json) lưu scope/counts/caseIDs, cross-check raw, các thành phần pick/ban, top5 và SHA256. [last20_bans.csv](last20_bans.csv) chứa hai team rows cho20ván cuối, có toàn bộ ban slots. [audit.py](audit.py) tái lập; assertions kiểm tra raw/clean case IDs, tổng đóng góp thành phần bằng ban score và hash DB/snapshot/hai model giữ nguyên.

```powershell
.venv\Scripts\python.exe reports/akali_ban_audit_20261128/audit.py
```

Không thay phương pháp/chức năng/công thức sản phẩm, không hạ điểm riêng Akali, không retrain/restartAPI/commit/push. Bổ sung minh chứng cho MR-25, dùng thao tác đọc/lọc/đếm MH-10..11. Không chạy lại toàn bộ232test vì source sản phẩm không đổi; kiểm tra phù hợp là query/count/raw cross-check/arithmetic/hash/link. Word chưa xuất lại.
