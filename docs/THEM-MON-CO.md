# Thêm môn cờ vào đấu trường

Lõi (`van.py`, `lo.py`, `elo.py`, `dong_co.py`) không biết gì về cờ úp. Nó chỉ gọi các hàm khai trong `TroChoi` (`dau_truong/tro_choi.py`).

| Môn | Tình trạng |
|---|---|
| Cờ úp | Luật tự viết, đầy đủ |
| Cờ tướng, cờ vua, Shogi, Janggi, Othello | Chạy được qua `fairy.py` (pyffish), có kiểm thử tái hiện. Chưa có lịch thi đấu và định dạng kỳ phổ riêng |
| Cờ vây | Chưa nối vào đấu trường. Cần cổng GTP cho KataGo và trọng tài đếm đất |

**Môn có trong Fairy-Stockfish:** thêm một dòng vào `BIEN_THE`.

**Môn khác:** viết lớp kế thừa `TroChoi` với `nuoc_hop_le`, `di`, `vi_tri`, `the_ban_dau`, `ben`, `ket_qua`; đăng ký trong `tao()`. Engine không nói UCI thì viết lớp có cùng hàm `nghi()`, `dong()` như `DongCo`.

Trước khi chạy hàng loạt một môn mới: có trọng tài thứ hai viết độc lập để đối chiếu, và ít nhất 100 ván qua `qa.py`.
