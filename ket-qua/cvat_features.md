# Xưởng tính năng CVAT · Nhóm VPTT

Hồ sơ điểm cộng (+10) theo [ngay-27/nang-cao-cvat.md](../ngay-27/nang-cao-cvat.md) · Phụ trách triển khai: **P1 — Võ Tiến Phát (`2A202603130`)**.
Chỉ ghi số tổng hợp; không dán ảnh, ảnh chụp màn hình hay nhãn gốc.

## Nhật ký chỗ đau khi dùng CVAT

| # | Đang làm gì | Tốn bao nhiêu (click / giây / frame phải lướt) | Mong CVAT làm gì | Bản trả phí có chưa? |
| --- | --- | --- | --- | --- |
| 1 | Mở task `D27-VPTT-seq01` trên CVAT local `v2.82.1` để kiểm chéo cuboid 3D lên ảnh `cam01/cam03/cam05` | Không chiếu được cuboid gốc (`v2.82.1 < v2.84.0`); extension cũ `v1.4.2` lại dùng ma trận `VF_CALIB` tĩnh nên lệch hoàn toàn, tốn ~15 phút tìm hiểu | Đọc `calib_log.json` / `.jpg.json` theo **từng frame** để chiếu cuboid 3D đúng vị trí trên mọi phiên bản CVAT và hiện bước nhảy calibration ngay trên ảnh | không (từ `v2.84.0` mới chiếu bản gốc, vẫn không vẽ vector độ lệch px hay đo xe đỗ/xe chạy) |
| 2 | Kiểm xác nhận cờ `calib_step` trên `sequence_01` `cam03` (f8–19) và đối chiếu xe đỗ trước/sau bước nhảy | Lướt tay qua 20 frame × 3 camera = 60 khung hình (tốn ~18–25 click), dễ chọn nhầm `track 1` dù `track 1` nằm ngoài FOV của `cam03` | Có bảng đèn tín hiệu `frame × cam`, nút nhảy thẳng tới cờ (`Alt+[/]`) và tự kiểm tra `track_id` có nằm trong góc nhìn camera hay không | không (bản Enterprise có Reports/QA 2D nhưng không có 3D camera-LiDAR residual router) |
| 3 | Sửa thử lỗi LBL `size_drift` của `track 3` đoạn `frame 10–19` (`l: 5.44 -> 4.35 m`, 10 frame) theo yêu cầu Nhánh B | Sửa thủ công từng frame trong CVAT mất ~30–40 thao tác kéo cạnh & căn tâm trên 10 frame (~3 phút), dễ làm lệch đáy Z | Cho phép khóa kích thước `L×W×H` chuẩn từ 1 frame tốt (`Alt+C`) rồi áp hàng loạt lên dải frame `10-19` trong khi giữ nguyên đáy Z và `track_id` | không |
| 4 | Kiểm tra box ma `track 90` (`sequence_04` f4–11) có `0` điểm LiDAR | Phải xoay camera 3D nhiều góc (~8–10 thao tác xoay/zoom) để chắc chắn trong hộp hoàn toàn rỗng | Hiện số điểm LiDAR trên mặt đất ngay trên nhãn cuboid (`⚠ 0pts`) để nhận diện box ma tức thì | không |

---

## Thẻ 1 · Chiếu 3D→2D theo từng frame kèm Vector độ lệch px & Đèn tín hiệu Camera

| Mục | Nội dung |
| --- | --- |
| Nguồn | lỗi nhãn/cảm biến + chỗ đau số 1 & 2 trong nhật ký |
| Lỗi thật hoặc chỗ đau hôm nay | `sequence_01` · `cam03` · frame `8–19` · `calib_step = 1.10°` (xe đỗ `track 2,4,5,6` nhảy từ `1.37 px` lên `18.71 px`, xe chạy `20.53 px`); `sequence_03` · `cam05` · frame `0–9` · `moving_only = 9.7 px` (xe đỗ `1.93 px` vs xe chạy `12.48 px`). Trên CVAT local `v2.82.1`, bản gốc chưa chiếu cuboid 3D lên ảnh camera |
| Họ lỗi | calibration & đồng bộ thời gian |
| Người gán nhãn đang khổ ở đâu | Phải chuyển qua lại giữa file CSV ngoài và CVAT, không nhìn trực tiếp được độ lệch (px) của từng xe trên ảnh để phân biệt nhanh lỗi calibration với lỗi đồng bộ |
| Hành vi mong muốn trong CVAT | Khi mở bất kỳ frame nào trong job 3D, CVAT (hoặc extension tích hợp) tự dùng đúng ma trận ngoại tham số của frame đó để chiếu cuboid lên 3 camera, vẽ vector độ lệch tới box 2D kèm nhãn `px` màu xanh/vàng/đỏ và hiển thị bảng **Đèn tín hiệu Camera** + **Bác sĩ Xe Đỗ / Xe Chạy** ngay trong HUD |
| CVAT hiện có | Từ `v2.84.0` mới chiếu khung dây 3D tĩnh lên ảnh ngữ cảnh (máy local `v2.82.1` chưa có); chưa có lưới `frame × camera` và chưa vẽ độ lệch so với 2D detection |
| Còn thiếu | Chiếu đa camera có đối chiếu 2D–3D & chẩn đoán calib/sync trực tiếp ([cvat#11396](https://github.com/cvat-ai/cvat/issues/11396), [cvat#6417](https://github.com/cvat-ai/cvat/issues/6417)) |
| Tier | ⭐ + ⭐⭐ + 🃏 (ghép *Đèn tín hiệu camera*, *Bác sĩ xe đỗ/xe chạy* và *Extension chiếu per-frame cho CVAT v2.82.1*) |

## Thẻ 2 · Bộ định tuyến lượt mở ảnh có kiểm chứng khả kiến & Flag Navigator (`Alt+[/]`)

| Mục | Nội dung |
| --- | --- |
| Nguồn | chỗ đau số 2 trong nhật ký + sai sót chọn nhầm `track 1` trên `cam03` |
| Lỗi thật hoặc chỗ đau hôm nay | `sequence_01` · `cam03` · `track 1` nằm ngoài khung hình `cam03` (chỉ có xe đỗ `2, 4, 5, 6`), trong khi quỹ mở ảnh cả nhóm chỉ có `30` lượt cho `4 × 20 × 3 = 240` khung hình (`frame × cam`) |
| Họ lỗi | thao tác CVAT / mọi họ lỗi |
| Người gán nhãn đang khổ ở đâu | Lướt tay từng frame mất nhiều click và dễ tiêu phí lượt mở ảnh vào camera mà `track_id` cần kiểm không hề xuất hiện |
| Hành vi mong muốn trong CVAT | Khi nạp `flags_0N.csv` hoặc bundle kiểm định, hệ thống tự xếp hạng danh sách ứng viên `(seq, frame, track_id, cam)` đã kiểm chứng 100% khả kiến trong khung hình, cho phép bấm 1 click (hoặc `Alt+[/]`) nhảy thẳng tới frame nghi ngờ và bấm 1 nút để copy sẵn dòng `audit_log.csv` kèm bộ đếm `X/30` |
| CVAT hiện có | Thanh trượt frame tuần tự và tab Issues chỉ hiện trên job 2D (không hiện trên workspace Standard 3D của `v2.82–v2.85`) |
| Còn thiếu | Bộ định tuyến QA 3D theo mức ưu tiên cờ & phím tắt nhảy giữa các frame nghi ngờ ([cvat#5227](https://github.com/cvat-ai/cvat/issues/5227)) |
| Tier | ⭐⭐ (*Bộ định tuyến lượt mở ảnh*) + 🃏 (*Flag Navigator & Audit Log Copier trong extension*) |

## Thẻ 3 · Khóa kích thước `L×W×H` xuyên frame & Bộ đếm điểm LiDAR chống box ma

| Mục | Nội dung |
| --- | --- |
| Nguồn | lỗi nhãn + chỗ đau số 3 & 4 trong nhật ký |
| Lỗi thật hoặc chỗ đau hôm nay | `sequence_01` · `track 3` · frame `10–19` · `size_drift +25%` (`l: 4.35 -> 5.44 m`, `size_cv = 0.1111`); `sequence_04` · `track 5` · frame `0–19` (`l = 9.50 m`); `sequence_04` · `track 90` · frame `4–11` (`no_support`, `0` điểm LiDAR) |
| Họ lỗi | size drift, size plausible & ghost (`no_support`) |
| Người gán nhãn đang khổ ở đâu | Khi gán nhãn qua 20 frame rất dễ kéo giãn nhầm chiều dài xe hoặc bỏ sót box ma không có điểm LiDAR nâng đỡ, còn sửa tay từng frame thì tốn 30–40 click |
| Hành vi mong muốn trong CVAT | Khi hiển thị cuboid 3D, CVAT đếm trực tiếp số điểm LiDAR trên mặt đất bên trong hộp và gắn huy hiệu đỏ `⚠ <10pts` nếu rỗng (box ma), cảnh báo trục `L/W/H` vượt ngưỡng lớp `Car`, đồng thời cho phép `Alt+C` copy kích thước từ frame chuẩn và áp đồng loạt cho cả dải frame (`10-19`) giữ nguyên đáy Z |
| CVAT hiện có | Cho phép sửa từng cuboid thủ công và nội suy tuyến tính, không có cảnh báo số điểm LiDAR trong box hay khóa kích thước cứng theo track |
| Còn thiếu | Kiểm tra vật lý / điểm nâng đỡ 3D và khóa kích thước vật cứng theo track (ngay cả bản CVAT trả phí cũng chưa có kiểm tra vật lý 3D) |
| Tier | ⭐ (*Khóa kích thước*) + ⭐⭐ (*Máy dò bóng ma*) |

---

## Tính năng đã làm thật: tổ hợp Thẻ 1 + Thẻ 2 + Thẻ 3

Nhóm triển khai đồng bộ 2 lớp dùng chung một công thức hình học (`scripts/day27_geometry.py`):
1. **Công cụ CLI + Dashboard HTML tĩnh (coach chạy lại ngay trên repo)**: `ket-qua/tinh-nang/fusion_audit_pack.py` — tạo `ket-qua/tinh-nang/audit_dashboard.html` (chứa *Đèn tín hiệu Camera*, *Bác sĩ Xe Đỗ / Xe Chạy*, và *Bộ định tuyến lượt mở ảnh có kiểm chứng khả kiến*).
2. **Nâng cấp trực tiếp Chrome Extension `CVAT Lạc Hồng Dark & LiDAR Pro` lên `v1.5.0`** (cài sẵn trên máy người dùng tại `~/Documents/cvat-pro-extension/`, không chứa dữ liệu lớp học): thêm module **Kiểm định Fusion · Day 27** nạp 1-click file bundle JSON xuất ra ngoài repo (`../d27-cvat/sequence_0N_audit_bundle.json`) để chiếu cuboid 3D theo từng frame ngay trên **CVAT `v2.82.1`**, vẽ vector độ lệch `px`, đếm điểm LiDAR chống box ma (`⚠ 0pts`), nhảy cờ `Alt+[/]`, và copy dòng `audit_log.csv`.

**Chạy lại (≤ 5 dòng, từ gốc repo):**

```bash
# Tạo dashboard tổng hợp trên sequence_01..04 (không xuất ảnh hay nhãn gốc vào repo)
python ket-qua/tinh-nang/fusion_audit_pack.py --data data --thresholds ket-qua/thresholds.yaml --out ket-qua/tinh-nang/audit_dashboard.html

# (Tuỳ chọn, ghi ra ngoài repo) Xuất thêm bundle JSON để nạp 1-click vào extension CVAT Lạc Hồng Pro v1.5.0
python ket-qua/tinh-nang/fusion_audit_pack.py --data data --thresholds ket-qua/thresholds.yaml --out ket-qua/tinh-nang/audit_dashboard.html --bundle-dir ../d27-cvat
```

**Đầu ra:**
- `ket-qua/tinh-nang/audit_dashboard.html`: mở bằng bất kỳ trình duyệt nào. Gồm 4 thẻ KPI tổng quan, lưới *Đèn tín hiệu Camera* (`frame × camera` tô xanh/vàng/đỏ cho cả `sequence_01..04`), bảng *Bác sĩ Xe Đỗ / Xe Chạy* kèm chẩn đoán tự động (`Calibration (SNS)` / `Đồng bộ (SNS/PRC)` / `Sạch`), và bảng *Bộ định tuyến lượt mở ảnh* (13 ứng viên ưu tiên, 100% khả kiến).
- `../d27-cvat/sequence_0N_audit_bundle.json` *(nằm ngoài repo)*: nạp vào nút **Nạp JSON/CSV** trong bảng HUD `Lạc Hồng · LiDAR` trên CVAT 3D (`http://localhost:8080/tasks/52/jobs/51`).

**Số đo trước / sau:**

| Sequence | Trước (cách duyệt thủ công / CVAT v2.82.1 gốc) | Sau (có Dashboard + Extension v1.5.0) | Ghi chú |
| --- | --- | --- | --- |
| 01 | 20 frame (60 khung `frame × cam`); CVAT `v2.82.1` không chiếu được 3D→2D; dễ ghi nhầm `track 1` ngoài FOV `cam03`; sửa `track 3` f10–19 tay tốn ~35 click | **2/20 frame** (4/60 khung `frame × cam`, giảm 93.3%); chiếu per-frame khớp `0.00 px` với `day27_geometry.py`; tự chọn đúng `track 2` khả kiến trên `cam03`; sửa `track 3` mất **3 thao tác** (`size_cv: 0.1111 -> 0.0`, `median_residual: 3.7 -> 2.2 px`) | Xác nhận đủ 2/2 cờ (`calib_step`, `size_drift`) + kiểm thử sửa lỗi Nhánh B |
| 02 | 20 frame (60 khung `frame × cam`) không biết sạch thật hay ngưỡng lỏng | **1/20 frame** (2/60 khung `frame × cam`, giảm 96.7%); lưới 60/60 ô xanh (`1.60–3.06 px`) + 2 lượt kiểm chứng `cam01`/`cam05` | Xác nhận sạch thật (0 cờ) |
| 03 | 20 frame (60 khung `frame × cam`) phải tự tính chênh lệch xe chạy − xe đỗ để tách calib vs sync | **3/20 frame** (5/60 khung `frame × cam`, giảm 91.7%); Bác sĩ tự chẩn đoán `cam05` đồng bộ f0–9 (`1.93` vs `12.48 px`) | Xác nhận đủ 4/4 cờ (`moving_only`, `yaw_flip`, 2× `implied_speed`) |
| 04 | 20 frame (60 khung `frame × cam`), phải xoay 3D kiểm box ma `track 90` | **2/20 frame** (2/60 khung `frame × cam`, giảm 96.7%); nhãn `⚠ 0pts` báo tức thì box ma `track 90` và `! (L>6.0)` báo `track 5` (`9.50 m`) | Xác nhận đủ 2/2 cờ (`size_plausible`, `no_support`) |
| **Tổng (01–04)** | **80 frame (240 khung `frame × cam`)** | **8/80 frame (gồm 7 frame xác nhận 8 cờ + 1 frame kiểm chứng seq 02 sạch, giảm 90.0% tổng thể; 13/240 khung `frame × cam`, giảm 94.6%), xác nhận 8/8 cờ đúng trong quỹ 13/30 lượt** | 0/13 ứng viên bị lỗi ngoài góc nhìn camera |

**Giới hạn đã biết:**
- Extension giả định hệ số méo ống kính `D = 0` cho gói Day 27 (giống CVAT gốc); trên camera góc rộng ngoài đời (chưa undistort), hình chiếu gần rìa ảnh vẫn lệch thêm nếu không truyền hệ số méo `D`.
- Chẩn đoán *Bác sĩ Xe Đỗ / Xe Chạy* dựa trên 2D detection đầu vào (`detections_2d.json`); trên detector thực tế có nhiều false positive/missed detection, cần bổ sung ghép Hungarian + ngưỡng IoU thay cho khoảng cách tâm đơn thuần.
- Bộ đếm điểm LiDAR trong extension hoạt động tốt trên điểm đã nạp vào WebGL scene của CVAT (nếu người dùng bật chế độ lọc/giảm mẫu point cloud ở phía server thì số điểm đếm sẽ nhỏ hơn file `.pcd` gốc).
- Tệp `sequence_0N_audit_bundle.json` chỉ dùng cục bộ trên máy duyệt (lưu ngoài repo `../d27-cvat/`), không chạy trên `sequence_05` trước tag `lock-d27`.

**Dùng AI?** Có: dùng trợ lý AI hỗ trợ rà soát mã nguồn `fusion_checks_l2.py`, viết `fusion_audit_pack.py` và mở rộng module Day 27 trong `cvat-pro-extension` (chỉ đưa mã nguồn và số liệu tổng hợp, tuyệt đối không đưa ảnh dữ liệu). Nhóm kiểm chứng lại toàn bộ bằng cách: (1) đối chiếu từng con số trung vị px và khả kiến camera trực tiếp bằng script trên `sequence_01..04`, (2) kiểm thử cú pháp JS (`node --check`) & đóng gói lại extension MV3, (3) kiểm đủ 5 mốc `python -m labkit --checkpoint team/thresholds/flags/holdout/submit` (0 lỗi; lưu ý `tests/test_labkit.py` là unit test dành cho bản mẫu `TEAM.md` chưa điền).

**Tốn lượt mở ảnh?** Không: `fusion_audit_pack.py` và dashboard chỉ tính trên số liệu/hình chiếu (0 lượt). Mọi lượt mở ảnh xác nhận thật trong CVAT đều đã ghi đủ trong `ket-qua/audit_log.csv` (`13/30` lượt cho `sequence_01..04`; tổng toàn đợt kèm hold-out `sequence_05` là `17/30` lượt).
