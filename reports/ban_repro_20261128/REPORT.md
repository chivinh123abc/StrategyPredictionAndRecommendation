# Sửa theo phiên thực tế: ván2 vẫn tự ban Ashe sau Seraphine

Ngày28/11/2026, user cung cấp export của hai ván. Đây là regression thực tế, không phải giả định đầu draft chưa có Fearless locks.

## Tái hiện và nguyên nhân

[input.json](input.json) giữ nguyên export; [before.json](before.json), source `v4_*.py.txt` và [replay.py](replay.py) lưu baseline v4 trước sửa. Replay dùng đúng ALL/as_of28/11/2026, T1/Gen.G, ván1 hoàn tất và10tướng đã khóa, prefix ván2 ở trước lượt1/3/5. Không tin score client; không sửa file đính kèm của user. Snapshot ID gốc được giữ trong kết quả để đối chiếu, bản replay từ settings/history được nạp bằng source hiện tại.

Ván2 blue ban Seraphine ở lượt1, Orianna ở lượt3, rồi v4 xếp Ashe top1 ở lượt5. [live_before.json](live_before.json) xác nhận API đang chạy cổng8000 cũng là v4, snapshot `a9613414…` **khớp chính phiên user**, top5 Ashe/Akali/Galio/Pantheon/Qiyana. Vì vậy đây không phải chỉ do xem nhầm phiên hay cache giao diện.

Trong snapshot có21trận Ashe bot:20đi cùng Seraphine và1Braum. Braum chỉ có1trận support trong cửa sổ, không có patch_presence ở patch đích, không đủ điều kiện trong role pool hiện tại. Sau khi Seraphine bị ban, có **0 mẫu đi cùng counterpart còn hợp lệ**. Không diễn giải số0này thành toàn bộ corpus không có trận Ashe với support khác.

V4 đúng ở chỗ bỏ pair bonus khi cặp mất, nhưng điểm nền vẫn là tín hiệu lịch sử gộp, **không phải bằng chứng sức mạnh độc lập ngoài cặp**. Khi các lựa chọn khác bị ban/Fearless, raw base loss của Ashe vẫn đủ lên top1. Kiểm thử v4 trước đây chỉ xác nhận nền giữ nguyên/pair loss0, chưa xác nhận hành vi auto trên chính trạng thái này; kết luận trước chưa giải quyết đủ yêu cầu.

## Bản sửa v5

Giữ công thức raw score/base/pair loss của v4 để không bịa một mức giảm sức mạnh. Bổ sung **tier bằng chứng ngoài cặp**, dùng ngưỡng mẫu5và tỷ lệ phụ thuộc60% đã có trong pair reservation:

1. Chỉ xét các role thực sự đóng góp enemy base loss của ứng viên ban.
2. Với bot/sup, đếm N role games, số trận thuộc cặp đủ mẫu/association dương hai chiều có counterpart nay mất khỏi pool hợp lệ, và số trận thực sự đã quan sát với counterpart còn dùng được. Missing counterpart không được nhận là mẫu độc lập. Khi ally counterpart đã chọn, chỉ xét chính ally đó.
3. Nếu N≥5, blocked_share≥60%, usable_partner_games<5 thì role cần review. Chỉ hạ tier toàn ứng viên khi mọi role đóng góp đều cần review. Một role flex khác có loss dương và N≥5 có thể giữ ưu tiên; một role khác chỉ có1–2mẫu không cứu bằng chứng.
4. Xếp tier trước rawscore. Ứng viên vẫn hợp lệ để chọn tay, nhưng không chen lên trên nhóm không có khoảng trống bằng chứng này chỉ vì điểm lịch sử cao. Nếu chỉ còn review-only, API và CLI dừng auto ban, kể cả khi bật allow_statistical_auto cho pick. Manual ban vẫn cho phép và có cảnh báo.

Đây là policy thận trọng do nhóm thiết kế, chưa chứng minh tối ưu hoặc tăng thắng; không có luật theo tên Ashe/Seraphine. Không coi thiếu mẫu là tướng yếu. Role khác đủ mẫu hoặc đối tác thay thế đủ mẫu không bị quy tắc này hạ ưu tiên. Chưa có gate mới cho các loại thiếu mẫu khác ngoài điều kiện cặp chiếm ưu thế đã mất.

## Kết quả trên đúng phiên

| Trước lượt ván2 | V4 top1 | V5 top1 | Vị trí Ashe v5 |
|---|---|---|---:|
|1, cặp còn mở|Seraphine|Seraphine|2|
|3, Seraphine đã ban|Orianna|Orianna|57|
|5, thêm Nocturne/Orianna/Vi đã ban|Ashe|Akali|55|

Raw priority Ashe ở lượt5 vẫn0,001342616, pair loss0; hạ **ưu tiên theo evidence tier**, không sửa thành một xác suất thắng thấp hơn. Vì điểm số không còn là tiêu chí duy nhất, UI ghi rõ xét bằng chứng ngoài cặp trước điểm ban và nêu20/21trận cùng đối tác đã mất,0mẫu với pool hợp lệ.

Regression API chạy lại6lượt ban đầu ván2 với10Fearless locks và flag test pick=true: blue không tự ban cả Seraphine lẫn Ashe. Browser kiểm tra đúng prefix4, API auto chọn Akali, rồi mở lịch sử Ashe của phiên gốc để xem cảnh báo. [corrected-prefix.json](browser/corrected-prefix.json), [ảnh cảnh báo](browser/standalone-warning.png), [after.json](after.json).

## Kiểm chứng và vận hành

VERIFIED: **232 unittest PASS (158,503giây),15/15Edge workflows PASS (1,7phút), TypeScript/Vite build PASS**. Có7unit mới cho gate tổng quát/đối tác thay thế/missing rows/fixed ally/roleflex/ngưỡng dependency/chiều support và2API regression cho input thật/auto guard bất kể flag test nhưng vẫn cho manual.30baseline pick giữ nguyên ranking/score; hash canonical DB, snapshot Rank và hai model không đổi. [checks.json](checks.json), python_tests.log/build.log/browser.log và fixture `tests/fixtures/ban_pair_session.json`.

Sau full suite có sửa tên status metadata để không gọi thiếu mẫu là supported; không đổi điều kiện/ranking. Targeted test gate được chạy lại và lưu riêng. Không sửa pick scoring, ban legacy, Rank statistics, schema/model hoặc retrain; không commit/push. Sổ MR-25/ADR-050 và AI/guide được đồng bộ.

API8000 ban đầu vẫn chạy v4; Windows từ chối dừng PID của đúng project trong sandbox. Sau khi yêu cầu quyền dừng được chấp nhận, đã restart đúng project API và **[live_after.json](live_after.json) xác minh v5**, snapshot0fe93bf9…, top5Akali/Galio/Pantheon/Qiyana/Ezreal trên đúng prefix. Chạy lại riêng browser case user trên chính8000 PASS (live_browser.log,4,2giây cả runner); ảnh cảnh báo đã xem, thể hiện lịch sử Ashe cũ để giải thích, không phải khẳng định auto v5 vẫn ban Ashe. Server live mới PID32444 ở8000 được giữ chạy; server test8367 đã dừng sau15browser tests. Log server.stdout.log/server.stderr.log giữ output vận hành. Không dừng hoặc thay dịch vụ khác.

Version identity v5 khác v4. Lịch sử40lượt đã chấp nhận không tự bị viết lại; cần tải lại UI và tạo phiên mới để auto lại. [resume_before_turn5.json](resume_before_turn5.json) là bản sao phiên ở trước lượt5 với snapshot v5, giữ completed game1/10locks để người phát triển tái hiện, không tự nhập vào trình duyệt của user. Không bỏ snapshot guard chỉ để tiếp tục phiên nguồn khác.

```powershell
.venv\Scripts\python.exe reports/ban_repro_20261128/replay.py after
.venv\Scripts\python.exe reports/ban_repro_20261128/verify.py
.venv\Scripts\python.exe reports/ban_repro_20261128/verify.py --browser
```

Giới hạn: đây là sửa hành vi với evidence gate và kiểm tra hồi quy; chưa có holdout đo tăng chất lượng ban/tỷ lệ thắng. Snapshot là cửa sổ128ván củaALL, không phải mẫu21Ashe lấy từ toàn bộ3.000ván. Trường hợp ban cả hai ở hai pha khác nhau vẫn có thể có lý do độc lập; không cấm tuyệt đối double ban.
