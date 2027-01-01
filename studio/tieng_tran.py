"""Tiếng trận của từng quân: ngựa hí, voi rống, xe lăn, pháo nổ, tốt hò, gươm sĩ, hậu hai nhát. Tổng hợp bằng công thức, không mẫu thu ngoài.

Công thức mang từ hai repo của chủ kênh, đã được chủ kênh nghe duyệt ở đó:
  cờ tướng: cotuong-clip 1b55614, v7/battle_sound.py, v7/foley.py, v7/sound_cp08.py, v6/sfx.py (duyệt 22/12/2026)
  cờ vua:   covua-clip fcf548b, audio/steel.py, audio/synth.py (sắt thép va nhau, ngựa hí, Tượng là voi rống, Xe húc như pháo)
Cờ úp dùng tiếng cờ tướng. Quân còn úp đi ăn thì chỉ có một tiếng chung 'phục binh': nghe không đoán được nó là quân gì.

Mỗi tiếng có sẵn phần lấy đà trước lúc chạm. LECH[ten] là số giây từ đầu tiếng tới lúc chạm; am_thanh.tron tự lùi lại từng đó."""
import numpy as np
from scipy import signal
from scipy.signal import butter, fftconvolve, lfilter, sawtooth, sosfilt

SR = 48000; B = SR // 30; HIT = 16 * B          # điểm chạm ở khung 16 như bản đã duyệt
rng = np.random.default_rng
giay = lambda d: np.arange(int(d * SR)) / SR
bp = lambda x, a, b, k=2: sosfilt(butter(k, [a / (SR / 2), min(b / (SR / 2), .99)], "band", output="sos"), x)
lp = lambda x, a, k=2: sosfilt(butter(k, a / (SR / 2), "low", output="sos"), x)
hp = lambda x, a, k=2: sosfilt(butter(k, a / (SR / 2), "high", output="sos"), x)
chuan = lambda x: np.asarray(x, float) / max(1e-8, float(np.max(np.abs(x))))
tat = lambda n, tau: np.exp(-np.arange(n) / (tau * SR))


def env(n, a=.005, d=.3, k=4.0): t = np.arange(n) / SR; return np.clip(t / max(a, 1e-4), 0, 1) * np.exp(-k * np.maximum(0, t - a) / max(d, 1e-4))
def mep(n, ms=18): t = np.arange(n) / SR; return np.minimum(1, t / (ms / 1000)) * np.minimum(1, np.maximum(0, (n - 1 - np.arange(n)) / (SR * ms / 1000)))
def cong_huong(x, hz, rong): r = np.exp(-np.pi * rong / SR); return lfilter([1 - r], [1, -2 * r * np.cos(2 * np.pi * hz / SR), r * r], x)


def dat(bus, x, at, g, pan=0.0):
    """Đặt tiếng một kênh vào bus hai kênh (2, n) tại mẫu 'at', pan từ -1 tới 1 hoặc (từ, tới)."""
    at = int(at); x = x[-at:] if at < 0 else x; at = max(at, 0); n = min(x.shape[-1], bus.shape[1] - at)
    if n <= 0: return
    if x.ndim == 2: bus[:, at:at + n] += g * x[:, :n]; return
    a = (np.clip(np.linspace(*pan, n) if isinstance(pan, tuple) else np.full(n, pan), -1, 1) + 1) * np.pi / 4; bus[:, at:at + n] += g * x[:n] * np.stack([np.cos(a), np.sin(a)])


# ---------------------------------------------------------------- cờ tướng (cotuong-clip)
def ngua_hi(hat):
    """Ngựa hí: vút lên, rung dần rồi xuống, kết bằng tiếng khịt mũi."""
    r = rng(hat); d = 1.55; n = int(d * SR); t = np.arange(n) / SR; f = np.interp(t, [0, .10, .30, .60, 1.0, 1.35, d], [480, 980, 1180, 1010, 760, 520, 380]) * r.uniform(.94, 1.06)
    sau = np.interp(t, [0, .25, .6, d], [.01, .05, .13, .16]); rung = 2 * np.pi * np.cumsum(np.interp(t, [0, .5, d], [13, 11, 8])) / SR; f = f * (1 + sau * np.sin(rung) + .012 * chuan(lp(r.normal(size=n), 40))); ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.tanh(1.3 * sum(np.sin(ph * h + .3 * h) / h ** .75 for h in range(1, 9))) + .35 * np.sin(2 * np.pi * np.cumsum(f * 1.47) / SR) + .5 * chuan(bp(r.normal(size=n), 700, 5200))
    x = .15 * x + chuan(cong_huong(x, 1250, 260)) + .7 * chuan(cong_huong(x, 2600, 420)) + .35 * chuan(cong_huong(x, 3900, 600)); muc = np.interp(t, [0, .05, .25, .7, 1.2, d], [0, .6, 1, .85, .45, 0]) * (1 - .42 * np.clip(sau * 6, 0, 1) * (.5 + .5 * np.cos(rung)))
    o = np.zeros(n + int(.45 * SR)); o[:n] = chuan(x * muc); m = int(.5 * SR); u = np.arange(m) / SR; o[-m:] += .38 * chuan(bp(r.normal(size=m), 160, 1700) * (.55 + .45 * np.sin(2 * np.pi * 27 * u))) * np.exp(-u * 7) * np.minimum(1, u * 60); return chuan(o)


def linh_ho(hat, nguoi=46, d=1.25):
    """Đám đông lính hò: nhiều giọng nam lệch nhau, âm 'a' và 'ơ', trải hai bên tai."""
    r = rng(hat); o = np.zeros((2, int((d + .35) * SR)))
    for _ in range(nguoi):
        l = r.uniform(.6, 1) * d; m = int(l * SR); t = np.arange(m) / SR; f = r.uniform(125, 235) * np.interp(t / l, [0, .18, .6, 1], [.82, 1.22, 1.12, .78]); f = f * (1 + .018 * np.sin(2 * np.pi * r.uniform(4, 7) * t + r.uniform(0, 6)) + .02 * chuan(lp(r.normal(size=m), 25)))
        hong = sawtooth(2 * np.pi * np.cumsum(f) / SR) + .35 * r.normal(size=m); k = r.uniform(.9, 1.13); mieng = ((760, 110), (1220, 150), (2650, 260)) if r.random() < .65 else ((560, 110), (1050, 150), (2500, 260))
        v = sum(chuan(cong_huong(hong, hz * k, w)) * g for (hz, w), g in zip(mieng, (1, .75, .4))); v = lp(v * np.interp(t / l, [0, .08, .55, 1], [0, 1, .8, 0]), r.uniform(2600, 6000)); dat(o, chuan(v), r.uniform(0, .22) * SR, r.uniform(.4, 1), r.uniform(-.9, .9))
    return o / np.max(np.abs(o))


def va(loai, hat):
    """Tiếng chạm theo chất liệu: lưỡi kiếm, khiên, vó, bánh xe, đất, đá."""
    d, hz, tt, dai, tram = {"kiem": (.55, (790, 1579, 2370, 3519, 5213), (16, 23, 8, 13, 29), (1300, 9800), .36), "khien": (.48, (126, 248, 462, 779, 1300), (16, 21, 28, 34, 49), (260, 4800), .60), "vo": (.26, (87, 149, 280, 526), (24, 39, 52, 65), (280, 5100), .70), "banh": (.62, (81, 123, 225, 416, 721), (7, 13, 17, 30, 41), (180, 3500), .65), "dat": (.70, (64, 110, 174, 333), (7, 14, 21, 25), (120, 2500), .85), "da": (.80, (50, 83, 151, 284, 493), (6, 10, 16, 28, 38), (110, 6800), .90)}[loai]
    n = int(d * SR); t = np.arange(n) / SR; r = rng(hat); s = np.zeros(n)
    for i, (f, k) in enumerate(zip(hz, tt)): s += np.sin(2 * np.pi * f * r.uniform(.96, 1.04) * t + r.uniform(0, .18)) * np.exp(-k * t) / (1 + .52 * i)
    x = .67 * s + .86 * chuan(bp(r.normal(size=n), *dai)) * np.exp(-t * (55 if loai == "kiem" else 38)) + tram * .67 * np.sin(2 * np.pi * np.cumsum(68 + 68 * np.exp(-t * 28)) / SR) * np.exp(-t * 16)
    if loai in ("da", "dat", "banh", "vo"):
        for j, c in enumerate(r.uniform(.026, min(d * .75, .32), 5)): i = int(c * SR); m = min(n - i, int(.045 * SR)); x[i:i + m] += (.15 / (1 + .2 * j)) * chuan(bp(r.normal(size=m), 700, 4600)) * np.exp(-np.arange(m) / SR * 90)
    return chuan(x * np.minimum(1, t * 1250) * mep(n, 8))


def vo_chay(hat, kieu="phi"):
    o = np.zeros(SR); r = rng(hat)
    for j, a in enumerate({"di": (0, .24, .48, .72), "chay": (0, .10, .31, .46), "phi": (0, .075, .15, .265, .38, .47)}[kieu]): i = round((a + (0 if j == 0 else r.uniform(-.013, .013))) * SR); y = va("vo", hat + j * 37)[:SR - i]; o[i:i + len(y)] += y * r.uniform(.65, 1)
    return chuan(o)


def xe_lan(d, hat):
    """Xe lăn: gỗ lọc cọc, trục kẽo kẹt, sỏi lạo xạo."""
    r = rng(hat); n = int(d * SR); t = np.arange(n) / SR; x = .9 * chuan(lp(r.normal(size=n), 170, 3)) + .28 * chuan(bp(r.normal(size=n), 900, 4200))
    for k in np.arange(0, d - .2, .085): i = int((k + r.uniform(0, .025)) * SR); y = va("banh", int(hat + k * 999))[:int(.12 * SR)]; y = y * np.exp(-np.arange(len(y)) / SR * 26); m = min(len(y), n - i); x[i:i + m] += y[:m] * r.uniform(.3, .75)
    l = np.sin(2 * np.pi * 2.6 * t); ket = np.sin(2 * np.pi * np.cumsum(520 + 130 * l) / SR) * np.clip(l, 0, 1) ** 3; return chuan(x + .16 * chuan(bp(np.tanh(4 * ket) + .3 * r.normal(size=n) * np.abs(ket), 400, 2600))) * mep(n, 60)


def dat_rung(hat, nang=True):
    """Chạm đất: nền trầm, tiếng kéo và những hạt sỏi văng lệch nhịp."""
    r = rng(hat); n = int(.94 * SR); t = np.arange(n) / SR; soi = r.normal(size=n); cao = (68 if nang else 108) + r.uniform(48, 75) * np.exp(-t * 28); x = (np.sin(2 * np.pi * np.cumsum(cao) / SR) + 1.8 * bp(soi, 75, 260)) * env(n, .003, .56 if nang else .27) + bp(soi, 400, 4900) * (.53 * env(n, .002, .104) + .19 * env(n, .084, .43))
    for a in r.uniform(.014, .75, 39): i = int(a * SR); m = min(int(r.integers(560, 2400)), n - i); x[i:i + m] += bp(r.normal(size=m), 480, r.uniform(1400, 5200)) * env(m, .001, m / SR) * .52 * (1 - a) ** 2
    return chuan(x)


def voi_rong(hat):
    """Voi rống: trượt cao độ nhanh, tiếng rung và hơi thở không đồng pha."""
    r = rng(hat); t = giay(1.84); n = len(t); tho = r.normal(size=n); f = np.interp(t, [0, .16, .31, .51, .85, 1.17, 1.42, 1.84], [186, 283, 435, 463, 379, 395, 220, 135]) * r.uniform(.91, 1.07) * (1 + lp(tho, 46) * .54 + .014 * np.sin(34 * t + .7 * np.sin(19 * t))); ph = 2 * np.pi * np.cumsum(f) / SR
    v = np.tanh(sum(np.sin(ph * h + .04 * h * np.sin(t * 43)) / h ** .85 for h in range(1, 10)) * (1 + .18 * np.sin(ph * .487) + .12 * np.sin(ph * .316)) * 1.45); p = np.interp(t, [0, .11, .24, .47, .87, 1.2, 1.53, 1.84], [0, .12, .66, 1, .82, .71, .11, 0])
    return chuan(p * (.37 * v + bp(v, 570, 2350) + .68 * bp(tho, 350, 3600)) + .45 * bp(tho, 130, 600) * env(n, .16, 1.65))


def day_bat(hat): n = int(.33 * SR); t = np.arange(n) / SR; x = chuan(bp(rng(hat).normal(size=n), 900, 7200)); return chuan((x * np.exp(-t * 31) + .73 * np.sin(2 * np.pi * (340 * t - 155 * t * t)) * np.exp(-t * 13)) * np.minimum(1, t * 1400) * mep(n, 8))
def gio_luot(hat, d=.32): n = max(32, round(d * SR)); t = np.linspace(0, 1, n); r = rng(hat); return chuan((.86 * chuan(bp(r.normal(size=n), 320, 4400)) + .15 * chuan(bp(r.normal(size=n), 800, 7600))) * np.sin(np.pi * t) ** 1.6)
def ban_da(hat): t = giay(1.3); n = len(t); r = rng(hat); return chuan(bp(r.normal(size=n), 300, 900) * (.5 + .5 * np.sin(2 * np.pi * 23 * t)) * env(n, .05, .35) * .6 + np.sin(2 * np.pi * (70 + 40 * np.exp(-t * 20)) * t) * env(n, .002, .2) + bp(r.normal(size=n), 400, 2400) * np.exp(-((t - .35) / .18) ** 2) * .9)
def trong_tran(hat): t = giay(1.4); n = len(t); return chuan(np.sin(2 * np.pi * np.cumsum(52 + 48 * np.exp(-t * 18)) / SR) * env(n, .002, .55) + bp(rng(hat).normal(size=n), 120, 900) * env(n, .001, .05) * .6)
def guom_cham(hat): t = giay(1.2); n = len(t); return chuan((sum(np.sin(2 * np.pi * f * t) * a * np.exp(-t * k) for f, a, k in ((2350, .6, 3.5), (3610, .45, 4.5), (5230, .3, 6), (7400, .2, 9))) * .7 + bp(rng(hat).normal(size=n), 1500, 12000) * env(n, .0005, .02) * 1.5) * np.minimum(1, t / .0008))


def no(hat):
    """Đá nổ dội: nền trầm, tiếng xé, mảnh vụn rơi."""
    t = giay(2.0); n = len(t); r = rng(hat); x = np.sin(2 * np.pi * (45 + 70 * np.exp(-t * 12)) * t) * env(n, .002, .6) * 1.3 + hp(r.normal(size=n), 800) * env(n, .0005, .06) * .9
    for k in r.uniform(.05, .9, 14): i = int(k * SR); m = int(.04 * SR); x[i:i + m] += bp(r.normal(size=m), 1200, 6000) * env(m, .001, .02) * r.uniform(.15, .4)
    return chuan(x)


def buoc(hat, d=.42, nhip=4.3):
    n = int(d * SR); o = np.zeros(n); r = rng(hat)
    for k in np.arange(0, d, 1 / nhip):
        i = int(k * SR); m = min(int(.08 * SR), n - i)
        if m > 10: o[i:i + m] += lp(r.normal(size=m), 1200) * env(m, .002, .04) + .25 * bp(r.normal(size=m), 3000, 7000) * env(m, .001, .02)
    return chuan(o)


def vong_lung(bus, hat, muc=.22):
    """Vọng thung lũng ngắn."""
    r = rng(hat); u = giay(.9); n = bus.shape[1]
    for c in (0, 1): x = bp(r.normal(size=len(u)), 150, 2600) * np.exp(-5 * u) * np.clip((u - .04) * 25, 0, 1); e = fftconvolve(bus[c], x / np.linalg.norm(x))[:n]; bus[c] += e * muc * np.linalg.norm(bus[c]) / max(1e-9, np.linalg.norm(e))
    return bus


def _tuong(ma, hat):
    """Một trận ăn quân cờ tướng. Chạm ở HIT."""
    s = 6301 + 13 * hat; o = np.zeros((2, int(3.1 * SR)))
    if ma == "N": dat(o, vo_chay(s + 1), 0, .40, (-.6, .2)); dat(o, ngua_hi(s), .10 * SR, .42, (.05, .3)); dat(o, guom_cham(s), HIT, .20, .3); dat(o, va("kiem", s + 2), HIT, .34, .3); dat(o, va("khien", s + 3), HIT + 5 * B, .18, .4)
    elif ma == "B":
        v = voi_rong(s); u = np.arange(len(v)) / SR + .05 - HIT / SR; dat(o, v * np.interp(u, [-.14, -.01, .07, .28], [1, .5, .5, 1]), .05 * SR, .46, (-.35, .2));          # voi nhường một nhịp cho tiếng dậm
        [dat(o, dat_rung(s + k), k * B, .42 if k == 16 else .24, -.2) for k in (2, 9, 16)]; dat(o, va("dat", s + 2), HIT, .34, .3)
    elif ma == "R": dat(o, xe_lan(1.0, s), 0, .46, (-.6, .3)); dat(o, vo_chay(s + 1), 0, .30, (-.5, .3)); dat(o, va("banh", s + 2), HIT, .44, .3); dat(o, dat_rung(s), HIT, .40, .3); dat(o, ngua_hi(s + 3), 1.05 * SR, .17, .35)
    elif ma == "C": dat(o, day_bat(s), round(HIT * .30), .24, -.6); dat(o, ban_da(s), round(HIT * .2), .38, -.5); dat(o, gio_luot(s + 1, .24), round(HIT * .5), .22, (-.6, .5)); dat(o, no(s), HIT, .74, .2); dat(o, va("da", s + 2), HIT, .44, .3); dat(o, linh_ho(s + 7, 22, 1.0), HIT + int(.35 * SR), .16)
    elif ma == "P": dat(o, linh_ho(s), 0, .46); dat(o, buoc(s, .5, 7), 0, .22, (-.4, .1)); dat(o, guom_cham(s), HIT, .19, .25); dat(o, va("khien", s + 9), HIT, .36, .35); dat(o, guom_cham(s + 4), HIT + 10 * B, .12, .1)
    elif ma == "A": dat(o, tuot_guom(s, .40), HIT - int(.46 * SR), .34, (-.5, .1)); dat(o, guom(s), HIT, .50, .25); dat(o, gio_luot(s + 3, .16), HIT + 2 * B, .22, (.3, -.3)); dat(o, guom(s + 1, 1.12), HIT + 5 * B, .46, -.25); dat(o, va("kiem", s + 2), HIT, .28, .2)
    elif ma == "K": dat(o, trong_tran(s + 2), HIT - int(.40 * SR), .40); dat(o, tuot_guom(s, .5), HIT - int(.52 * SR), .30, -.2); dat(o, guom(s, 1.5), HIT, .58, .1); dat(o, trong_tran(s + 5), HIT, .60); dat(o, dat_rung(s), HIT, .30)
    else: dat(o, chuan(bp(rng(s).normal(size=SR), 120, 700) * np.sin(np.pi * np.linspace(0, 1, SR)) ** 2), 0, .24); dat(o, gio_luot(s, .36), HIT - int(.34 * SR), .34, (-.5, .4)); dat(o, va("kiem", s + 2), HIT, .46, .2); dat(o, va("khien", s + 3), HIT + 3 * B, .22, .3)          # X: phục binh, chưa ai biết là quân gì
    dat(o, trong_tran(s), HIT, .22); return vong_lung(o, s)


# ---------------------------------------------------------------- cờ vua, quân thép (covua-clip)
def _giong(f0, hoa, doc): ph = 2 * np.pi * np.cumsum(f0) / SR; return sum(np.where(k * f0 < 15000, np.sin(k * ph + .7 * k), 0) / k ** doc for k in range(1, hoa + 1))


def chien_ma(hat, d=1.15):
    """Ngựa chiến: vút nhanh, xuống dài, rung rộng dần, khịt mũi."""
    r = rng(hat); t = giay(d); u = t / d; p = 1 + .06 * r.standard_normal(); nhip = 11 + 2 * r.random(); f0 = np.interp(u, [0, .12, .3, .7, 1], [620, 1180, 1060, 700, 430]) * p; rung = np.sin(2 * np.pi * nhip * t) * np.interp(u, [0, .15, .5, 1], [0, .03, .11, .14])
    x = _giong(f0 * (1 + rung + .02 * lp(r.standard_normal(len(t)), 40) * .25), 14, .9); x = .5 * x + 1.4 * bp(x, 900, 1700) + 1.1 * bp(x, 2300, 3600); x = (chuan(x) + bp(r.standard_normal(len(t)), 1500, 6000) * .35) * (1 - .55 * np.interp(u, [0, .25, 1], [0, .3, 1]) * (.5 + .5 * np.sin(2 * np.pi * nhip * t + 1.2))) * np.interp(u, [0, .06, .65, 1], [0, 1, .8, 0])
    ts = giay(.32); k = bp(r.standard_normal(len(ts)), 250, 2600) * (.55 + .45 * np.sign(np.sin(2 * np.pi * 27 * ts))) * np.exp(-ts / .1); o = np.zeros(len(t) + int(.22 * SR)); o[:len(t)] += x; o[-len(ts):] += .45 * chuan(k); return chuan(o)


def voi_chien(hat, d=1.3):
    """Voi chiến: hơi kèn uốn lên, rách ở giữa rồi rơi xuống, nền ngực rung."""
    r = rng(hat); t = giay(d); u = t / d; tho = chuan(lp(r.standard_normal(len(t)), 90)); f = np.interp(u, [0, .1, .35, .6, .85, 1], [290, 430, 560, 530, 420, 300]) * (1 + .05 * r.standard_normal()) * (1 + .035 * tho + .012 * np.sin(2 * np.pi * 6.5 * t)); x = np.tanh(1.8 * chuan(_giong(f, 26, .55))); x = .6 * x + 1.5 * bp(x, 700, 1500) + 1.3 * bp(x, 2200, 4200)
    rach = 1 - np.interp(u, [0, .35, .7, 1], [.15, .5, .55, .2]) * (.5 + .5 * np.sin(2 * np.pi * np.cumsum(52 + 14 * tho) / SR)); x = (chuan(x) * rach + bp(r.standard_normal(len(t)), 900, 5000) * .22) * np.interp(u, [0, .07, .4, .8, 1], [0, .9, 1, .75, 0]) + np.sin(2 * np.pi * np.cumsum(46 + 10 * u) / SR) * .22 * np.interp(u, [0, .3, 1], [0, 1, 0]); return chuan(x)


def _thep(hat):
    r = rng(hat); t = giay(1.4); n = len(t); x = np.zeros(n); g = 900 + 400 * r.random()
    for k, m in enumerate((1, 1.47, 2.09, 2.56, 3.17, 4.11, 5.4)): x += np.sin(2 * np.pi * g * m * (1 + .01 * r.standard_normal()) * t + r.random() * 6) * tat(n, .5 / (1 + k * .5)) / (1 + k * .4)
    return chuan((x + hp(r.standard_normal(n), 1500) * tat(n, .01) * 1.5) * np.minimum(1, t / .001) * np.linspace(1, 0, n))


def guom(hat, co=1.0): x = _thep(hat); return chuan(np.interp(np.arange(0, len(x) - 1, 1 / co), np.arange(len(x)), x)) if co != 1 else x
def khien(hat): x = guom(hat, 1.15); n = int(.3 * SR); x[:n] += 1.3 * bp(rng(hat).standard_normal(n), 120, 700) * tat(n, .04); return chuan(x * np.exp(-np.arange(len(x)) / (.35 * SR)))


def tuot_guom(hat, d=.42):
    """Gươm rời vỏ: tiếng cạ dâng lên rồi ngân."""
    r = rng(hat); t = giay(d + .5); n = len(t); u = np.clip(t / d, 0, 1); z = r.standard_normal(n); x = (bp(z, 1800, 4000) * (1 - u) + bp(z, 4000, 9500) * u) * np.where(t < d, .3 + .7 * u ** 2, np.exp(-(t - d) / .02)); return chuan(x + sum(a * np.sin(2 * np.pi * f * t) for f, a in ((3150, 1), (4730, .6), (6890, .35))) * np.where(t < d, .35 * u ** 3, np.exp(-(t - d) / .14) * .35))


def buoc_thep(hat, nang=1.0):
    """Tượng sắt đặt xuống gỗ: thịch, giáp rung, ngân ngắn."""
    r = rng(hat); t = giay(.32); n = len(t); x = 1.1 * nang * np.sin(2 * np.pi * np.cumsum((95 - 25 * min(nang, 1.6)) * np.exp(-t * 9) + 45) / SR) * tat(n, .05 * nang) + bp(r.standard_normal(n), 180, 900) * tat(n, .022 * nang) * .8 + .13 * sum(np.sin(2 * np.pi * f * (1 + .03 * r.standard_normal()) * t + 6 * r.random()) * tat(n, k) for f, k in ((1720, .03), (2610, .045), (3980, .03))) / nang
    for _ in range(4): k = int(r.uniform(.004, .09) * SR); m = min(n - k, int(.02 * SR)); x[k:k + m] += .35 * hp(r.standard_normal(m), 3000) * tat(m, .004) * r.uniform(.3, .8)
    return chuan(x)


def banh_sat(d, hat):
    """Tháp công thành trên bánh sắt: rền trầm, lách cách từng nan, trục rít mỏng."""
    r = rng(hat); t = giay(max(.3, d)); n = len(t); v = np.sin(np.pi * np.clip(t / t[-1], 0, 1)) ** .6; x = (chuan(lp(r.standard_normal(n), 170, 3) * (.75 + .25 * np.sin(2 * np.pi * np.cumsum(9 * v) / SR))) * .8 + bp(r.standard_normal(n), 700, 2600) * .28 * (.6 + .4 * np.sin(2 * np.pi * np.cumsum(23 * v) / SR)) + np.sin(2 * np.pi * np.cumsum(1450 + 120 * np.sin(2 * np.pi * 3.1 * t)) / SR) * .09 * np.clip(np.sin(2 * np.pi * 2.3 * t), 0, 1)) * v
    for k in np.flatnonzero(np.diff(np.floor(np.cumsum(10 * v) / SR))): m = min(n - k, int(.05 * SR)); x[k:k + m] += bp(r.standard_normal(m), 300, 1800) * tat(m, .008) * .8 if m > 10 else 0
    return chuan(x * mep(n, 50))


def huc(hat): t = giay(1.7); n = len(t); r = rng(hat); x = lp(r.standard_normal(n), 3500) * tat(n, .028) * 1.2 + np.sin(2 * np.pi * np.cumsum(125 * np.exp(-t * 6) + 38) / SR) * tat(n, .34) * 1.3 + lp(r.standard_normal(n), 220) * tat(n, .4) * 2.2; p = lp(_thep(hat), 3000); x[:len(p)] += .35 * p; return chuan(np.tanh(1.3 * x))
def do_xuong(hat, nang=1.0):
    o = np.zeros(int(.75 * SR))
    for k, (a, g) in enumerate(((0, 1), (.13, .4), (.22, .2))): x = buoc_thep(hat + k, nang * 1.2); i = int(a * SR); o[i:i + len(x)] += g * x
    return chuan(o)


def _truoc_don(x, dau, cham): thap = lp(x, 2800); x = thap + .32 * (x - thap); t = dau + np.arange(len(x)) / SR; return x * np.clip(1 - (t - (cham - .3)) / .25, .35, 1)          # tiếng thú nhường chỗ cho tiếng thép lúc chạm


def _vua(ma, hat):
    """Một trận ăn quân cờ vua, quân thép. Chạm ở HIT."""
    s = 101 + 17 * hat; o = np.zeros((2, int(2.9 * SR))); h = HIT / SR
    if ma == "N": dat(o, _truoc_don(chien_ma(s), 0, h), 0, .60, (-.3, .2)); [dat(o, va("vo", s + k), a * SR, .34, -.2) for k, a in enumerate((.05, .13, .30, .37))]; dat(o, guom(s), HIT, .74, .2)
    elif ma == "B": dat(o, _truoc_don(voi_chien(s), 0, h), 0, .70, (-.3, .2)); dat(o, guom(s, 1.2), HIT, .62, .2); dat(o, dat_rung(s), HIT, .34)
    elif ma == "R": dat(o, banh_sat(.62, s), 0, .50, (-.6, .2)); dat(o, huc(s), HIT, .95, .1)
    elif ma == "Q": dat(o, tuot_guom(s, .42), HIT - int(.48 * SR), .44, (-.4, .1)); dat(o, guom(s, .86), HIT, .66, .3); dat(o, gio_luot(s + 3, .14), HIT + 3 * B, .24, (.4, -.4)); dat(o, guom(s + 1, .8), HIT + 6 * B, .62, -.3)
    elif ma == "K": dat(o, tuot_guom(s, .5), 0, .40, -.2); dat(o, buoc_thep(s, 1.5), .22 * SR, .5); dat(o, guom(s, 1.5), HIT, .74, .1); dat(o, no(s), HIT + int(.02 * SR), .42)
    else: [dat(o, buoc_thep(s + k, .8), a * SR, .30, -.2) for k, a in enumerate((.08, .24, .40))]; dat(o, khien(s), HIT, .74, .2)
    dat(o, do_xuong(s + 5, 1.1), HIT + int(.32 * SR), .36, .35); return vong_lung(o, s, .14)


# ---------------------------------------------------------------- bước đi không ăn quân và lúc lộ mặt
def _di(ma, hat):
    """Đi thường: nhỏ và ngắn, chỉ đủ để nhận ra quân nào đang đi."""
    s = 901 + 29 * hat; o = np.zeros((2, int(.95 * SR)))
    if ma == "N": dat(o, vo_chay(s, "chay"), 0, .8, (-.4, .2))
    elif ma == "R": dat(o, xe_lan(.5, s), 0, .8, (-.4, .2))
    elif ma == "B": dat(o, dat_rung(s, False), 0, .5, -.2); dat(o, dat_rung(s + 3, False), .22 * SR, .8, .1)
    elif ma == "C": dat(o, xe_lan(.34, s), 0, .5, (-.3, .1)); dat(o, va("banh", s + 2), .30 * SR, .7)
    elif ma == "Q": dat(o, tuot_guom(s, .28), 0, .7, (-.3, .2))
    elif ma == "A": dat(o, gio_luot(s, .26), 0, .7, (-.3, .3)); dat(o, va("kiem", s), .24 * SR, .22)
    elif ma == "K": dat(o, trong_tran(s), 0, .9)
    else: dat(o, buoc(s, .5, 5), 0, .8, (-.2, .2))
    return o


def _hien(ma, hat):
    """Cờ úp, lúc vừa lộ mặt: tiếng của đúng quân đó. Chỉ gọi sau khi khán giả đã thấy mặt quân."""
    s = 401 + 23 * hat; o = np.zeros((2, int(2.2 * SR)))
    if ma == "N": dat(o, ngua_hi(s), 0, .9)
    elif ma == "B": dat(o, voi_rong(s), 0, .9)
    elif ma == "R": dat(o, xe_lan(.8, s), 0, .7, (-.5, .4)); dat(o, va("banh", s), .05 * SR, .7)
    elif ma == "C": dat(o, no(s), 0, .9)
    elif ma == "P": dat(o, linh_ho(s, 24, 1.0), 0, .9)
    else: dat(o, tuot_guom(s, .3), 0, .9, (-.3, .3))
    return vong_lung(o, s, .18)


TUONG = {"N": "Mã: vó phi, ngựa hí", "B": "Tượng: voi rống, đất rung", "R": "Xe: xe trận lăn và húc", "C": "Pháo: bắn đá, nổ dội", "P": "Tốt: lính hò, khiên giáo", "A": "Sĩ: tuốt gươm, hai nhát", "K": "Tướng: trống trận, đại đao", "X": "Quân úp: phục binh"}
VUA = {"N": "Mã: ngựa chiến hí, thép", "B": "Tượng: voi chiến rống, thép", "R": "Xe: tháp bánh sắt, húc như pháo", "Q": "Hậu: tuốt gươm, hai nhát", "K": "Vua: bước nặng, đại kiếm", "P": "Tốt: bước giáp, khiên"}
TEN = {f"an-co-tuong-{k}": f"Ăn quân cờ tướng, cờ úp, {v}" for k, v in TUONG.items()} | {f"an-co-vua-{k}": f"Ăn quân cờ vua, {v}" for k, v in VUA.items()} | {f"di-{k}": f"Bước đi, {v}" for k, v in {"N": "vó ngựa", "R": "bánh xe", "B": "bước voi", "C": "kéo pháo", "Q": "gươm lướt", "A": "áo và gươm", "K": "một tiếng trống", "P": "bước lính"}.items()} | {f"hien-{k}": f"Lộ mặt, {v}" for k, v in {"N": "ngựa hí", "B": "voi rống", "R": "xe lăn", "C": "pháo nổ", "P": "lính hò", "A": "tuốt gươm"}.items()}
BU = {"an-co-vua-R": -6}          # bù cho tiếng dày hơn hẳn các tiếng khác, dB
LECH = {k: HIT / SR for k in TEN if k[:3] == "an-"}; BAN = 3          # mỗi tiếng ăn quân có 3 bản khác nhau để không lặp y hệt


def ten_an(mon, ma): return f"an-{'co-vua' if mon == 'co-vua' else 'co-tuong'}-{ma}"


def tao(ten, hat=0):
    """Mảng (2, n), đỉnh 1, tắt êm ở cuối."""
    loai, ma = ten.rsplit("-", 1); x = {"an-co-tuong": _tuong, "an-co-vua": _vua, "di": _di, "hien": _hien}[loai](ma, hat); n = x.shape[1]; k = int((.9 if loai[:2] == "an" else .3) * SR); x[:, n - k:] *= np.cos(np.linspace(0, np.pi / 2, k)) ** 2; return (x / np.abs(x).max()).astype(np.float32)
