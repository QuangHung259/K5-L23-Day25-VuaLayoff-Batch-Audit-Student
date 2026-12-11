# Pre-label có tiết kiệm công không · Nhóm VuaLayoff

Frame Day 24 đã đo: `s04f16` (phần việc `L1` của P3 từ Day 24, đối chiếu giữa pre-label gốc `r0_L1.csv` và bản khóa Day 24 v1 `r2_L1_K2.csv`, kèm tổng hợp cả `6` frame `L1`) · lệnh: `python scripts/prelabel.py cost ...`

| So sánh | Giữ nguyên | Sửa | Xóa | Thêm | Công sửa (0,3·xóa + 1·thêm + 0,5·sửa) |
|---|---:|---:|---:|---:|---:|
| pre-label → bản bạn sửa (10 box đầu T1 trên CVAT) | — | — | — | — | *(chưa xuất CSV từ CVAT trên máy P3)* |
| pre-label (`r0_L1`) → Day 24 v1 (`r2_L1_K2`) · riêng `s04f16` | 12 | 3 | 1 | 1 | 2,8 (tiết kiệm **82,5%** so với vẽ 16 box) |
| pre-label (`r0_L1`) → Day 24 v1 (`r2_L1_K2`) · cả `L1` (6 frame) | 38 | 9 | 17 | 4 | 13,6 (tiết kiệm **73,3%** so với vẽ 51 box) |
| bản bạn sửa → Day 24 v1 | — | — | — | — | *(chưa xuất CSV từ CVAT trên máy P3)* |

Vẽ mới toàn bộ tốn `1 × số box` (`16,0` công cho `s04f16`; `51,0` công cho toàn bộ `L1`). Sửa từ pre-label PointPillars tiết kiệm được **`13,2` công (`82,5%`)** trên frame `s04f16` và **`37,4` công (`73,3%`)** trên cả `6` frame `L1` (`64` box pre-label → `51` box khóa v1).

Một lỗi `checks.py` bắt được: **`R_DAY` (`E2`, đáy box lệch `ground_z > 0,20 m`)** bắt trúng các box `Car` lơ lửng trong `L1` (ví dụ `s02f33:p3` cao `+0,33 m`, `s02f39:p6` cao `+0,30 m`, `s02f33:p4` cao `+0,26 m`) · Một lỗi nó bỏ sót: **`E1` ngược đầu `180°` và `E6` hộp ma trên vật cứng** — ví dụ `s04f16:p15` (`Car` ở `49,0 m`, `14` điểm, `yaw = 86,9°` ngược luồng xe trên `cam03`) hoặc `s02f51:p9` (`Pedestrian` thực chất là tủ điện trắng tại dải phân cách trên `cam07`/`cam08`) mà script LiDAR không phân biệt được nếu không soi camera.

## 3 box tôi tin

| Frame | box_id | Class | pp_score | Vì sao tin |
|---|---|---|---:|---|
| `s04f16` | `p3` (`pp_id=2`) | Car | 0,9368 | Gần cảm biến (`15,9 m`), dày điểm (`562` điểm LiDAR), kích thước `4,70 × 1,87 × 1,61 m` nằm gọn trong Bảng 4.3, `yaw = 4,7463 rad` đúng chiều luồng xe. |
| `s04f16` | `p9` (`pp_id=8`) | Car | 0,8842 | Sát cảm biến (`6,0 m`), cụm điểm rất rõ (`2999` điểm), kích thước `4,49 × 1,91 × 1,47 m`, giữ nguyên hoàn toàn đến bản khóa `r2_L1_K2.csv`. |
| `s02f25` | `p8` (`pp_id=7`) | Car | 0,8866 | Khoảng cách trung bình (`16,9 m`), `445` điểm, kích thước `4,53 × 1,93 × 1,41 m` và hướng `4,6204 rad` khớp xe thật, không phải chỉnh ở bản khóa v1. |

## 3 box tôi không tin

| Frame | box_id | Class | pp_score | Vì sao không tin |
|---|---|---|---:|---|
| `s04f16` | `p16` (`pp_id=15`) | Car | 0,5209 | `pp_score` sát ngưỡng cắt `0,50`; kích thước `3,22 × 1,65 × 1,49 m` dưới chuẩn Car (Bảng 4.3) và lệch hướng (`yaw = 0,9277 rad`), thực tế phải đổi thành `Cyclist` (`1,95 × 0,80 × 1,70 m`, `yaw = 4,7124 rad`). |
| `s04f16` | `p15` (`pp_id=14`) | Car | 0,6747 | Xe ở xa `49,0 m`, chỉ còn `14` điểm LiDAR; model đặt ngược đầu `E1` (`86,9°` ngược với luồng `~270°` trên `cam03`) và sai cao độ/kích thước (`3,87 × 1,70 m` → phải sửa thành `4,20 × 1,80 m`, `z = -1,05 m`, `yaw = 4,7124 rad`). |
| `s02f51` | `p9` (`pp_id=8`) | Pedestrian | 0,5582 | `pp_score` thấp (`0,5582`), `bot_err = +0,47 m`; đối chiếu `cam07`/`cam08` cho thấy đây là hộp ma (`E6`) vẽ lên tủ điện trắng ở dải phân cách, phải xóa bỏ. |

Tôi tin model ở **class `Car` trong phạm vi gần–trung bình (`< 25 m`), có `pp_score ≥ 0,85` và cụm điểm dày (`≥ 200` điểm)** vì tọa độ tâm, kích thước và hướng rất ổn định (12/16 box ở `s04f16` giữ nguyên không cần sửa), nhưng **không tin** ở **khoảng xa (`30–50 m`) ít điểm, `pp_score < 0,70`, hoặc vật nhỏ/vật cứng bên đường** vì dễ ngược hướng (`E1`), sai class (`E4`) hoặc sinh hộp ma (`E6`).
