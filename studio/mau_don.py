"""Clip mẫu đòn ăn quân: không lời, mỗi loại quân ăn một lần theo nước đi đúng luật, để nghe và xem trọn bộ tiếng, hiệu ứng.

  python3 -m studio don               dựng cả ba môn vào ra/mau-don
Thế cờ vua và cờ tướng do máy dò để có chuỗi ăn quân liền nhau, không phải ván thật. Cờ úp lấy ván máy đấu máy bo-1 số 2663."""
from pathlib import Path

from . import GOC, am_thanh, dao_dien, don_danh, dung_hinh, ghi
from .ban_ve import KHO
from .van import Van, tim

MAU = {"co-vua": ("MAUDON-V", 0, 6), "co-tuong": ("MAUDON-T", 0, 9), "co-up": ("bo-1:2663", 23, 32)}          # mã thế, từ sau nước nào, tới nước nào


def timeline(mon, kho="doc", nghi=1.15):
    ma, a, b = MAU[mon]; v = Van(*tim(ma)); pt = {"nuoc": [{} for _ in v.nuoc]}; k = KHO[kho]; dd = dao_dien.DaoDien([v], [pt], [], [], {"kho": kho, "w": k["w"], "h": k["h"], "fps": 30, "tieu_de": "Bộ đòn ăn quân"}); pha = dd._pha(0, 0.0, a); t = 1.0; tl = dd.tl; dd._tieng("trong", .02, -4)
    for n in v.nuoc[a:b]:
        xong = dd.nuoc(0, n, t, "an-quan" if n.bat else "thuong", pha)
        if n.bat: tl["hud"] = [h for h in tl["hud"] if h["t1"] <= t] + [{"t0": round(t, 3), "t1": round(xong + nghi, 3), "tieu_de": don_danh.TEN[f"don-{n.quan.ma}"].split(":")[0] + " ra đòn", "nguon": "kich-ban"}]
        t = xong + (nghi if n.bat else .35)
    tl["tong"] = round(t + 1.2, 4); tl["khung"] = int(tl["tong"] * 30); tl["tong"] = round(tl["khung"] / 30, 4); tl["hieu_ung"] = [e for e in tl["hieu_ung"] if e["ten"] != "ket-tran"]; return tl, v, pt


def dung(mon, kho="doc", ra=None):
    o = Path(ra or GOC / "ra/mau-don"); o.mkdir(parents=True, exist_ok=True); lam = o / f"lam-{mon}-{kho}"; lam.mkdir(exist_ok=True); tl, v, pt = timeline(mon, kho); ghi(lam / "timeline.json", tl); dung_hinh.dung(tl, [v], [pt], lam, in_ra=lambda *a, **k: None); d = am_thanh.tron(tl, lam, .55); f = o / f"bo-don-{mon}-{kho}.mp4"; am_thanh.ghep(lam / "hinh.mp4", lam / "tieng.wav", f); return f, tl["tong"], d
