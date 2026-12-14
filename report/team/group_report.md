# Báo cáo nhóm · Day 27

## 1. Thông tin nhóm

- Tên nhóm: **VPTT** (`K5 · L2`)
- Nhánh thực hiện: **B** (6 luật mặc định + 2 luật mới `floating`, `point_drop` + bảng độ lệch trung vị xe đỗ / xe chạy theo từng camera)
- Danh sách thành viên, MSSV và phân công vai: xem [TEAM.md](../../TEAM.md)

## 2. Tóm tắt ngưỡng và kết quả kiểm định

- Bảng ngưỡng đã khóa tại tag `lock-d27`: xem `ket-qua/thresholds.yaml` (`calib_deg = 0.5`, `calib_min_frames = 3`, `moving_px = 6.0`, `moving_speed_ms = 1.5`, `size_cv = 0.05`, `yaw_jump_deg = 90`, `v_max_car_ms = 30`, `no_support_frames = 3`).
- Bảng đúng/sai bộ kiểm tra và tách calibration vs đồng bộ: xem `ket-qua/check_report.md` (8/8 cờ đúng, 0 cờ sai; `sequence_02` sạch thật với trung vị `1.60–3.06 px`).
- Quỹ lượt mở ảnh đã dùng: `17 / 30` lượt (chi tiết trong `ket-qua/audit_log.csv`, tối đa `2` lượt/track và `5` lượt/sequence — nằm trong giới hạn ≤ 3 lượt/track và ≤ 10 lượt/sequence).

## 3. Kết quả sequence kiểm tra (sequence 05)

Tóm tắt cờ phát hiện trong `ket-qua/flags_holdout.csv` sau tag `lock-d27`:

- Chạy **1 lần** trên `sequence_05` với bộ ngưỡng đã khóa, phát hiện **3 cờ** và xác nhận **3/3 đúng** (`4` lượt kiểm chứng):
  - `calib_step` trên `cam01` frame `12–19` (`0.75°`): xe đỗ `13.40 px`, xe chạy `12.41 px` (f0–11 chỉ `2.31 px` / `2.08 px`) → **lệch calibration (`SNS`)**.
  - `implied_speed` trên `track 3` (`95 m/s`) và `track 8` (`91 m/s`) tại frame `14–15`: tráo ID giữa `(18.91; -6.07)` và `(14.28; 1.79)` → **ID swap (`LBL`)**.

## 4. Quyết định bàn giao và điều kiện

Tổng hợp quyết định theo đơn vị nhỏ nhất (chi tiết trong `ket-qua/qc6.csv` và `ket-qua/decision.md`):

- **Release:** Toàn bộ `sequence_02` (`cam01`, `cam03`, `cam05`); phần cảm biến `cam01`/`cam05` của `sequence_01`; phần cảm biến `cam01`/`cam03` của `sequence_03`; phần cảm biến `cam01`/`cam03`/`cam05` của `sequence_04`; phần cảm biến `cam03`/`cam05` của `sequence_05`.
- **Rework:**
  - `sequence_01`: `cam03` từ frame 8–19 (`calib_step = 1.10 deg`, `SNS`) và `track 3` frame 10–19 (`size_drift +25%`, `LBL`).
  - `sequence_03`: `cam05` frame 0–9 (`moving_only = 9.7 px`, `SNS`/`PRC`), `track 2` frame 6–9 (`yaw_flip 180°`, `LBL`), `track 4 & 6` frame 11–12 (`implied_speed 84 m/s` ID swap, `LBL`).
  - `sequence_04`: `track 5` frame 0–19 (`l = 9.50 m`, `LBL`) và `track 90` frame 4–11 (`0` điểm LiDAR, `MDL`/`LBL`).
  - `sequence_05`: `cam01` frame 12–19 (`calib_step = 0.75 deg`, `SNS`) và `track 3 & 8` frame 14–15 (`implied_speed 95/91 m/s` ID swap, `LBL`).

## 5. Tổng hợp đóng góp và phần nâng cao (nếu có)

- Chi tiết đóng góp cá nhân và Exit ticket nằm trong từng tệp `report/team/<MSSV>_<HoTen>.md` (đủ 4 thành viên `P1..P4`).
- Phần nâng cao Nhánh B: đã bổ sung 2 luật `floating` và `point_drop` trong `scripts/fusion_checks_l2.py`, bảng độ lệch trung vị xe đỗ / xe chạy theo từng camera trong `ket-qua/check_report.md`, và kiểm thử sửa lỗi LBL `size_drift` (`sequence_01` `track 3` f10–19: `l: 5.44 -> 4.35 m`, `size_cv: 0.1111 -> 0.0`, `median_residual: 3.7 -> 2.2 px`, cờ `size_drift` biến mất).
- Điểm cộng Xưởng tính năng CVAT (+10): xem [ket-qua/cvat_features.md](../../ket-qua/cvat_features.md) và bộ công cụ chạy lại `ket-qua/tinh-nang/fusion_audit_pack.py` + `ket-qua/tinh-nang/audit_dashboard.html` (kèm nâng cấp extension `CVAT Lạc Hồng Dark & LiDAR Pro v1.5.0` chiếu cuboid 3D theo từng frame cho CVAT `v2.82.1`).
