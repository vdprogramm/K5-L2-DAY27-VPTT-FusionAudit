# Báo cáo cá nhân — NguyenKhanhTung-2A202603144

## 1. Thông tin thành viên

- Họ tên: Nguyễn Khánh Tùng
- MSSV: `2A202603144`
- Email: `26ai.tungnk2@vinuni.edu.vn`
- Bí danh & vai trò trong nhóm: `P3` — Trưởng nhật ký (`ket-qua/audit_log.csv`, giữ quỹ 30 lượt; kiêm Điều phối, 5 slide `ket-qua/present.pdf`; phụ trách `sequence_03`)

## 2. Phần việc phụ trách và đóng góp cụ thể

- Ngưỡng đã đề xuất và con số làm căn cứ: Đề xuất `yaw_jump_deg: 90` (40/41 track có `max_yaw_jump_deg = 0.0°`, bắt gọn pha lật `180.0°` của `sequence_03` track 2) và `calib_min_frames: 3` để loại nhiễu đơn lẻ.
- Một cờ đã xem trên CVAT (seq / frame / track / camera, đúng hay sai, vì sao): `sequence_03` / frame `4` / track `10` / `cam05` (`moving_only`) — **đúng**: xe chạy lệch `12.48 px` trong khi xe đỗ track `1` trên cùng camera chỉ lệch `1.93 px` (f0–9), xác nhận lệch đồng bộ (`SNS`/`PRC`).
- Một lần đổi ý khi thấy số liệu mới: Trước khi đối chiếu xe đỗ trên `cam05` (`1.93 px`), có thể nhầm độ lệch `12.48 px` của xe chạy là lệch calibration; sau khi so với xe đỗ thì đổi kết luận sang lệch đồng bộ thời gian.
- Dấu hiệu tin nhất để phân biệt calibration và đồng bộ: Xe đỗ đứng yên không bị ảnh hưởng bởi trễ timestamp nên vẫn khớp ảnh (`~1.9 px`), chỉ xe chạy mới lệch tỉ lệ theo vận tốc.

## 3. Bằng chứng

- Các dòng đã ghi / phụ trách trong `ket-qua/`: `ket-qua/audit_log.csv` (quản lý toàn bộ `17 / 30` lượt gồm cả `sequence_05`, trực tiếp kiểm 5 lượt trên `sequence_03`), `ket-qua/flags_03.csv` (4/4 cờ đúng), `ket-qua/present.pdf` (6 slide gồm 5 slide chính + 1 slide demo điểm cộng).

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Lỗi lệch đồng bộ thời gian (time-sync) giữa camera và LiDAR, mã `SNS` hoặc `PRC`.
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Để ngăn việc tinh chỉnh ngưỡng theo đáp án của tập kiểm tra, giữ nguyên giá trị đánh giá khách quan của hold-out.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: (1) Tráo ID (ID swap) sang xe khác hoặc (2) box bị đặt sai vị trí đột ngột. Mở ảnh tại frame xảy ra bước nhảy để xem track ID đó có đang gắn nhầm sang chiếc xe kế bên hay không.
