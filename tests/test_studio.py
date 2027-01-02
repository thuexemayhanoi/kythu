"""Test của KỲ THỦ STUDIO. Không cần engine, không cần giọng đọc: chỉ luật, hình, timeline, âm thanh và các bẫy lỗi cố ý cài vào."""
import copy
import json
import math
import re
import tempfile
import unittest
from pathlib import Path

import numpy as np

import studio
from dau_truong.tro_choi import SaiLuat
from studio import GOC, LoiStudio, am_thanh, anh_bia, ban_ve, cau_hinh, chien_thuat, chuyen_dong, dao_dien, don_danh, don_the, dung_hinh, giong_khop, hieu_ung, kenh, kiem, loat, loi_binh, mau_don, may_quay, mo_dau, quan_ve, san_xuat, seo, tieng_tran, tu_soan
from studio.van import Van, di_bien, o_so, o_ten, tim

TAM = Path(tempfile.mkdtemp()); XQ = "rnbakabnr/9/1c5c1/p1p1p1p1p/9/9/P1P1P1P1P/1C5C1/9/RNBAKABNR w - - 0 1"


def van(mon, nuoc, fen=None, kq="*", ma="thu"):
    f = TAM / f"{ma}-{abs(hash((mon, tuple(nuoc), fen)))}.json"; f.write_text(json.dumps({"mon": mon, "id": ma, "ben": ["A", "B"], "kq": kq, "nuoc": nuoc, **({"fen": fen} if fen else {})})); return Van(f)


def don(v, i=None): return {d["don"] for d in don_the.nhan_don(v, i or len(v.nuoc))}
def mau(ma): return Van(*tim(ma))


def timeline(v, nuoc, kho="ngang", **k):
    b = san_xuat.KHO[kho]; tong = nuoc[-1].get("tl1", nuoc[-1]["t1"]) + 1.5; return {"kho": kho, "w": b["w"], "h": b["h"], "fps": 30, "mo": .1, "dong": .1, "tong": tong, "khung": int(tong * 30), "tieu_de": "Thử", "van": [v.id], "cau": [], "dau": [], "hieu_ung": [], "may_quay": [], "tieng": [], "hud": [], "pha": [{"t0": 0, "loai": "chinh", "van": 0, "tu_the": nuoc[0]["luot"] - 1, "nuoc": nuoc}], **k}


class CoVua(unittest.TestCase):
    def test_nhap_thanh_hai_ben(s):
        v = van("co-vua", ["e1c1", "e8g8"], "r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1"); s.assertEqual([n.dac_biet for n in v.nuoc], [["nhap-thanh"]] * 2); s.assertEqual((v.the[1][2, 0].ma, v.the[1][3, 0].ma), ("K", "R")); s.assertEqual((v.the[2][6, 7].ma, v.the[2][5, 7].ma), ("K", "R")); s.assertEqual(v.the[1][3, 0].so, v.the[0][0, 0].so)
    def test_bat_qua_duong(s): v = van("co-vua", ["d2d4", "e4d3"], "4k3/8/8/8/4p3/8/3P4/4K3 w - - 0 1"); n = v.nuoc[1]; s.assertEqual((n.dac_biet, n.o_bat, n.bat.ma), (["qua-duong"], (3, 3), "P")); s.assertNotIn((3, 3), v.the[2])
    def test_phong_cap(s): v = van("co-vua", ["a7a8q"], "7k/P7/8/8/8/8/8/K7 w - - 0 1"); s.assertEqual((v.nuoc[0].phong, v.the[1][0, 7].ma, v.the[1][0, 7].so), ("Q", "Q", v.the[0][0, 6].so)); s.assertIn("phong-cap", don(v))
    def test_chieu_doi_va_chieu_mo(s):
        f = "4k3/8/8/8/4N3/8/4R3/K7 w - - 0 1"; s.assertTrue({"chieu", "chieu-doi"} <= don(van("co-vua", ["e4f6"], f))); d = don(van("co-vua", ["e4c5"], f)); s.assertTrue({"chieu", "chieu-mo"} <= d); s.assertNotIn("chieu-doi", d)
    def test_chieu_het(s): v = van("co-vua", ["f2f3", "e7e5", "g2g4", "d8h4"]); s.assertTrue(v.nuoc[-1].het); s.assertEqual((v.kq, v.ly), ("0-1", "chiếu bí")); s.assertIn("chieu-het", don(v))
    def test_het_nuoc_la_hoa(s): v = van("co-vua", ["f7g6"], "7k/5Q2/8/8/8/8/8/K7 w - - 0 1"); s.assertEqual(v.kq, "1/2-1/2"); s.assertFalse(v.nuoc[-1].het)
    def test_ghim(s): v = van("co-vua", ["f1b5"], "4k3/8/2n5/8/8/8/8/4KB2 w - - 0 1"); d = next(x for x in don_the.nhan_don(v, 1) if x["don"] == "ghim"); s.assertEqual((d["o"][0], d["tu"]), ((2, 5), (1, 4)))
    def test_khong_ghim_khi_khong_co_vua_sau_lung(s): s.assertNotIn("ghim", don(van("co-vua", ["f1b5"], "7k/8/2n5/8/8/8/8/4KB2 w - - 0 1")))
    def test_xien(s): s.assertIn("xien", don(van("co-vua", ["a1e1"], "4q3/8/8/4k3/8/8/8/R5K1 w - - 0 1")))
    def test_don_doi(s): v = van("co-vua", ["d5c7"], "r3k3/8/8/3N4/8/8/8/4K3 w - - 0 1"); d = next(x for x in don_the.nhan_don(v, 1) if x["don"] == "don-doi"); s.assertEqual(set(d["o"]), {(0, 7), (4, 7)})
    def test_khong_goi_don_doi_khi_quan_bi_bat_lai(s): s.assertNotIn("don-doi", don(van("co-vua", ["d5c7"], "r3k3/8/1b6/3N4/8/8/8/4K3 w - - 0 1")))
    def test_phan_sat(s): s.assertIn("phan-sat", don(van("co-vua", ["d7d8"], "6k1/3R1ppp/8/3p4/8/8/r4PPP/6K1 w - - 0 1"))); s.assertNotIn("phan-sat", don(van("co-vua", ["d7d8"], "6k1/3R1ppp/8/3p4/8/8/5PPP/6K1 w - - 0 1")))
    def test_nuoc_sai_luat_bi_chan(s):
        for m in (["e2e5"], ["e2e4", "e7e5", "e1e3"]): s.assertRaises(SaiLuat, van, "co-vua", m)
    def test_kq_ghi_sai_bi_chan(s): s.assertRaises(SaiLuat, van, "co-vua", ["f2f3", "e7e5", "g2g4", "d8h4"], None, "1-0")


class CoTuong(unittest.TestCase):
    def sai(s, m, f=XQ): s.assertRaises(SaiLuat, van, "co-tuong", [m], f)
    def test_chan_ma(s): s.sai("b1d2"); van("co-tuong", ["b1c3"], XQ)
    def test_mat_tuong(s): f = "3k5/9/9/9/9/9/9/9/3P5/2B1K4 w - - 0 1"; s.sai("c1e3", f); van("co-tuong", ["c1a3"], f)
    def test_ngoi_phao(s): s.sai("b3b8"); v = van("co-tuong", ["b3b10"], XQ); s.assertEqual(v.nuoc[0].bat.ma, "N")
    def test_cung(s): s.sai("d1c1", "4k4/9/9/9/9/9/9/9/9/3K5 w - - 0 1")
    def test_tot_qua_song(s): f = "3k5/9/9/9/4P4/9/P8/9/9/4K4 w - - 0 1"; s.sai("a4b4", f); van("co-tuong", ["e6d6"], f)
    def test_tuong_doi_mat(s): s.sai("e3d3", "4k4/9/9/9/9/9/9/4R4/9/4K4 w - - 0 1")
    def test_het_nuoc_la_thua(s): v = van("co-tuong", ["i1i9"], "3k5/9/9/9/9/9/9/9/9/4K3R w - - 0 1"); s.assertEqual(v.kq, "1-0"); s.assertFalse(v.nuoc[-1].chieu)
    def test_phao_dau(s): s.assertIn("phao-dau", don(van("co-tuong", ["h3e3"], XQ))); s.assertNotIn("phao-dau", don(van("co-tuong", ["h3f3"], XQ)))
    def test_song_phao(s): s.assertIn("song-phao", don(van("co-tuong", ["b2e2"], "4k4/9/9/4C4/9/9/9/9/1C7/3K5 w - - 0 1")))
    def test_phao_chieu_nho_ngoi_dich_khong_phai_song_phao(s): s.assertNotIn("song-phao", don(van("co-tuong", ["b2e2"], "4k4/9/9/4p4/9/9/9/9/1C7/3K5 w - - 0 1")))
    def test_ma_ngoa_tao(s): s.assertIn("ma-ngoa-tao", don(van("co-tuong", ["b7c9"], "4k4/9/9/1N7/9/9/9/9/9/3K5 w - - 0 1")))
    def test_song_xe(s): d = don(van("co-tuong", ["i1i10"], "4k4/R8/9/9/9/9/9/9/9/3K4R w - - 0 1")); s.assertTrue({"song-xe", "chieu-het"} <= d)
    def test_mot_xe_khong_goi_song_xe(s): s.assertNotIn("song-xe", don(van("co-tuong", ["i1i10"], "4k4/9/9/9/9/9/9/9/9/3K4R w - - 0 1")))
    def test_xe_phao(s): s.assertIn("xe-phao", don(van("co-tuong", ["a6e6"], "4k4/9/9/9/R8/9/9/4C4/9/3K5 w - - 0 1")))
    def test_90_giao_diem(s): bc = ban_ve.BoCuc("co-tuong", "ngang"); p = [bc.tam((c, h)) for c in range(9) for h in range(10)]; s.assertEqual(len(set(p)), 90); s.assertAlmostEqual(p[10][0] - p[0][0], p[89][0] - p[79][0])


class CoUp(unittest.TestCase):
    @classmethod
    def setUpClass(c): c.v = mau("UP504")
    def test_the_dau_chi_ngua_hai_tuong(s): t = s.v.the[0]; s.assertEqual((len(t), sum(q.ma == "K" for q in t.values()), sum(q.ma == "X" for q in t.values())), (32, 2, 30))
    def test_quan_chi_lo_sau_khi_di(s):
        da = set()
        for i, t in enumerate(s.v.the):
            if i: da.add(s.v.nuoc[i - 1].quan.so)
            s.assertFalse([q for q in t.values() if q.ma not in "XK" and q.so not in da])
    def test_moves_json_khong_lo(s):
        d = s.v.cong_khai(); j = json.dumps(d); s.assertNotIn('"xep"', j); s.assertNotIn('"hat"', j)
        for n, x in zip(s.v.nuoc, d["nuoc"]):
            if n.bat and n.bat.ma == "X": s.assertEqual(x["bat"], "X")
    def test_bang_da_bat_giu_quan_up(s): b = s.v.bat_duoc(51, 0); s.assertTrue(any(q.ma == "X" for q in b))
    def test_hai_mau_up_giong_nhau_tuyet_doi(s): a = quan_ve.mat("co-up", "X", 0, 933); s.assertIs(a, quan_ve.mat("co-up", "X", 0, 933)); r = a.shape[0] // 2; g = a[r - 30:r + 30, r - 30:r + 30, :3].astype(int); s.assertLess(g.std(axis=(0, 1)).max(), 9)
    def test_bien_dung_truoc_quan_up(s): i = 26; s.assertEqual(di_bien(s.v, i, ["f0e1"]), [])
    def test_nhac_quan_phai_chi_dung_o(s):
        """Câu nhắc quân mà nước đi không đụng tới: chỉ đúng ô quân ấy thì nhận, chỉ nhầm quân hoặc không chỉ thì vẫn bị trừ. Quân úp không lộ tên."""
        v = mau("TH02"); i = next(i for i, n in enumerate(v.nuoc, 1) if n.quan.ma != "C" and not n.bat and any(q.ma == "C" for q in v.the[i].values())); o = lambda m: next(o_ten(x, v.mon) for x, q in v.the[i].items() if q.ma == m); n = v.nuoc[i - 1]
        y = {"stt": i, "ten": n.ten, "quan": "Xe", "het": False, "nang": 1}; k = lambda cd: [x for x in loi_binh.qa.chuyen_mon([{"id": "C1", "van": "T", "luot": i, "loai": "CK", "vai": "ke", "cau": "Pháo mất ngòi."}], [{"id": "T", "mon": v.mon, "nuoc": [{**y, "stt": x + 1, "chi": loi_binh._quan_duoc_chi({"luot": i, "lenh": loi_binh.doc_chi_dan(cd, v.mon)}, v) if x == i - 1 else []} for x in range(i + 3)]}]) if "nhắc tới Pháo" in str(x)]
        s.assertFalse(k("vong=" + o("C"))); s.assertTrue(k("vong=" + o("K"))); s.assertTrue(k("")); s.assertEqual(set(loi_binh._quan_duoc_chi({"luot": 0, "lenh": loi_binh.doc_chi_dan("vong=a0,b0", "co-up")}, s.v)), {"quân úp"})
    def test_bat_loi_lo_quan(s):
        c = lambda l, t: [{"id": "C1", "van": 0, "luot": l, "cau": t}]; s.assertTrue(loi_binh.lo_quan_up(c(26, "Quân ấy lật ra Xe rồi!"), [mau("UP504")])) if not any(n.lat == "R" for n in s.v.nuoc[:26]) else s.assertTrue(loi_binh.lo_quan_up(c(3, "Hắn lật ra Tượng!"), [s.v])); s.assertFalse(loi_binh.lo_quan_up(c(27, "Sĩ úp tiến lên, lật ra Xe."), [s.v])); s.assertTrue(loi_binh.lo_quan_up(c(28, "Quân úp vừa mất chính là Tốt."), [s.v]))


class Hinh(unittest.TestCase):
    """Dựng khung thật rồi đọc ngược bàn cờ từ ảnh."""
    def _doc(s, v, nuoc, kho, t): tl = timeline(v, nuoc, kho); d = dung_hinh.DungHinh(tl, [v], [{"nuoc": [{} for _ in v.nuoc]}]); im = d.khung(t); s.assertEqual(im.shape, (tl["h"], tl["w"], 3)); return kiem.DocBan(d.bc[v.mon]).ban(im), d
    def _the(s, v, i): return {o: (q.ma, q.ben) for o, q in v.the[i].items()}
    def _di(s, v, i, **k): return [{"luot": i, "t0": .5, "t1": 1.0, "nhip": "thuong", **k}]
    def test_doc_nguoc_ban_ca_ba_mon_hai_kho(s):
        for ma, i in (("AMS1889_LASBAU", 29), ("TH02", 25), ("UP504", 30)):
            v = mau(ma); k = {"tl0": 1.05, "tl1": 1.5} if v.nuoc[i - 1].lat else {}
            for kho in ("ngang", "doc"): b, _ = s._doc(v, s._di(v, i, **k), kho, 2.2); s.assertEqual(b, s._the(v, i), f"{ma} {kho}")
    def test_nuoc_dac_biet_ve_dung(s):
        for v, i, k in ((van("co-vua", ["e1c1", "e8g8"], "r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1"), 1, {}), (van("co-vua", ["d2d4", "e4d3"], "4k3/8/8/8/4p3/8/3P4/4K3 w - - 0 1"), 2, {}), (van("co-vua", ["a7a8q"], "7k/P7/8/8/8/8/8/K7 w - - 0 1"), 1, {"tl0": 1.04, "tl1": 1.5})): b, _ = s._doc(v, s._di(v, i, **k), "doc", 2.3); s.assertEqual(b, s._the(v, i))
    def test_lat_dung_luc(s):
        v = mau("UP504"); n = s._di(v, 27, tl0=1.1, tl1=1.7); o = v.nuoc[26].den; truoc, d = s._doc(v, n, "ngang", 1.08); s.assertEqual(truoc[o][0], "X"); sau = kiem.DocBan(d.bc["co-up"]).ban(d.khung(2.0)); s.assertEqual(sau[o], ("R", 0)); lo = d.pha[0].nuoc[0][1].lo; s.assertAlmostEqual(lo, 1.4, places=3)
        for t in np.arange(1.1, lo - .001, 1 / 30): s.assertNotEqual((kiem.DocBan(d.bc["co-up"]).o(d.khung(t), o)[0] or ("",))[0], "R")
    def test_quan_bi_an_con_tren_ban_toi_luc_cham(s):
        v = mau("TH02"); i = 33; o = v.nuoc[i - 1].den; b, d = s._doc(v, s._di(v, i), "ngang", .62); s.assertEqual(b[o], ("C", 1)); m = d.pha[0].nuoc[0][1]; s.assertGreater(m.th, .62); s.assertLessEqual(m.th, m.t1)
    def test_bat_duoc_quan_bien_mat(s): v = mau("TH02"); b, d = s._doc(v, s._di(v, 23), "ngang", 2.0); im = d.khung(2.0); bc = d.bc["co-tuong"]; x, y = map(int, bc.tam((4, 9))); im[y - 45:y + 45, x - 45:x + 45] = (80, 120, 110); s.assertNotIn((4, 9), kiem.DocBan(bc).ban(im)); s.assertIn((4, 9), b)
    def test_khung_tat_dinh(s): v = mau("UP504"); tl = timeline(v, s._di(v, 27, tl0=1.1, tl1=1.7), "doc"); p = [{"nuoc": [{} for _ in v.nuoc]}]; s.assertTrue(np.array_equal(dung_hinh.DungHinh(tl, [v], p).khung(1.3), dung_hinh.DungHinh(tl, [v], p).khung(1.3)))
    def test_sua_ky_pho_thi_hinh_cu_het_hieu_luc(s):
        """Lỗi từng gặp: sửa tên giải trong kỳ phổ mà máy vẫn lấy lại mảnh hình cũ, phiếu duyệt cũ vẫn cho PASS."""
        v, tl = ThoiGian()._tap("TH02"); w = copy.copy(v); w.giai = "Giải khác"; f = dao_dien.dau_ky_pho; s.assertEqual(tl["dau_ky_pho"], f([v])); s.assertNotEqual(f([v]), f([w])); b = {**tl, "dau_ky_pho": f([w])}; s.assertNotEqual(dung_hinh.dau_van_tay(tl), dung_hinh.dau_van_tay(b))
    def test_dau_van_tay_chi_theo_hinh(s):
        """Cùng timeline mà khác chỗ để tệp tiếng thì cùng dấu; nhích một nước 1 mili giây thì khác dấu; mọi module mà dung_hinh gọi để vẽ phải nằm trong danh sách."""
        v = mau("TH02"); a = timeline(v, s._di(v, 23), "ngang", cau=[{"cau": "Thử", "dau": 0, "tep": "/a/1.wav"}]); b = copy.deepcopy(a); b["cau"][0]["tep"] = "/b/1.wav"; c = copy.deepcopy(a); c["pha"][0]["nuoc"][0]["t0"] += .001; f = dung_hinh.dau_van_tay; s.assertEqual(f(a), f(b)); s.assertNotEqual(f(a), f(c))
        for t in dung_hinh.MA_VE:
            for m in re.findall(r"^from \. import (.+)$", (GOC / f"studio/{t}.py").read_text("utf-8"), re.M): s.assertFalse({x.strip() for x in m.split(",")} & {p.stem for p in (GOC / "studio").glob("*.py")} - set(dung_hinh.MA_VE), t)
    def test_vung_an_toan_doc(s):
        for mon in ("co-vua", "co-tuong", "co-up"): bc = ban_ve.BoCuc(mon, "doc"); s.assertTrue(48 <= bc.x and bc.x + bc.bw <= 888 and 288 <= bc.y and bc.y + bc.bh <= 1250)
    def test_bien_gia_dinh_khac_van_that(s):
        v = mau("TH02"); tl = timeline(v, s._di(v, 31), "ngang"); tl["pha"] += [{"t0": 1.6, "loai": "bien", "van": 0, "tu_the": 30, "bien": ["e2c2"], "nuoc": [{"luot": 31, "t0": 2.0, "t1": 2.4, "nhip": "thuong"}]}, {"t0": 3.2, "loai": "chinh", "van": 0, "tu_the": 31, "nuoc": []}]; tl["tong"] = 5; d = dung_hinh.DungHinh(tl, [v], [{"nuoc": [{} for _ in v.nuoc]}]); bc = d.bc["co-tuong"]; r = kiem.DocBan(bc); s.assertEqual(r.ban(d.khung(4.0)), s._the(v, 31)); a, b = d.khung(2.8), d.khung(4.0); xam = lambda im: im[bc.y:bc.y + bc.bh, bc.x:bc.x + bc.bw].astype(int); s.assertGreater(np.abs(xam(a) - xam(b)).mean(), 5); s.assertEqual(d._tieu_de(d.pha[1], 2.8)[0], "Biến giả định")


class ChuyenDong(unittest.TestCase):
    def test_nhip_trong_khoang(s):
        for k, c in cau_hinh("chuyen-dong").items():
            if isinstance(c, dict): s.assertTrue(c["khoang"][0] <= c["dung"] <= c["khoang"][1], k)
    def test_quan_bi_an_vang_ra_cho_trong(s):
        for ma in ("TH02", "AMS1889_LASBAU", "UP504"):
            v = mau(ma); bc = ban_ve.BoCuc(v.mon, "ngang"); de = 0
            for n in v.nuoc:
                if not n.bat: continue
                m = chuyen_dong.NuocDi(bc, dung_hinh._doi(v, n, {"t0": 0, "t1": .5}, v.the[n.stt - 1] if hasattr(n, "stt") else {}, v.the[v.nuoc.index(n) + 1])); co = set(v.the[v.nuoc.index(n) + 1]); o = n.o_bat; dich = (o[0] + round(m.van[0]), o[1] - round(m.van[1])); quanh = [(o[0] + a, o[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]; de += dich in co and sum(q in co for q in quanh) < 4
            s.assertEqual(de, 0, ma)
    def test_duong_di_lien_tuc(s): x = [chuyen_dong.di(i / 200) for i in range(201)]; s.assertAlmostEqual(x[0], 0); s.assertAlmostEqual(x[-1], 1, places=6); s.assertTrue(all(0 <= b - a < .02 for a, b in zip(x, x[1:])))
    def test_dau_va_hieu_ung_tat_het_gio(s):
        bc = ban_ve.BoCuc("co-vua", "ngang"); n = ban_ve.nen_ban(bc)
        for ten in hieu_ung.TEN: im = n.copy(); [hieu_ung.ve_hieu_ung(im, bc, {"ten": ten, "o": (3, 3), "tu": (1, 1), "den": (5, 5), "t0": 0, "t1": 1}, 1.0, l) for l in ("duoi", "tren")]; s.assertTrue(np.array_equal(im, n), ten)
    def test_dau_nam_duoi_quan(s):
        v = mau("TH02"); nuoc = [{"luot": 23, "t0": .5, "t1": 1.0, "nhip": "thuong"}]; tl = timeline(v, nuoc, "ngang", dau=[{"loai": "mui-ten", "kieu": "tan-cong", "tu": (3, 0), "den": (3, 9), "t0": 1.0, "t1": 2.4}]); d = dung_hinh.DungHinh(tl, [v], [{"nuoc": [{} for _ in v.nuoc]}]); s.assertEqual(kiem.DocBan(d.bc["co-tuong"]).ban(d.khung(1.9)), {o: (q.ma, q.ben) for o, q in v.the[23].items()})
    def test_may_quay_giu_o_quan_trong(s):
        for kho in ("ngang", "doc"):
            bc = ban_ve.BoCuc("co-tuong", kho); o = [(0, 0), (8, 9), (4, 9)]; m = may_quay.tinh(bc, [{"t": 0, "o": o, "ti_le": 1.5}])[0]; s.assertLessEqual(m[4], may_quay.MQ["toi_da"]["ngang" if bc.ngang else "doc"]); v = may_quay.vung_nhin(bc)
            for x, y in map(bc.tam, o): s.assertTrue(v[0] - 1 <= m[2] + (x - m[2]) * m[4] <= v[2] + 1 and v[1] - 1 <= m[3] + (y - m[3]) * m[4] <= v[3] + 1)
    def test_phong_khong_dong_toi_khung_ban(s): bc = ban_ve.BoCuc("co-vua", "doc"); a = ban_ve.nen_ban(bc); b = may_quay.quay(a.copy(), bc, *bc.tam((6, 6)), 1.14); m = np.ones(a.shape[:2], bool); m[bc.y:bc.y + bc.bh, bc.x:bc.x + bc.bw] = False; s.assertTrue(np.array_equal(a[m], b[m])); s.assertFalse(np.array_equal(a, b))


class ThoiGian(unittest.TestCase):
    def _tap(s, ma="AMS1889_LASBAU", kho="ngang"):
        v = mau(ma); ds, dau = loi_binh.doc_kich_ban(loi_binh.KB / f"{ma}.txt", [v]); giong_khop.MAY, cu = Path("/khong-co"), giong_khop.MAY
        try: g = giong_khop.thu(ds, TAM / ma)
        finally: giong_khop.MAY = cu
        for x, c in zip(g, ds): x["moc"] = [(m + .04, k) for m, k in x["moc"]]
        pt = {"nuoc": [{"nhan": []} for _ in v.nuoc]}; b = san_xuat.KHO[kho]; return v, dao_dien.DaoDien([v], [pt], ds, g, {"kho": kho, "w": b["w"], "h": b["h"], "fps": 30, "tieu_de": "Thử"}).lap()
    def test_quan_xuat_phat_dung_moc(s):
        for ma in ("AMS1889_LASBAU", "TH02", "UP504"): _, tl = s._tap(ma); x = dao_dien.kiem_dong_bo(tl); s.assertGreater(len(x), 10); s.assertLess(sorted(k["lech_ms"] for k in x)[int(len(x) * .9)], 100, ma)
    def test_khong_bo_nuoc_khong_chong_nuoc(s):
        for ma in ("AMS1889_LASBAU", "TH02", "UP504"):
            _, tl = s._tap(ma); s.assertEqual(kiem._lien_mach(tl), [])
            for p in tl["pha"]:
                for a, b in zip(p["nuoc"], p["nuoc"][1:]): s.assertGreaterEqual(b["t0"], a.get("tl1", a["t1"]))
    def test_khong_doc_chong_cau(s): _, tl = s._tap(); s.assertTrue(all(b["dau"] >= a["cuoi"] for a, b in zip(tl["cau"], tl["cau"][1:])))
    def test_dau_tat_khi_the_doi(s):
        _, tl = s._tap(); di = [x["t0"] for p in tl["pha"] for x in p["nuoc"]]
        for d in tl["dau"]: s.assertFalse([t for t in di if d["t0"] + .03 < t < d["t1"] - .13], d)
    def test_moc_theo_quang_nghi(s):
        sr = 48000; t = lambda d: .3 * np.sin(2 * np.pi * 220 * np.arange(int(d * sr)) / sr).astype(np.float32); im = lambda d: np.zeros(int(d * sr), np.float32); x = np.concatenate([im(.05), t(1.0), im(.18), t(1.1), im(.05)]); m = giong_khop.moc("Một hai ba bốn, ^năm sáu bảy tám.", x, sr); s.assertEqual(m[0][1], "lang"); s.assertAlmostEqual(m[0][0], 1.23, delta=.04)
    def test_hai_moc_khong_chung_quang_nghi(s): g = giong_khop._ghep([1.0, 1.1, 2.0], [1.05, 2.05]); s.assertEqual(sum(x == 1.05 for x in g), 1); s.assertEqual(g[2], 2.05)
    def test_srt(s): f = TAM / "a.srt"; r = giong_khop.ghi_srt([{"cau": "Hai Tượng trắng sắp lao vào chỗ chết để phá một tòa thành, và cả thiên hạ nín thở đợi xem kết cục.", "dau": 1, "cuoi": 6}, {"cau": "Chiếu!", "dau": 6.3, "cuoi": 7}], f); s.assertTrue(all(len(d) <= 44 for _, _, t in r for d in t.split("\n"))); s.assertTrue(all(a[1] <= b[0] + 1e-6 for a, b in zip(r, r[1:]))); s.assertRegex(f.read_text(), r"00:00:01,000 --> ")


class AmThanh(unittest.TestCase):
    def test_moi_tieng_co_that_va_tat_em(s):
        for k in am_thanh.TEN: x = am_thanh.tieng(k); s.assertGreater(np.abs(x).max(), .9, k); s.assertLess(np.abs(x[:, -200:]).max(), .05, k); s.assertTrue(np.isfinite(x).all())
    def test_vao_tran_khong_nhac_nen(s): s.assertEqual({k: v["nhac"] for k, v in json.loads((GOC / "studio/cau-hinh/giao-dien.json").read_text("utf-8"))["phong_cach"].items()}, {"kiem-hiep": 0, "thanh": 0})
    def test_nhac_noi_vong(s): x = am_thanh.nhac(3, 2); s.assertLess(abs(float(x[0, 0] - x[0, -1])), .12)
    def test_cau_dut_sat_ranh_gioi_khoi_tron(s):
        """Lỗi từng gặp ở video 8 phút: câu kết thúc trong 0,1 giây trước mốc 20 giây làm bản trộn sập."""
        import wave
        o = TAM / "am2"; o.mkdir(exist_ok=True); w = wave.open(str(o / "c.wav"), "wb"); w.setparams((1, 2, 48000, 0, "NONE", "")); w.writeframes((np.sin(np.arange(48000 * 2) * .03) * 8000).astype(np.int16).tobytes()); w.close(); s.assertLessEqual(am_thanh.tron({"tong": 22, "van": ["x"], "cau": [{"dau": 17.95, "cuoi": 19.95, "cuong_do": 1, "tep": str(o / "c.wav")}], "tieng": []}, o)["dinh_that_dbtp"], -1)
    def test_nhac_ha_khi_co_loi(s): tl = {"cau": [{"dau": 1, "cuoi": 2, "cuong_do": 1}]}; c = am_thanh._co_loi(tl, 0, 48000 * 4); s.assertLess(c[24000], .01); s.assertGreater(c[72000], .99); s.assertLess(c[48000 * 3], .01)
    def test_chuan_phat_song(s):
        import wave
        o = TAM / "am"; o.mkdir(exist_ok=True); w = wave.open(str(o / "c.wav"), "wb"); w.setparams((1, 2, 48000, 0, "NONE", "")); t = np.arange(48000 * 3) / 48000; w.writeframes((np.sin(2 * np.pi * 180 * t) * np.clip(np.sin(2 * np.pi * 3 * t), 0, 1) * 9000).astype(np.int16).tobytes()); w.close()
        d = am_thanh.tron({"tong": 8, "van": ["x"], "cau": [{"dau": 1, "cuoi": 4, "cuong_do": 2, "tep": str(o / "c.wav")}], "tieng": [{"ten": "chieu-het", "t": 5, "db": 0}, {"ten": "an-quan", "t": 2, "db": 0}]}, o); s.assertAlmostEqual(d["lufs"], -14, delta=.6); s.assertLessEqual(d["dinh_that_dbtp"], -1)


class LoiVaSEO(unittest.TestCase):
    def test_kich_ban_sai_bi_chan(s):
        v = mau("TH02")
        for t in ("5|K|ke|Một\n3|K|ke|Hai", "999|K|ke|Quá", "3|Z|ke|Loại lạ", "3|K|ke|Ô lạ|vong=z9", "3|K|ke|Ngoài bàn|vong=a11"): f = TAM / "k.txt"; f.write_text(t); s.assertRaises(LoiStudio, loi_binh.doc_kich_ban, f, [v])
    def test_ba_kich_ban_mau_doc_duoc(s):
        for f in loi_binh.KB.glob("*.txt"): mv = f.stem.removesuffix("-dai"); ck = kenh.the(mv) if kenh.la_ma(mv) else None; ds, d = loi_binh.doc_kich_ban(f, [Van(*tim(m, ck["mon"])) for m in ck["van"].split()] if ck else [mau(mv)]); s.assertGreater(len(ds), 8); s.assertTrue(d.get("tieu_de") or kenh.dau_de(mv).get("tieu_de") if ck else d.get("tieu_de"), f.stem)          # clip kênh lấy tiêu đề từ bảng
    def test_cau_ghep_hong_bi_bat(s):
        c = lambda t: [{"id": "C1", "cau": t}]
        for t in ("Nước ấy bắt luôn một quân úp, bên trong là quân úp.", "Biên bản gốc nằm ở Ván máy đấu máy.", "Cửa thắng là None phần trăm.", "{n} ra tay."): s.assertTrue(loi_binh.vo_nghia(c(t)), t)
        for t in ("Quân bị bắt còn úp mặt, chỉ bên bắt được mới biết nó là gì.", "Sĩ úp 4 tiến 5, trở mặt là Xe."): s.assertFalse(loi_binh.vo_nghia(c(t)), t)
    def test_seo(s):
        v, tl = ThoiGian()._tap("TH02"); d = seo.viet([v], tl, {"bia_luot": "34"}, ["song-xe"], "shorts-50-59"); s.assertLessEqual(len(d["tieu_de"]), 100); s.assertIn("bên đi sau thắng sau 28 hiệp", d["mo_ta"]); s.assertNotRegex(json.dumps(d, ensure_ascii=False).lower(), "hải đăng"); s.assertTrue(all(x.startswith("#") and " " not in x for x in d["hashtag"]))
    def _bo(s, **sua):
        """Một video giả đủ bộ SEO, rồi cài lỗi vào đúng một chỗ."""
        import cv2
        ra = Path(tempfile.mkdtemp()); v, tl = ThoiGian()._tap("TH02"); tl = tl | {"w": 1920, "h": 1080}; (ra / "video.mp4").write_bytes(b"x"); giong_khop.ghi_srt(tl["cau"], ra / "subtitle.srt"); cv2.imwrite(str(ra / "thumbnail.jpg"), np.zeros(sua.pop("anh", (720, 1280)) + (3,), np.uint8)); studio.ghi(ra / "timeline.json", tl)
        d = seo.viet([v], tl, {}, ["xe-phao"], "dai-12-40") | {k: x for k, x in sua.items() if k in seo.CAN}; studio.ghi(ra / "seo.json", d)
        if "srt" in sua: f = ra / "subtitle.srt"; f.write_text(sua["srt"](f.read_text("utf-8")), "utf-8")
        for t in sua.get("xoa", []): (ra / t).unlink()
        return ra
    def test_bo_seo_du_va_bat_loi(s):
        """Chủ kênh chốt: video nào cũng kèm SRT, JPG, JSON. Mỗi lỗi cố ý phải bị gọi tên."""
        s.assertEqual(seo.kiem_bo(s._bo()), [])
        for sua, loi in (({"xoa": ["subtitle.srt"]}, "thiếu subtitle.srt"), ({"xoa": ["thumbnail.jpg"]}, "thiếu thumbnail.jpg"), ({"xoa": ["seo.json"]}, "thiếu seo.json"), ({"tu_khoa": []}, "thiếu tu_khoa"), ({"hashtag": ["#a b", "#c", "#d"]}, "hashtag"), ({"tieu_de": "x" * 101}, "tối đa 100"), ({"tieu_de": "Ván hay phần 2"}, "không chia phần"), ({"tieu_de": "Ván hay 1/2"}, "không chia phần"),
                         ({"tu_khoa": [f"từ khóa rất dài số {i}" for i in range(40)]}, "tối đa 500"), ({"mo_ta": "không có thẻ"}, "hashtag chưa nằm"), ({"anh": (1080, 1920)}, "sai khổ"), ({"srt": lambda x: x.replace("00:00:0", "00:00:1", 1)}, "mốc giờ"), ({"srt": lambda x: mo_dau.doi_srt(x, 1)}, "lệch tiếng"), ({"srt": lambda x: x.rsplit("\n\n", 1)[0]}, "không trùng lời")):
            s.assertIn(loi, " ".join(seo.kiem_bo(s._bo(**sua))), sua)
    def test_bo_seo_ban_co_intro(s):
        """Bản đã gắn intro có bộ riêng: phụ đề lùi 10 giây. Lấy nhầm phụ đề của bản chưa gắn thì bị bắt."""
        ra = s._bo(); (ra / "ban-dang.mp4").write_bytes(b"x"); x = json.loads((ra / "seo.json").read_text("utf-8")); studio.ghi(ra / "ban-dang-seo.json", mo_dau.doi_seo(x) | {"tep": {"video": "ban-dang.mp4", "phu_de": "ban-dang.srt", "anh_bia": "thumbnail.jpg"}}); t = (ra / "subtitle.srt").read_text("utf-8")
        (ra / "ban-dang.srt").write_text(mo_dau.doi_srt(t), "utf-8"); s.assertEqual(seo.kiem_bo(ra), []); (ra / "ban-dang.srt").write_text(t, "utf-8"); s.assertIn("lệch tiếng", " ".join(seo.kiem_bo(ra)))
    def test_chuong_khong_trung_ten(s): h = lambda t, n: {"t0": t, "tieu_de": n}; s.assertEqual([n for _, n in seo.chuong({"tong": 740, "hud": [h(300, "Song Xe"), h(500, "Song Xe"), h(600, "Chiếu hết")]})], ["Bày trận", "Song Xe", "Chiếu hết"])
    def test_mo_ta_giu_hoa_ten_quan_va_mo_bang_cau_moc(s): v, tl = ThoiGian()._tap("TH02"); d = seo.viet([v], tl, {}, ["xe-phao", "chieu-mo"], "shorts-50-59"); s.assertIn("Xe Pháo phối hợp, chiếu mở", d["mo_ta"]); s.assertTrue(d["mo_ta"].startswith(tl["cau"][0]["cau"]))
    def test_yeu_cau_sai_bi_chan(s):
        for y in ({"kieu": "la"}, {"kho": "vuong"}, {"fps": 17}, {"muc": "sieu"}, {"chat_luong": "8k"}, {"van": ["TH02", "TH03"]}): s.assertRaises(LoiStudio, san_xuat.hoan_chinh, {"van": "TH02", **y})
    def test_loat_khu_trung(s): s.assertEqual(len(loat.mo_rong({"chung": {"kho": "doc"}, "video": [{"van": "TH02"}, {"van": "TH02"}, {"van": "TH03"}]})), 2)
    def test_phim_dai_moi_van_mot_phim(s):
        """Chủ kênh chốt 01/01/2027: mỗi ván trọn vẹn một phim 12 tới 40 phút, ván quá dài tới 60 phút, không gộp, không chia. Giới hạn đã chừa 10 giây intro."""
        K = {k: v for k, v in cau_hinh("kieu").items() if k[0] != "_"}; dai = {k: v for k, v in K.items() if v.get("tron_van")}; s.assertEqual(len(K), 8); s.assertEqual({k: [x + 10 for x in v["giay"]] for k, v in dai.items()}, {"dai-12-40": [720, 2400], "dai-40-60": [2400, 3600]}); s.assertFalse([k for k, v in dai.items() if v.get("nhieu_van")])
        for cu, moi in san_xuat.KIEU_CU.items(): s.assertRaisesRegex(LoiStudio, moi, san_xuat.hoan_chinh, {"van": "TH02", "kieu": cu}); s.assertIn(moi, K)
        s.assertRaises(LoiStudio, san_xuat.hoan_chinh, {"van": ["TH02", "TH03"], "kieu": "dai-12-40"}); s.assertTrue(str(san_xuat._tep_loi(san_xuat.hoan_chinh({"van": "TH02", "kieu": "dai-12-40"}))).endswith("TH02-dai.txt"))
    def test_phim_dai_phai_tron_van(s):
        v = mau("TH02"); L = len(v.nuoc); ds = lambda *x: [{"luot": i} for i in x]; du = range(0, L + 1); s.assertIsNone(san_xuat._tron_van(ds(*du), v, "dai-12-40"))
        s.assertRaisesRegex(LoiStudio, "nhảy từ nước 10", san_xuat._tron_van, ds(*range(11), *range(30, L + 1)), v, "dai-12-40"); s.assertRaisesRegex(LoiStudio, "dừng ở nước", san_xuat._tron_van, ds(*range(L - 3)), v, "dai-12-40"); s.assertRaisesRegex(LoiStudio, "dai-12-40", san_xuat._tron_van, ds(*du), v, "dai-40-60")
    def test_nhan_sai_bi_bat(s): v, tl = ThoiGian()._tap("TH02"); tl["hud"].append({"t0": 1.0, "t1": 3, "tieu_de": "Song Xe", "nguon": "don"}); s.assertTrue(kiem._nhan_dung(tl, [v], [{"nuoc": [{"nhan": []} for _ in v.nuoc]}], None))
    def test_noi_sai_ket_qua_bi_bat(s): v = mau("TH02"); s.assertFalse(kiem._noi_dung_kq({"cau": [{"van": v.id, "luot": 56, "cau": "Hồng Soái thắng rồi!"}]}, [v])); s.assertTrue(kiem._noi_dung_kq({"cau": [{"van": v.id, "luot": 56, "cau": "Hắc Tướng thắng rồi!"}]}, [v]))
    def test_giai_do_va_phan_tich(s):
        v = mau("AMS1889_LASBAU"); n = [{"stt": i + 1, "ben": x.ben, "m": x.m, "ten": x.ten, "nhan": [], "tot": x.m, "p0": .5, "p1": .5, "wr1": .5, "so_cach": 20} for i, x in enumerate(v.nuoc)]; n[32]["nhan"] = ["thi"]; n[32]["p1"] = .99; n[25] |= {"nhan": ["sai"], "p1": .1, "tot": "g7g6", "ten_tot": "Tốt g6"}; pt = {"may": {"muc": "deep"}, "nuoc": n}; ds, d = tu_soan.giai_do(v, pt); s.assertTrue(any(l["lenh"] == "cho" for c in ds for l in c["lenh"])); ds, d = tu_soan.phan_tich_the(v, pt); b = next(l for c in ds for l in c["lenh"] if l["lenh"] == "bien"); s.assertEqual((b["tu"], b["nuoc"]), (25, ["g7g6"]))


class GiongVaYeuCau(unittest.TestCase):
    @classmethod
    def setUpClass(c): import importlib.util as u; k = u.spec_from_file_location("doc_giong", GOC / "giong/doc.py"); c.d = u.module_from_spec(k); k.loader.exec_module(c.d)
    def test_tu_dien_doc_duoc(s):
        """Mọi cách đọc trong từ điển chuyên môn phải là âm tiết tiếng Việt, đủ các nhóm bắt buộc."""
        td = json.loads((GOC / "giong/tu_dien.json").read_text("utf-8")); s.assertTrue({"co-vua", "co-tuong", "co-up", "ky-thu", "toa-do", "chien-thuat", "kiem-hiep"} <= set(td)); van_ = "aăâeêioôơuưyàáảãạằắẳẵặầấẩẫậèéẻẽẹềếểễệìíỉĩịòóỏõọồốổỗộờớởỡợùúủũụừứửữựỳýỷỹỵ"
        am = re.compile(rf"(ngh|ng|nh|gh|gi|kh|ph|th|tr|ch|qu|[bcdđghklmnprstvx])?[{van_}]{{1,3}}(ch|ng|nh|[cmnpt])?|gi", re.I)
        for nhom, ds in td.items():
            if isinstance(ds, dict): s.assertFalse([(k, w) for k, v in ds.items() if k[0] != "_" for w in v.split() if not am.fullmatch(w)], nhom)
    def test_doc_ky_hieu(s):
        for a, b in (("Nf3 rồi Qxh7+", "Mã ép ba rồi Hậu bắt hát bảy"), ("O-O-O", "nhập thành dài"), ("còn 43%", "còn bốn mươi ba phần trăm"), ("Tartakower", "Tác ta cô vơ"), ("Pháo 5 bình 7", "Pháo năm bình bảy"), ("Mã h5", "Mã hát năm")): s.assertEqual(s.d.cau_doc(a), b)
    def test_ten_giong_khong_bao_gio_duoc_doc(s):
        f = TAM / "g.txt"; f.write_text("ke|Tôi là Hải Đăng đây", "utf-8"); s.assertRaises(SystemExit, s.d.doc_kich_ban, f); f.write_text("ke|Ngọn hải đăng ngoài khơi", "utf-8"); s.assertRaises(SystemExit, s.d.doc_kich_ban, f)
        for t in (GOC / "studio/kich-ban").glob("*.txt"): s.assertNotRegex(t.read_text("utf-8").lower(), "hải đăng")
    def test_giong_la_bi_chan(s): s.assertRaises(LoiStudio, san_xuat.hoan_chinh, {"van": "TH02", "giong": "ai-do"}); s.assertEqual(san_xuat.hoan_chinh({"van": "TH02", "giong": "khong"})["giong"], "khong")
    def test_nam_khong_lap(s): s.assertEqual(mau("TH02").giai, "Ván giao hữu năm 1962"); s.assertEqual(mau("UP504").giai, "Ván máy đấu máy")
    def test_bam_nut_tren_github(s):
        b = {"mon": "co-tuong", "van": "TH02 TH03", "so": "1", "kho": "ca-hai", "kieu": "shorts-50-59", "fps": "60", "chat_luong": "cao", "phong_cach": "thanh", "muc": "deep", "giong": "kenh", "qa": "nhanh", "may": "99"}; g = TAM / "gh"; v = loat.yeu_cau(GOC / "studio/yeu-cau.json", TAM / "yc.json", json.dumps(b), g); s.assertEqual(len(v), 4); s.assertEqual(len({x["ten"] for x in v}), 4); s.assertIn("may=14\n", g.read_text()); y = studio.doc(TAM / "yc.json")["video"][0]; s.assertEqual((y["fps"], y["muc"], y["chat_luong"], y["qa"]), (60, "deep", "cao", "nhanh"))
        s.assertRaises(LoiStudio, loat.yeu_cau, GOC / "studio/yeu-cau.json", TAM / "yc.json", json.dumps(b | {"van": "KHONG_CO"}))
    def test_co_phieu_moi_thi_cham_lai(s):
        """Bỏ qua việc đã xong, nhưng không được bỏ qua khi kịch bản, mã vẽ hay phiếu duyệt đã đổi."""
        from unittest import mock
        o = TAM / "xong"; (o / "lam").mkdir(parents=True, exist_ok=True); tl = {"cau": [], "tong": 5}; studio.ghi(o / "lam/timeline-day-du.json", tl); d = TAM / "duyet"; d.mkdir(exist_ok=True); (d / "x.json").unlink(missing_ok=True); vt = dung_hinh.dau_van_tay(tl)
        dat = lambda t, **k: studio.ghi(o / "manifest.json", {"trang_thai": t, "van_tay": vt, "dau_vao": "A"} | k); xong = lambda: loat._da_xong(o, "x", {})
        with mock.patch.object(kiem, "DUYET", d), mock.patch.object(san_xuat, "dau_vao", lambda y: "A"):
            dat("PASS"); s.assertTrue(xong()); dat("PASS", dau_vao="kịch bản cũ"); s.assertFalse(xong()); dat("CHỜ DUYỆT HÌNH"); s.assertTrue(xong()); dat("CHỜ DUYỆT HÌNH", van_tay="mã vẽ cũ"); s.assertFalse(xong()); dat("CHỜ DUYỆT HÌNH")
            studio.ghi(d / "x.json", {"van_tay": "khac"}); s.assertTrue(xong()); studio.ghi(d / "x.json", {"van_tay": vt}); s.assertFalse(xong()); dat("HOLD"); s.assertFalse(xong())
    def test_yeu_cau_mau_la_sau_video(s): s.assertEqual(len(loat.yeu_cau(GOC / "tests/mau/yeu-cau.json", TAM / "yc.json")), 6)
    def test_yeu_cau_dang_cho_hop_le(s): d = json.loads((GOC / "studio/yeu-cau.json").read_text("utf-8")); s.assertGreaterEqual(len(loat.yeu_cau(GOC / "studio/yeu-cau.json", TAM / "yc2.json")), len(d["video"]))


class Kenh(unittest.TestCase):
    """Bảng clip của kênh và lệnh kenh."""
    def test_bang_sach(s): s.assertEqual(kenh.kiem(), []); s.assertGreaterEqual(len(kenh.bang()), 243)
    def test_kiem_bat_duoc_dong_hong(s):
        """Cài bốn lỗi: trùng tên tập, lượt vượt ván, chép tiêu đề của kênh nguồn, tiêu đề quá dài."""
        from unittest import mock
        h, d, *_ = kenh._csv(GOC / "kenh/nguon/co-vua-60-shorts.csv"); g = dict(zip(h, d)); tua = next(v for k, v in g.items() if k.startswith("Tiêu đề")); ds = [dict(c) for c in kenh.bang() if c["mon"] == "co-vua"][:5]
        ds[1]["ten_tap"] = ds[0]["ten_tap"]; ds[2]["luot_den"] = "999"; ds[3]["tieu_de"] = tua; ds[4]["tieu_de"] = "Dài " * 20
        with mock.patch.object(kenh, "bang", lambda: ds): loi = " | ".join(kenh.kiem())
        for x in ("ten_tap trùng", "không hợp với ván", "chép y của kênh kia", "quá 70"): s.assertIn(x, loi)
    def test_clip_ke_tiep_xoay_vong_ba_mon(s):
        t = kenh.tiep(6); s.assertEqual(len(set(t)), 6); s.assertEqual(sorted(m[:2] for m in t), ["KT", "KT", "KU", "KU", "KV", "KV"]); s.assertTrue(all(m[:2] == "KU" for m in kenh.tiep(4, "co-up"))); s.assertTrue(all(kenh.tinh_trang(kenh.the(m)) in ("SẴN", "CÓ LỜI") for m in t))
    def test_ma_clip_thanh_yeu_cau(s):
        y = san_xuat.hoan_chinh({"clip": "KV002", "kho": "ngang"}); s.assertEqual((y["van"], y["kich_ban"], y["kho"]), (["KV002"], "studio/kich-ban/KV002.txt", "ngang")); s.assertTrue(san_xuat.ma_video(y).startswith("KV002_")); y = next(c for c in kenh.bang() if c["dang"] == "y-tuong"); s.assertRaises(LoiStudio, kenh.yeu_cau, y["ma"]); s.assertRaises(LoiStudio, kenh.yeu_cau, "KV999")
    def test_yeu_cau_kenh_tren_github(s):
        v = loat.mo_rong({"kenh": {"tiep": 3}, "chung": {"muc": "preview"}}); s.assertEqual([y["clip"] for y in v], kenh.tiep(3)); s.assertTrue(all(y["muc"] == "preview" for y in v)); b = {"mon": "co-up", "van": "KU001", "so": "1", "kho": "doc", "kieu": "shorts-50-59", "fps": "30", "chat_luong": "chuan", "phong_cach": "kiem-hiep", "muc": "theo-kieu", "giong": "kenh", "qa": "day-du", "may": "1"}
        v = loat.yeu_cau(GOC / "studio/yeu-cau.json", TAM / "yc.json", json.dumps(b)); s.assertEqual(len(v), 1); s.assertIn("KU001", v[0]["ten"])
    def test_tieu_de_lay_tu_bang_kich_ban_thang(s):
        y = {"clip": "KV002"}; c = kenh.the("KV002"); d = san_xuat._tu_bang(y, {"viet_tay": True}, True); s.assertEqual((d["tieu_de"], d["seo_tieu_de"], d["dang"]), (c["ten_tap"], c["tieu_de"], "bay")); s.assertEqual(san_xuat._tu_bang(y, {"tieu_de": "Tên riêng"}, True)["tieu_de"], "Tên riêng")
    def test_noi_qua_bi_bat(s):
        """Cài hai câu sai từng lọt vào kịch bản thật, và hai câu đúng cùng kiểu để chắc là không bắt oan."""
        v = mau("KT003"); c = lambda i, t: {"id": "C", "van": 0, "luot": i, "loi": t, "cau": t.replace("^", "")}
        s.assertTrue(loi_binh.noi_qua([c(1, "^Tướng đen chỉ còn một đường.")], [v])); s.assertFalse(loi_binh.noi_qua([c(3, "^Đen chỉ còn một nước.")], [v])); s.assertFalse(loi_binh.noi_qua([c(3, "Một nước nữa là chiếu bí!")], [v])); u = mau("bo-1:7355"); s.assertTrue(loi_binh.noi_qua([c(44, "Thêm một nước nữa thôi, Hắc Tướng sẽ chiếu bí.")], [u])); s.assertFalse(loi_binh.noi_qua([c(48, "Một nước nữa là chiếu bí!")], [u]))
    def test_moi_kich_ban_tay_khong_noi_qua(s):
        for f in sorted((GOC / "studio/kich-ban").glob("*.txt")): ma = f.stem.removesuffix("-dai"); v = [mau(m) for m in (kenh.the(ma)["van"].split() if kenh.la_ma(ma) else [ma])]; s.assertEqual([x for x in loi_binh.noi_qua(loi_binh.doc_kich_ban(f, v)[0], v) if "chỉ còn một đường" in x], [], f.name)
    def test_ben_di_sau_mo_man(s):
        """Thế bắt đầu từ bên đi sau: lượt đi, biến thử và thế không có nước nào đều phải đúng bên."""
        v = mau("KT003"); s.assertEqual([v.toi_luot(i) for i in (0, 1, 4)], [1, 0, 1]); s.assertEqual(di_bien(v, 0, [v.nuoc[0].m])[0][0].ben, 1); s.assertEqual(mau("KV056").toi_luot(0), 0); s.assertEqual((v.loai, mau("KV002").loai, mau("TH02").loai), ("the", "bay", None)); s.assertNotIn("Hiệp", dung_hinh._phu_doc(v, 2)); s.assertNotRegex(v.giai, r"TH\d")
    def test_bien_ly_thuyet_khong_gia_lam_van_that(s):
        for ma, co, khong in (("KV002", "không phải ván đấu thật", "Kết quả:"), ("KT003", "do máy tính tìm ra", "Kết quả:")): v = mau(ma); x = seo.viet([v], {"tieu_de": "T", "cau": [{"van": v.id, "luot": 0, "dau": 0, "cuoi": 1, "cau": "a"}], "tong": 40, "van": [v.id], "w": 1080, "h": 1920, "pha": []}, kenh.dau_de(ma), [], "shorts-30-45"); s.assertIn(co, x["mo_ta"]); s.assertNotIn(khong, x["mo_ta"]); s.assertEqual(x["tu_khoa"][0], kenh.the(ma)["tu_khoa"])


class TiengTranVaDon(unittest.TestCase):
    """Mỗi quân một tiếng, một đòn khi ăn quân; cờ úp không lộ quân; intro."""
    def test_tieng_cham_dung_luc(s):
        """Năng lượng phải bật lên ngay tại mốc chạm đã khai, đo trên từng tiếng ăn quân của ba môn."""
        for k in tieng_tran.LECH:
            for hat in range(tieng_tran.BAN): x = tieng_tran.tao(k, hat); h = int(tieng_tran.LECH[k] * 48000); f = lambda d: d[h:h + 2400].mean() / d[h - 1400:h - 100].mean(); s.assertGreater(max(f((np.diff(x, axis=1) ** 2).sum(0)), f((x ** 2).sum(0))), 2, f"{k} bản {hat}")          # cú chạm là tiếng đanh hoặc tiếng trầm
    def test_moi_quan_mot_tieng_khac_nhau(s):
        for nhom in ("co-tuong", "co-vua"):
            ks = [k for k in tieng_tran.LECH if nhom in k]; pho = [np.abs(np.fft.rfft(tieng_tran.tao(k).mean(0), 1 << 17))[:20000].reshape(200, -1).mean(1) for k in ks]; pho = [p / np.linalg.norm(p) for p in pho]
            for i in range(len(ks)):
                for j in range(i): s.assertLess(float(pho[i] @ pho[j]), .995, (ks[i], ks[j]))
    def test_tron_dat_cham_dung_moc(s):
        """Sự kiện ghi giờ chạm; lúc trộn phải tự lùi phần lấy đà. Cài lỗi: bỏ phần lùi thì mốc lệch hơn nửa giây."""
        from unittest import mock
        def moc(): d = TAM / "tran"; d.mkdir(exist_ok=True); am_thanh.tron({"tong": 6, "van": ["x"], "cau": [], "tieng": [{"ten": "an-co-vua-K", "t": 3, "db": 6}]}, d, 0.0); x = giong_khop.doc_wav(d / "tieng.wav")[0]; x = np.asarray(x, float); e = np.convolve(np.diff(x) ** 2, np.ones(480), "same"); return float(np.argmax(e[:-4800] * 0 + np.r_[e[480:], np.zeros(480)][:len(e) - 4800] - e[:len(e) - 4800]) / 48000)
        s.assertAlmostEqual(moc(), 3, delta=.06)
        with mock.patch.dict(tieng_tran.LECH, {"an-co-vua-K": 0}): s.assertGreater(abs(moc() - 3), .4)
    def test_dao_dien_goi_dung_tieng_va_don(s):
        for mon in ("co-vua", "co-tuong"):
            tl, v, _ = mau_don.timeline(mon); an = [n.quan.ma for n in v.nuoc if n.bat]; s.assertEqual([e["ten"][-1] for e in tl["tieng"] if e["ten"][:3] == "an-"], an); s.assertEqual([e["ten"][-1] for e in tl["hieu_ung"] if e["ten"][:4] == "don-"], an); s.assertTrue(all(mon in e["ten"] for e in tl["tieng"] if e["ten"][:3] == "an-"))
            for e in tl["hieu_ung"]:
                if e["ten"][:4] == "don-": s.assertTrue(any(abs(t["t"] - e["cham"]) < .002 for t in tl["tieng"] if t["ten"][:3] == "an-"))
    def test_co_up_khong_lo_quan_qua_tieng_va_hinh(s):
        """Quân còn úp đi ăn: tiếng và đòn đều là loại chung. Tiếng riêng của quân chỉ vang sau khi mặt đã lộ."""
        tl, v, _ = mau_don.timeline("co-up"); up = 0
        for p in tl["pha"]:
            for x in p["nuoc"]:
                n = v.nuoc[x["luot"] - 1]
                if n.quan.ma != "X": continue
                up += 1; lo = (x["tl0"] + x["tl1"]) / 2; rieng = [e for e in tl["tieng"] if e["ten"][:3] in ("an-", "di-", "hie") and x["t0"] - .01 <= e["t"] < lo - .01]; s.assertTrue(all(e["ten"][-1] == "X" for e in rieng), rieng)
        s.assertGreater(up, 0); a, b = (Van(*tim("UP504")) for _ in range(2)); s.assertNotIn("di-X", tieng_tran.TEN); s.assertNotIn("hien-X", tieng_tran.TEN)
        for m1, m2 in zip(don_danh._manh("co-up", "X", 0, 980, "no", 0), don_danh._manh("co-up", "X", 0, 980, "no", 0)): s.assertTrue((m1[0] == m2[0]).all())
    def test_chin_don_ve_dung_luc_va_tat_han(s):
        for mon in ("co-vua", "co-tuong"):
            bc = ban_ve.BoCuc(mon, "doc"); nen = ban_ve.nen_ban(bc)
            for k in don_danh.TEN:
                e = {"ten": k, "tu": (2, 2), "den": (4, 5), "o": (4, 5), "t0": 1.0, "t1": 2.2, "cham": 1.45, "mau": (255, 170, 90), "hat": 2}
                def ve_(t): im = nen.copy(); [hieu_ung.ve_hieu_ung(im, bc, e, t, l) for l in ("duoi", "tren")]; return im
                a = ve_(1.56); s.assertGreater((np.abs(a.astype(int) - nen).max(-1) > 20).sum(), 1500, k); s.assertTrue((a == ve_(1.56)).all()); s.assertTrue((ve_(2.21) == nen).all()); s.assertTrue((ve_(.99) == nen).all())
    def test_intro(s):
        """Ba môn, hai khổ: đúng khổ, dựng lại y hệt, năm cảnh khác nhau, không cảnh nào đen."""
        for mon in mo_dau.TEN_MON:
            for kho, (w, h) in mo_dau.KHO.items():
                if kho == "doc" and mon != "co-up": continue
                a = [mo_dau.khung(mon, kho, t) for t in (1.3, 2.1, 6.9, 7.7, 9.7)]; s.assertTrue(all(x.shape == (h, w, 3) for x in a)); s.assertTrue(all(x.mean() > 25 for x in a)); s.assertTrue(all(np.abs(a[i].astype(int) - a[i + 1]).mean() > 8 for i in range(4))); s.assertTrue((mo_dau.khung(mon, kho, 9.7) == a[-1]).all())
        s.assertEqual([mo_dau._canh(i / 30) for i in (47, 48, 71, 72, 95, 96, 119, 120, 143, 144, 215, 216, 254, 255)], [0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7])          # khung nào cũng thuộc đúng một cảnh, không chồng hai cảnh
        for mon in mo_dau.TEN_MON:
            x = mo_dau.nhac_hieu(mon); s.assertGreaterEqual(x.shape[1], 10 * 48000); s.assertTrue(np.isfinite(x).all())
    def test_intro_lui_phu_de_va_chuong(s):
        s.assertEqual(mo_dau.doi_srt("1\n00:00:02,120 --> 00:59:58,000\na"), "1\n00:00:12,120 --> 01:00:08,000\na"); x = mo_dau.doi_seo({"mo_ta": "Các hồi:\n0:00 Bày trận\n3:39 Giao phong\n59:55 Kết", "chuong": [{"t": "0:00", "ten": "a"}, {"t": "3:39", "ten": "b"}]}); s.assertEqual(x["mo_ta"], "Các hồi:\n0:00 Bày trận\n3:49 Giao phong\n1:00:05 Kết"); s.assertEqual([c["t"] for c in x["chuong"]], ["0:00", "3:49"])
        s.assertTrue(san_xuat.hoan_chinh({"van": "UP504", "kieu": "dai-12-40"})["intro"])
    def test_phim_dai_bat_buoc_co_intro(s):
        """Chủ kênh chốt: phim dài của cả ba môn phải có intro, không có đường nào bỏ được."""
        for van in ("AMS1889_LASBAU", "TH02", "UP504"):
            for kieu in ("dai-12-40", "dai-40-60", "tuyen-tap"):
                y = {"van": van, "kieu": kieu}; s.assertTrue(san_xuat.hoan_chinh(y)["intro"], y); s.assertTrue(san_xuat.hoan_chinh({**y, "intro": "theo-kieu"})["intro"], y); s.assertRaises(LoiStudio, san_xuat.hoan_chinh, {**y, "intro": "khong"}); s.assertRaises(LoiStudio, san_xuat.hoan_chinh, {**y, "intro": False})
    def test_shorts_khong_co_intro(s):
        """Chủ kênh chốt: intro chỉ cho phim dài khổ ngang."""
        for y in ({}, {"kho": "ngang"}, {"kho": "doc"}, {"kieu": "giai-do"}, {"kieu": "doc-150-175"}): s.assertFalse(san_xuat.hoan_chinh({"van": "UP504", **y})["intro"], y); s.assertRaises(LoiStudio, san_xuat.hoan_chinh, {"van": "UP504", "intro": "co", **y})
        s.assertFalse(san_xuat.hoan_chinh({"van": "UP504", "kieu": "dai-12-40", "kho": "doc"})["intro"])
    def test_ten_kenh_mot_noi(s):
        """Tên kênh chỉ khai ở cau-hinh/kenh.json; intro, mô tả, hashtag đều lấy từ đó."""
        k = cau_hinh("kenh"); s.assertEqual(mo_dau.TEN_KENH, k["ten"]); v, tl = ThoiGian()._tap("TH02"); d = seo.viet([v], tl, {}, [], "shorts-50-59"); s.assertIn(k["link"], d["mo_ta"]); s.assertIn(k["the"], d["hashtag"]); s.assertIn(k["ten"].lower(), d["tu_khoa"])
        for f in (GOC / "studio").glob("*.py"): s.assertNotRegex(f.read_text("utf-8"), r'"Kỳ Thủ"', f.name)


class DoLech(unittest.TestCase):
    def test_bat_duoc_hinh_tre_hai_khung(s):
        """Cài lỗi: cắt bỏ hai khung đầu của video, phép đo phải ra đúng 2, còn video gốc phải ra 0."""
        import subprocess
        v = mau("TH02"); tl = timeline(v, [{"luot": 23, "t0": .8, "t1": 1.2, "nhip": "thuong"}, {"luot": 24, "t0": 1.9, "t1": 2.3, "nhip": "thuong"}], "ngang"); pt = [{"nuoc": [{} for _ in v.nuoc]}]; o = TAM / "lech"; dung_hinh.dung(tl, [v], pt, o, in_ra=lambda *a, **k: None); bc = ban_ve.BoCuc("co-tuong", "ngang"); mq = may_quay.tinh(bc, []); s.assertEqual(kiem._khoi_dong(kiem.Phim(o / "hinh.mp4"), tl, [v], pt, bc, mq)["lech_khung"], 0)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(o / "hinh.mp4"), "-vf", "trim=start_frame=2,setpts=PTS-STARTPTS", "-c:v", "libx264", "-crf", "16", str(o / "tre.mp4")], check=True); s.assertEqual(kiem._khoi_dong(kiem.Phim(o / "tre.mp4"), tl, [v], pt, bc, mq)["lech_khung"], 2)
    def test_chu_bia_doc_khong_de_len_ban(s):
        for ma, i in (("TH02", 34), ("AMS1889_LASBAU", 33), ("UP504", 27)): v = mau(ma); a, b = (np.asarray(anh_bia.ve_bia(v, i, [], c, p, TAM / "b.jpg", False)).astype(int) for c, p in (("Thử | Chữ Thật Dài | Trên Bìa", "dòng phụ"), (" | ", " "))); y = np.abs(a - b).max(-1).max(1).nonzero()[0]; cao = {"co-vua": 1008}.get(v.mon, 1120); s.assertGreater(len(y), 100); s.assertLess(y.max(), 1920 - cao - 44 - 20, ma)


class CongQA(unittest.TestCase):
    def test_tai_hien_100_van_moi_mon(s): r = loat.cong(100); s.assertTrue(r["dat"], r); s.assertGreater(r["mon"]["co-up"]["lan_lat"], 1000)
    def test_anh_mau_goc_khong_doi(s):
        """Bàn trống của studio cộng quân phải cho đúng màu của ảnh mẫu đã chốt (sai số trung bình dưới 4 mức vì studio thêm vân gỗ rất nhẹ)."""
        import cv2
        from PIL import Image
        for mon in ("co-tuong", "co-up"): bc = ban_ve.BoCuc(mon, "doc-day"); im = ban_ve.nen_ban(bc); v = van("co-tuong", ["h3e3"], XQ) if mon == "co-tuong" else mau("UP504"); c, inv = quan_ve.lop_quan(bc, v.the[0]); a, b, d, e = bc.hop(12); r = im[b:e, a:d]; cv2.add(cv2.multiply(r, inv, scale=1 / 255), c, dst=r); m = np.asarray(Image.open(GOC / f"ban-co/anh/{mon}-doc.png").convert("RGB")); s.assertLess(np.abs(im.astype(int) - m).mean(), 4, mon)


if __name__ == "__main__": unittest.main()
