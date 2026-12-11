# Báo cáo cá nhân · Day 25

- **Họ và tên:** Phạm Võ Quang Hưng
- **Mã học viên / MSSV:** `2A202603259` (`202603259`)
- **Nhóm:** VuaLayoff (K5-L23)
- **Mã vai:** P2 · Script và máy chung

## Phần việc

- Giữ máy chung: đủ 6 lô trong `data/`, `.venv`, task CVAT `lo3` (task 45) và `lo4` (task 46). Thêm task 47 chứa `lo4_fixed.json` để QC xem đúng bản đã sửa.
- Viết `src/batch_checks.py`: `batch_rule_base` (L-Z), `batch_rule_size` (L-SIZE), `batch_rule_xy` (L-XY), `batch_rule_yaw` (L-YAW), `batch_rule_ecode` (tỉ lệ mã E, chỉ ghi số); thêm quy tắc từng box `rule_reversed` (E1) và `rule_offset` (E7); thêm `--range-table` xuất bảng class × khoảng cách × lô.
- Xuất `batch_report.json`, `flags.csv`, `script_note.md`; chạy `fix_lot.py` cho `lo1`, `lo4`, `lo6` và xuất `batch_report_sau_sua.json`.
- Viết `tickets/TK-2.md` (lo4, L-SIZE) và nội dung slide 3.
- QC 21 box (lo3 11 box trên task 45, lo4 10 box trên task 47), gộp vào `qc.csv`: 16 OK, 5 lỗi (E1 ×2 Car lệch hướng ở lo4, E2 ×2 Cyclist bay cao, E7 ×1). Cả 3 box script gắn cờ đều có lỗi thật; 2 box E1 script bỏ sót vì không có quy tắc yaw cho Car.

## Phiếu cá nhân

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu | Tôi dựng máy chung (6 lô, venv, `check_setup.py --counts`) nên không tự đo T1. | Số box theo lô: lo1 220, lo2 145, lo3 183, lo4 170, lo5 182, lo6 192; chỉ lo2 có Truck và Bus. | Dùng số box theo class để đặt `MIN_N`: Pedestrian chỉ 5–14 box/lô nên không đủ để kết luận cả lô. |
| Lô của tôi ở vòng 1 (`lo3`, `lo4`) | `lo4`: L-SIZE trên Car. `lo3`: có dấu hiệu L-YAW nhưng yếu. | lo4: Car trung vị 3,54 × 1,49 × 1,27 m, 0/135 box trong Bảng 4.3; Cyclist cùng lô bình thường. lo3: 7/10 cặp Cyclist–Car song song bị ngược chiều; lô khác 0–48%. | lo4: mở 3–4 box Car xem box có nhỏ hơn đám điểm không. lo3: xem camera `s01f33:p6`, `s03f14:p17`, `s03f45:p3` trước khi sửa. |
| Lô của tôi ở vòng 2 (`lo1`, `lo2`) | `lo1`: L-XY. `lo2`: L-NONE. | lo1: Car (−0,26; +0,23), Cyclist (−0,16; +0,34), Pedestrian (−0,18; +0,28) m, cả 3 class lệch cùng chiều; lô khác ≤ 0,10 m. lo2: Truck lệch (−0,32; +0,07) m nhưng chỉ 8 box. | Sửa lo1 rồi đo lại; không sửa lo2. |
| Lô của tôi ở vòng 3 (`lo6`) | Phép sửa `--dz -0.45` giữ được. | Khoảng cách đáy box Car tới mặt đất từ 0,518 xuống 0,068 m, Cyclist từ 0,555 xuống 0,105 m; các lô sạch 0,05–0,14 m. Ngọc xóa thêm 7 box Car nằm < 1,5 m quanh cảm biến (box vẽ lên chính xe thu dữ liệu). | Mở ≥ 2 box khác để xác minh đáy box chạm mặt đường. |
| Một cảnh báo của script mà tôi cho là nhầm | L-Z ở `lo5` khi dùng ngưỡng ban đầu (`MIN_N = 10`). | Pedestrian lo5 (n = 10) có trung vị khoảng cách tới mặt đất 0,49 m, nhưng từng box lệch từ −0,45 đến +1,06 m (`s02f33:p18` +1,06, `s01f18:p12` −0,45). Lệch không cùng chiều nên là lỗi lẻ: người đứng trên vỉa hè, còn vòng quanh box lại lấy mặt đường thấp hơn. | Thêm điều kiện ≥ 12 box và ≥ 60% box lệch cùng chiều. Ghi trong `script_note.md` và `audit_plan.md`. |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | `lo6 s05f41:p23` (Car) phải xóa. | Box có kích thước hợp lệ và 636 điểm bên trong. Script chỉ gắn cờ E2, giống mọi box khác của lô bị nâng cao, nên sửa dz xong là hết cờ; script không có quy tắc nào bắt loại box này. Nhưng tâm box chỉ cách cảm biến 0,3 m: đây là chính xe thu dữ liệu, không phải vật cần gán. Mỗi lô có 1–7 box như vậy (lo2 1, lo6 7). | Đã xóa ở lo5 và lo6. Ở lo1–lo4 chưa xóa, vì xóa thì mẫu QC đã rút không còn khớp. Ghi thành lỗi model trong báo cáo lỗi model. |

**Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu:**

- Tôi đổi tham số sửa `lo1` từ (−0,2; +0,3) sang (−0,35; +0,4). Lần đo đầu cho kết quả hụt, vì khung box chỉ được nới 0,5 m mỗi bên nên box càng lệch xa càng gom thiếu điểm của vật. Sửa theo số đầu xong vẫn còn lệch (−0,07; +0,11) m; sửa theo số mới thì còn ≤ 0,06 m, ngang các lô sạch. Hai bộ số cách nhau 0,18 m, lớn hơn dung sai chấm 0,15 m.
- Tôi vẫn phân vân về `lo3`: 7/10 cặp là mẫu nhỏ, và có người đi xe đạp ngược chiều thật. Nhóm để Hold để chờ camera, thay vì lật cả lô. *(Cập nhật sau T7 khi Coach công bố đáp án.)*

## Exit ticket

1. **Lỗi cả lô của lô khác lỗi một box thế nào? Nêu một mã `L-*` và một số đo đủ để người khác xác minh kết luận của bạn.**
   Lỗi một box là sai lệch ở vài box, mỗi box một kiểu, và có ở mọi lô của cùng model. Lỗi cả lô là cùng một phép biến đổi lặp lại trên gần như mọi box của một class, nên có thể sửa bằng một tham số chung. Ví dụ **L-SIZE ở `lo4`**: trung vị Car là 3,54 × 1,49 × 1,27 m (n = 135), bằng 0,88 / 0,86 / 0,85 lần các lô cùng model, và 0/135 box nằm trong Bảng 4.3. Với Car gần (< 20 m), box chỉ chứa 41% điểm LiDAR của xe, trong khi ở lo2, lo3, lo5, lo6 là 95–98%. Kiểm lại bằng `batch_report.json` (`batch_rule_size`, lô lo4).

2. **Sau một phép sửa, bằng chứng nào cho bạn giữ hay hoàn tác? Nêu một chỉ số trước và sau sửa, và cách xác minh trên box khác.**
   Giữ phép sửa khi chỉ số bị cờ trở về khoảng của các lô sạch, không quy tắc nào khác bật cờ mới, và ≥ 2 box chưa mở trước đó cũng thấy đúng. Ví dụ `lo1` (L-XY): độ lệch chung của Cyclist từ (−0,16; +0,34) m về (−0,02; +0,03) m; Car từ (−0,26; +0,23) về (0,00; −0,06) m. Nếu đo lại mà vẫn còn lệch thì chưa giữ: lần sửa đầu (−0,2; +0,3) vẫn còn (−0,07; +0,11) m nên tôi thay bằng tham số khác. Đồng thời phải kiểm quy tắc khác không bị ảnh hưởng: sau khi dịch XY, khoảng cách đáy box Cyclist tới mặt đất lên 0,31 m, nhưng chỉ 46% box vượt ngưỡng nên đây không phải lỗi mới. Xác minh trên CVAT bằng cách mở ≥ 2 box khác (ưu tiên Cyclist gần, nhiều điểm) và xem tâm box có nằm giữa đám điểm không.

3. **Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC, nhóm chọn quyết định gì và ghi ở đâu?**
   Lệnh rút mẫu sẽ lấy cả 7 box và bù số box còn thiếu từ lô khác cho đủ 60. Nhóm xem hết 7 box, chọn **Hold**, ghi `root_cause` và trường `qc_shortfall` của lô đó trong `ket-qua/diagnosis.json` (ví dụ `"Còn 7 box trong bán kính 50 m sau sửa"`), và giữ Hold đến lúc nộp.
