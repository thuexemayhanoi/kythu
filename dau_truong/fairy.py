"""Các môn cờ khác qua Fairy-Stockfish (pyffish, GPL-3.0): cờ tướng, cờ vua, Shogi, Janggi, Othello. Luật và xử thắng thua do thư viện này lo."""
import pyffish as sf

from .tro_choi import SaiLuat, TroChoi

BIEN_THE = {"co-tuong": "xiangqi", "co-vua": "chess", "shogi": "shogi", "janggi": "janggi", "othello": "flipello"}


class Fairy(TroChoi):
    def __init__(self, ten, fen=None):
        self.ten, self.bt = ten, BIEN_THE[ten]; self.fen0 = fen or sf.start_fen(self.bt); self.dau = 0 if self.fen0.split()[1] == "w" else 1; self.nuoc, self.ket_qua, self.duoc_xin_hoa, self._n = [], None, False, {}; self._xet()

    @property
    def ben(self): return (self.dau + len(self.nuoc)) % 2
    def _nho(self, k, ham):
        """Mỗi thế chỉ hỏi thư viện một lần cho mỗi câu hỏi."""
        k = (k, len(self.nuoc))
        if k not in self._n: self._n = {a: b for a, b in self._n.items() if a[1] == k[1]}; self._n[k] = ham()
        return self._n[k]

    def fen(self): return self._nho("fen", lambda: sf.get_fen(self.bt, self.fen0, self.nuoc))
    def _hl(self): return self._nho("hl", lambda: sf.legal_moves(self.bt, self.fen0, self.nuoc))
    def nuoc_hop_le(self): return [] if self.ket_qua and not self.duoc_xin_hoa else list(self._hl())
    def vi_tri(self, ben, dem=False): return f"position fen {self.fen0}" + (" moves " + " ".join(self.nuoc) if self.nuoc else "")
    def the_ban_dau(self): return {"fen": self.fen0}

    def di(self, nuoc):
        if nuoc not in self.nuoc_hop_le(): raise SaiLuat(f"nước sai luật: {nuoc}")
        self.nuoc.append(nuoc); self._xet(); return {"m": nuoc}

    def _xet(self):
        """duoc_xin_hoa: thế đã lặp hoặc quá số lượt, trọng tài cho kết thúc, nhưng kỳ phổ thật có thể đi tiếp vì không ai xin hòa."""
        self.ket_qua, self.duoc_xin_hoa = None, False
        kq = lambda gt: "1/2-1/2" if gt == 0 else ("1-0" if (gt > 0) == (self.ben == 0) else "0-1")        # gt tính theo bên đang đi
        het, gt = sf.is_immediate_game_end(self.bt, self.fen0, self.nuoc)
        if het: self.ket_qua = kq(gt), "luật kết thúc ngay"; return
        if not self._hl(): self.ket_qua = kq(sf.game_result(self.bt, self.fen0, self.nuoc)), "chiếu bí" if sf.gives_check(self.bt, self.fen0, self.nuoc) else "hết nước đi"; return
        het, gt = sf.is_optional_game_end(self.bt, self.fen0, self.nuoc)
        if het: self.ket_qua, self.duoc_xin_hoa = (kq(gt), "lặp thế hoặc quá số lượt"), True
