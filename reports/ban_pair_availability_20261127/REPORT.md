# Ban khi đối tác đã mất khả dụng — 27/11/2026

**Lịch sử v3:** đã được thay bởi [v4 giữ nền và tính giá trị cặp một lần](../ban_pair_marginal_20261127/REPORT.md). Kết quả dưới đây giữ đúng mốc v3, không phải hành vi hiện tại. Source v3 đã lưu trong report v4 để replay; script cũ có version guard để tránh ghi đè artifact lịch sử.

## Hành vi được sửa

Trước đây BanPlanner lọc tướng đã cấm/chọn/Fearless khỏi pool nhưng không giảm điểm một bot còn lại vì support đi cặp đã mất. Sau giả định ban một support, pool bot cũng chỉ được giữ nguyên. Do đó có thể tiếp tục ưu tiên ban cả hai nửa cặp mà chưa phản ánh phần liên hệ đã bị phá.

Bản contextual v3 xét điều kiện còn khả dụng của các cặp **bot–sup**, gồm cả AP bot, theo cùng quy tắc cho mọi tên tướng. Sau mỗi giả định ban, tính lại pool cả hai đội, kể cả role khác có đối tác vừa mất. Không đổi điểm gợi ý pick, pair reservation, ban legacy, thống kê Rank hoặc dữ liệu/model. Không mô phỏng cây phản ứng và không nhận tối ưu BO5.

## Policy và cách giải thích

Với điểm gốc `s`, số trận theo role `N`, cặp có `n >= min_games` và effective lift `L > 1`:

```
a_pair = (n / N) * (1 - 1 / L)
D = sum(a_pair của đối tác mất khả dụng)
score_pool = s * (1 - D)
```

`D` được chặn trong [0,1] để bảo vệ tính hợp lệ số học. Cùng một role đối tác, pair counts chia tập role games; khi số liệu nhất quán và lift hữu hạn, vẫn còn phần điểm dư. Không thêm một mức trừ riêng cho Ashe hay gán trọng số theo một ván. **Cách phân bổ này là policy do nhóm tự thiết kế**, chưa fit/kiểm chứng như một phép đo sức mạnh phối hợp. Association không phải synergy nhân quả. Không được diễn giải “giữ 46% điểm pool” thành “tướng còn 46% sức mạnh” hoặc xác suất thắng.

- Cặp thiếu mẫu hoặc lift <= 1 không tạo phần trừ; thiếu mẫu không chứng minh tướng chơi riêng kém.
- Đối tác khả dụng giữ phần allocation. Đối tác đã ban, được đội kia chọn, bị khóa Fearless hoặc không đủ điều kiện patch/role hiện tại mất allocation.
- Nếu đội đã chọn một tướng ở role đối tác, không áp dụng thêm điều chỉnh này vì điểm composition hiện có đã xét ally được chọn. Chưa bổ sung đánh giá future flex của ally đã gán role.
- Tính lại thứ tự trong cùng tầng bằng chứng; không nâng sparse fallback thành supported sau một giả định ban. Top-k và capacity cố định giữ nguyên. Điểm gốc của các row được giữ trong trace để đối chiếu, score gợi ý pick không bị ghi đè.
- Điểm ban vẫn là `(enemy_loss - own_cost_weight * own_access_cost) / 5`. Chi phí tự cấm và lịch chọn trước giữ nguyên. Net score/thứ hạng có thể thay đổi khác chiều với điểm một tướng do có phương án thay thế và tác động lên cả hai đội.

## Đối chiếu trên dữ liệu hiện có

Baseline [before.json](before.json) được lưu **trước sửa**, tám trạng thái kiểm soát: first side blue/red × mở cặp/Seraphine đã ban/Seraphine khóa Fearless/ban Ezreal. Mọi trạng thái dùng cùng scope WLDS, as_of 04/11/2026, 92 trận lịch sử/80 trận patch trong snapshot. Đây là thử độ nhạy với các exclusions giữ nguyên slot/picks; không phải chuỗi ban hợp lệ được phát lại từ ảnh hoặc ván đấu. Cutoff này không được nhận là holdout trước ván Gen.G–LYON ngày 04/11.

[after.json](after.json) và [comparison.json](comparison.json) lưu kết quả cùng scope. Ở trường hợp first side blue:

| Trạng thái | Điểm pool gốc Ashe địch | Điểm pool sau điều chỉnh | Điểm ban Ashe cũ | Điểm ban Ashe v3 |
|---|---:|---:|---:|---:|
| Cặp còn mở | 0,203678 | 0,203678 | 0,002217 | 0,004036 |
| Seraphine đã ban | 0,203678 | 0,094477 | 0,002217 | 0 |
| Seraphine khóa Fearless | 0,203678 | 0,094477 | 0,002217 | 0 |

Trong snapshot này Ashe–Seraphine có 13 lượt ghép, effective lift khoảng 2,3662. Khi cặp còn mở, cấm Ashe v3 tính cả tác động mất đối tác của Seraphine, vì vậy điểm ban có thể cao hơn bản cũ. Khi Seraphine đã bị loại, phần allocation mất làm Ashe xuống dưới top-k có ích cho loss ở trạng thái này. **Điểm ban 0 là mất pool biên top-k bằng 0, không phải Ashe có sức mạnh bằng 0 hoặc bị loại khỏi danh sách hợp lệ.** Trong scope khác, có đối tác thay thế hoặc roster khác, kết quả có thể khác; không có quy tắc cố định “Seraphine bị ban thì không ban Ashe”.

UI có mục “Đối tác còn khả dụng khi xét ban” trong hiểu lựa chọn, hiển thị điểm pool gốc/điều chỉnh, phần điểm giữ lại, đối tác và số mẫu/mất khả dụng. Với lựa chọn tay ngoài top 5: sau khi ban, bấm lượt tương ứng trong Diễn biến để tính lại bằng chứng tại thời điểm trước lượt đó. API public có `ban_partner_availability`; trace đầy đủ có `pool_impact` trước/sau gồm tác động sang role khác, không xuất tài khoản người chơi.

## Kiểm chứng và tái lập

7 unit mới về đối tác thay thế, AP bot và chiều sup→bot, thiếu mẫu/lift trung tính, tránh tính composition hai lần, ban/Fearless/địch pick, cache không đột biến trạng thái, tác động giả định sang role khác và giảm enemy pool loss. Có thêm regression API và browser thật với Rumble/Seraphine là hai lượt ban đầu, chọn tay ban Ashe rồi mở bằng chứng lịch sử.

VERIFIED: đã xác minh 221 unittest và 13 kịch bản Edge sau khi sửa giả định trong test. Lượt đầy đủ đầu tiên có 220 unittest đạt/1 lỗi fixture và 12 browser đạt/1 lỗi fixture: test giả định Ashe luôn trong top5 sau khi Seraphine bị ban. Đã sửa test dùng ban tay rồi mở bằng chứng lịch sử; chạy lại đúng test API PASS (19,885 giây) và browser PASS (16,3 giây cả runner). Không sửa thuật toán để ép Ashe vào top5. Log lần đầu được giữ nguyên, log chạy lại ở `python_fixture_retry.log` và `browser_fixture_retry.log`; script `finalize_fixture_retry.py` ghi kết quả tổng hợp. Những lần tái lập mới dùng `verify.py` bình thường.

Build TS/Vite PASS, gồm nhãn điểm ban trên UI. Cả30trạng thái pick giữ nguyên ranking/score; SHA256 canonical DB, snapshot Rank, hai model khớp trước/sau. [checks.json](checks.json) ghi rõ kết quả sau targeted retry, không gọi lượt đầu là all-pass. Log ở `python_tests.log`, `build.log`, `browser.log`; [ảnh bằng chứng mất đối tác](browser/blocked-partner.png) đã xem kiểm tra. Server test cổng8367 đã dừng sau kiểm chứng. Không xuất lại Word.

```powershell
.venv\Scripts\python.exe reports/ban_pair_availability_20261127/verify.py
.venv\Scripts\python.exe -m uvicorn src.api.app:app --host 127.0.0.1 --port 8367
.venv\Scripts\python.exe reports/ban_pair_availability_20261127/verify.py --browser
```

`review.py before` chỉ dùng một lần trước sửa, không ghi đè baseline. `review.py after` tái lập kết quả phiên bản hiện tại. API identity chuyển sang `fixed_capacity_pair_availability_v3`, phiên cũ khác identity cần xuất và tạo lại. Word của mốc trước chưa được xuất lại; report/ảnh đợt này lưu riêng.

Giới hạn: kiểm tra xác nhận hành vi/code và độ nhạy trên tám trạng thái, chưa chứng minh tăng chất lượng chiến thuật/Recall trên holdout hoặc tăng tỷ lệ thắng. Ngưỡng và association tái sử dụng pipeline cũ; policy allocation mới vẫn cần đánh giá độc lập nếu muốn kết luận hiệu quả. Không đổi schema, thu dữ liệu, retrain hoặc commit/push.
