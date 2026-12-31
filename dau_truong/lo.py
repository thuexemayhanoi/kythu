"""Chạy hàng loạt ván: song song, ghi điểm dừng sau từng ván, chạy lại thì bỏ qua ván đã xong, engine chết thì mở lại và chơi lại ván đó."""
import hashlib
import json
import multiprocessing as mp
import os
import time
from itertools import combinations
from pathlib import Path

from .co_up import CoUp
from .dong_co import DongCo, LoiEngine
from .ky_pho import doc_kho, gon
from .tro_choi import SaiLuat
from .van import choi, tai_hien


def hat_cua(bo, i):
    """Hạt giống 64 bit của bộ quân thứ i trong bộ ván tên 'bo'. Ai cũng tính lại được."""
    return int.from_bytes(hashlib.sha256(f"kythu/co-up/{bo}/{i}".encode()).digest()[:8], "big")


def lich_sinh(bo, tu, den, engine):
    """Mỗi ván một bộ quân riêng. Các cặp engine, kể cả tự đấu, được xoay vòng đều."""
    cap = [(a, b) for a in engine for b in engine]
    return [{"id": i, "bo": bo, "hat": str(hat_cua(bo, i)), "do": cap[i % len(cap)][0], "den": cap[i % len(cap)][1]} for i in range(tu, den)]


def lich_giai(bo, engine, so_cap):
    """Vòng tròn: mỗi cặp engine chơi so_cap bộ quân, mỗi bộ hai ván đổi màu."""
    ra = []
    for a, b in combinations(engine, 2):
        for c in range(so_cap):
            for x, y in ((a, b), (b, a)): ra.append({"id": f"{a}-{b}-{c}-{x}", "bo": bo, "hat": str(hat_cua(bo, c)), "cap": c, "do": x, "den": y})
    return ra


def _mot(viec):
    """Mỗi ván mở hai tiến trình engine mới tinh: không nhớ gì từ ván trước, và chạy lại ra đúng ván cũ."""
    v, luat, nut, ms = viec; loi = []
    for _ in range(3):
        try:
            with DongCo(v["do"]) as x, DongCo(v["den"]) as y: bg = choi(CoUp(hat=int(v["hat"]), luat=luat), (x, y), nut, ms)
            tai_hien(bg); return {**v, **bg}
        except LoiEngine as l: loi.append(str(l))                        # hỏng máy: chơi lại từ đầu với engine mới
        except SaiLuat as l: loi.append(f"SAI LUẬT: {l}"); break         # hỏng luật: không che, ghi lại để QA chặn
    return {**v, "loi": loi}


def da_co(tep):
    """Đọc điểm dừng. Dòng cuối bị cắt dở vì mất điện hay bị ngắt thì bỏ đi."""
    p = Path(tep); ra = {}
    if not p.exists(): return ra
    d = p.read_bytes(); lanh = d[:d.rfind(b"\n") + 1]
    if lanh != d: p.write_bytes(lanh)
    for s in lanh.decode().splitlines(): v = json.loads(s); ra[v["id"]] = v
    return ra


def chay(lich, tep, luat="viet-nam", nut=None, ms=None, nhanh=None, han_phut=None):
    """Chạy các ván trong lịch, ghi nối vào tep (.jsonl). Trả số liệu; 'con' là số ván chưa xong."""
    tep = Path(tep); tep.parent.mkdir(parents=True, exist_ok=True); xong = da_co(tep); con = [v for v in lich if v["id"] not in xong]; t0 = time.time(); sai = []
    def viec():
        for v in con:
            if han_phut and time.time() - t0 > han_phut * 60: return
            yield v, luat, nut, ms
    with open(tep, "a", encoding="utf-8") as f, mp.Pool(nhanh or os.cpu_count()) as pool:
        for i, bg in enumerate(pool.imap_unordered(_mot, viec()), 1):
            if "loi" in bg: sai.append(bg); print("LỖI", bg, flush=True); continue
            f.write(gon(bg) + "\n"); f.flush(); os.fsync(f.fileno()); xong[bg["id"]] = bg
            if i % 100 == 0: print(f"{len(xong)}/{len(lich)} ván, {time.time() - t0:.0f} giây", flush=True)
    thieu = [v["id"] for v in lich if v["id"] not in xong]
    return {"van": len(lich) - len(thieu), "con": len(thieu), "loi": sai, "giay": round(time.time() - t0, 1)}


def _kiem_mot(bg):
    try:
        if bg.get("n", 0) < 1 or "kq" not in bg: raise SaiLuat("bản ghi thiếu kết quả")
        v = tai_hien(bg)
        if not v.ket_qua: raise SaiLuat("ván chưa kết thúc")
        return None
    except (SaiLuat, KeyError, ValueError) as l: return f"ván {bg.get('id')}: {l}"


def kiem_kho(cac, nhanh=None):
    """Tái hiện toàn bộ ván. Trả danh sách lỗi, rỗng là đạt."""
    with mp.Pool(nhanh or os.cpu_count()) as p: return [x for x in p.imap_unordered(_kiem_mot, cac, 20) if x]
