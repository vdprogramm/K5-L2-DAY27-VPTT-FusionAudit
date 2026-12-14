# Báo cáo cá nhân — PhamDucTho-2A202603182

## 1. Thông tin thành viên

- Họ tên: Phạm Đức Thọ
- MSSV: `2A202603182`
- Email: `26ai.thopd@vinuni.edu.vn`
- Bí danh & vai trò trong nhóm: `P4` — Trưởng QC (`ket-qua/qc6.csv`, `ket-qua/decision.md`, `ket-qua/check_report.md`, kiểm mỗi nhận định có một con số; phụ trách `sequence_04`)

## 2. Phần việc phụ trách và đóng góp cụ thể

- Ngưỡng đã đề xuất và con số làm căn cứ: Đề xuất `no_support_frames: 3` (40/41 track có `>= 10` điểm LiDAR liên tục; 3 frame liên tiếp đủ bắt box ma 8 frame ở `sequence_04` track 90 có `0` điểm).
- Một cờ đã xem trên CVAT (seq / frame / track / camera, đúng hay sai, vì sao): `sequence_04` / frame `6` / track `90` / `cam01` (`no_support`) — **đúng**: khung cuboid tại `(22.0; -9.0)` có `0` điểm LiDAR trong suốt 8 frame `4–11` và không có xe trên ảnh, là box ma (`MDL`/`LBL`).
- Một lần đổi ý khi thấy số liệu mới: Ban đầu định gán **Hold** cho cả `sequence_01` và `sequence_03`, nhưng sau khi tách được từng camera và khoảng frame cụ thể (`cam03` f8–19 và `cam05` f0–9), đã chuyển sang **Rework** đúng đơn vị nhỏ nhất và **Release** các camera sạch còn lại.
- Dấu hiệu tin nhất để phân biệt calibration và đồng bộ: Kiểm tra độ lệch trung vị trên cả 2 nhóm xe đỗ và xe chạy: cùng lệch từ một frame cố định là calibration; chỉ xe chạy lệch còn xe đỗ khớp là đồng bộ.

## 3. Bằng chứng

- Các dòng đã ghi / phụ trách trong `ket-qua/`: `ket-qua/qc6.csv` (15 dòng `camera × sequence` cho `sequence_01..05`, đồng bộ điều kiện cảm biến vs cuboid 3D), `ket-qua/decision.md`, `ket-qua/check_report.md` (đối soát lại tổng quỹ `13` lượt cho `sequence_01..04` + `4` lượt hold-out `sequence_05` = `17/30` lượt, tối đa `2` lượt/track và `5` lượt/sequence), `ket-qua/flags_04.csv` (2/2 cờ đúng), `ket-qua/audit_log.csv` (2 lượt của `P4` trên `sequence_04`), và rà soát nhất quán `report/team/group_report.md`.

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Lỗi lệch đồng bộ thời gian (time-sync), mã nguyên nhân `SNS` hoặc `PRC`.
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Để đảm bảo bộ ngưỡng được kiểm định độc lập trên dữ liệu mới, tránh hiện tượng chỉnh ngưỡng chạy theo tập test.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: (1) Nhầm/tráo ID giữa hai xe (ID swap) hoặc (2) lỗi tọa độ box ở một frame. Mở 1 lượt ảnh tại frame nhảy để xác nhận ID đó có đang nhảy sang xe khác hay không.
