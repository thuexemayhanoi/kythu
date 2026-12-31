"""Các môn cờ khác qua Fairy-Stockfish (pyffish, GPL-3.0): cờ tướng, cờ vua, Shogi, Janggi, Othello. Luật và xử thắng thua do thư viện này lo."""
import pyffish as sf

from .tro_choi import SaiLuat, TroChoi

BIEN_THE = {"co-tuong": "xiangqi", "co-vua": "chess", "shogi": "shogi", "janggi": "janggi", "othello": "flipello"}


class Fairy(TroChoi):
    def __init__(self, ten, fen=None):
        self.ten, self.bt = ten, BIEN_THE[ten]; self.fen0 = fen or sf.start_fen(self.bt); self.dau = 0 if self.fen0.split()[1] == "w" else 1; self.nuoc, self.ket_qua = [], None; self._xet()

    @property
    def ben(self): return (self.dau + len(self.nuoc)) % 2
    def fen(self): return sf.get_fen(self.bt, self.fen0, self.nuoc)
    def nuoc_hop_le(self): return [] if self.ket_qua else sf.legal_moves(self.bt, self.fen0, self.nuoc)
    def vi_tri(self, ben, dem=False): return f"position fen {self.fen0}" + (" moves " + " ".join(self.nuoc) if self.nuoc else "")
    def the_ban_dau(self): return {"fen": self.fen0}

    def di(self, nuoc):
        if nuoc not in self.nuoc_hop_le(): raise SaiLuat(f"nước sai luật: {nuoc}")
        self.nuoc.append(nuoc); self._xet(); return {"m": nuoc}

    def _xet(self):
        kq = lambda gt: "1/2-1/2" if gt == 0 else ("1-0" if (gt > 0) == (self.ben == 0) else "0-1")        # gt tính theo bên đang đi
        het, gt = sf.is_immediate_game_end(self.bt, self.fen0, self.nuoc)
        if het: self.ket_qua = kq(gt), "luật kết thúc ngay"; return
        if not sf.legal_moves(self.bt, self.fen0, self.nuoc): self.ket_qua = kq(sf.game_result(self.bt, self.fen0, self.nuoc)), "chiếu bí" if sf.gives_check(self.bt, self.fen0, self.nuoc) else "hết nước đi"; return
        het, gt = sf.is_optional_game_end(self.bt, self.fen0, self.nuoc)
        if het: self.ket_qua = kq(gt), "lặp thế hoặc quá số lượt"
