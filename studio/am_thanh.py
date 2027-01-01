"""Âm thanh (Audio Engine): tiếng quân gỗ, gươm, gió, trống, cồng và nhạc nền ngũ cung, tất cả tổng hợp bằng numpy nên là tài sản gốc của kênh.

Trộn theo khối 20 giây để video một giờ vẫn không tốn RAM. Nhạc và tiếng tự hạ khi có lời. Xuất 48 kHz, hai kênh, -14 LUFS, đỉnh thật dưới -1 dBTP, đo bằng ffmpeg ebur128."""
import json
import math
import re
import subprocess
from functools import lru_cache
from pathlib import Path

import numpy as np

from . import LoiStudio, cau_hinh, tieng_tran
from .giong_khop import doc_wav

AT = cau_hinh("am-thanh"); SR = 48000
db = lambda x: 10 ** (x / 20)
TEN = {"dat-quan": "Đặt quân gỗ", "an-quan": "Ăn quân", "lat-quan": "Lật quân", "lo-R": "Lộ Xe", "lo-C": "Lộ Pháo", "lo-N": "Lộ Mã", "lo-P": "Lộ Tốt", "lo-A": "Lộ Sĩ", "lo-B": "Lộ Tượng", "chieu": "Chiếu", "chieu-het": "Chiếu hết", "kiem": "Tiếng gươm", "gio": "Tiếng gió", "trong": "Tiếng trống", "chuyen-canh": "Chuyển cảnh", "cao-trao": "Cao trào", "hoa-quan": "Hóa quân", "ket": "Kết thúc"}


def _t(d): return np.arange(int(d * SR)) / SR
def _r(hat): return np.random.default_rng(hat)
def _loc(x, thap=None, cao=None):
    """Lọc dải bằng FFT, mép mềm."""
    n = len(x); X = np.fft.rfft(x, 2 * n); f = np.fft.rfftfreq(2 * n, 1 / SR); g = np.ones_like(f)
    if cao: g /= np.sqrt(1 + (f / cao) ** 6)
    if thap: g *= 1 - 1 / np.sqrt(1 + (f / thap) ** 6)
    return np.fft.irfft(X * g)[:n]


def _tat(x, k=.22):
    """Tắt êm ở cuối để không nghe tiếng 'tách'."""
    n = max(1, int(len(x) * k)); x[-n:] *= np.cos(np.linspace(0, np.pi / 2, n)) ** 2; return x


def _dieu(d, cac, hat=0):
    """Tổng các dao động tắt dần: (tần số, biên độ, thời gian tắt)."""
    t = _t(d); r = _r(hat); return _tat(sum(a * np.exp(-t / k) * np.sin(2 * np.pi * f * t + r.uniform(0, .4)) for f, a, k in cac))


@lru_cache(4)
def _vang_ir(d, sang):
    r = _r(11); n = int(d * SR); e = np.exp(-_t(d) / (d / 5)); return np.stack([_loc(r.standard_normal(n) * e, 180, sang) for _ in range(2)]) / math.sqrt(n) * 4


def _vang(x, muc=.25, d=1.6, sang=5200):
    """Tiếng vang của khe núi."""
    ir = _vang_ir(d, sang); n = x.shape[-1] + ir.shape[1]; kho = np.stack([x, x]) if x.ndim == 1 else x; L = 1 << (n - 1).bit_length(); w = np.fft.irfft(np.fft.rfft(kho, L) * np.fft.rfft(ir, L), L)[:, :n]; o = np.zeros((2, n)); o[:, :kho.shape[1]] = kho; return o + muc * w


def _day(f, d, sang=.5, hat=0):
    """Dây gảy (Karplus-Strong), giống tiếng tranh."""
    n = int(d * SR); p = SR / f; k = int(p); b = _loc(_r(hat).standard_normal(k), None, 2500 + 6500 * sang); o = np.zeros(n); o[:k] = b; g = .5 ** (1 / (f * d * .42))
    for i in range(k, n, k): j = min(i + k, n); m = o[i - k:j - k]; o[i:j] = g * (.5 * m + .5 * np.concatenate([[o[i - k - 1] if i > k else m[0]], m[:-1]]))
    return _tat(o * np.minimum(1, _t(d) * 900)[:n] / (np.abs(o).max() + 1e-9))


def _trong(d=.9, f0=128, f1=52, da=.16):
    t = _t(d); ph = 2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-t / .045)) / SR; return _tat(np.sin(ph) * np.exp(-t / (d * .28)) + da * _loc(_r(3).standard_normal(len(t)), 200, 2400) * np.exp(-t / .03) * 3)


def _cong(d=4.5, f=98):
    t = _t(d); r = _r(8); return sum(a * np.exp(-t / k) * np.sin(2 * np.pi * f * m * t * (1 + .002 * np.exp(-t)) + r.uniform(0, 6)) for m, a, k in ((1, 1, 2.0), (1.49, .7, 1.7), (2.01, .8, 1.4), (2.74, .5, 1.0), (3.76, .45, .8), (5.1, .3, .5), (6.9, .22, .35))) * np.minimum(1, t / .012)


def _go(nang=1.0, hat=1):
    """Quân gỗ chạm bàn gỗ."""
    x = _dieu(.32, [(188, .9 * nang, .040), (412, .8, .032), (905, .55, .022), (1630, .34, .014), (2850, .18, .008)], hat); c = _loc(_r(hat).standard_normal(len(x)), 900, 7000) * np.exp(-_t(.32) / .004) * 1.1; return x + c


def _xoet(d, f0, f1, hat=2, be=.55):
    """Tiếng lướt: ồn trắng chạy qua dải tần dịch chuyển."""
    n = int(d * SR); x = _r(hat).standard_normal(n); o = np.zeros(n); m = 14; w = np.hanning(2 * (n // m)); b = n // m
    for i in range(m): f = f0 * (f1 / f0) ** (i / (m - 1)); a, z = max(0, (i - 1) * b), min(n, (i + 1) * b); y = _loc(x[a:z], f * (1 - be), f * (1 + be)); o[a:z] += y * w[(0 if i else b):(0 if i else b) + len(y)]
    return o * np.sin(np.pi * np.linspace(0, 1, n)) ** .7


def _thep(d=1.1, f=2150, hat=4): return _dieu(d, [(f, 1, .34), (f * 1.52, .7, .27), (f * 2.11, .5, .20), (f * 2.93, .34, .13), (f * .5, .25, .22)], hat) * np.minimum(1, _t(d) / .004)


def _cho(x, *them):
    """Đặt thêm các tiếng vào thời điểm cho trước: (giây, mảng, độ lớn)."""
    n = max([x.shape[-1]] + [int(t * SR) + y.shape[-1] for t, y, _ in them]); o = np.zeros(n); o[:len(x)] = x
    for t, y, g in them: i = int(t * SR); o[i:i + len(y)] += g * y
    return o


TEN |= tieng_tran.TEN


@lru_cache(64)
def tieng(ten, hat=0):
    """Một tiếng động, mảng (2, n) đã chuẩn đỉnh về 1. hat: bản thứ mấy, chỉ tiếng trận có nhiều bản."""
    if ten in tieng_tran.TEN: return tieng_tran.tao(ten, hat)
    G = AT["nhac"]["chu_am_hz"]; not_ = lambda b: G * 2 ** (b / 12)
    x = {"dat-quan": lambda: _vang(_go(), .10, .7), "an-quan": lambda: _vang(_cho(_go(1.5, 5), (.035, _go(.8, 6), .55), (0, _trong(.3, 170, 80), .8), (0, _xoet(.16, 1800, 5200, 9), .5)), .16, .9),
         "lat-quan": lambda: _vang(_cho(_xoet(.26, 700, 3600, 7), (.20, _go(.5, 8), .5)), .14, .8), "lo-R": lambda: _vang(_cho(np.zeros(1), *[(i * .055, _day(not_(b), 1.6, .8, b), .8) for i, b in enumerate((12, 19, 24, 27))], (0, _trong(.7), .8), (.04, _thep(1.4, 1870), .16)), .34, 2.0),
         "lo-C": lambda: _vang(_cho(_trong(.9, 150, 46), (0, _day(not_(7), 1.4, .7, 7), .7), (.08, _day(not_(12), 1.4, .7, 8), .7), (0, _xoet(.3, 400, 1800), .5)), .30, 1.8), "lo-N": lambda: _vang(_cho(np.zeros(1), (0, _day(not_(15), 1.2, .8, 9), .8), (.10, _day(not_(19), 1.3, .8, 10), .8), (0, _go(.7, 11), .5), (.09, _go(.7, 12), .5)), .28, 1.6),
         "lo-P": lambda: _vang(_day(not_(0), 1.1, .3, 13), .20, 1.2), "lo-A": lambda: _vang(_dieu(1.4, [(not_(24), 1, .5), (not_(24) * 2.4, .4, .25), (not_(24) * 4.1, .2, .12)]), .30, 1.6), "lo-B": lambda: _vang(_dieu(1.6, [(not_(17), 1, .6), (not_(17) * 2.4, .45, .3), (not_(17) * 3.9, .2, .15)]), .32, 1.8),
         "chieu": lambda: _vang(_cho(_thep(1.2, 2150) * .55, (0, _trong(.6, 140, 60), 1.0), (0, _xoet(.18, 2500, 7000, 12), .35)), .28, 1.6), "chieu-het": lambda: _vang(_cho(_cong(4.6), (0, _trong(1.1, 160, 44), 1.6), (.20, _trong(1.0, 140, 42), 1.2), (.02, _thep(1.8, 1720), .35)), .34, 2.6),
         "kiem": lambda: _vang(_cho(_xoet(.34, 1600, 8200, 14) * 1.2, (.13, _thep(1.0, 2650), .30)), .24, 1.5), "gio": lambda: _vang(_loc(_r(15).standard_normal(int(4.5 * SR)), 160, 900) * (.55 + .45 * np.sin(2 * np.pi * _t(4.5) / 2.9)) * np.sin(np.pi * np.linspace(0, 1, int(4.5 * SR))) ** .8, .3, 2.0), "trong": lambda: _vang(_cho(_trong(1.1), (.22, _trong(.8, 120, 56), .7)), .26, 1.8),
         "chuyen-canh": lambda: _vang(_xoet(.55, 300, 2600, 16, .7), .26, 1.4), "cao-trao": lambda: _vang(_cho(np.zeros(int(1.8 * SR)), *[(1.7 * (1 - (1 - i / 13) ** 1.5), _trong(.5, 130, 60), .25 + .75 * i / 13) for i in range(14)], (0, _xoet(1.7, 200, 3200, 17, .6), .4)), .24, 1.6),
         "hoa-quan": lambda: _vang(_cho(np.zeros(1), *[(i * .06, _day(not_(b), 1.3, .9, 20 + b), .7) for i, b in enumerate((12, 15, 19, 22, 24, 31))]), .36, 2.0), "ket": lambda: _vang(_cho(_cong(3.4, 110) * .55, (.35, _trong(1.0), .8)), .34, 2.4)}[ten]()
    x = x * np.linspace(1, 0, x.shape[1]) ** .25; return (x / np.abs(x).max()).astype(np.float32)


# --- nhạc nền ---
@lru_cache(8)
def nhac(hat, muc, o=16):
    """Một vòng nhạc 16 ô nhịp ở mức căng 1 tới 3, ba mức cùng nhịp cùng hòa âm nên chuyển qua lại không vấp. Giai điệu do hạt giống quyết định."""
    c = AT["nhac"]; b = 60 / c["nhip_phut"]; n = int(o * 4 * b * SR); L = np.zeros((2, n + 3 * SR)); r = _r(hat); th, G = c["thang_am"], c["chu_am_hz"]; f = lambda bac: G * 2 ** ((th[bac % 5] + 12 * (bac // 5)) / 12)
    def dat(t, x, g, pan=0.0): i = max(0, int(t * SR)); e = min(i + len(x), L.shape[1]); k = x[:e - i] * g; L[0, i:e] += k * math.cos((pan + 1) * math.pi / 4) * 1.41; L[1, i:e] += k * math.sin((pan + 1) * math.pi / 4) * 1.41
    goc = [0, 0, 3, 3, 1, 1, 4, 0] * (o // 8)
    t = _t(8.2 * b); nen = lambda ff: sum(a * np.sin(2 * np.pi * ff * m * t + .5 * np.sin(2 * np.pi * .18 * t)) for m, a in ((.5, .8), (1, .5), (1.5, .16), (2, .08))) * np.sin(np.pi * np.linspace(0, 1, len(t))) ** .6
    for i in range(0, o, 2): dat(i * 4 * b, nen(f(goc[i])), .15)
    mt, bac = _r(hat + 1), 5
    for i in range(o):                                      # giai điệu dây gảy: mỗi hai ô một câu, câu sau đáp câu trước
        mau = [(0, 1), (1.5, 1), (2, 1), (3, 1)] if i % 4 in (0, 2) else [(0, 1), (1, 1), (2.5, 1)] if i % 4 == 1 else [(0, 1), (2, 1)]
        for p, _ in mau:
            bac = int(np.clip(bac + mt.choice([-2, -1, -1, 0, 1, 1, 2]), 3, 11)); bac = goc[i] + 5 if p == 0 and i % 2 == 0 else bac; dat((i * 4 + p) * b + mt.uniform(-.008, .008), _day(f(bac), 1.5, .45, int(mt.integers(99))), .20 * mt.uniform(.75, 1), mt.uniform(-.35, .35))
        if muc >= 2: [dat((i * 4 + p) * b, _day(f(goc[i] + q), 1.0, .3, i * 7 + q), .13, -.4) for p, q in ((0, 0), (1, 2), (2, 0), (3, 2))]
    tr, nho, moc = _trong(.8), _trong(.32, 210, 120), _go(.6, 31)
    for i in range(o):
        for p, x, g in ([(0, tr, .30)] if muc == 1 and i % 2 == 0 else []) + ([(0, tr, .42), (2, tr, .30), (3, nho, .22), (1.5, moc, .08)] if muc == 2 else []) + ([(0, tr, .55), (.75, nho, .24), (1.5, nho, .30), (2, tr, .50), (2.75, nho, .26), (3, nho, .30), (3.5, nho, .34)] + [(k / 2, moc, .09) for k in range(8)] if muc == 3 else []): dat((i * 4 + p) * b, x, g)
    w = _vang(L[:, :n], .22, 1.8, 4200); vong = w[:, :n].copy(); vong[:, :w.shape[1] - n] += w[:, n:2 * n]; return (vong / np.abs(vong).max() * .8).astype(np.float32)


def _duong_cang(tl, a, b):
    """Mức căng của nhạc theo từng mẫu: lời càng căng trống càng dồn, đổi mức trong 1,2 giây."""
    t = np.arange(a, b) / SR; y = np.ones(b - a, np.float32); cu = 1.0
    for c in tl["cau"]:
        k = float(c["cuong_do"])
        if k != cu: x = np.clip((t - c["dau"] + .3) / 1.2, 0, 1); y += ((k - cu) * x * x * (3 - 2 * x)).astype(np.float32); cu = k
    return y


def _co_loi(tl, a, b):
    """1 khi đang có lời, 0 khi im, chuyển mềm theo thời gian vào và ra."""
    t = np.arange(a, b) / SR; y = np.zeros(b - a, np.float32); v, r = AT["vao_ms"] / 1000, AT["ra_ms"] / 1000
    for c in tl["cau"]:
        if c["dau"] - v < t[-1] and c["cuoi"] + r > t[0]: np.maximum(y, np.clip(np.minimum((t - c["dau"] + v) / v, (c["cuoi"] + r - t) / r), 0, 1), out=y)
    return y * y * (3 - 2 * y)


def _nen_nhac(tl, vong, a, b):
    c = _duong_cang(tl, a, b); vi = np.arange(a, b) % vong[1].shape[1]; t = np.arange(a, b) / SR
    return sum(vong[k][:, vi] * np.clip(1 - np.abs(c - k), 0, 1) for k in (1, 2, 3)) * np.clip(t / 1.2, 0, 1) * np.clip((tl["tong"] - t) / 1.6, 0, 1)


def tron(tl, ra, manh_nhac=0, nhac_hat=None):
    """Trộn giọng và tiếng trận thành ra/tieng.wav đạt chuẩn phát sóng. manh_nhac = 0: không nhạc nền (chuẩn của kênh). Trả số đo."""
    ra = Path(ra); n = int(round(tl["tong"] * SR)); khoi = 20 * SR; hat = nhac_hat if nhac_hat is not None else sum(map(ord, "".join(tl["van"]))) % 97; loi = [c for c in tl["cau"] if c["tep"]]; tho = ra / "tieng-tho.wav"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_f32le", str(tho)], stdin=subprocess.PIPE); g_loi = _muc_loi(loi) if loi else 1.0; nl = [0.0, 1e-9]; vong = {k: nhac(hat, k) for k in (1, 2, 3)} if manh_nhac else {}
    for a in range(0, n, khoi):
        b = min(a + khoi, n); m = np.zeros((2, b - a), np.float32); co = _co_loi(tl, a, b) if loi else np.zeros(b - a, np.float32)
        for e in tl["tieng"]:
            x = tieng(e["ten"], e.get("hat", 0)); i = int(round((e["t"] - tieng_tran.LECH.get(e["ten"], 0)) * SR)); u, v = max(a, i), min(b, i + x.shape[1])
            if u < v: m[:, u - a:v - a] += x[:, u - i:v - i] * db(AT["tieng_db"] + e["db"])
        m *= db(AT["tieng_khi_co_loi_db"] * co)
        if manh_nhac: m += _nen_nhac(tl, vong, a, b) * db(AT["nhac_db"] + 9 + AT["nhac_khi_co_loi_db"] * co) * manh_nhac
        co_ = co > .95; nl[1] += float((m[:, co_] ** 2).sum())
        for c in loi:
            i = int(round(c["dau"] * SR)); j = i + int((c["cuoi"] - c["dau"]) * SR) + SR // 10
            if j <= a or i >= b: continue
            x, _ = doc_wav(c["tep"]); u, v = max(a, i), min(b, i + len(x))
            if u < v: y = x[u - i:v - i] * g_loi; m[:, u - a:v - a] += y; nl[0] += 2 * float((y ** 2).sum())          # câu dứt ngay trước ranh giới khối thì khối sau không còn gì để trộn
        p.stdin.write(np.ascontiguousarray(m.T, np.float32).tobytes())
    p.stdin.close()
    if p.wait(): raise LoiStudio("âm thanh", "ffmpeg không ghi được bản trộn")
    d = chuan_am(tho, ra / "tieng.wav")
    return d | {"loi_tren_nen_db": round(10 * math.log10((nl[0] + 1e-9) / nl[1]), 1)}


def chuan_am(tho, ket):
    """Đưa một bản trộn thô về -14 LUFS, đỉnh thật dưới trần. Xong thì xóa bản thô, trả số đo."""
    dich, dinh = AT["chuan"]["lufs"], AT["chuan"]["dinh_that_dbtp"] - 1.0; g = dich - do_am(tho)["lufs"]
    for _ in range(4):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tho), "-af", f"volume={g:.3f}dB,aresample=192000,alimiter=limit={db(dinh):.4f}:attack=4:release=80:level=false,aresample={SR}", "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(ket)], check=True); d = do_am(ket)
        if abs(d["lufs"] - dich) <= .3: break
        g += dich - d["lufs"]
    Path(tho).unlink(); return d


def _muc_loi(loi):
    """Kéo cả tập giọng về cùng một mức, đo trên phần có tiếng."""
    e = np.concatenate([(lambda x: x[np.abs(x) > .02])(doc_wav(c["tep"])[0]) for c in loi[:40]]); return float(.16 / (np.sqrt((e ** 2).mean()) + 1e-9))


def do_am(tep):
    """Đo LUFS tích hợp và đỉnh thật bằng bộ đo ebur128 của ffmpeg."""
    s = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(tep), "-map", "0:a", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr.split("Summary:")[-1]; f = lambda r: float(re.search(r, s)[1]); return {"lufs": f(r"I:\s+(-?[\d.]+) LUFS"), "dinh_that_dbtp": f(r"Peak:\s+(-?[\d.]+|-inf) dBFS"), "lra": f(r"LRA:\s+(-?[\d.]+) LU")}


def ghep(hinh, tieng_, ra):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(hinh), "-i", str(tieng_), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", str(SR), "-ac", "2", "-shortest", "-movflags", "+faststart", str(ra)], check=True)
