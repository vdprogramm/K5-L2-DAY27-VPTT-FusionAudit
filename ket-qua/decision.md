# Quyết định bàn giao · Day 27

| Sequence | Đơn vị (camera/track/đoạn) | Quyết định | Con số làm bằng chứng | Điều kiện |
| --- | --- | --- | --- | --- |
| sequence_01 | `cam03` từ frame 8–19 | **Rework** (`SNS`) | `calib_step = 1.10 deg`; xe đỗ `18.71 px`, xe chạy `20.53 px` (f0–7 chỉ `1.37 px` / `2.89 px`) | Hiệu chỉnh lại ngoại tham số `cam03` từ frame 8 và kiểm tra lại hình chiếu < `0.5°` |
| sequence_01 | `track 3` đoạn frame 10–19 | **Rework** (`LBL`) | `size_drift +25%` (`l = 4.35 m` f0–9 tăng lên `5.44 m` f10–19; `size_cv = 0.1111`) | Sửa lại kích thước cuboid `track 3` khớp point cloud (`l ≈ 4.35 m`) |
| sequence_01 | `cam01`, `cam05` (các track còn lại) | **Release** | `cam01`: đỗ `2.41 px`, chạy `2.01 px`; `cam05`: đỗ `2.44 px`, chạy `2.15 px` | — |
| sequence_02 | Toàn bộ `cam01`, `cam03`, `cam05` | **Release** | `0` cờ; độ lệch trung vị mọi camera `1.60–3.06 px` (`< 0.18°`), `size_cv = 0.0` | — |
| sequence_03 | `cam05` đoạn frame 0–9 | **Rework** (`SNS` / `PRC`) | `moving_only = 9.7 px`; xe đỗ `1.93 px`, xe chạy `12.48 px` | Căn chỉnh lại đồng bộ timestamp `cam05` đoạn f0–9 về mức chênh `< 6.0 px` |
| sequence_03 | `track 2` (f6–9), `track 4 & 6` (f11–12) | **Rework** (`LBL`) | `track 2` `yaw_flip = 180.0°` (f6–9); `track 4 <-> 6` `implied_speed = 84 m/s` tại f12 | Sửa hướng `track 2` về `-180°` và tách/gán lại đúng ID `track 4` và `6` từ f12 |
| sequence_03 | `cam01`, `cam03` (mặt cảm biến) | **Release** | `cam01`: đỗ `2.19 px`, chạy `1.71 px`; `cam03`: đỗ `2.05 px`, chạy `2.23 px` | — |
| sequence_04 | `track 5` (f0–19), `track 90` (f4–11) | **Rework** (`LBL` / `MDL`) | `track 5` `l = 9.50 m` (`median_residual = 8.5 px`); `track 90` có `0` điểm LiDAR trong 8 frame | Sửa kích thước `track 5` về phạm vi xe con `[3.0, 6.0] m` và xóa box ma `track 90` |
| sequence_04 | `cam01`, `cam03`, `cam05` (mặt cảm biến) | **Release** | Độ lệch trung vị xe đỗ/chạy mọi camera `1.79–3.08 px` | — |
| sequence_05 | Toàn bộ sequence 05 (hold-out) | **Hold** (`chua_kiem`) | Chưa nhận gói `day27_holdout_seq05.zip` từ coach sau tag `lock-d27` | Giải nén `sequence_05`, chạy `fusion_checks_l2.py` đúng 1 lần và rà cờ trước khi mở khóa |

Mã nguyên nhân: `LBL` (người gán nhãn; box ma chấp nhận cả `MDL`), `MDL` (mô hình tiền gán nhãn / box ma), `SNS` (cảm biến/calib; đồng bộ chấp nhận cả `PRC`), `PRC` (quy trình/xử lý dữ liệu; đồng bộ chấp nhận cả `SNS`).
Hold: ghi rõ cần kiểm gì thêm.
