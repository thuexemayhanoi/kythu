"""Test hội đồng engine cờ tướng, cổng nhắc máy và hồi quy ba môn. Phần lõi dùng engine giả nên chạy được ở máy chưa cài engine nào; phần chạy thật tự bỏ qua khi thiếu."""
import json
import tempfile
import unittest
from pathlib import Path

import test_studio as T  # nạp trước: nó đưa thư mục script của skill vào đường dẫn
import nhac_may
from dau_truong import giai_tuong, hoi_dong as hd, may_tuong as mt
from dau_truong.dong_co import LoiEngine
from dau_truong.tro_choi import tao
from studio import GOC, LoiStudio, kiem, loi_binh, phan_tich, san_xuat, seo, tu_soan
from studio.van import Van, tim

TAM = Path(tempfile.mkdtemp()); CO = mt.san_co()


class Gia:
    """Engine giả: diem[vị trí] = {nước: điểm}. Ghi lại mọi lần bị hỏi."""
    def __init__(s, ma, sach, hong=0): s.ma, s.ten, s.sach, s.hoi, s.hong = ma, ma, sach, [], hong
    def moi(s): pass
    def dong(s): pass
    def nghi(s, vt, nut=None, ms=None, dong=1, chi=None):
        s.hoi.append((vt, nut, dong, tuple(chi or ())))
        if s.hong: raise LoiEngine("chết giả")
        d = s.sach[vt]; d = {k: v for k, v in d.items() if not chi or k in chi} or d; cac = [{"nuoc": k, "diem": v, "sau": 9, "bien": [k], "wdl": None} for k, v in sorted(d.items(), key=lambda x: -x[1])[:dong]]
        return {**cac[0], "nut": nut, "cac": cac}


def dung(a, b, hong=()):
    may = {"fairy": Gia("fairy", a, "fairy" in hong), "duffish": Gia("duffish", b, "duffish" in hong)}; kho = hd.KhoNho(Path(tempfile.mkdtemp()) / "k.sqlite"); return hd.HoiDong(["fairy", "duffish"], kho, lambda m: may[m]), may


class HoiDongGia(unittest.TestCase):
    def test_dong_y_thi_khong_hoi_them(s):
        h, m = dung({"A": {"x": 50}}, {"A": {"x": 60}}); g = h.doc_van([("A", 0)], (1, 2, 3))[0]; s.assertEqual((g["nuoc"], g["bac"], g["dong_thuan"]), ("x", 1, "nhất trí")); s.assertEqual(len(m["fairy"].hoi), 1)
    def test_bat_dong_thi_hoi_sau_va_hoi_cheo(s):
        """Hai engine trái ý: nước của engine này phải được đưa cho engine kia chấm, bằng số nút của bậc cao hơn."""
        h, m = dung({"A": {"x": 0, "y": -50}}, {"A": {"y": 3000, "x": 0}}); g = h.doc_van([("A", 0)], (1, 2, 3))[0]
        s.assertEqual([(n, c) for _, n, _, c in m["fairy"].hoi], [(1, ()), (2, ("x", "y")), (3, ("x", "y"))]); s.assertEqual((g["bac"], g["dong_thuan"]), (3, "bất đồng")); s.assertEqual(g["nuoc"], "x")          # chủ lực quyết
        s.assertIn("y", [k["nuoc"] for k in g["khac"]])
    def test_ai_thay_sat_thi_tin(s): h, _ = dung({"A": {"x": 20}}, {"A": {"y": 29990}}); g = h.doc_van([("A", 0)], (1, 2, 3))[0]; s.assertEqual((g["nuoc"], g["sat"], g["wr"]), ("y", 29990, 1.0))
    def test_sai_lam_phai_duoc_doi_chung(s):
        """Hai thế chấm riêng trông như tụt, nhưng so trong cùng một thế thì nước đã đi không kém: rút lời chê."""
        a = {"A": {"x": 600, "z": 610}, "B": {"q": 0}}; h, m = dung(a, a); goc = m["fairy"].nghi
        def nghi(vt, nut=None, ms=None, dong=1, chi=None): r = goc(vt, nut, ms, dong, chi); return r if chi or vt != "A" else {**r, "nuoc": "x", "diem": 600, "cac": [{"nuoc": "x", "diem": 600, "sau": 9, "bien": ["x"], "wdl": None}]}
        m["fairy"].nghi = nghi; m["duffish"].nghi = nghi; g = h.doc_van([("A", 0), ("B", 1)], (1, 2, 3), ["z"]); s.assertEqual(g[0]["nuoc"], "z"); s.assertIn("doi_chung", g[0]); s.assertGreater(1 - g[1]["wr"], .7)
    def test_sai_lam_that_duoc_giu(s):
        a = {"A": {"x": 600, "z": -600}, "B": {"q": 600}}; h, _ = dung(a, a); g = h.doc_van([("A", 0), ("B", 1)], (1, 2, 3), ["z"]); s.assertEqual(g[0]["nuoc"], "x"); s.assertGreater(g[0]["doi_chung"]["cua_tot"] - g[0]["doi_chung"]["cua_di"], .5)
    def test_engine_hong_thi_con_lai_lam_tiep(s):
        for hong, con in (("duffish", "fairy"), ("fairy", "duffish")):
            h, m = dung({"A": {"x": 1}}, {"A": {"x": 1}}, (hong,)); g = h.doc_van([("A", 0)], (1, 2, 3))[0]; s.assertEqual((h.ma, g["nuoc"], g["dong_thuan"]), ([con], "x", "một engine")); s.assertIn(hong, h.tk["may_hong"]); s.assertEqual(len(m[hong].hoi), 2)          # thử mở lại một lần rồi mới bỏ
    def test_ca_hoi_dong_hong_thi_bao(s): h, _ = dung({"A": {"x": 1}}, {"A": {"x": 1}}, ("fairy", "duffish")); s.assertRaises(LoiEngine, h.doc_van, [("A", 0)], (1, 2, 3))
    def test_cache_khong_hoi_lai(s):
        h, m = dung({"A": {"x": 1}}, {"A": {"x": 1}}); h.doc_van([("A", 0)], (1, 2, 3)); n = len(m["fairy"].hoi); h.doc_van([("A", 0)], (1, 2, 3)); s.assertEqual(len(m["fairy"].hoi), n); s.assertGreater(h.kho.trung, 0); h.doc_van([("A", 0)], (7, 8, 9)); s.assertGreater(len(m["fairy"].hoi), n)
    def test_doi_diem_ra_cua(s):
        for a, b in ((0, 30), (72, 40)): v = [hd.tu_diem(x, a, b) for x in (-500, -50, 0, 50, 500)]; s.assertEqual(v, sorted(v)); s.assertAlmostEqual(v[2], .5); s.assertAlmostEqual(v[1] + v[3], 1)


class DanhSachEngine(unittest.TestCase):
    d = json.loads((GOC / "engine/co-tuong/engines.json").read_text("utf-8"))
    def test_giay_phep_va_ghim_phien_ban(s):
        for m, c in s.d["engine"].items():
            s.assertRegex(c["commit"], r"^[0-9a-f]{40}$", m); s.assertTrue(c["giay_phep"] and c["giay_phep_mang"] and c["thuong_mai"], m); s.assertRegex(c["nguon"], "^https://github.com/", m)
            s.assertTrue("CC0" in c["giay_phep_mang"] if c["mang"] else c["giay_phep_mang"] == "Không dùng mạng", m)          # chỉ mạng CC0 hoặc không mạng
    def test_hoi_dong_va_bi_loai(s): s.assertEqual(s.d["hoi_dong"][0], "fairy"); s.assertTrue(set(s.d["hoi_dong"]) <= set(s.d["engine"])); s.assertFalse({k.lower() for k in s.d["loai"]} & {c["ten"].lower() for c in s.d["engine"].values()})
    def test_git_khong_chua_engine_va_mang(s):
        import subprocess
        t = subprocess.run(["git", "ls-files"], cwd=GOC, capture_output=True, text=True).stdout.split("\n"); s.assertFalse([x for x in t if x.endswith((".nnue", ".onnx", ".mp4", ".wav", ".sqlite")) or "BOOK.DAT" in x])
    def test_chu_luc_theo_ket_qua_giai(s):
        """Chủ lực phải là engine đứng đầu giải nội bộ, và bảng phải tính lại được từ từng ván."""
        v = [json.loads(x) for x in (giai_tuong.O / "van.jsonl").read_text("utf-8").splitlines()]; b = json.loads((giai_tuong.O / "bang-elo.json").read_text("utf-8")); s.assertEqual(b["bang"][0]["engine"], s.d["hoi_dong"][0]); s.assertEqual(b["van"], len(v)); s.assertEqual(b["di_sai_luat"], {})
        for x in v[::25]:
            t = tao("co-tuong"); [t.di(n["m"]) for n in x["nuoc"]]
            if "300" not in x["ly"]: s.assertEqual(t.ket_qua[0], x["kq"], x["id"])


@unittest.skipUnless("fairy" in CO, "máy chưa cài engine cờ tướng")
class HoiDongThat(unittest.TestCase):
    def test_moi_engine_di_dung_luat(s):
        for m in CO:
            with mt.MayTuong(m) as e:
                t = tao("co-tuong")
                for _ in range(6): t.di(e.nghi(t.vi_tri(0), nut=3000)["nuoc"])
    def test_ky_pho_giu_nguyen_va_du_truong(s):
        v = Van(*tim("TH02")); goc = json.dumps(v.v, ensure_ascii=False); tep = v.tep.read_bytes(); d = phan_tich.phan_tich(v, "preview"); s.assertEqual(goc, json.dumps(v.v, ensure_ascii=False)); s.assertEqual(tep, v.tep.read_bytes()); s.assertEqual([x["m"] for x in d["nuoc"]], [n.m for n in v.nuoc])
        for x in d["nuoc"]: s.assertTrue({"dong_thuan", "y_kien", "vong", "p0", "p1"} <= set(x))
        s.assertTrue({"sai lầm", "sai lầm lớn"} & {k["loai"] for k in d["moc"]}); s.assertTrue(all(k["nuoc"] == v.nuoc[k["luot"] - 1].ten for k in d["moc"]))


class CongNhacMay(unittest.TestCase):
    """Cổng chạy trước khi thu giọng, cho cả ba môn, rồi chạy lại trên phụ đề cuối."""
    PHAM = ["Máy chấm Đỏ hơn hẳn.", "Cửa thắng giờ còn 12 phần trăm.", "Theo phần mềm, đây là nước hay.", "Trí tuệ nhân tạo chọn nước khác.", "Engine bảo thế là xong."]
    def _pt(s, v):
        """Số liệu giả, đủ trường để dựng câu thay."""
        return {"mon": v.mon, "may": None, "nuoc": [{"stt": n.stt, "ben": n.ben, "ten": n.ten, "m": n.m, "the": v.fen[n.stt - 1], "the_sau": v.fen[n.stt], "wr0": .5, "wr1": .8, "p0": .5, "p1": .8 if n.ben == 0 else .2, "nhan": [], "bat": None, "chieu": False} for n in v.nuoc]}
    def _ds(s, v, cau): return [{"id": f"C{i}", "van": 0, "luot": min(i, len(v.nuoc)), "loai": "C", "vai": "phan", "loi": c, "cau": c, "lenh": []} for i, c in enumerate(cau, 1)]
    def test_ba_mon_tu_viet_lai(s):
        for ma in ("TH02", "AMS1889_LASBAU", "UP504"):
            v = T.mau(ma); p = phan_tich.phan_tich(v, "preview")
            if p["nuoc"][0].get("wr1") is None: continue          # máy chưa cài engine của môn này
            for kieu in ("shorts", "dai"):
                ds = s._ds(v, s.PHAM); r = loi_binh.cong_nhac_may(ds, [v], [p], kieu); s.assertTrue(r["dat"]); s.assertEqual(r["truoc_khi_sua"], 5); s.assertLessEqual(len(nhac_may.dem([c["cau"] for c in ds])), nhac_may.GIOI_HAN[kieu]); s.assertEqual(len({c["cau"] for c in ds}), 5, "câu viết lại bị lặp"); s.assertFalse(loi_binh.noi_qua(ds, [v], [p]))
    def test_duoi_muc_thi_giu_nguyen(s): v = T.mau("TH02"); ds = s._ds(v, ["Xe đỏ giữ lộ.", s.PHAM[0]]); r = loi_binh.cong_nhac_may(ds, [v], [None], "shorts"); s.assertEqual((r["so_doan"], r["viet_lai"]), (1, [])); s.assertEqual(ds[1]["cau"], s.PHAM[0])
    def test_khong_viet_lai_duoc_thi_dung(s):
        v = T.mau("TH02"); g, loi_binh.du_phong = loi_binh.du_phong, lambda *a: []
        try: s.assertRaises(LoiStudio, loi_binh.cong_nhac_may, s._ds(v, s.PHAM), [v], [None], "dai")
        finally: loi_binh.du_phong = g
    def test_moi_kich_ban_tay_dat(s):
        for f in loi_binh.KB.glob("*.txt"): cau = [x.split("|")[3] for x in f.read_text("utf-8").splitlines() if x[:1].isdigit()]; r = nhac_may.cong(cau, "dai" if f.stem.endswith("-dai") else "shorts"); s.assertTrue(r["dat"], (f.name, r["doan"]))
    def test_srt_ghep_cau_bi_cat(s):
        t = "1\n00:00:01,000 --> 00:00:02,000\nCửa thắng của Đỏ còn\n\n2\n00:00:02,000 --> 00:00:03,000\nmười hai phần trăm.\n"; s.assertEqual(len(nhac_may.dem(nhac_may.cau_tu_srt(t))), 1)
    def test_bo_seo_dem_ca_tieu_de(s):
        x = T.LoiVaSEO(); ra = x._bo(tieu_de="Máy chấm thua mà vẫn thắng"); s.assertEqual(seo.kiem_bo(ra), [])          # một lần thì được
        tl = json.loads((ra / "timeline.json").read_text("utf-8")); n = len(tl["cau"])
        for c in tl["cau"][:3]: c["cau"] = "Máy chấm Đỏ hơn."
        (ra / "timeline.json").write_text(json.dumps(tl, ensure_ascii=False), "utf-8"); T.giong_khop.ghi_srt(tl["cau"], ra / "subtitle.srt"); s.assertGreater(n, 3); s.assertIn("nhắc máy", " ".join(seo.kiem_bo(ra)))
    def test_qa_cuoi_bat_loi_cai_vao(s):
        """Phép đo trong kiem.py: cài câu nhắc máy vào phụ đề, hạ điểm bình luận, thì phải giữ video lại."""
        t = lambda n: "".join(f"{i}\n00:00:{i:02},000 --> 00:00:{i:02},900\nMáy chấm Đỏ hơn.\n\n" for i in range(1, n + 1)) + "50\n00:00:50,000 --> 00:00:51,000\nXe đỏ giữ lộ.\n"
        for kieu, n, dat in (("shorts-50-59", 1, True), ("shorts-50-59", 2, False), ("dai-12-40", 3, True), ("dai-12-40", 4, False)): s.assertEqual(kiem.cong_loi(t(n), kieu, {})[0][0]["dat"], dat, (kieu, n))
        for d, dat in ((9.0, True), (8.9, False)): s.assertEqual(kiem.cong_loi(t(0), "shorts-50-59", {"binh_luan": d})[1][0]["dat"], dat)
    def test_cau_thay_khong_lap_ve(s):
        v = T.mau("UP504"); p = phan_tich.phan_tich(v, "preview")
        if p["nuoc"][0].get("wr1") is None: s.skipTest("chưa cài engine cờ úp")
        n = len(v.nuoc); ds = [{"id": f"C{i}", "van": 0, "luot": n, "loai": "C", "vai": "phan", "loi": c, "cau": c, "lenh": []} for i, c in enumerate(s.PHAM[:2])]; loi_binh.cong_nhac_may(ds, [v], [p], "shorts"); s.assertNotEqual(ds[0]["cau"], ds[1]["cau"]); s.assertTrue(all("tử địa" not in c["cau"] for c in ds), "ván đã chiếu bí thì không nói sắp thua")
    def test_lat_quan_up_khong_bi_tinh(s): s.assertIsNone(nhac_may.soi("Cửa lật ra Xe chỉ có 14 phần trăm.")); s.assertIsNotNone(nhac_may.soi("Cửa thắng chỉ có 14 phần trăm."))
    def test_tu_soan_khong_doc_so(s):
        """Các kiểu lời tự soạn (giải đố, phân tích thế, tuyển tập) không còn câu nào đọc phần trăm hay nhắc máy quá mức."""
        for ma in ("TH02", "AMS1889_LASBAU", "UP504"):
            v = T.mau(ma); p = phan_tich.phan_tich(v, "preview")
            if p["nuoc"][0].get("wr1") is None: continue
            for ham, a in ((tu_soan.phan_tich_the, (v, p, None)), (tu_soan.tuyen_tap, ([v], [p]))):
                try: ds, _ = ham(*a)
                except LoiStudio: continue
                s.assertTrue(nhac_may.cong([c["cau"] for c in ds], "shorts")["dat"], (ma, ham.__name__, nhac_may.dem([c["cau"] for c in ds])))


class BienMinhHoa(unittest.TestCase):
    def test_bien_sai_luat_bi_chan_truoc_khi_thu_giong(s):
        v = T.mau("TH02"); c = lambda tu, ns: [{"id": "C1", "van": 0, "luot": 31, "lenh": [{"lenh": "bien", "tu": tu, "nuoc": ns}]}]
        s.assertEqual(loi_binh.kiem_bien(c(30, ["e2c2"]), [v]), []); s.assertTrue(loi_binh.kiem_bien(c(30, ["e2c3"]), [v])); s.assertTrue(loi_binh.kiem_bien(c(30, ["a1a1"]), [v]))
    def test_bien_cua_may_deu_di_duoc(s):
        """Đường biến engine đưa ra phải đi lại được bằng luật cờ, không có nước ma."""
        if not CO: s.skipTest("chưa cài engine")
        v = T.mau("TH02"); d = phan_tich.phan_tich(v, "preview")
        for x in d["nuoc"][::4]:
            if x.get("tot") and x["tot"] != x["m"]: s.assertEqual(loi_binh.kiem_bien([{"id": x["stt"], "van": 0, "luot": x["stt"], "lenh": [{"lenh": "bien", "tu": x["stt"] - 1, "nuoc": [x["tot"]]}]}], [v]), [])


class HoiQuy(unittest.TestCase):
    """Cờ vua và cờ úp vẫn đi đường cũ: không đụng tới hội đồng cờ tướng."""
    def test_hai_mon_kia_khong_goi_hoi_dong(s):
        g, phan_tich._hoi_dong = phan_tich._hoi_dong, lambda *a, **k: s.fail("gọi nhầm hội đồng cờ tướng")
        try:
            for ma in ("AMS1889_LASBAU", "UP504"): d = phan_tich.phan_tich(T.mau(ma), "preview"); s.assertNotIn("Hội đồng", str(d.get("may")))
        finally: phan_tich._hoi_dong = g
    def test_co_up_khong_dua_quan_up_cho_engine(s): d = phan_tich.phan_tich(T.mau("UP504"), "preview"); s.assertFalse((d.get("may") or {}).get("thay_quan_up"))
    def test_khong_co_engine_van_chay(s):
        g, mt.san_co = mt.san_co, lambda: []
        try: d = phan_tich.phan_tich(T.mau("TH03"), "preview"); s.assertEqual(len(d["nuoc"]), len(T.mau("TH03").nuoc))
        finally: mt.san_co = g


if __name__ == "__main__": unittest.main()
