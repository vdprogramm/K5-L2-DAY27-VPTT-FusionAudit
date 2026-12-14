# Team · Day 27

## Thông tin nhóm

- Tên nhóm (mã nhóm): **VPTT**
- Lớp / Level: **K5 · L2**
- Nhánh thực hiện: **B**
- Repo nhóm: `K5-L2-DAY27-VPTT-FusionAudit`

## Thành viên

Điền đầy đủ thành viên (4–5 người). Dùng cột `Bí danh` (`P1` … `P5`) khi ghi cột `reviewer` trong `ket-qua/audit_log.csv`.

| STT | Họ tên | MSSV | Email | Bí danh | Vai trò |
| --: | ------ | ---- | ----- | ------- | ------- |
|   1 | Võ Tiến Phát | 2A202603130 | 26ai.phatvt@vinuni.edu.vn | P1 | Trưởng guideline (chốt ngưỡng `thresholds.yaml`, ghi lý do từ phân bố; phụ trách `sequence_01`) |
|   2 | Đinh Thành Vinh | 2A202603044 | 26ai.vinhdt2@vinuni.edu.vn | P2 | Người chạy lệnh (`labkit`, `fusion_checks_l2.py`, luật nhánh B, giữ tên tệp; phụ trách `sequence_02`) |
|   3 | Nguyễn Khánh Tùng | 2A202603144 | 26ai.tungnk2@vinuni.edu.vn | P3 | Trưởng nhật ký (`audit_log.csv`, giữ quỹ 30 lượt; kiêm Điều phối, 5 slide `present.pdf`; phụ trách `sequence_03`) |
|   4 | Phạm Đức Thọ | 2A202603182 | 26ai.thopd@vinuni.edu.vn | P4 | Trưởng QC (`qc6.csv`, `decision.md`, `check_report.md`, kiểm mỗi nhận định có một con số; phụ trách `sequence_04`) |

Chia sequence 01–04 cho các máy: một sequence chỉ nằm trên một máy CVAT; ai mở ảnh của sequence nào thì sang máy đó. Trưởng nhật ký là người duy nhất ghi `audit_log.csv` để quỹ 30 lượt không bị đếm trùng.

## Ghi nhận T1 · Ba nhân chứng (frame 0, sequence 01)

- Xe đỗ track: `1..6` (tiêu biểu track `1` trên `cam01`/`cam05` tốc độ `0.58 m/s`, độ lệch frame 0: `0.96 px` trên `cam01`, `1.37 px` trên `cam05`; trên `cam03` quan sát các xe đỗ `2, 4, 5, 6`, tiêu biểu track `2` tốc độ `0.57 m/s`, độ lệch frame 0: `1.07 px`)
- Xe chạy track: `7..10` (tiêu biểu track `7`, tốc độ `13.05 m/s`, độ lệch hình chiếu frame 0: `0.78 px` trên `cam01`, `2.95 px` trên `cam03`, `2.27 px` trên `cam05`)
- Nhân chứng đang bất đồng (nếu có): Không có bất đồng tại frame 0 (`sequence_01`): cả 3 nhân chứng (điểm LiDAR, ảnh camera 2D, hình chiếu cuboid 3D) đều khớp trong khoảng `0.34–3.43 px` trên cả 3 camera `cam01`, `cam03`, `cam05`. Task CVAT `D27-VPTT-seq01` đã được nạp 20 frame × 3 camera + 10 track 3D; trên CVAT local `v2.82.1` đã chiếu trực tiếp bằng extension `CVAT Lạc Hồng Dark & LiDAR Pro v1.5.0`.

## Cá nhân

Mỗi thành viên tạo một báo cáo riêng trong `report/team/` theo dạng:

```text
report/team/MSSV_HoTen.md
```

- `report/team/2A202603130_VoTienPhat.md`
- `report/team/2A202603044_DinhThanhVinh.md`
- `report/team/2A202603144_NguyenKhanhTung.md`
- `report/team/2A202603182_PhamDucTho.md`
