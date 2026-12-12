# Báo cáo cá nhân · Day 25

- **Họ và tên:** Nguyễn Thị Ngọc
- **Mã học viên / MSSV:** `2A202603236` (`202603236`)
- **Nhóm:** VuaLayoff (K5-L23)
- **Mã vai:** P4 · QC (`qc.csv`, `decision.md`, `TEAM.md`, máy giữ task `lo6`)

## Phần việc đã thực hiện

- **T1–T2:** Mở gói lô vào `data/` (đủ 6 lô, khớp gói gốc), tạo task CVAT `D25-VUALAYOFF-lo6` (6 frame, 192 cuboid). Điền `TEAM.md` (mã nhóm, vai, máy giữ task), chép mẫu `qc.csv`, `decision.md`, khung `diagnosis.json`.
- **T4 · lo6:** Đo trung vị (đáy box − mặt đất `ground_z`) theo class: Car `+0,52 m`, Cyclist `+0,55 m`, trong khi lo1–lo5 chỉ `0,03–0,21 m`. Thử `--dz` −0,40 / −0,45 / −0,50, chọn **−0,45** (Car còn `+0,07`, Cyclist `+0,10 m`, ngang các lô sạch). Đẩy bản sửa vào task CVAT riêng, mở box và **xóa 7 box Car ma ở vị trí xe ego** (cách LiDAR `0,3–1,4 m`): `s01f43:p25`, `s01f56:p28`, `s02f34:p18`, `s03f57:p30`, `s04f47:p11`, `s04f47:p15`, `s05f41:p23` → `lo6_fixed.json` còn 185 box.
- **T4 · lo5 (vòng 2):** Không có lỗi cả lô; xóa 5 box ma cùng kiểu quanh xe ego (`s01f18:p16`, `s01f40:p18`, `s02f33:p17`, `s04f13:p13`, `s04f58:p11`) → `lo5_fixed.json` 177 box. Phát hiện box ma ego có ở **cả 6 lô** (1–7 box/lô) nên báo nhóm ghi thành lỗi chung của model.
- **T5–T6 · QC:** Rút mẫu 60 box với `random.seed("VuaLayoff")` trên tệp cuối (lo1 10, lo2 9, lo3 11, lo4 10, lo5 11, lo6 9), viết `src/qc_split.py` để chia danh sách theo máy giữ task và gộp lại. Chấm 9 box lo6 (`reviewer=P4`, đo bằng LiDAR trên `lo6_fixed.json`): 7 OK, 2 `E2 chinh`. Chạy `qc_sample.py summary` (60/60 box hợp lệ) và điền bảng `decision.md`.

## Phiếu cá nhân

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu | Không làm T1 trên máy P4 (P3 làm `prelabel_report.md`). | — | — |
| Lô của tôi ở vòng 1 (`lo6`) | `L-Z` trên Car và Cyclist. | Đáy box − mặt đất: Car `+0,518 m` (n = 128, 74% box > 0,35 m), Cyclist `+0,555 m` (n = 59, 68%); các lô khác `0,03–0,21 m`. Kích thước, lệch tâm XY, tỉ lệ Cyclist ngược đều ngang các lô khác. | Sửa `--dz -0.45` cả lô, chạy lại `batch_checks.py --fixed`: hết cờ. |
| Lô của tôi ở vòng 2 (`lo5`) | `L-NONE`; chỉ có 5 box ma quanh xe ego. | Car đáy − mặt đất `0,14 m`, Cyclist `0,03 m`; Pedestrian (n = 10) lệch rải rác `−0,45` đến `+1,06 m`, không cùng chiều. | Xóa 5 box ma; Pedestrian ghi phiếu lỗi, không sửa cả class. |
| Lô của tôi ở vòng 3 (`lo3`, `lo4`) | `lo4` đã sửa L-SIZE đúng; `lo3` còn cờ L-YAW cần camera. | `lo4` Car sau sửa `4,11 × 1,72 × 1,48 m`, 53% trong Bảng 4.3. `lo3` 7/10 cặp Cyclist–Car ngược chiều nhưng chỉ 10 cặp. | Giữ `lo3` Hold cho đến khi xem ảnh camera các box E1. |
| Một cảnh báo của script mà tôi cho là nhầm | Starter `batch_rule_base` báo `L-Z` ở lo1, lo3, lo4. | So với mốc độ cao cố định thì lệch, nhưng so với mặt đất quanh box thì Car lo1 `0,07`, lo3 `0,05`, lo4 `0,09 m` — bình thường. | Nhóm đổi quy tắc sang so với `ctx.ground_z`. |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | Box Car ở `s05f41:p23` (lo6). | Kích thước Car hợp lệ (3,72 × 1,63 × 1,45 m), 636 điểm, không có cờ nào ngoài E2 — nhưng tâm box chỉ cách LiDAR `0,3 m`, tức là chính xe thu dữ liệu. | Đã xóa cùng 6 box ego khác; kiểm cả 6 lô theo khoảng cách < 2 m. |

**Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu:** QC lo6 của tôi dựa trên số đo LiDAR (đáy box so với mặt đất, kích thước, số điểm, lệch tâm), chưa xem lại từng box trên ảnh camera. Hai box `E2` (`s01f43:p18` `−0,59 m`, `s01f56:p25` `−0,73 m`) có thể do mặt đất quanh box bị ước lượng sai (dốc, vỉa hè) chứ không hẳn box cắm xuống. Tôi cũng còn phân vân `−0,45` có nằm trong dung sai `±0,1 m` của lỗi cài ở lo6 hay không: Pedestrian (n = 5) sau sửa vẫn cao `+0,42 m`.

## Exit ticket

1. **Lỗi cả lô của lô khác lỗi một box thế nào? Nêu một mã `L-*` và một số đo đủ để người khác xác minh kết luận của bạn.**
   Lỗi một box là sai số rải rác, mỗi box một kiểu và không cùng chiều (ví dụ Pedestrian lo5 lệch độ cao từ `−0,45` đến `+1,06 m`). Lỗi cả lô là cùng một độ lệch lặp trên phần lớn box của cả một class đủ mẫu, và lệch rõ so với các lô khác của cùng model, nên sửa được bằng một phép biến đổi chung. Ví dụ **`L-Z` ở lo6**: trung vị (đáy box − mặt đất `ctx.ground_z`) của Car là `+0,518 m` với n = 128 (74% box vượt 0,35 m), Cyclist `+0,555 m` với n = 59, trong khi 5 lô còn lại chỉ `0,03–0,21 m`. Ai chạy lại `python src/batch_checks.py data --out …` cũng ra cùng số này trong `batch_report.json`.

2. **Sau một phép sửa, bằng chứng nào cho bạn giữ hay hoàn tác? Nêu một chỉ số trước và sau sửa, và cách xác minh trên box khác.**
   Giữ khi chỉ số về ngang các lô sạch, script hết cờ và không sinh cờ mới, đồng thời mở box khác thấy đúng; hoàn tác nếu chỉ số xấu đi. Với lo6, tôi thử 3 giá trị: `dz −0,40` (Car còn `+0,12 m`), `−0,45` (Car `+0,07`, Cyclist `+0,10 m`), `−0,50` (Car `+0,02`, nhưng tâm box so với tâm cụm điểm chuyển sang lệch `−0,13 m`). Chọn −0,45 vì khớp lô sạch nhất (Car lo1–lo5 khoảng `0,08 m`). Cờ E2 của lo6 giảm từ `135/192` xuống `73/192` (38%, ngang lo1 41% và lo5 34%). Xác minh bằng cách mở các box chưa dùng để đo, ví dụ Cyclist `s01f43:p23`, `p5`, `p7` (trước sửa có cờ E2, sau sửa hết), xem đáy box chạm mặt đất trên view bên.

3. **Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC, nhóm chọn quyết định gì và ghi ở đâu?**
   Lệnh `qc_sample.py draw` sẽ lấy hết 7 box của lô đó và bù từ lô khác cho đủ 60. Nhóm xem hết 7 box, chọn **Hold**, ghi `qc_shortfall` (ví dụ `"Còn 7 box trong bán kính 50 m sau sửa"`) cùng `root_cause` cho lô đó trong `ket-qua/diagnosis.json`, ghi số box thực tế vào `decision.md`, và giữ Hold đến lúc nộp `submit-d25`.
