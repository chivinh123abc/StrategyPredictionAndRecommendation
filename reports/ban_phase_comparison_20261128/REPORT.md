# Đối chứng lịch sử ban theo pha với contextual v5

Ngày28/11/2026. Theo yêu cầu user, chỉ chạy thí nghiệm ngoài sản phẩm; không thay scoring, UI, API, DB hoặc model.

## Thiết kế chốt trước khi tính metric

[protocol.json](protocol.json) được ghi trước replay, không sửa sau khi xem kết quả. Primary comparison là **phase1_ban_frequency trừ v5 ở Recall@5 phần test**. So ba cách:

1. **V5:** nguyên BanPlanner hiện tại, gồm base/pair loss, self-cost và evidence tier.
2. **Tần suất ban tổng:** số ván có ban ứng viên trong cả5slot ở patch đích của historical snapshot.
3. **Tần suất ban pha đầu:** chỉ đếm ban1..3 trong cùng historical snapshot/patch.

Hai baseline chỉ xếp theo count, tie theo tên tướng; không dùng v5 score giấu trong tie-break, không fit trọng số. Cả ba cùng candidate pool và cùng evidence tier v5; count score không phải xác suất. Baseline không có self-cost riêng, nên thí nghiệm này chưa đo hiệu quả của một công thức kết hợp frequency+self-cost.

Scope: Worlds2026patch16.20, chỉ6lượt ban trước pick.98ván trong kho; loại3series/11ván đầu vì chưa có ít nhất10ván patch đã kết thúc trước series. Còn **87ván/43series/522lượt ban**. Nửa43series đầu là21series validation, còn22series test; không dùng kết quả validation/test để tune phương pháp.

| Phần | Series | Ván | Lượt ban |
|---|---:|---:|---:|
| Validation |21|29|174|
| Test |22|58|348|
| Tổng |43|87|522|

History chỉ lấy các trận **đã kết thúc trước lúc series mục tiêu bắt đầu**, chốt một snapshot cho cả series. Không đưa nhãn ban/kết quả/roster của chính series vào thống kê. Các lượt ban trước đó và tướng đã dùng ở ván trước trong series chỉ dùng làm exclusions đã biết. Đổi side/first-pick được giữ theo source; planner tạo mới từng game, tên tuyển thủ lấy từ history trước series. Tái sử dụng chính sách snapshot/candidate của v5 với cutoff trước series; không dùng vai trò hoặc pick cuối của game đang dự đoán.

Đây là walk-forward retrospective: các series trước đã kết thúc có thể trở thành history cho series sau. Các audit trước đó đã xem dữ liệu tổng, nên **không gọi đây là blind prospective test chưa từng bị nhìn**. Test series bắt đầu25/10/2026 19:11UTC, series cuối bắt đầu14/11/2026; ngày trận cuối có thể sau ngày bắt đầu series.

## Kết quả phần test

Recall@k là tỷ lệ lượt ban thực tế có trong topk, không phải tỷ lệ thắng hoặc phần trăm lượt ban tối ưu.

| Cách xếp | Top1 đúng | Top3 có lượt ban thật | Top5 có lượt ban thật | MRR@5 |
|---|---:|---:|---:|---:|
| V5 |14,94% (52/348)|36,49% (127/348)|47,99% (167/348)|0,2662|
| Tần suất ban tổng |19,83% (69/348)|45,98% (160/348)|59,77% (208/348)|0,3346|
| **Tần suất ban pha đầu** |**21,26% (74/348)**|**48,85% (170/348)**|**63,22% (220/348)**|**0,3615**|

Primary gain: phase baseline tăng **15,23điểm phần trăm Recall@5**, gợi đúng thêm53lượt so với v5. So với tần suất ban tổng, tăng3,45điểm phần trăm, thêm12lượt. Đây là bằng chứng trong scope này rằng lịch sử ban trực tiếp là một baseline mạnh, còn việc phân pha mang thêm lợi ích retrieval ở phần test.

So sánh cặp theo22series test, phase baseline tốt hơnv5 ở16series, bằng4, kém2; trung bình chênh Recall@5 theo series +15,53điểm phần trăm. Không dùng522lượt tương quan cùng series để suy p-value độc lập hoặc tuyên bố ý nghĩa thống kê.

## Kiểm tra chiều ngược lại và những ca không cải thiện

**Validation không cho thấy thắng toàn diện:** v5 Recall@5 là37,93% (66/174), phase baseline37,36% (65/174), tần suất tổng34,48% (60/174). Phase baseline nhỉnh ởTop1/Top3/MRR nhưng kém1lượt ởTop5. Vì vậy không khẳng định frequency thắng ở mọi giai đoạn, patch hoặc độ dày history. History và thể thức các giai đoạn khác nhau nên chưa tách được nguyên nhân.

Riêng9lượt ban **Akali** trong phần test, Top5:

| Cách xếp | Đúng top5 |
|---|---:|
| V5 |3/9|
| Tần suất ban tổng |6/9|
| Tần suất ban pha đầu |1/9|

Mẫu9rất nhỏ, chỉ là chẩn đoán theo câu hỏi của user, không primary endpoint và không được dùng để tune lại. Nó cho thấy **phase frequency đơn độc có thể bỏ sót ban đặc thù đối thủ/bối cảnh**. Ví dụLYON–Gen.G25/10, Akali thực tế ban2: v5hạng5, phase baselinehạng10. Không dùng cải thiện trung bình để kết luận nên luôn hạ Akali hoặc bỏ toàn bộ tín hiệu ngữ cảnh.

Các ví dụ phase baseline đúng/v5 trượt khác có Nocturne (v5#38→baseline#1), Olaf (#40→#2), RenataGlasc (#10→#3), Cassiopeia (#11→#3); xem chi tiết gameid/team/slot ở diagnostics.json. Đây là khả năng gợi lại lựa chọn đã xảy ra, không kết luận các lựa chọnv5 là sai chiến thuật.

## Đúng lượt ban3 và độ phủ

Gộp F/S theo số ban của mỗi đội, phần test mỗi số ban có116query:

| Lượt ban của đội | V5 Recall@5 | Ban tổng | Ban pha đầu |
|---|---:|---:|---:|
|1|44,83%|68,10%|68,97%|
|2|54,31%|62,07%|62,93%|
|3|44,83%|49,14%|57,76%|

Riêngban3, phase baseline gợi đúng67/116so với52/116củav5, tăng12,93điểm phần trăm. Đây không phải đánh giá pha2 hoặc “ban5toàncục” của mọi trận; với first_sideblue trong export user, turn5mới tương ứng blueban3.

Candidate coverage cùng nhau: validation70,69%, test98,28%, tổng89,08%. Những nhãn nằm ngoài common pool vẫn tính miss cho tất cả, không xóa khỏi mẫu số.6nhãn test không covered: Sivir,Draven,Kha'Zix,LeBlanc,Zeri,Kindred (mỗi tướng1lượt). Vì chung pool, baseline không được thêm tướng nhờ biết nhãn; nhưng kết quả vẫn bị giới hạn bởi cách v5 sinh candidate từ history/pick eligibility. Không nhận coverage98% trong test là coverage cho mọi giai đoạn.

## Kết luận sử dụng

- Có cơ sở **ưu tiên thử lịch sử ban làm nền của gợi ý ban pha đầu**, thay vì chỉ suy ban từ chênh điểm pick. Ban pha đầu là baseline đáng phát triển trong scope này.
- **Chưa nên thay toàn bộ v5 bằng count pha đầu:** validation chưa tăng Recall@5, nhómAkali nhỏ còn giảm, baseline chưa kiểm thử chi phí tự cấm/tín hiệu người chơi khi kết hợp. Bước kết hợp là một phương pháp mới cần đối chứng riêng, không được nhận là đã được bảng này chứng minh.
- Không dùng test đã xem để fit tỷ trọng trộn và gọi kết quả sau đó là test mới. Nếu phát triển tiếp cần quy trình đánh giá tách biệt hoặc dữ liệu tương lai; chưa cam kết tăng thắng/optimalban.
- **Không áp dụng vào sản phẩm trong đợt này**, theo ràng buộc user. Giữ v5, không restart API, không retrain/commit/push hoặc xuất lại Word.

## Minh chứng và kiểm tra

- [results.json](results.json): metrics validation/test/all, by-slot, paired series, training/target IDs và cutoff từng series, source/code hashes.
- [queries.jsonl](queries.jsonl):522query, common pool, exclusions, nhãn và rank/top5từngphươngpháp.
- [ranks.csv](ranks.csv): bảng đối chiếu từng lượt.
- [diagnostics.json](diagnostics.json): misses/ban-number/Akali và ví dụ.
- [checks.json](checks.json): check độc lập PASS cho temporal separation, legal top5, rank/coverage/metric, hash source/DB/snapshot/hai model.
- [evaluate.py](evaluate.py), [check.py](check.py): tái lập. Runtime replay khoảng274,71giây trên máy hiện tại, không phải benchmark API.

```powershell
.venv\Scripts\python.exe reports/ban_phase_comparison_20261128/evaluate.py
.venv\Scripts\python.exe reports/ban_phase_comparison_20261128/check.py
```

Giới hạn thêm: series grouping/HardFearless/first-pick/ban order lấy từ builder hiện có, chưa xác minh VOD hoặc official series IDs. Pha2 không được đánh giá vì thứ tự pick/role trong game chưa được xác minh đủ để tránh future information. Không thay đổi giả định builder trong lần đối chứng này.
