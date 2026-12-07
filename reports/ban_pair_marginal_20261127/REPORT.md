# Contextual ban v4: giữ nền, xét giá trị cặp biên

Ngày cập nhật: 27/11/2026. User yêu cầu chọn và áp dụng cải thiện phù hợp nhất với phạm vi dự án.

## Phương án được áp dụng

Chọn **điểm nền giữ nguyên + giá trị các cặp bot/sup còn khả dụng tính một lần cấp đội**. Sau một giả định ban, đo phần mất đi của cả hai thành phần và trừ chi phí tự cấm. Thay bản v3 trừ một phần association trực tiếp khỏi điểm nền của từng tướng.

Lý do chọn trong phạm vi đồ án: tái sử dụng recommender/pair evidence/SQLite; công thức ngắn, có thể truy vết trên UI; không cần thêm dữ liệu, model, framework hoặc search tree. Nó đáp ứng trực tiếp yêu cầu giữ giá trị riêng và ngừng tính lại lợi ích phá cặp. Đây là lựa chọn theo tính đúng đắn nghiệp vụ, khả năng giải thích và phạm vi triển khai; **chưa có bằng chứng phương án này tốt nhất về thắng trận hay chất lượng chiến thuật**. Không chọn tham số bằng cách fit ví dụ Ashe–Seraphine.

## Công thức và ranh giới

Điểm nền `s` là output recommender trong ngữ cảnh đã lộ, không phải sức mạnh độc lập nhân quả đã tách khỏi mọi ảnh hưởng của đồng đội. Giữ nguyên `s` khi tướng đối tác bị ban/chọn/Fearless. Role pool, ngưỡng supported/sparse, slot và chi phí lấy lượt trước giữ nguyên.

```
B(team) = sum_role [sum(top-k max(0, s_champion)) / k]
L(pair) = min(effective_lift(bot | sup), effective_lift(sup | bot))
option(pair) = min(max(0, s_bot), max(0, s_sup)) * (1 - 1/L)
P(team) = sum(top-k available option values) / k

enemy_loss = ΔB_enemy + ΔP_enemy
own_loss = ΔB_own + ΔP_own
ban_priority = (enemy_loss - w * access_cost(own_loss)) / 5
```

- `k=pool_top_k` hiện có (mặc định3), không thêm một hệ số pair mới để fit. `w`/access_cost tái sử dụng v2/v3. Năm role vẫn là đơn vị chuẩn hóa của score; P là một hạng tử bổ sung có cùng thang utility, chưa calibration.
- Cặp chỉ có option khi `n >= min_games` (mặc định5), hai chiều association hữu hạn và >1, cả bot/sup còn trong pool hợp lệ. Dùng min lift và min hai điểm nền là policy bảo thủ do nhóm thiết kế, không phải công thức đã được chứng minh tối ưu.
- Top-k cặp là các **phương án thay thế**; không nhận đội có thể chơi nhiều bot lane đồng thời. Một tuple bot/sup chỉ được đếm một lần, không cộng thêm cho mỗi chiều/role. AP bot xử lý như mọi bot khác qua role quan sát.
- Khi một endpoint bị loại, option đó biến mất. Nếu còn đối tác khác, option thay thế vẫn được xét. Ban tiếp endpoint còn lại không được tính lại lợi ích phá cặp đã mất; vẫn có thể có lợi ích nền hoặc lợi ích phá cặp khác.
- Nếu bot hoặc sup của đội đã được chọn, không cộng future-pair P vì recommender hiện có đã chấm composition theo ally đã lộ. Chưa bổ sung đánh giá tương lai cho flex ally đã được gán role.
- Không nâng sparse fallback khi giả định ban loại ứng viên supported cuối cùng. Không suy cặp kém từ việc thiếu mẫu. Không dùng lớp tướng để suy tỷ lệ sát thương phép/vật lý.

## Minh họa trên dữ liệu thật

Scope WLDS, as_of04/11/2026, T1/Gen.G, first side blue trong panel kiểm soát:

| Trạng thái | Nền Ashe trong pool địch | Lợi ích ban nền | Lợi ích phá cặp còn mở | Chi phí tự cấm tổng | Ưu tiên ban ròng |
|---|---:|---:|---:|---:|---:|
| Cặp còn mở | 0,203678 | 0,002217 | 0,003987 | 0,000971 | 0,005233 |
| Seraphine đã ban | 0,203678 | 0,002217 | 0 | 0 | 0,002217 |
| Seraphine khóa Fearless | 0,203678 | 0,002217 | 0 | 0 | 0,002217 |

Đây là raw utility/priority units; UI nhân100 khi hiển thị điểm ban, không phải phần trăm thắng. Nền không bị giảm thành0,094477 như v3; cũng không ép điểm ban về0 chỉ vì mất Seraphine. **Phần phá cặp đã mất bằng0**, còn giá trị ban nền có thể vẫn dương. Thứ hạng/net ở scope khác không bắt buộc giảm đơn điệu vì có đối tác thay thế, roster và chi phí tự cấm khác.

Các trạng thái này chỉ thay exclusions ở cùng slot/picks, không phải replay ảnh hoặc holdout trước trận Gen.G–LYON. as_of04/11 là cuối ngày, không nhận là cutoff trước một ván cùng ngày.

## Đối chứng và cache

[before.json](before.json) và hai file `v3_*.py.txt` lưu output/source v3 trước sửa,32trạng thái/4scope-cutoff: WLDS04/11, WLDS24/11, LCK24/11 và ALL24/11; mỗi scope có hai first side và bốn tình huống cặp mở/ban Seraphine/khóa Seraphine/ban Ezreal.

Trong kiểm tra phát hiện key cache contextual v3 thiếu `first_side`. Một planner dùng lại giữa các trạng thái khác quyền chọn trước có thể trả metadata/self-cost của trạng thái trước. V4 thêm first_side vào key và có regression riêng. Vì vậy so sánh chính thức dùng **[v3_replayed.json](v3_replayed.json)** chạy lại từ source v3 đã đóng băng và [after.json](after.json) v4, mỗi trạng thái tạo planner mới. Giữ nguyên before.json ban đầu, không sửa lịch sử để làm đẹp số liệu. Bộ nạp frozen chỉ đổi tên import helper để tránh dùng nhầm helper v4; không sửa công thức v3.

[comparison.json](comparison.json) ghi top5, score/loss của Ashe, điểm nền/pool và latency từng trạng thái. VERIFIED:32trạng thái cùng scope/hash,21/32tập top5 thay đổi; đây là thay đổi hành vi, chưa chứng minh gợi ý tốt hơn. Median tạo planner+contextual trong panel planner mới: v3 khoảng0,242giây, v4 khoảng0,123giây. Đây chưa phải end-to-end API; còn chịu ảnh hưởng tải đồng thời/cache nội bộ advisor nên không nhận là benchmark tốc độ tổng quát. [checks.json](checks.json) ghi kiểm chứng chính thức và nguồn so sánh frozen v3.

## UI/API và kiểm chứng

- `ban_value_breakdown` công khai lợi ích nền địch, lợi ích cặp địch, chi phí nền của mình, chi phí cặp của mình và net; tổng bốn phần khớp score. UI hiển thị ở “Điểm ban: nền, cặp và chi phí tự cấm”.
- `ban_partner_availability` giữ nền, số đối tác còn hợp lệ và các cặp mất/còn; không còn `factor/adjusted_score` của v3. Trace có `pair_pool_impact` trước/sau và role `pool_impact` riêng.
- Identity chuyển `fixed_capacity_joint_pair_v4`; phiên lưu cũ khác identity cần xuất rồi tạo lại. Không schema migration. Pick scoring/pair reservation, ban legacy và Rank statistics không thay đổi.
- Đã chạy toàn bộ **222 unittest PASS (181,316 giây)**; sau đó bổ sung cache regression và chạy **9 test pair/cache PASS**, gồm8test đã có và1test mới, tổng223test riêng biệt được xác minh. **14/14 Edge workflows PASS (2,8phút)**:2ban-pair,3AP bot/context,5Pro,4Rank. Build TS/Vite PASS. Log đầy đủ giữ riêng, không có fixture failure ở đợt này.
- 9 kiểm thử pair/cache gồm giữ nền qua ban/lock/enemy pick, AP bot bằng tên tổng quát, đối tác thay thế, cặp đếm một lần/tổng loss theo chuỗi, không cộng future pair khi đã có ally, thiếu mẫu/association trung tính hoặc bất đối xứng, không nâng sparse tier, breakdown/self-cost/state immutability và cache first side.

VERIFIED:30baseline pick giữ nguyên thứ tự và score; SHA256 canonical DB/snapshot Rank/hai model khớp trước/sau. Đã xem [ảnh cặp mất](browser/blocked-partner.png), [ảnh cặp còn mở](browser/open-pair.png). Source CLI lưu thêm pair_pool_impact để giữ trace khi xuất. Server test8367 đã dừng. Không retrain, thu thêm dữ liệu hoặc commit/push. Word của mốc trước chưa xuất lại; ảnh/report mới lưu riêng.

```powershell
# Tái lập replay từ source v3 đã lưu; không ghi đè before.json
.venv\Scripts\python.exe reports/ban_pair_marginal_20261127/review.py v3_replayed
.venv\Scripts\python.exe reports/ban_pair_marginal_20261127/review.py after
.venv\Scripts\python.exe reports/ban_pair_marginal_20261127/verify.py
.venv\Scripts\python.exe -m uvicorn src.api.app:app --host 127.0.0.1 --port 8367
.venv\Scripts\python.exe reports/ban_pair_marginal_20261127/verify.py --browser
```

Giới hạn: kiểm tra bất biến, hồi quy và độ nhạy32trạng thái; chưa đo pro-ban retrieval trên holdout hoặc tăng thắng. Sự hiếm của việc ban cả Ashe/Seraphine trong3.000ván chỉ là kiểm kê, không được dùng để fit allocation hoặc chứng minh policy v4 đúng. Base và association vẫn là tín hiệu lịch sử có nhiễu/ít mẫu; không gọi cặp có lift cao là cặp hiệu quả nhất đã xác nhận.
