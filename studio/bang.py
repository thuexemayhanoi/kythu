"""Bảng theo dõi sản xuất (Production Dashboard): một trang HTML tự đủ, mở thẳng bằng trình duyệt, không cần máy chủ."""
import html
import json
from pathlib import Path

from . import GOC, PHIEN_BAN, doc
from .kiem import THANG

MAU = {"PASS": "#3f8f63", "CHỜ DUYỆT HÌNH": "#b98a2c", "HOLD": "#b5402f", "CHƯA ĐẠT": "#b5402f", "LỖI": "#b5402f"}
e = lambda s: html.escape(str(s))


def _tep(f): return doc(f) if Path(f).exists() else {}


def ghi_bang(ra=None, tep=None):
    ra = Path(ra or GOC / "ra"); vs = [(doc(f), _tep(f.parent / "qa-report.json"), f.parent) for f in sorted(ra.glob("*/manifest.json"))]; ma = _tep(GOC / "bao-cao/test-studio.json"); cong = _tep(GOC / "bao-cao/cong-studio.json"); hs = _tep(GOC / "bao-cao/hieu-suat-studio.json")
    import csv
    f = GOC / "studio/master-matrix/tai-san.csv"; ts = list(csv.DictReader(open(f, encoding="utf-8-sig"))) if f.exists() else []; nhom = {}
    for a in ts: nhom.setdefault(a["nhom"], []).append(int(a["diem_qa"]))
    o = [("Video đã dựng", len(vs)), ("PASS", sum(m["trang_thai"] == "PASS" for m, _, _ in vs)), ("Đang giữ", sum(m["trang_thai"] in ("HOLD", "CHƯA ĐẠT") for m, _, _ in vs)), ("Tài sản đạt", f"{sum(int(a['diem_qa']) == 100 for a in ts)}/{len(ts)}"), ("Test đạt", f"{ma.get('dat', 0)}/{ma.get('tong', 0)}"), ("Cổng 100 ván", "đạt" if cong.get("dat") else "chưa")]
    the = "".join(f"<div class=o><b>{e(v)}</b><span>{e(k)}</span></div>" for k, v in o); hang = ""
    for m, q, p in vs:
        muc = "".join(f"<td>{v['diem']:g}<small>/{v['toi_da']}</small></td>" for v in q.get("diem", {}).values()); hang += f"<tr><th scope=row>{e(m['tieu_de'])}<small>{e(m['ma'])}</small></th><td><span class=tt style='background:{MAU.get(m['trang_thai'], '#666')}'>{e(m['trang_thai'])}</span></td><td class=n>{m['diem']:g}</td>{muc}<td>{m['giay']:.0f} s</td><td>{m['hieu_suat']['tong_giay']:.0f} s</td></tr>" + (f"<tr class=h><td colspan={6 + len(THANG)}>{e('; '.join(m['hold']))}</td></tr>" if m["hold"] else "")
    dau = "".join(f"<th>{e(k)}</th>" for k in ("Luật", "Thiết kế", "Chuyển động", "Hiệu ứng", "Phân tích", "Lời", "Giọng", "Đồng bộ", "Âm thanh", "Kỹ thuật")); tsan = "".join(f"<tr><th scope=row>{e(k)}</th><td>{len(v)}</td><td>{sum(x == 100 for x in v)}</td></tr>" for k, v in nhom.items()); hsu = "".join(f"<tr><th scope=row>{e(r['kho'])}, {r['giay_hinh']} giây</th><td>{r['giay_dung']} s</td><td>{r['khung_moi_giay']}</td><td>{r['ram_mb_moi_tien_trinh']} MB x {r['tien_trinh']}</td><td>{r['cpu_phan_tram']}%</td><td>{r['mb']} MB</td></tr>" for r in hs.get("ket_qua", []))
    s = f"""<!doctype html><html lang=vi><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Kỳ Thủ Studio</title><style>
:root{{--n:#f4f1e8;--c:#1d2422;--v:#d9d2bf;--p:#fffdf6;--m:#5d6a63}}@media(prefers-color-scheme:dark){{:root{{--n:#14191a;--c:#ece6d6;--v:#333c3b;--p:#1c2324;--m:#9fada6}}}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--n);color:var(--c);font:16px/1.5 system-ui,sans-serif;padding:24px max(16px,calc((100vw - 1180px)/2))}}h1{{font-size:28px;margin:0 0 4px}}h2{{font-size:19px;margin:36px 0 10px}}p{{margin:0;color:var(--m)}}
.oo{{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:1px;background:var(--v);border:1px solid var(--v);margin-top:20px}}.o{{background:var(--p);padding:14px 16px}}.o b{{display:block;font-size:26px;font-variant-numeric:tabular-nums}}.o span{{color:var(--m);font-size:14px}}
.c{{overflow-x:auto;border:1px solid var(--v);background:var(--p)}}table{{border-collapse:collapse;width:100%;font-size:14px;font-variant-numeric:tabular-nums}}th,td{{padding:9px 12px;text-align:left;border-bottom:1px solid var(--v);white-space:nowrap}}thead th{{color:var(--m);font-weight:600}}th small,td small{{color:var(--m);font-weight:400}}th[scope=row] small{{display:block}}.n{{font-weight:700;font-size:17px}}.tt{{color:#fff;padding:3px 9px;font-size:13px}}.h td{{color:#b5402f;white-space:normal}}
</style><h1>Kỳ Thủ Studio</h1><p>Phiên bản {PHIEN_BAN}. Số liệu đọc từ manifest và báo cáo QA, không nhập tay.</p><div class=oo>{the}</div>
<h2>Video</h2><div class=c><table><thead><tr><th>Tập</th><th>Trạng thái</th><th>Điểm</th>{dau}<th>Dài</th><th>Thời gian làm</th></tr></thead><tbody>{hang or '<tr><td colspan=15>Chưa có video nào. Chạy: python3 -m studio lam --van TH02</td></tr>'}</tbody></table></div>
<h2>Tài sản dùng chung</h2><div class=c><table><thead><tr><th>Nhóm</th><th>Số lượng</th><th>Thử đạt</th></tr></thead><tbody>{tsan}</tbody></table></div>
<h2>Hiệu suất dựng hình</h2><div class=c><table><thead><tr><th>Bài đo</th><th>Thời gian</th><th>Khung mỗi giây</th><th>RAM</th><th>CPU</th><th>Dung lượng</th></tr></thead><tbody>{hsu}</tbody></table></div></html>"""
    tep = Path(tep or ra / "bang-theo-doi.html"); tep.parent.mkdir(parents=True, exist_ok=True); tep.write_text(s, "utf-8"); return tep


def tom_tat(ra, tep):
    """Bảng điểm dạng Markdown cho trang tóm tắt của GitHub Actions."""
    d = ["## Kỳ Thủ Studio", "", "| Video | Trạng thái | Điểm | Dài | Thời gian làm | Giữ vì |", "|---|---|---|---|---|---|"]
    for f in sorted(Path(ra).glob("*/manifest.json")): m = doc(f); q = _tep(f.parent / "qa-report.json"); d.append(f"| {m['ma']} | {m['trang_thai']} | {m['diem']:g}/{q.get('toi_da', 100)} | {m['giay']:.1f} giây | {m['hieu_suat']['tong_giay']:.0f} giây | {'; '.join(m['hold']) or 'không'} |")
    d += ["", "CHỜ DUYỆT HÌNH: máy đã chấm xong phần của máy, còn 13 điểm cần người xem hình. Tải video ở mục Artifacts bên dưới."]
    with open(tep, "a", encoding="utf-8") as g: g.write("\n".join(d) + "\n")
