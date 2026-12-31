"""Khuôn chung cho mọi môn cờ. Lõi (van.py, elo.py, lo.py, ky_pho.py) chỉ gọi những gì khai ở đây, nên thêm môn mới không phải sửa lõi."""
from abc import ABC, abstractmethod


class TroChoi(ABC):
    """Một ván đang chơi. ben: 0 đi trước (Đỏ, Trắng), 1 đi sau. ket_qua: None hoặc ('1-0' | '0-1' | '1/2-1/2', lý do)."""
    ten = ""; ben = 0; ket_qua = None; giao_thuc = "uci"

    @abstractmethod
    def nuoc_hop_le(self): """Danh sách nước đúng luật của bên đang đi."""

    @abstractmethod
    def di(self, nuoc): """Đi một nước, trả dict sự kiện công khai cho trọng tài. Sai luật thì ném SaiLuat và ván giữ nguyên."""

    @abstractmethod
    def vi_tri(self, ben, dem=False): """Câu lệnh 'position ...' gửi engine của một bên. Chỉ được chứa điều bên đó thật sự biết."""

    @abstractmethod
    def the_ban_dau(self): """Dữ kiện đủ để dựng lại thế xuất phát khi tái hiện kỳ phổ."""

    def doc_nuoc(self, s): """Đổi nước engine trả về sang cách viết của di()."""; return s


class SaiLuat(ValueError):
    """Nước đi sai luật."""


def tao(ten, **k):
    """Tạo ván theo tên môn: co-up, hoặc co-tuong, co-vua, shogi, janggi, othello (qua Fairy-Stockfish)."""
    if ten == "co-up":
        from .co_up import CoUp
        return CoUp(**k)
    from .fairy import BIEN_THE, Fairy
    if ten in BIEN_THE: return Fairy(ten, **k)
    raise ValueError(f"chưa có môn {ten!r}. Cách thêm: docs/THEM-MON-CO.md")
