"""Cho hai engine chơi một ván dưới quyền trọng tài, và tái hiện ván đã ghi để chứng minh nó đúng."""
from .co_up import CoUp
from .dong_co import xac_suat_thang
from .tro_choi import SaiLuat, tao

PHIEN_BAN = "kythu-van-1"
NGOAI_BAN = ("xin thua", "hết giờ")          # ván người thật dừng vì chuyện ngoài bàn cờ, trọng tài không tự xử được


def choi(tro, hai, nut=None, ms=None, toi_da=5000):
    """hai = (engine đi trước, engine đi sau). Hai bên luôn là hai tiến trình khác nhau, nên không bên nào dò được bảng nhớ của bên kia. Muốn chạy lại ra đúng ván cũ thì mở engine mới cho từng ván."""
    if hai[0] is hai[1]: raise ValueError("mỗi bên phải là một tiến trình engine riêng")
    bg = {"v": PHIEN_BAN, "mon": tro.ten, **tro.the_ban_dau(), "do": hai[0].ma, "den": hai[1].ma, "gh": f"nodes {nut}" if nut else f"movetime {ms}", "nuoc": []}
    while not tro.ket_qua:
        if len(bg["nuoc"]) >= toi_da: raise SaiLuat(f"ván dài quá {toi_da} lượt")
        e = hai[tro.ben]; r = e.nghi(tro.vi_tri(tro.ben, e.dem), nut, ms); m = tro.doc_nuoc(r["nuoc"])
        try: sk = tro.di(m)
        except SaiLuat as l: raise SaiLuat(f"{e.ma} lượt {len(bg['nuoc']) + 1}: {l}") from None
        if r["diem"] is not None: sk |= {"s": r["diem"], "p": round(xac_suat_thang(r["diem"], e.thang), 3), "d": r["sau"]}
        bg["nuoc"].append({k: v for k, v in sk.items() if v not in (None, False)})
    bg["kq"], bg["ly"] = tro.ket_qua; bg["n"] = len(bg["nuoc"]); return bg


def dung_lai(bg):
    """Tạo lại ván trống đúng thế xuất phát của bản ghi."""
    if bg["mon"] == "co-up": return CoUp(hat=int(bg["hat"]), luat=bg["luat"]) if bg.get("hat") is not None else CoUp(xep=bg["xep"], luat=bg["luat"], dau=bg.get("dau", 0))
    return tao(bg["mon"], fen=bg["fen"])


def tai_hien(bg):
    """Đi lại từng nước. Ném SaiLuat nếu có nước sai luật, quân lật sai, xác suất sai, hoặc kết quả không khớp. Trả ván ở thế cuối."""
    v = dung_lai(bg)
    if bg["mon"] == "co-up" and list(v.xep) != list(bg["xep"]): raise SaiLuat("hạt giống không ra đúng bộ quân đã ghi")
    for i, n in enumerate(bg["nuoc"], 1):
        sk = v.di(n["m"])
        for k in ("l", "b", "bu", "x"):
            if k in sk and (sk[k] or None) != (n.get(k) or None): raise SaiLuat(f"lượt {i} {n['m']}: ghi {k}={n.get(k)!r}, đúng ra là {sk[k]!r}")
    if not (bg.get("ly") in NGOAI_BAN and v.ket_qua is None) and bg.get("kq", "*") != "*" and (v.ket_qua or ("*",))[0] != bg["kq"]: raise SaiLuat(f"kết quả ghi {bg['kq']}, trọng tài xử {v.ket_qua}")
    if bg.get("ly") and v.ket_qua and v.ket_qua[1] != bg["ly"]: raise SaiLuat(f"lý do ghi {bg['ly']!r}, trọng tài xử {v.ket_qua[1]!r}")
    if bg.get("n") not in (None, len(bg["nuoc"])): raise SaiLuat("số lượt ghi không khớp")
    return v
