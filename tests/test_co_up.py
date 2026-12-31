"""Kiểm luật, lật quân, bảo mật thông tin, định dạng, điểm dừng. Chạy: python3 -m unittest discover -s tests -v"""
import json
import random
import tempfile
import unittest
from pathlib import Path

from dau_truong import elo, ky_pho, lo
from dau_truong.co_up import KHO, O_UP, CoUp, bi_chieu, cac_nuoc, so_o, ten_o, xao
from dau_truong.tro_choi import SaiLuat, tao
from dau_truong.van import tai_hien


def the(**quan):
    """Dựng bàn trống rồi đặt quân, ví dụ the(e0='K', e9='k', a5='B')."""
    b = ["."] * 90
    for o, p in quan.items(): b[so_o(o)] = p
    return b


def di_duoc(b, o, ben=0): return {ten_o(d) for s, d in cac_nuoc(b, ben) if s == so_o(o)}


def van_ngau_nhien(hat, toi_da=9999):
    r = random.Random(hat); v = CoUp(hat=r.getrandbits(64)); bg = {"v": "kythu-van-1", "mon": "co-up", **v.the_ban_dau(), "do": "a", "den": "b", "gh": "-", "nuoc": []}
    while not v.ket_qua and len(v.nuoc) < toi_da: bg["nuoc"].append({k: x for k, x in v.di(r.choice(v.nuoc_hop_le())).items() if x not in (None, False)})
    if v.ket_qua: bg["kq"], bg["ly"] = v.ket_qua; bg["n"] = len(v.nuoc)
    return v, bg


class Luat(unittest.TestCase):
    def test_xao_quan(self):
        for h in range(300):
            for x in xao(h): self.assertEqual(sorted(x), sorted(KHO))
        self.assertEqual(len({xao(h) for h in range(2000)}), 2000)
        dem = sum(xao(h)[0][0] == "P" for h in range(6000)) / 6000; self.assertAlmostEqual(dem, 1 / 3, delta=.03)

    def test_khai_cuoc(self): self.assertEqual(len(CoUp(hat=1).nuoc_hop_le()), 44)

    def test_quan_up_di_theo_o(self):
        v = CoUp(hat=1); h = v.nuoc_hop_le()
        self.assertIn("b0c2", h); self.assertIn("a3a4", h); self.assertIn("h2h9", h); self.assertNotIn("a3b3", h)       # ô Mã, ô Tốt, ô Pháo, Tốt chưa qua sông không đi ngang

    def test_si_tuong_ngua_ra_khoi_nha(self):
        self.assertIn("g3", di_duoc(the(d0="K", e9="k", f2="A"), "f2"))                       # Sĩ ngửa ra khỏi cung
        self.assertIn("e6", di_duoc(the(d0="K", f9="k", c4="B"), "c4"))                       # Tượng ngửa qua sông
        self.assertNotIn("e6", di_duoc(the(d0="K", f9="k", c4="B", d5="p"), "c4"))            # Tượng vẫn bị cản mắt

    def test_si_up_trong_cung(self): self.assertEqual(di_duoc(the(e0="K", d9="k", d0="X"), "d0"), {"e1"})

    def test_tot(self):
        self.assertEqual(di_duoc(the(e0="K", d9="k", c4="P"), "c4"), {"c5"}); self.assertEqual(di_duoc(the(e0="K", d9="k", c5="P"), "c5"), {"c6", "b5", "d5"})
        self.assertEqual(di_duoc(the(e0="K", d9="k", c9="P"), "c9"), {"b9", "d9"})     # Tốt ở hàng cuối chỉ đi ngang

    def test_lo_mat_tuong(self):
        self.assertTrue(bi_chieu(the(e0="K", e9="k"), 0)); self.assertFalse(bi_chieu(the(e0="K", e9="k", e5="P"), 0))
        self.assertEqual(di_duoc(the(e0="K", e9="k", e5="R"), "e5") - {f"e{i}" for i in range(10)}, set())          # quân che mặt tướng không được rời lộ

    def test_chieu_si_tuong_ngua(self):
        self.assertTrue(bi_chieu(the(e0="K", d9="k", d1="a"), 0)); self.assertTrue(bi_chieu(the(e0="K", d9="k", c2="b"), 0)); self.assertFalse(bi_chieu(the(e0="K", d9="k", c2="b", d1="P"), 0))

    def test_phao(self):
        self.assertTrue(bi_chieu(the(e0="K", d9="k", e5="c", e3="X"), 0)); self.assertFalse(bi_chieu(the(e0="K", d9="k", e5="c"), 0))

    def test_sai_luat_khong_doi_ban(self):
        v = CoUp(hat=3); truoc = "".join(v.b)
        for m in ("a0a9", "e0e2", "a9a8", "a3b3", "zz", "", "a0a0", "e5e6", "a3a4a5"):
            with self.assertRaises(SaiLuat): v.di(m)
        self.assertEqual((truoc, 0, []), ("".join(v.b), v.ben, v.nuoc))


class LatQuan(unittest.TestCase):
    def test_xac_suat(self):
        for g in range(40):
            r = random.Random(g); v = CoUp(hat=g)
            while not v.ket_qua and len(v.nuoc) < 80:
                for ben in (0, 1):
                    up = [o for o in range(90) if v.b[o] in "Xx"]
                    for o in up: self.assertAlmostEqual(sum(v.xac_suat(ben, o).values()), 1); self.assertGreater(v.xac_suat(ben, o)[v._that[o].upper()], 0)
                    for c, x in ((0, "X"), (1, "x")):
                        rieng = sum(v.rieng[1 - c].values()) if ben == c else 0; self.assertEqual(sum(v.be_quan(ben, c).values()), v.b.count(x) + rieng)
                v.di(r.choice(v.nuoc_hop_le()))

    def test_khong_lo_quan_up(self):
        """Đổi chỗ những quân mà một bên chưa thể biết: mọi thứ bên đó nhận được phải giữ nguyên từng chữ."""
        thu = 0
        for g in range(120):
            v, bg = van_ngau_nhien(g, 70)
            for ben in (0, 1):
                chi_minh = CoUp(hat=int(bg["hat"])); biet, vt = set(), {o: o for o in range(90) if chi_minh.b[o] in "Xx"}      # biet: ô gốc của quân mà bên này đã biết mặt
                for n in bg["nuoc"]:
                    o, d = so_o(n["m"][:2]), so_o(n["m"][2:]); i = chi_minh.ben
                    if d in vt:
                        if chi_minh.b[d] not in "Xx" or i == ben: biet.add(vt[d])
                        del vt[d]
                    if o in vt:
                        if chi_minh.b[o] in "Xx": biet.add(vt[o])
                        vt[d] = vt.pop(o)
                    chi_minh.di(n["m"])
                moi = [list(bg["xep"][0]), list(bg["xep"][1])]; r = random.Random(g)
                for c in (0, 1):
                    an = [k for k, o in enumerate(O_UP) if (o if c == 0 else (9 - o // 9) * 9 + o % 9) not in biet]; q = [moi[c][k] for k in an]; r.shuffle(q)
                    for k, x in zip(an, q): moi[c][k] = x
                if ["".join(x) for x in moi] == bg["xep"]: continue
                w = CoUp(xep=["".join(x) for x in moi]); a = CoUp(hat=int(bg["hat"]))
                for n in bg["nuoc"]:
                    self.assertEqual((a.vi_tri(ben), a.vi_tri(ben, True), a.fen(ben)), (w.vi_tri(ben), w.vi_tri(ben, True), w.fen(ben))); a.di(n["m"]); w.di(n["m"])
                self.assertEqual((a.vi_tri(ben), a.fen(ben)), (w.vi_tri(ben), w.fen(ben))); thu += 1
        self.assertGreater(thu, 200)

    def test_chi_ben_bat_biet_quan_up(self):
        for g in range(200):
            v, bg = van_ngau_nhien(g, 60)
            for i, n in enumerate(bg["nuoc"]):
                ta, kia = (v.vi_tri(b).split()[8 + i:][:1] for b in (i % 2, 1 - i % 2))        # 8 mục đầu là 'position fen ... moves'
                if n.get("bu"): self.assertEqual(ta[0][:-1], kia[0]); self.assertEqual(ta[0][-1].upper(), n["b"]); return
        self.fail("không gặp ca bắt quân úp nào")


class KyPho(unittest.TestCase):
    def test_vong_lap(self):
        for g in range(30):
            _, bg = van_ngau_nhien(g); a = ky_pho.doc_pgn(ky_pho.ghi_pgn(bg)); self.assertEqual({k: a[k] for k in bg}, bg)
            b = ky_pho.doc_wxf(ky_pho.ghi_wxf(bg)); self.assertEqual(b["nuoc"], bg["nuoc"]); self.assertEqual((b["kq"], b["ly"], b["xep"]), (bg["kq"], bg["ly"], bg["xep"])); self.assertEqual(ky_pho.doc_json(ky_pho.ghi_json(bg)), bg)

    def test_tu_choi_van_bi_sua(self):
        _, bg = van_ngau_nhien(5); i = next(i for i, n in enumerate(bg["nuoc"]) if n.get("l")); j = next(i for i, n in enumerate(bg["nuoc"]) if n.get("bu"))
        def hong(f):
            x = json.loads(json.dumps(bg)); f(x)
            with self.assertRaises((SaiLuat, ValueError)): tai_hien(x)
        hong(lambda x: x["nuoc"][i].update(l="R" if bg["nuoc"][i]["l"] != "R" else "P")); hong(lambda x: x["nuoc"][j].update(b="K")); hong(lambda x: x["nuoc"][i].update(x=.9)); hong(lambda x: x["nuoc"].pop())
        hong(lambda x: x.update(kq="1-0" if bg["kq"] != "1-0" else "0-1")); hong(lambda x: x.update(hat=str(int(bg["hat"]) ^ 1))); hong(lambda x: x["nuoc"][3].update(m="a0a9")); hong(lambda x: x.update(ly="chiếu dai"))


class Lo(unittest.TestCase):
    def test_hat_khac_nhau(self): self.assertEqual(len({lo.hat_cua("bo-1", i) for i in range(10000)}), 10000)

    def test_diem_dung_bi_cat(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "a.jsonl"; p.write_text('{"id":1}\n{"id":2}\n{"id":3,"nu'); self.assertEqual(set(lo.da_co(p)), {1, 2}); self.assertEqual(p.read_text(), '{"id":1}\n{"id":2}\n')

    def test_elo(self):
        cac = [{"id": i, "do": a, "den": b, "cap": i // 2, "kq": k} for i, (a, b, k) in enumerate([("x", "y", "1-0"), ("y", "x", "0-1"), ("x", "y", "1-0"), ("y", "x", "1-0")] * 25)]
        b = elo.bang(cac); self.assertEqual(b[0]["engine"], "x"); self.assertAlmostEqual(b[0]["elo"] - b[1]["elo"], 191, delta=12); self.assertEqual(elo.theo_cap(cac)["x", "y"][:2], [1.0, .5])


class MonKhac(unittest.TestCase):
    def test_cung_mot_khuon(self):
        try: import pyffish  # noqa: F401
        except ImportError: self.skipTest("chưa cài pyffish")
        for m in ("co-tuong", "co-vua", "shogi", "janggi", "othello"):
            v = tao(m); r = random.Random(2)
            while not v.ket_qua and len(v.nuoc) < 200: v.di(r.choice(v.nuoc_hop_le()))
            w = tao(m, **v.the_ban_dau()); [w.di(x) for x in v.nuoc]; self.assertEqual(w.ket_qua, v.ket_qua); self.assertIn("position fen", v.vi_tri(0))


if __name__ == "__main__": unittest.main()
