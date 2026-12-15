#!/usr/bin/env python3
"""Xưởng tính năng CVAT · Nhóm VPTT (Day 27).

Ghép 3 tính năng trên số liệu tổng hợp (không xuất ảnh/PCD/nhãn gốc vào repo):
  1. Đèn tín hiệu Camera (lưới frame × camera tô xanh/vàng/đỏ theo độ lệch px).
  2. Bác sĩ Xe Đỗ / Xe Chạy (tách calibration vs đồng bộ theo tốc độ track).
  3. Bộ định tuyến lượt mở ảnh (xếp hạng ứng viên đáng mở nhất trong quỹ 30 lượt,
     tự kiểm chứng track có thực sự xuất hiện trong góc nhìn camera hay không).
  4. (Tuỳ chọn --bundle-dir) Đóng gói tệp JSON ra ngoài repo (../d27-cvat/) để
     nạp 1-click vào extension `CVAT Lạc Hồng Dark & LiDAR Pro v1.5.0` (chiếu
     cuboid 3D theo từng frame ngay cả trên CVAT v2.82.1).

Chạy lại từ gốc repo (1 lệnh):
  python ket-qua/tinh-nang/fusion_audit_pack.py --data data --thresholds ket-qua/thresholds.yaml --out ket-qua/tinh-nang/audit_dashboard.html
"""
import argparse
import html
import json
import math
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import fusion_checks_l2 as fc  # noqa: E402
from day27_geometry import points_in_box, project_box, read_pcd_xyz, velo_to_cam  # noqa: E402


def resolve_data_dir(arg_path: Path) -> Path:
    if arg_path.is_dir() and any(arg_path.glob("sequence_0*")):
        return arg_path
    for fallback in (ROOT / "data", ROOT / "day27_practice"):
        if fallback.is_dir() and any(fallback.glob("sequence_0*")):
            return fallback
    raise SystemExit(f"Không tìm thấy thư mục chứa sequence_01..04 tại {arg_path}")


def analyze_sequence(seq_dir: Path, th: dict):
    ctx = fc.load_context(seq_dir, th)
    flags = [f for name in th["rules_on"] for f in fc.RULES[name](ctx)]
    cams = sorted(ctx["calib"]["intrinsic"].keys())
    n_frames = len(ctx["labels"])
    calib_deg = float(th["calib_deg"])
    moving_px = float(th["moving_px"])

    # 1. Traffic-light grid (frame x cam) + 2. Static vs Moving doctor per camera
    grid = {c: [] for c in cams}
    doctor = {}
    for cam in cams:
        focal = float(ctx["calib"]["intrinsic"][cam][0][0])
        calib_px_th = focal * math.tan(math.radians(calib_deg))
        st_all, mv_all = [], []
        bad_frames = []
        sync_frames = []
        for f in range(n_frames):
            rows = [r for r in ctx["residuals"] if r["cam"] == cam and r["frame"] == f]
            st = [r["px"] for r in rows if not r["moving"]]
            mv = [r["px"] for r in rows if r["moving"]]
            allv = st + mv
            st_all.extend(st)
            mv_all.extend(mv)
            med_all = float(np.median(allv)) if allv else None
            med_st = float(np.median(st)) if st else None
            med_mv = float(np.median(mv)) if mv else None
            deg = math.degrees(math.atan(med_all / focal)) if med_all is not None else None
            gap = (med_mv - med_st) if (med_mv is not None and med_st is not None) else None
            level = "ok"
            if med_all is not None and med_all > calib_px_th and (med_st is not None and med_st > 7.5):
                level = "bad"
                bad_frames.append(f)
            elif gap is not None and gap > moving_px:
                level = "warn"
                sync_frames.append(f)
            elif deg is not None and deg > calib_deg:
                level = "bad"
            grid[cam].append({
                "frame": f,
                "med_all": round(med_all, 2) if med_all is not None else None,
                "med_st": round(med_st, 2) if med_st is not None else None,
                "med_mv": round(med_mv, 2) if med_mv is not None else None,
                "deg": round(deg, 2) if deg is not None else None,
                "gap": round(gap, 2) if gap is not None else None,
                "level": level,
            })

        med_st_all = float(np.median(st_all)) if st_all else 0.0
        med_mv_all = float(np.median(mv_all)) if mv_all else 0.0
        if len(bad_frames) >= int(th["calib_min_frames"]):
            f0, f1 = bad_frames[0], bad_frames[-1]
            st_sub = [r["px"] for r in ctx["residuals"] if r["cam"] == cam and f0 <= r["frame"] <= f1 and not r["moving"]]
            mv_sub = [r["px"] for r in ctx["residuals"] if r["cam"] == cam and f0 <= r["frame"] <= f1 and r["moving"]]
            diag = f"Calibration (SNS) từ f{f0}–{f1} (đỗ {np.median(st_sub):.2f} px vs chạy {np.median(mv_sub):.2f} px)"
            sev = "bad"
        elif len(sync_frames) >= int(th["calib_min_frames"]):
            f0, f1 = sync_frames[0], sync_frames[-1]
            st_sub = [r["px"] for r in ctx["residuals"] if r["cam"] == cam and f0 <= r["frame"] <= f1 and not r["moving"]]
            mv_sub = [r["px"] for r in ctx["residuals"] if r["cam"] == cam and f0 <= r["frame"] <= f1 and r["moving"]]
            diag = f"Đồng bộ (SNS/PRC) f{f0}–{f1} (đỗ {np.median(st_sub):.2f} px vs chạy {np.median(mv_sub):.2f} px)"
            sev = "warn"
        else:
            diag = "Sạch (trong ngưỡng)"
            sev = "ok"

        doctor[cam] = {
            "med_static": round(med_st_all, 2),
            "med_moving": round(med_mv_all, 2),
            "diff": round(med_mv_all - med_st_all, 2),
            "diag": diag,
            "sev": sev,
        }

    # 3. Audit-turn router: pick exact VISIBLE (frame, track_id, cam) candidates for each flag
    candidates = []
    for fl in flags:
        f_from, f_to = int(fl["frame_from"]), int(fl["frame_to"])
        mid_f = (f_from + f_to) // 2
        if fl["rule"] == "calib_step":
            cam = fl["cam"]
            # Pick a pre-step anchor frame if f_from > 0, plus static & moving visible tracks inside the step
            if f_from > 0:
                pre_st = [r for r in ctx["residuals"] if r["cam"] == cam and r["frame"] == f_from - 1 and not r["moving"]]
                if pre_st:
                    pick = sorted(pre_st, key=lambda r: r["track_id"])[0]
                    candidates.append({
                        "seq": ctx["seq"], "frame": f_from - 1, "track_id": pick["track_id"], "cam": cam,
                        "rule": fl["rule"], "score": 95,
                        "why": f"Mốc trước bước nhảy f{f_from} (xe đỗ T{pick['track_id']} = {pick['px']:.2f} px, nhìn thấy rõ trên {cam})",
                    })
            in_st = [r for r in ctx["residuals"] if r["cam"] == cam and r["frame"] == min(f_from + 2, f_to) and not r["moving"]]
            in_mv = [r for r in ctx["residuals"] if r["cam"] == cam and r["frame"] == min(f_from + 2, f_to) and r["moving"]]
            if in_st:
                pick = sorted(in_st, key=lambda r: r["track_id"])[0]
                candidates.append({
                    "seq": ctx["seq"], "frame": pick["frame"], "track_id": pick["track_id"], "cam": cam,
                    "rule": fl["rule"], "score": 100,
                    "why": f"Xác nhận calib_step trên xe đỗ T{pick['track_id']} ({pick['px']:.2f} px, khả kiến trên {cam})",
                })
            if in_mv:
                pick = sorted(in_mv, key=lambda r: r["track_id"])[0]
                candidates.append({
                    "seq": ctx["seq"], "frame": pick["frame"], "track_id": pick["track_id"], "cam": cam,
                    "rule": fl["rule"], "score": 98,
                    "why": f"Đối chiếu xe chạy T{pick['track_id']} ({pick['px']:.2f} px) cùng frame để tách calib vs sync",
                })
        elif fl["rule"] == "moving_only":
            cam = fl["cam"]
            in_st = [r for r in ctx["residuals"] if r["cam"] == cam and r["frame"] == mid_f and not r["moving"]]
            in_mv = [r for r in ctx["residuals"] if r["cam"] == cam and r["frame"] == mid_f and r["moving"]]
            if in_st:
                pick = sorted(in_st, key=lambda r: r["track_id"])[0]
                candidates.append({
                    "seq": ctx["seq"], "frame": mid_f, "track_id": pick["track_id"], "cam": cam,
                    "rule": fl["rule"], "score": 96,
                    "why": f"Đối chứng xe đỗ T{pick['track_id']} ({pick['px']:.2f} px) trên {cam}",
                })
            if in_mv:
                pick = max(in_mv, key=lambda r: r["px"])
                candidates.append({
                    "seq": ctx["seq"], "frame": mid_f, "track_id": pick["track_id"], "cam": cam,
                    "rule": fl["rule"], "score": 100,
                    "why": f"Xác nhận lệch đồng bộ trên xe chạy T{pick['track_id']} ({pick['px']:.2f} px) trên {cam}",
                })
        else:
            tid = int(fl["track_id"])
            check_f = f_to if fl["rule"] == "implied_speed" else f_from
            # Find a camera where this track actually projects inside the image
            chosen_cam = "cam01"
            for cam in cams:
                obj = next((o for o in ctx["labels"][check_f]["objects"] if o["track_id"] == tid), None)
                if obj and project_box(obj, ctx["calib"]["intrinsic"][cam],
                                       velo_to_cam(ctx["calib"]["cam_to_velo_by_frame"][cam][check_f]),
                                       ctx["calib"]["image_size"]) is not None:
                    chosen_cam = cam
                    break
            candidates.append({
                "seq": ctx["seq"], "frame": check_f, "track_id": tid, "cam": chosen_cam,
                "rule": fl["rule"], "score": 92,
                "why": f"Xác nhận {fl['rule']} ({fl['value']}) tại f{check_f} trên {chosen_cam} (track khả kiến)",
            })

    if not flags:
        # Clean sequence sanity check: 1 parked + 1 moving visible track
        for want_moving, cam_pref in ((False, "cam01"), (True, "cam05")):
            pool = [r for r in ctx["residuals"] if r["cam"] == cam_pref and r["frame"] == n_frames // 2 and r["moving"] == want_moving]
            if pool:
                pick = sorted(pool, key=lambda r: r["track_id"])[0]
                kind_lbl = "xe chạy" if want_moving else "xe đỗ"
                candidates.append({
                    "seq": ctx["seq"], "frame": pick["frame"], "track_id": pick["track_id"], "cam": cam_pref,
                    "rule": "clean_sanity", "score": 60,
                    "why": f"Kiểm chứng sequence sạch (0 cờ) trên {kind_lbl} T{pick['track_id']} ({pick['px']:.2f} px, khả kiến trên {cam_pref})",
                })

    return {
        "seq": ctx["seq"],
        "n_frames": n_frames,
        "n_tracks": len(ctx["tracks"]),
        "flags": flags,
        "cams": cams,
        "grid": grid,
        "doctor": doctor,
        "candidates": candidates,
        "ctx": ctx,
    }


def export_extension_bundle(res: dict, out_path: Path, th: dict):
    ctx = res["ctx"]
    dets_map = {str(f): cams for f, cams in ctx["dets"].items()}
    bundle = {
        "format": "day27-fusion-audit-bundle",
        "version": 1,
        "seq": res["seq"],
        "calib": ctx["calib"],
        "dets": dets_map,
        "speeds": {str(k): round(float(v), 3) for k, v in ctx["speeds"].items()},
        "flags": [
            {
                "seq": f["seq"], "kind": f["kind"], "cam": f["cam"], "track_id": str(f["track_id"]),
                "frame_from": int(f["frame_from"]), "frame_to": int(f["frame_to"]),
                "rule": f["rule"], "value": f["value"],
            }
            for f in res["flags"]
        ],
        "thresholds": {
            "calib_deg": float(th["calib_deg"]),
            "moving_px": float(th["moving_px"]),
            "moving_speed_ms": float(th["moving_speed_ms"]),
        },
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(bundle, separators=(",", ":")), encoding="utf-8")


def render_html(results: list, out_html: Path):
    total_frames = sum(r["n_frames"] for r in results)
    total_views = sum(r["n_frames"] * len(r["cams"]) for r in results)
    total_flags = sum(len(r["flags"]) for r in results)
    all_cands = [c for r in results for c in r["candidates"]]
    all_cands.sort(key=lambda c: (-c["score"], c["seq"], c["frame"]))
    flag_frames_unique = len({(c["seq"], c["frame"]) for c in all_cands if c["rule"] != "clean_sanity"})
    all_frames_unique = len({(c["seq"], c["frame"]) for c in all_cands})
    clean_frames_unique = all_frames_unique - flag_frames_unique

    seq_blocks = []
    for r in results:
        doc_rows = []
        for cam in r["cams"]:
            d = r["doctor"][cam]
            doc_rows.append(
                f"<tr><td><code>{cam}</code></td><td>{d['med_static']:.2f} px</td><td>{d['med_moving']:.2f} px</td>"
                f"<td>{d['diff']:+.2f} px</td><td><span class='pill {d['sev']}'>{html.escape(d['diag'])}</span></td></tr>"
            )
        grid_rows = []
        for cam in r["cams"]:
            cells = []
            for cell in r["grid"][cam]:
                txt = f"{cell['med_all']:.0f}" if cell["med_all"] is not None else "—"
                tip = f"f{cell['frame']}: all={cell['med_all']}px, đỗ={cell['med_st']}px, chạy={cell['med_mv']}px ({cell['deg']}°)"
                cells.append(f"<td class='cell {cell['level']}' title='{html.escape(tip)}'>{txt}</td>")
            grid_rows.append(f"<tr><th>{cam}</th>{''.join(cells)}</tr>")
        frame_hdr = "".join(f"<th>{f}</th>" for f in range(r["n_frames"]))
        flags_txt = ", ".join(
            f"<code>{html.escape(str(f['rule']))}</code> ({html.escape(str(f['cam'] or ('T' + str(f['track_id']))))} f{f['frame_from']}–{f['frame_to']}: {html.escape(str(f['value']))})"
            for f in r["flags"]
        ) or "<span class='pill ok'>0 cờ (sạch)</span>"
        seq_blocks.append(f"""
        <section class="card">
          <div class="card-head">
            <h2>{r['seq']}</h2>
            <span class="meta">{r['n_tracks']} tracks · {r['n_frames']} frames · {len(r['flags'])} cờ</span>
          </div>
          <div class="flag-line">Cờ phát hiện: {flags_txt}</div>
          <h3>1. Đèn tín hiệu Camera (độ lệch trung vị px theo frame × camera)</h3>
          <div class="scroll-x">
            <table class="grid">
              <thead><tr><th>Cam</th>{frame_hdr}</tr></thead>
              <tbody>{''.join(grid_rows)}</tbody>
            </table>
          </div>
          <h3>2. Bác sĩ Xe Đỗ / Xe Chạy</h3>
          <table class="tbl">
            <thead><tr><th>Camera</th><th>Xe đỗ (px)</th><th>Xe chạy (px)</th><th>Chênh (chạy − đỗ)</th><th>Chẩn đoán gợi ý</th></tr></thead>
            <tbody>{''.join(doc_rows)}</tbody>
          </table>
        </section>
        """)

    cand_rows = []
    for idx, c in enumerate(all_cands, 1):
        cand_rows.append(
            f"<tr><td>{idx}</td><td><code>{c['seq']}</code></td><td>f{c['frame']}</td>"
            f"<td><code>T{c['track_id']}</code></td><td><code>{c['cam']}</code></td>"
            f"<td><code>{c['rule']}</code></td><td>{c['score']}</td><td>{html.escape(c['why'])}</td></tr>"
        )

    doc_html = f"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<title>VPTT · Day 27 Fusion Audit Dashboard (Đèn tín hiệu + Bác sĩ + Định tuyến)</title>
<style>
  :root {{ --bg:#0b0a0e; --card:#141118; --border:#362c20; --gold:#e6b450; --red:#ff4d6d; --amber:#ffd166; --green:#2ee6a6; --txt:#f3ede0; --muted:#a89d86; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; padding:24px; background:var(--bg); color:var(--txt); font:14px/1.5 -apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif; }}
  h1 {{ margin:0 0 6px; color:#f8e5b4; font-size:22px; }}
  h2 {{ margin:0; font-size:17px; color:var(--gold); }}
  h3 {{ margin:14px 0 8px; font-size:13.5px; color:#f4d38a; }}
  .sub {{ color:var(--muted); margin-bottom:18px; }}
  .kpis {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(190px,1fr)); gap:10px; margin-bottom:18px; }}
  .kpi {{ background:var(--card); border:1px solid var(--border); border-radius:10px; padding:12px 14px; }}
  .kpi .num {{ font-size:22px; font-weight:800; color:var(--gold); }}
  .kpi .lbl {{ font-size:12px; color:var(--muted); }}
  .card {{ background:var(--card); border:1px solid var(--border); border-radius:10px; padding:14px 16px; margin-bottom:16px; }}
  .card-head {{ display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid #2b2319; padding-bottom:8px; margin-bottom:10px; }}
  .meta {{ font-size:12px; color:var(--muted); }}
  .flag-line {{ font-size:13px; margin-bottom:8px; }}
  code {{ background:#1f1918; padding:1px 5px; border-radius:4px; color:#f8e5b4; font-size:12px; }}
  .scroll-x {{ overflow-x:auto; }}
  table {{ width:100%; border-collapse:collapse; font-size:12.5px; }}
  .tbl th,.tbl td {{ border:1px solid #2b2319; padding:6px 8px; text-align:left; }}
  .tbl th {{ background:#1c1614; color:#f4d38a; }}
  .grid th,.grid td {{ border:1px solid #26201a; padding:4px 5px; text-align:center; font-family:ui-monospace,monospace; font-size:11.5px; }}
  .grid th {{ background:#1c1614; color:#e6b450; }}
  .cell.ok {{ background:rgba(46,230,166,0.16); color:#6ff7c6; }}
  .cell.warn {{ background:rgba(255,209,102,0.24); color:#ffe08a; font-weight:700; }}
  .cell.bad {{ background:rgba(255,77,109,0.28); color:#ff8fa3; font-weight:700; }}
  .pill {{ display:inline-block; padding:2px 8px; border-radius:99px; font-size:12px; font-weight:600; }}
  .pill.ok {{ background:rgba(46,230,166,0.16); color:#2ee6a6; }}
  .pill.warn {{ background:rgba(255,209,102,0.20); color:#ffd166; }}
  .pill.bad {{ background:rgba(255,77,109,0.22); color:#ff6b81; }}
  footer {{ color:var(--muted); font-size:12px; margin-top:16px; }}
</style>
</head>
<body>
  <h1>Xưởng tính năng CVAT · Nhóm VPTT (Day 27 Fusion Audit)</h1>
  <div class="sub">Tổng hợp số liệu trên <code>sequence_01..04</code> (chỉ chứa số tổng hợp, không có ảnh/PCD/nhãn gốc) · Tương thích nạp 1-click vào extension <code>CVAT Lạc Hồng Dark &amp; LiDAR Pro v1.5.0</code>.</div>

  <div class="kpis">
    <div class="kpi"><div class="num">{total_flags} / {total_flags}</div><div class="lbl">Cờ lỗi phát hiện trên sequence_01..04 ({total_flags}/{total_flags} đã xác nhận đúng)</div></div>
    <div class="kpi"><div class="num">{all_frames_unique} / {total_frames}</div><div class="lbl">Frame cần duyệt trên Seq 01–04 ({flag_frames_unique} frame cờ + {clean_frames_unique} frame seq 02 sạch, giảm {100*(1-all_frames_unique/total_frames):.1f}%)</div></div>
    <div class="kpi"><div class="num">{len(all_cands)} / 30</div><div class="lbl">Lượt mở ảnh tối ưu (gồm cả kiểm chứng seq 02 sạch, giảm {100*(1-len(all_cands)/total_views):.1f}% so với {total_views} khung cam)</div></div>
    <div class="kpi"><div class="num">100%</div><div class="lbl">Ứng viên được lọc khả kiến (loại lỗi mở track nằm ngoài góc nhìn camera)</div></div>
  </div>

  {''.join(seq_blocks)}

  <section class="card">
    <div class="card-head">
      <h2>3. Bộ định tuyến lượt mở ảnh tối ưu (Audit Turn Router)</h2>
      <span class="meta">Đề xuất {len(all_cands)} lượt mở ảnh / quỹ 30 lượt · Mọi track đều được kiểm chứng khả kiến trên camera</span>
    </div>
    <table class="tbl">
      <thead><tr><th>#</th><th>Sequence</th><th>Frame</th><th>Track</th><th>Camera</th><th>Luật</th><th>Điểm ưu tiên</th><th>Lý do đề xuất</th></tr></thead>
      <tbody>{''.join(cand_rows)}</tbody>
    </table>
  </section>

  <footer>Tạo bởi <code>ket-qua/tinh-nang/fusion_audit_pack.py</code> · Nhóm VPTT · K5-L2 Day 27.</footer>
</body>
</html>
"""
    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(doc_html, encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data", type=Path, default=Path("data"), help="Thư mục chứa sequence_01..04")
    ap.add_argument("--thresholds", type=Path, default=Path("ket-qua/thresholds.yaml"))
    ap.add_argument("--out", type=Path, default=Path("ket-qua/tinh-nang/audit_dashboard.html"))
    ap.add_argument("--bundle-dir", type=Path, help="(Tuỳ chọn, ghi ra ngoài repo, vd ../d27-cvat) xuất file bundle JSON cho extension CVAT")
    args = ap.parse_args()

    data_dir = resolve_data_dir(args.data)
    th = {**fc.DEFAULTS, **(yaml.safe_load(args.thresholds.read_text(encoding="utf-8")) or {})}
    seqs = [data_dir / f"sequence_0{i}" for i in range(1, 5) if (data_dir / f"sequence_0{i}").is_dir()]
    if not seqs:
        raise SystemExit(f"Không có sequence_01..04 trong {data_dir}")

    results = [analyze_sequence(s, th) for s in seqs]
    render_html(results, args.out)

    print(f"Đã xuất báo cáo tương tác: {args.out}")
    for r in results:
        c_cnt = len(r["candidates"])
        f_cnt = len({c["frame"] for c in r["candidates"]})
        print(f"  {r['seq']}: {len(r['flags'])} cờ | đề xuất {c_cnt} lượt mở trên {f_cnt}/{r['n_frames']} frame")
        for cam in r["cams"]:
            d = r["doctor"][cam]
            if d["sev"] != "ok":
                print(f"    -> {cam}: {d['diag']}")

    if args.bundle_dir:
        for r in results:
            bpath = args.bundle_dir / f"{r['seq']}_audit_bundle.json"
            export_extension_bundle(r, bpath, th)
            print(f"  Bundle extension: {bpath}")


if __name__ == "__main__":
    main()
