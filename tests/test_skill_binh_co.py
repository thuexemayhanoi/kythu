"""Test của skill binh-co-tuong-co-up: máy soát giọng còn bắt được lỗi cố ý cài vào, sổ quân cờ úp khớp kho và không lộ quân úp."""
import re
import sys
import tempfile
import unittest
from pathlib import Path

from studio import GOC
from studio.van import Van, tim

S = GOC / "skills/binh-co-tuong-co-up"; sys.path.insert(0, str(S / "scripts"))
import so_quan  # noqa: E402
import soat_loi  # noqa: E402


def soat(loi, that=(), kieu=None): f = Path(tempfile.mkstemp(suffix=".txt")[1]); f.write_text(loi, "utf-8"); ds, _, ghi = soat_loi.doc(f); return soat_loi.soat(ds, ghi, kieu, that)


class Giong(unittest.TestCase):
    SACH = "1|K|cao|Con Tốt này sắp đổi lấy một cỗ Xe!\n2|CK|ke|^Xe đỏ rút về giữ sông.\n3|K|ke|Bạn có dám chém không?\n"
    def test_sach(s): s.assertEqual(soat(s.SACH)["sua"], [])
    def test_hai_bai_mau_sach(s):
        for m in ("HD043", "KU030"): ds, _, g = soat_loi.doc(GOC / f"studio/kich-ban/{m}.txt"); s.assertEqual(soat_loi.soat(ds, g, None, ["Trềnh A Sáng", "Trang Hoành Minh"])["sua"], [], m)
    def test_bat_ten_vay_muon(s): s.assertIn("Lăng Ba", str(soat(s.SACH + "4|K|ke|Mã lướt đi như Lăng Ba Vi Bộ.")["sua"])); s.assertIn("Độc Cô", str(soat(s.SACH + "4|K|ke|Một nhát.|ten=Độc_Cô_Nhất_Kiếm")["sua"]))
    def test_giai_thoai_phai_co_nguon(s): c = s.SACH + "4|K|ke|Tương truyền đêm ấy ông thức trắng."; s.assertTrue(soat(c)["sua"]); s.assertFalse(soat("# nguồn: hồi ký, trang 12\n" + c)["sua"])
    def test_khong_ta_mo_hoi_nguoi_that(s): s.assertTrue(soat(s.SACH + "4|X|ke|Trán Lại Lý Huynh lấm tấm mồ hôi.", ["Lại Lý Huynh"])["sua"]); s.assertFalse(soat(s.SACH + "4|X|ke|Hồng Soái toát mồ hôi.", ["Lại Lý Huynh"])["sua"])
    def test_khong_buoc_toi(s): s.assertTrue(soat(s.SACH + "4|K|ke|Ván này rõ là dàn xếp.")["sua"])
    def test_sai_dang_thi_dung(s): s.assertRaises(SystemExit, soat, "câu không có cột")


class SoQuan(unittest.TestCase):
    @classmethod
    def setUpClass(c): c.v = Van(*tim("bo-1:1144", "co-up")); c.so = so_quan.so(c.v)
    def test_khop_xac_suat_trong_kho(s):
        for i, n in enumerate(s.v.nuoc):
            if n.lat and n.lat in so_quan.MANH: s.assertEqual(s.so[i]["ben"][n.ben]["lat_ra"][so_quan.TEN[n.lat]], n.xs, n.stt)
    def test_quan_up_bi_bat_khong_lo(s):
        n = s.v.nuoc[39]; s.assertEqual(n.bat.ma, "X"); a, b = (s.so[i]["ben"][1 - n.ben] for i in (39, 40)); s.assertEqual(a["chua_ro"], b["chua_ro"]); s.assertEqual((b["nap"], b["mat_nap"]), (a["nap"] - 1, a["mat_nap"] + 1))


class Kho(unittest.TestCase):
    def test_ten_chieu_co_that_va_khong_vay_muon(s):
        t = [l.split("\t")[0] for l in (S / "assets/tuyet-ky-chin-ben.tsv").read_text("utf-8").splitlines()[2:]]; s.assertEqual((len(t), len(set(t))), (300, 300)); s.assertFalse([x for x in t for v in soat_loi.VAY if v.casefold() in x.casefold()])
        k = (S / "references/kho-kiem-hiep.md").read_text("utf-8"); b = k[k.index("| Trên bàn | Tên |"):k.index("Cần tên mới thì")].splitlines()[2:]; s.assertFalse([x for l in b if l.startswith("|") for x in map(str.strip, l.split("|")[2].split("·")) if x not in t])
    def test_lien_ket_trong_skill_con_dung(s):
        for f in [S / "SKILL.md", *(S / "references").glob("*.md")]:
            for m in re.findall(r"`((?:references|assets|scripts)/[\w./-]+)`", f.read_text("utf-8")): s.assertTrue((S / m).exists(), f"{f.name}: {m}")


if __name__ == "__main__": unittest.main()
