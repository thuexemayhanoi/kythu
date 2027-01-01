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


def ghi_bao_cao():
    """Viết docs/BAO-CAO-STUDIO.md và docs/HIEU-SUAT.md từ số liệu đã đo. Đừng sửa tay, chạy lại là mất."""
    import csv
    b = GOC / "bao-cao"; vs = _tep(b / "video-mau.json") or []; t = _tep(b / "test-studio.json"); c = _tep(b / "cong-studio.json"); h = _tep(b / "hieu-suat-studio.json"); k = _tep(b / "kieu-da-thu.json"); f = GOC / "studio/master-matrix/tai-san.csv"; ts = list(csv.DictReader(open(f, encoding="utf-8-sig"))) if f.exists() else []; nhom = {}; TM = {"co-vua": "Cờ vua", "co-tuong": "Cờ tướng", "co-up": "Cờ úp"}; KH = {"doc": "dọc", "ngang": "ngang"}; ng = [doc(x) for x in sorted((GOC / "studio/duyet").glob("*.json"))]; phieu = {x["ma"]: x for x in ng}
    for a in ts: nhom.setdefault(a["nhom"], []).append(a["diem_qa"] == "100")
    d = ["# Báo cáo QA của KỲ THỦ STUDIO", "", "File này do `python3 -m studio bao-cao` ghi ra từ số đo trong `bao-cao/`. Muốn đổi số thì đo lại, đừng sửa tay.", "", "## Video mẫu và clip kênh", "", "| Video | Trạng thái | Điểm | Dài | Dung lượng | Độ to | Đỉnh thật |", "|---|---|---|---|---|---|---|"] + [f"| {TM[v['mon']]}, {KH.get(v['kho'], v['kho'])} (`{v['ma']}`) | {v['trang_thai']} | {v['diem']:g} | {v['giay']:.1f} giây | {v['mb']} MB | {v['lufs']} LUFS | {v['dinh_dbtp']} dBTP |" for v in vs]
    if vs: d += ["", "Từng mục:", "", "| Mục | " + " | ".join(f"{TM[v['mon']]} {KH.get(v['kho'], v['kho'])}" for v in vs) + " |", "|---|" + "---|" * len(vs)] + [f"| {m} | " + " | ".join(v["theo_muc"][m] for v in vs) + " |" for m in vs[0]["theo_muc"]] + ["", "Mất điểm ở đâu, tính cả phần chấm bằng mắt:", "", "| Video | Máy đo | Thiết kế | Chuyển động | Hiệu ứng |", "|---|---|---|---|---|"] + [f"| {TM[v['mon']]} {KH.get(v['kho'], v['kho'])} | {'; '.join(x for x in v['mat_diem'] if not x.startswith('Duyệt bằng mắt')) or 'không mất'} | " + " | ".join(f"{phieu[v['ma']][k]:g}/{mx}" for k, mx in (("thiet_ke", 6), ("chuyen_dong", 4), ("hieu_ung", 3))) + " |" for v in vs if v["ma"] in phieu] + ["", "Người duyệt ghi:", ""] + [f"- {x}." for x in dict.fromkeys(g for p in ng for g in p["ghi_chu"].values())]
    d += ["", "87 điểm do máy đo trên `video.mp4`. 13 điểm nhìn bằng mắt lấy từ phiếu trong `studio/duyet/`, người duyệt ghi trong phiếu: " + (", ".join(sorted({x["nguoi"] for x in ng})) or "chưa có") + "."]
    d += ["", "## Test", "", f"{t.get('dat', 0)}/{t.get('tong', 0)} test đạt" + (f", hỏng: {', '.join(t['hong'])}" if t.get("hong") else "") + f". Bộ kiểm của skill bình luận: {t.get('skill_kiem_thu', 'chưa chạy')}.", "", "## Cổng QA trước khi chạy loạt", "", "| Môn | Ván đi lại | Nước | Lỗi |", "|---|---|---|---|"] + [f"| {TM[m]} | {x['van']}{', ' + str(x['van_khac_nhau']) + ' ván khác nhau' if 'van_khac_nhau' in x else ', sinh ngẫu nhiên'} | {f"{x['nuoc']:,}".replace(',', '.')} | {x['so_loi']} |" for m, x in c.get("mon", {}).items()]
    d += ["", "## Tài sản", "", f"{sum(a['diem_qa'] == '100' for a in ts)}/{len(ts)} tài sản đạt mọi phép thử. Mỗi tài sản được vẽ hoặc phát thử thật. Danh sách: `studio/master-matrix/MASTER-MATRIX.xlsx`.", "", "| Nhóm | Số lượng | Đạt |", "|---|---|---|"] + [f"| {a} | {len(x)} | {sum(x)} |" for a, x in nhom.items()]
    if k: d += ["", "## Mười kiểu video đã thử tới đâu", "", "| Kiểu | Đã dựng thật | Kết quả |", "|---|---|---|"] + [f"| `{x['kieu']}` | {x['thu']} | {x['ket_qua']} |" for x in k]
    d += ["", "## Hạn chế còn lại", ""] + [f"- {x}" for x in _tep(b / "han-che.json") or []]; (GOC / "docs/BAO-CAO-STUDIO.md").write_text("\n".join(d) + "\n", "utf-8")
    e_ = ["# Hiệu suất", "", "File này do `python3 -m studio bao-cao` ghi ra. Đo lại bằng `python3 -m studio do`.", ""]
    for x in h.get("may_do", [h] if h else []): e_ += [f"## {x.get('ten', 'Máy đo')}", "", f"{x['may']['nhan']} nhân {x['may']['cpu']}, không GPU. {x['cach_do']}.", "", "| Khổ | Hình | Dựng mất | Khung mỗi giây | So với thời gian thực | RAM mỗi tiến trình | Tiến trình | CPU | Dung lượng |", "|---|---|---|---|---|---|---|---|---|"] + [f"| {r['kho']} | {r['giay_hinh']} giây | {r['giay_dung']} giây | {r['khung_moi_giay']} | {r['nhanh_hon_thoi_gian_thuc']} lần | {r['ram_mb_moi_tien_trinh']} MB | {r['tien_trinh']} | {r['cpu_phan_tram']}% | {r['mb']} MB |" for r in x["ket_qua"]] + ["", x.get("ghi_chu", ""), ""]
    if vs: e_ += ["## Cả dây chuyền, sáu video mẫu", "", "| Video | Dựng hình | Cả dây chuyền |", "|---|---|---|"] + [f"| {TM[v['mon']]} {KH.get(v['kho'], v['kho'])} | {v['giay_dung_hinh']} giây | {v['tong_giay']:.0f} giây |" for v in vs] + ["", "Số này là khi phân tích engine và giọng đọc đã có trong cache. Làm lần đầu trên GitHub, một video cờ tướng một phút mất 234 giây, trong đó phân tích mức `deep` 120 giây và đọc giọng 22 giây."]
    (GOC / "docs/HIEU-SUAT.md").write_text("\n".join(e_) + "\n", "utf-8"); return "docs/BAO-CAO-STUDIO.md, docs/HIEU-SUAT.md"
