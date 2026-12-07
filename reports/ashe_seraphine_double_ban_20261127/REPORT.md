# Đối chiếu cấm cả Ashe và Seraphine trong kho Pro

Ngày truy vấn: 27/11/2026. Nguồn: canonical SQLite, bảng tournament_matches và tournament_players sau shared cleaning. Kho có **3.000 ván**, thời gian bản ghi 10/05/2025–14/11/2026. Đây là phạm vi dữ liệu đang có, không phải toàn bộ đấu giải thế giới.

## Kết quả

- 262 ván có Ashe bị ban; 171 ván có Seraphine bị ban.
- **4 ván có cả hai bị ban**; trong đó **1 ván cùng đội ban cả hai**, 3 ván mỗi đội ban một tướng.
- Không có trường hợp cùng đội ban cả hai trong ba lượt ban đầu ở kho này. Trường hợp cùng đội duy nhất là Ashe ban1, Seraphine ban5, thuộc hai pha khác nhau.

| Ngày trong DB | Giải / patch | Trận | Ashe bị ban bởi | Seraphine bị ban bởi | Cùng đội? |
|---|---|---|---|---|---|
| 16/04/2026 | LCK / 16.07 | Gen.G – HANJIN BRION | Gen.G, ban2 | HANJIN BRION, ban5 | Không |
| 06/05/2026 | LPL / 16.09 | Team WE – Invictus Gaming | Team WE, ban5 | Invictus Gaming, ban1 | Không |
| 07/05/2026 | LPL / 16.09 | Team WE – Weibo Gaming | **Team WE, ban1** | **Team WE, ban5** | **Có** |
| 16/10/2026 | Worlds / 16.20 | FURIA – Cloud9 | Cloud9, ban1 | FURIA, ban4 | Không |

Patch trong cột số 16.2 hiển thị thành 16.20 theo quy ước patch_code hiện có. Ngày giữ nguyên ngày bản ghi DB, không xác nhận lại múi giờ nguồn ngoài.

Trường hợp cùng đội là `13259-13259_game_2`: Team WE ban Ashe / Varus / Lucian / Nautilus / Seraphine; Weibo ban Karma / Vi / Xin Zhao / Jhin / Sivir. Đội hình cuối theo player roles: Team WE K'Sante–Lee Sin–Ryze–Caitlyn–Bard; Weibo Renekton–Pantheon–Annie–Ezreal–Neeko. Đây là đội hình cuối, không nhận rằng toàn bộ đội hình đã lộ ở ban5. Các cột pick1..5 chưa được xác minh bằng VOD là thứ tự thao tác.

Không có cặp trận T1–Gen.G trong bốn ván trên; ảnh ở hội thoại không được nhận là trận Pro có trong dữ liệu. Trong scope LCK của kho không có cùng đội ban cả hai; ở Worlds patch16.20 cũng chỉ có một ván chia ban giữa hai đội. Scope LPL16.09 có63ván và chứa trường hợp cùng đội duy nhất; không dùng tần suất toàn corpus để suy chính sách cho riêng patch16.20.

## Diễn giải phù hợp

Có tiền lệ ban cả hai, nên không thể đặt luật tuyệt đối “ban Seraphine rồi thì ban Ashe luôn sai”. Nhưng tiền lệ cũng không chứng minh nên ban cả hai trong draft đang mô phỏng. Khi một nửa cặp đã mất, phần lợi ích chỉ để phá cặp đó không còn; lượt ban tiếp theo cần có lý do độc lập hoặc lý do theo các cặp còn lại, role, pool đối thủ và phương án thay thế.

Trong dữ liệu, ban1 và ban5 thuộc hai giai đoạn khác nhau với các pick xen giữa. Chưa có bằng chứng thứ tự VOD và ý đồ chiến thuật để kết luận Team WE ban5 vì gì. Kết quả trận không tách được tác động nhân quả của một lượt ban. Vì vậy chưa thể khẳng định “tự làm mất lợi thế” như một kết luận đã đo được. Policy contextual v3 đợt trước là heuristic; truy vấn này bổ sung bằng chứng thực tế và giới hạn, **không tự chứng minh công thức phân bổ v3 đúng hoặc tối ưu**.

## Minh chứng và tái lập

[results.json](results.json) lưu tổng số, counts theo giải/patch, bốn gameid và từng ban/đội; [matches.csv](matches.csv) lưu hai team rows mỗi ván; [roles.csv](roles.csv) lưu role cuối. Query kiểm tra từng ván đúng hai team rows Blue/Red và hai occurrences, đối chiếu tập case IDs cùng đội/khác đội giữa raw và cleaned, SHA256 DB giữ nguyên (`20e3d9739b271283f35a1ba33f345e3593bafe4e31212906d35939d91b2f740c`). Không truy cập mạng, đổi score, schema hoặc model; không retrain.

```powershell
.venv\Scripts\python.exe reports/ashe_seraphine_double_ban_20261127/query.py
```
