# kythu
Kênh 3 loại cờ: cờ tướng, cờ úp, cờ vua. Bình luận theo phong cách kiếm hiệp.

## Chuẩn của kênh

**Hình**
- Cờ tướng: bàn xanh ngọc viền vàng, quân gỗ kem dày.
- Cờ úp: cùng bàn, cùng quân. Quân úp để trơn, không chữ, không hình, chỉ có viền đỏ hoặc viền đen. Hai Tướng để ngửa.
- Cờ vua: ô xanh lá và kem, tọa độ nằm trong ô, bộ quân tự vẽ.
- Video ngang 1920x1080: bàn cờ ở giữa, thông tin hai kỳ thủ hai bên.
- Video dọc 1080x1920: bàn cờ ở giữa, phía trên để tên trận.
- Không in phụ đề lên hình. Phụ đề nộp riêng bằng file SRT để người xem tự bật.

**Lời bình**
- Chất kiếm hiệp tối thiểu 70%.
- Chốt nước đi trước, viết lời sau. Lời tới đâu, quân chạy tới đó.
- Nước đi phải được máy kiểm tra đúng luật.
- Nhân vật và tên chiêu tự đặt, không mượn của tác giả nào.

## Thư mục `ban-co`

| Tệp | Việc |
|---|---|
| `anh/` | 6 ảnh mẫu: 3 loại cờ, mỗi loại một khổ dọc và một khổ ngang |
| `ban.py` | Vẽ bàn cờ: `xq()` cho cờ tướng và cờ úp, `cv()` cho cờ vua |
| `quan.py` | Bộ quân cờ vua tự vẽ |
| `khung.py` | Bố cục ngang, đi quân và kiểm tra luật cờ tướng |
| `nen.py` | Vẽ phông nền trăng núi |
| `anh_mau.py` | Xuất lại 6 ảnh mẫu |

Chạy lại:

```sh
sudo apt install fonts-noto-cjk
cd ban-co
pip install -r requirements.txt
python3 anh_mau.py
```

## Thư mục `giong`, `engine`, `ky-pho`

| Thư mục | Có gì | Cài / chạy |
|---|---|---|
| `giong/` | Giọng đọc của kênh, kiểu "Phim chưởng hùng hồn", chạy CPU, không cần mạng khi đọc | `bash giong/cai.sh`, rồi `.cache/giong/venv/bin/python giong/doc.py giong/mau.txt ra/mau` |
| `engine/` | Fairy-Stockfish cho cờ tướng, Stockfish 19 cho cờ vua, `luat.py` kiểm luật và đọc nước đi tiếng Việt | `bash engine/cai.sh`, rồi `python3 engine/may.py co-tuong` |
| `ky-pho/` | 47 ván cờ tướng, 174 ván cờ vua, tra ở `danh-sach.csv` | `python3 ky-pho/kiem.py` |

- Tên giọng chỉ là cấu hình: không đọc, không hiện trên hình, phụ đề hay mô tả. `doc.py` tự chặn.
- Ván có thật thì giữ nguyên từng nước, máy chỉ chấm điểm và nêu biến.
- Cờ tướng dùng mạng NNUE giấy phép CC0. Không dùng mạng của Pikafish vì cần xin phép khi làm thương mại.
- Kỳ phổ chỉ lấy nước đi, tên người, giải và kết quả. Không chép lời bình của nguồn. Ván `CT01`, `CT02`, `CT03` chưa đủ hai nguồn, khi làm video phải nói rõ "theo một nguồn".
- Nguồn: chuyển từ `cotuong-clip` (1b55614) và `covua-clip` (fcf548b) ngày 01/01/2027.

| Thành phần | Giấy phép |
|---|---|
| VieNeu-TTS v3 Turbo, MOSS Audio Tokenizer | Apache-2.0 |
| Fairy-Stockfish, Stockfish 19, pyffish, python-chess | GPL-3.0 |
| Mạng `xiangqi-c07e94a5c7cb.nnue` | CC0 |

Phông chữ Charm và Be Vietnam Pro dùng giấy phép OFL, kèm trong `ban-co/font`.
