"""Bảng clip của kênh (Channel Matrix). Nguồn gốc duy nhất là kenh/clip.csv, mỗi dòng một clip; Excel chỉ là bản xuất ra để xem.

  python3 -m studio kenh                     tình trạng ba môn, clip kế tiếp
  python3 -m studio kenh tiep 6 [--mon co-up]   sáu clip kế tiếp, xoay vòng ba môn
  python3 -m studio kenh xem KV002           thẻ clip
  python3 -m studio kenh viet KV002          hồ sơ viết lời: từng nước, điểm máy, đòn, ô bàn cờ
  python3 -m studio kenh lam KV002 KU004     dựng ngay trên máy này
  python3 -m studio kenh day KV002 KU004     ghi studio/yeu-cau.json, push là GitHub dựng
  python3 -m studio kenh kiem | xuat         soát cả bảng | ghi kenh/MATRIX-KENH.xlsx

Cột và quy ước: docs/LENH-KENH.md. Tình trạng không ghi tay: suy từ kịch bản, phiếu duyệt hình và cột link."""
import csv
import json
import re
from functools import lru_cache
from pathlib import Path

from . import GOC, LoiStudio, doc, ghi
from .van import MON, Van, tim

K = GOC / "kenh"; DAU = {"KV": "co-vua", "KT": "co-tuong", "KU": "co-up"}; MA = re.compile(r"K[VTU]\d{3}")
COT = ["ma", "mon", "dang", "nhom", "van", "luot_tu", "luot_den", "luot_chot", "ten_tap", "tieu_de", "moc", "bia", "y_chinh", "cau_do", "tu_khoa", "luot_tim", "kieu", "luu_y", "goc", "link"]
DANG = {"tran": "Ván thật", "may": "Ván máy đấu máy", "bay": "Bẫy, biến lý thuyết", "the": "Thế cờ, luật cờ", "y-tuong": "Mới có ý tưởng"}
BAC = ["CẦN THẾ", "SẴN", "CÓ LỜI", "ĐÃ DUYỆT", "ĐÃ ĐĂNG"]
la_ma = lambda s: bool(MA.fullmatch(str(s)))


def _csv(f): return list(csv.reader(Path(f).read_text("utf-8-sig").splitlines(keepends=True)))


@lru_cache(1)
def bang(): h, *ds = _csv(K / "clip.csv"); return [dict(zip(h, d)) for d in ds]


def the(ma): return next((c for c in bang() if c["ma"] == ma), None) or (_ for _ in ()).throw(LoiStudio("kênh", f"bảng kênh không có mã {ma}"))


def kich_ban(c):
    """Kịch bản tay của clip: ưu tiên tệp mang mã clip, không có thì dùng tệp mang mã ván."""
    from .loi_binh import KB
    return next((f for t in (c["ma"], c["van"].replace(":", "-")) if t and (f := KB / f"{t}.txt").exists()), None)


def phieu(c):
    from .kiem import DUYET
    return [f for t in (c["ma"], c["van"].replace(":", "-")) if t for f in sorted(DUYET.glob(f"{t}_*.json")) if not doc(f).get("hold")]


def tinh_trang(c): return "ĐÃ ĐĂNG" if c["link"] else "CẦN THẾ" if not c["van"] else "ĐÃ DUYỆT" if phieu(c) else "CÓ LỜI" if kich_ban(c) else "SẴN"


def yeu_cau(ma):
    """Đổi một mã clip thành yêu cầu sản xuất. Chưa có lời tay thì ván thật để máy tự viết, bẫy và thế cờ thì dựng kiểu ra đố."""
    c = the(ma)
    if not c["van"]: raise LoiStudio("kênh", f"{ma} mới có ý tưởng, chưa có thế cờ: soạn thế, ghi ky-pho/the/{c['mon']}/{ma}.json rồi điền cột van")
    f = kich_ban(c); return {"clip": ma, "mon": c["mon"], "van": c["van"].split(), "kich_ban": str(f.relative_to(GOC)) if f else None, **({"kieu": c["kieu"]} if f or c["dang"] in ("tran", "may") else {"kieu": "giai-do", "luot": int(c["luot_chot"] or 0) or None})}


def dau_de(ma):
    """Phần đầu kịch bản lấy từ bảng: tên tập, tiêu đề, chữ bìa, từ khóa. Kịch bản tay ghi dòng @ nào thì dòng đó thắng."""
    c = the(ma); phu = {"bay": "Bẫy khai cuộc" if "Khai cuộc" in c["nhom"] else "Biến lý thuyết", "the": "Luật cờ" if "Luật" in c["nhom"] else "Thế cờ"}.get(c["dang"])
    return {k: v for k, v in {"tieu_de": c["ten_tap"], "seo_tieu_de": c["tieu_de"], "bia": c["bia"], "bia_luot": c["luot_chot"], "bia_phu": phu, "tu_khoa": c["tu_khoa"], "dang": c["dang"], "nhom": c["nhom"]}.items() if v}


def tiep(n=6, mon=None):
    """N clip kế tiếp chưa làm, xoay vòng ba môn, trong mỗi môn theo thứ tự dòng của bảng."""
    con = {m: [c["ma"] for c in bang() if c["mon"] == m and tinh_trang(c) in ("SẴN", "CÓ LỜI")] for m in DAU.values() if mon in (None, "", m)}
    return [x[i] for i in range(max(map(len, con.values()), default=0)) for x in con.values() if i < len(x)][:n]


def dem():
    d = {m: dict.fromkeys(BAC, 0) for m in DAU.values()}
    for c in bang(): d[c["mon"]][tinh_trang(c)] += 1
    return d


def tom_tat():
    d = dem(); con = [d[m]["SẴN"] + d[m]["CÓ LỜI"] for m in d]; r = [f"{'':9}" + "".join(f"{b:>10}" for b in BAC)] + [f"{MON[m]:9}" + "".join(f"{d[m][b]:>10}" for b in BAC) for m in d]
    return "\n".join(r + ["", f"Mỗi ngày mỗi môn một clip thì còn đủ {min(con)} ngày."] + ["", "Kế tiếp:"] + [f"  {the(m)['ma']}  {MON[the(m)['mon']]:9} {the(m)['ten_tap']}: {the(m)['tieu_de']}" for m in tiep(6)])


def xem(ma):
    c = the(ma); ten = {"dang": DANG[c["dang"]], "mon": MON[c["mon"]]}
    return "\n".join([f"{c['ma']} · {tinh_trang(c)}"] + [f"  {k:10} {ten.get(k, v)}" for k, v in c.items() if v and k != "ma"])


def ho_so(ma):
    """Mọi dữ kiện cần để viết lời tay cho một clip: không phải tra lại ở đâu khác. Nước ngoài khung kể vẫn in để biết bối cảnh gần đó."""
    from nhac_may import GIOI_HAN as loi_nm

    from . import don_the, phan_tich
    from .hud import GD
    if la_ma(ma): c = the(ma); ra = [xem(ma), ""]
    else: tim(ma); c = {"van": ma, "luot_tu": "", "luot_den": "", "mon": "", "ma": ma}; ra = [f"{ma} · ván lẻ, không có trong bảng clip", ""]      # phim dài viết thẳng từ mã ván
    if not c["van"]: return "\n".join(ra + ["Chưa có thế cờ. Soạn thế, kiểm bằng engine, ghi vào ky-pho/the trước khi viết lời."])
    f = kich_ban(c); ra += [f"Kịch bản: {f.relative_to(GOC)}" if f else f"Chưa có kịch bản. Viết vào studio/kich-ban/{ma}.txt"]
    for m in c["van"].split():
        v = Van(*tim(m)); p = phan_tich.phan_tich(v, "standard"); L = len(v.nuoc); a = max(1, int(c["luot_tu"] or 1) - 2); b = min(L, int(c["luot_den"] or L) + 2); nv = [x["ten"] for x in GD["nhan_vat"][v.mon]]; pc = lambda x: "  ?" if x is None else f"{round(100 * x):3}"
        ra += ["", f"{m}: {nv[0]}{' (' + v.ben[0] + ')' if v.ben else ''} gặp {nv[1]}{' (' + v.ben[1] + ')' if v.ben else ''}. {v.giai or ''} Kết quả {v.kq}{', ' + v.ly if v.ly else ''}, {L} nước. Máy chấm: {p.get('may_cham') or 'chưa cài engine'}.", f"Thế trước nước {a}: {v.fen[a - 1]}", f"{'lượt':>4} {'bên':5} {'nước':24} {'đi':6} cửa thắng bên đi, trước và sau"]
        for n, x in zip(v.nuoc[a - 1:b], p["nuoc"][a - 1:b]):
            don = [d["ten"] for d in don_the.nhan_don(v, n.stt, p if p.get("may") else None)]; them = [f"bắt {'quân úp' if n.bat.ma == 'X' else x.get('bat') or n.bat.ma}"] if n.bat else []
            if n.lat: them.append(f"lật ra {x.get('lat')}, cửa {n.xs}%")
            if x.get("tot") and x["tot"] != n.m: them.append(f"máy thích {x.get('ten_tot')} ({x['tot']})")
            ra.append(f"{n.stt:4} {nv[n.ben].split()[-1]:5} {n.ten:24} {n.m:6} {pc(x.get('p0'))} → {pc(x.get('p1'))}  {'; '.join(them + don)}")
        ks = [k for k in p.get("moc") or [] if a <= k["luot"] <= b]
        if ks: ra += ["", "Thời điểm đáng kể (chọn chuyện từ đây; số liệu để người viết cân nhắc, không đọc ra lời):"] + [f"  {k['luot']:4} {k['nuoc']:16} {k['loai']}" + (f", nên đi {k['nen_di']}" if k.get("nen_di") else "") + (f", đối phương đáp {k['bi']}" if k.get("bi") else "") + (f" [{k['dong_thuan']}]" if k.get("dong_thuan") else "") for k in ks]
        if p.get("moc") is not None: ra += ["", f"Lời bình: phim dài tối đa {loi_nm['dai']} câu nhắc máy hay công bố số máy chấm, Shorts tối đa {loi_nm['shorts']}, tốt nhất là 0. Nói lý do nhìn thấy trên bàn."]
    return "\n".join(ra)


def cat_seo(ra):
    """Cất bộ SEO của một video đã dựng vào kho: kenh/seo/<mã>/ gồm phụ đề SRT, ảnh bìa JPG, JSON. Chỉ nhận bộ đã soát đủ. Video không bao giờ vào đây."""
    import shutil

    from . import seo
    ra = Path(ra)
    if loi := seo.kiem_bo(ra): raise LoiStudio("bộ SEO", "; ".join(loi[:3]))
    dai = (ra / "ban-dang.mp4").exists(); ma = ra.name.split("_")[0]; o = K / "seo" / ma; o.mkdir(parents=True, exist_ok=True); srt, jpg, js = ("ban-dang.srt", "thumbnail.jpg", "ban-dang-seo.json") if dai else ("subtitle.srt", "thumbnail.jpg", "seo.json")
    shutil.copy(ra / srt, o / "phu-de.srt"); shutil.copy(ra / jpg, o / "anh-bia.jpg"); d = json.loads((ra / js).read_text("utf-8")); d["tep"] = {"phu_de": "phu-de.srt", "anh_bia": "anh-bia.jpg"}; (o / "seo.json").write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", "utf-8"); return o


def kiem():
    """Soát cả bảng bằng luật cờ và quy tắc của kênh. Trả danh sách lỗi, rỗng là sạch."""
    from .loi_binh import qa
    loi = []; thay = {}; goc = {_gon(r[i]) for f in (K / "nguon").glob("*.csv") for h, *ds in [_csv(f)] for i, t in enumerate(h) if t.startswith("Tiêu đề") for r in ds if r[i]}
    from .san_xuat import KIEU
    for i, c in enumerate(bang(), 2):
        bao = lambda s: loi.append(f"dòng {i} {c['ma']}: {s}")
        if not la_ma(c["ma"]) or DAU[c["ma"][:2]] != c["mon"]: bao("mã không khớp môn")
        if c["dang"] not in DANG: bao(f"dạng lạ {c['dang']}")
        if c["dang"] == "y-tuong":
            if c["van"]: bao("đã có thế thì đổi dạng")
            continue
        for k in ("ma", "ten_tap", "tieu_de", "moc", "bia"):
            v = _gon(c[k])
            if not v: bao(f"thiếu {k}")
            elif (k, v) in thay: bao(f"{k} trùng với {thay[k, v]}")
            thay[k, v] = c["ma"]
        if len(c["tieu_de"]) > 70: bao(f"tiêu đề {len(c['tieu_de'])} ký tự, quá 70")
        if _gon(c["tieu_de"]) in goc: bao("tiêu đề chép y của kênh kia")
        if len(c["bia"].replace("|", "")) > 34 or any(len(x.strip()) > 16 for x in c["bia"].split("|")): bao("chữ bìa dài quá, mỗi dòng tối đa 16 ký tự")
        if c["kieu"] not in KIEU: bao(f"kiểu lạ {c['kieu']}")
        for m in re.findall(qa.CAM + r"|(?<!thượng )[Hh]ải [Đđ]ăng", " ".join(c.values())): bao(f"tên không được dùng: {m}")
        try: vs = [Van(*tim(m, c["mon"])) for m in c["van"].split()]
        except Exception as e: bao(f"kỳ phổ hỏng: {e}"); continue
        khoa = ("nước", c["mon"], tuple(x.m for v in vs for x in v.nuoc), vs[0].fen[0])
        if khoa in thay: bao(f"cùng ván với {thay[khoa]}")
        thay[khoa] = c["ma"]; L = len(vs[0].nuoc); a, b, t = (int(c[k] or 0) for k in ("luot_tu", "luot_den", "luot_chot"))
        if not (0 <= a <= max(t, 0) <= max(b, t) <= L): bao(f"lượt {a}, {t}, {b} không hợp với ván {L} nước")
        if c["dang"] == "may" and not re.search(r"máy", c["y_chinh"]): bao("ván máy đấu máy thì ý chính phải nói rõ là máy")
    return loi


_gon = lambda s: re.sub(r"[\W_]+", " ", s.casefold()).strip()


def day(mas, kho=None):
    """Ghi yêu cầu cho GitHub Actions. Push tệp này là luồng san-xuat tự chạy."""
    ds = [{"clip": m} | ({"kho": k} if k else {}) for m in mas for k in (kho or [None])]; [yeu_cau(m) for m in mas]
    f = GOC / "studio/yeu-cau.json"; ghi(f, {"ten": f"Bảng kênh: {' '.join(mas)}", "may": min(6, max(1, len(ds))), "video": ds}); return f


def xuat(tep=None):
    """Bảng Excel ba trang: tình trạng, clip, video dài. Sửa nội dung thì sửa kenh/clip.csv rồi xuất lại."""
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter as L
    TEN = {"ma": "Mã", "mon": "Môn", "tt": "Tình trạng", "ten_tap": "Tên tập", "tieu_de": "Tiêu đề YouTube", "moc": "Câu móc", "bia": "Chữ bìa", "nhom": "Danh sách phát", "dang": "Dạng", "y_chinh": "Ý chính", "cau_do": "Nước để ra đố", "van": "Mã ván, thế", "luot_tu": "Kể từ nước", "luot_chot": "Nước chốt", "luot_den": "Tới nước", "tu_khoa": "Từ khóa", "luot_tim": "Lượt tìm mỗi tháng", "kieu": "Kiểu video", "luu_y": "Cần nhớ khi viết lời", "goc": "Lấy từ", "link": "Link đã đăng"}
    RONG = {"ma": 8, "mon": 10, "tt": 12, "ten_tap": 26, "tieu_de": 52, "moc": 40, "bia": 24, "nhom": 24, "dang": 18, "y_chinh": 60, "cau_do": 16, "van": 20, "luot_tu": 9, "luot_chot": 9, "luot_den": 9, "tu_khoa": 26, "luot_tim": 12, "kieu": 14, "luu_y": 40, "goc": 22, "link": 30}
    NEN = {"SẴN": "E6EFE3", "CÓ LỜI": "D6E6F2", "ĐÃ DUYỆT": "BFE0C6", "ĐÃ ĐĂNG": "9CCBA6", "CẦN THẾ": "F3E3C8"}; w = Workbook(); dau = lambda s, n: [(setattr(o, "font", Font(name="Arial", size=11, bold=True, color="FFFFFF")), setattr(o, "fill", PatternFill("solid", fgColor="1F4D43")), setattr(o, "alignment", Alignment(wrap_text=True, vertical="center"))) for o in s[n]]
    s = w.active; s.title = "Tình trạng"; d = dem(); s.append(["Môn", *BAC, "Cộng"]); n = len(bang()) + 1
    for m in d: r = s.max_row + 1; s.append([MON[m], *[f"=COUNTIFS(Clip!$B$2:$B${n},$A{r},Clip!$C$2:$C${n},{L(k + 2)}$1)" for k in range(len(BAC))], f"=SUM(B{r}:{L(len(BAC) + 1)}{r})"])
    s.append(["Cộng", *[f"=SUM({L(k)}2:{L(k)}4)" for k in range(2, len(BAC) + 3)]]); s.append([]); [s.append(x) for x in [["CẦN THẾ", "mới có ý tưởng, chưa soạn thế cờ"], ["SẴN", "ván hoặc thế đã kiểm luật, chờ viết lời"], ["CÓ LỜI", "đã có kịch bản tay, chờ dựng"], ["ĐÃ DUYỆT", "đã dựng, có phiếu duyệt hình"], ["ĐÃ ĐĂNG", "đã điền link YouTube"], [], ["Bản gốc là kenh/clip.csv trong repo kythu. Sửa ở đó rồi chạy: python3 -m studio kenh xuat"]]]; dau(s, 1); s.column_dimensions["A"].width = 14; [setattr(s.column_dimensions[L(k)], "width", 13) for k in range(2, 9)]
    s = w.create_sheet("Clip"); cot = list(TEN); s.append([TEN[k] for k in cot]); dau(s, 1)
    for c in bang(): t = tinh_trang(c); x = c | {"tt": t, "mon": MON[c["mon"]], "dang": DANG[c["dang"]]}; s.append([int(x[k]) if k in ("luot_tu", "luot_den", "luot_chot", "luot_tim") and x[k].isdigit() else x[k] or None for k in cot]); s.cell(s.max_row, 3).fill = PatternFill("solid", fgColor=NEN[t])
    for k, t in enumerate(cot, 1): s.column_dimensions[L(k)].width = RONG[t]
    s.freeze_panes = "E2"; s.auto_filter.ref = s.dimensions; f = K / "video-dai.csv"
    if f.exists():
        q = w.create_sheet("Video dài"); ds = _csv(f); [q.append([int(x) if x.isdigit() and len(x) < 9 else x or None for x in r]) for r in ds]; dau(q, 1); q.freeze_panes = "C2"; q.auto_filter.ref = q.dimensions; [setattr(q.column_dimensions[L(k)], "width", r) for k, r in enumerate((9, 10, 13, 56, 20, 60, 34, 26, 20), 1)]
    for s in w:
        for r in s.iter_rows(min_row=2):
            for o in r: o.font = Font(name="Arial", size=10, bold=s.title == "Clip" and o.column == 1); o.alignment = Alignment(wrap_text=s.title != "Tình trạng", vertical="top")
    tep = tep or K / "MATRIX-KENH.xlsx"; w.save(tep); return tep
