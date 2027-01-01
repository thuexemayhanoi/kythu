# kythu
Kênh [Đế Chế Cờ](https://www.youtube.com/@dechecocacloai), 3 loại cờ: cờ tướng, cờ úp, cờ vua. Bình luận theo phong cách kiếm hiệp.

## Lệnh kênh

Bảng của kênh có 243 clip ngắn cho ba môn và 407 đề tài video dài. Xem kênh tới đâu, làm clip nào tiếp:

```sh
python3 -m studio kenh              # tình trạng và clip nên làm tiếp
python3 -m studio kenh lam KV007    # làm một clip
```

Cách nói với agent và ý nghĩa từng cột: [`docs/LENH-KENH.md`](docs/LENH-KENH.md).

## Làm video: KỲ THỦ STUDIO

Đưa vào mã trận, nhận về video 1080p kèm phụ đề, ảnh bìa, SEO và báo cáo QA. Chạy bằng CPU, không gọi API trả phí, không tự đăng YouTube.

```sh
python3 -m studio lam --van TH02 --kieu shorts-50-59 --kho ngang
```

Không cần máy riêng: vào tab **Actions**, chọn **san-xuat**, bấm **Run workflow**, chọn môn cờ, mã trận, khổ hình, thời lượng. Video nằm ở mục **Artifacts**.

| Cần gì | Đọc |
|---|---|
| Cài máy, làm một video, làm hàng loạt, viết kịch bản, thêm kỳ phổ | [`docs/STUDIO.md`](docs/STUDIO.md) |
| Điểm từng video mẫu, test, hạn chế còn lại | [`docs/BAO-CAO-STUDIO.md`](docs/BAO-CAO-STUDIO.md) |
| Tốc độ đo thật | [`docs/HIEU-SUAT.md`](docs/HIEU-SUAT.md) |
| Danh sách module và tài sản | [`studio/master-matrix/MASTER-MATRIX.xlsx`](studio/master-matrix/MASTER-MATRIX.xlsx) |

## Chuẩn của kênh

**Hình**
- Cờ tướng: bàn xanh ngọc viền vàng, quân gỗ kem dày.
- Cờ úp: cùng bàn, cùng quân. Quân úp để trơn, không chữ, không hình, chỉ có viền đỏ hoặc viền đen. Hai Tướng để ngửa.
- Cờ vua: ô xanh lá và kem, tọa độ nằm trong ô, bộ quân tự vẽ.
- Video ngang 1920x1080: bàn cờ ở giữa, thông tin hai kỳ thủ hai bên.
- Video dọc 1080x1920: bàn cờ ở giữa, phía trên để tên trận.
- Không in phụ đề lên hình. Phụ đề nộp riêng bằng file SRT để người xem tự bật.

**Lời bình**
- Vẫn là giọng kiếm hiệp, nhưng 80 tới 90% là chuyên môn, diễn biến, tâm lý, chiến thuật; chữ kiếm hiệp 10 tới 20%.
- Người bình nói, không phải máy nói: nhắc máy hay đọc số máy chấm tối đa 3 câu một phim dài, 1 câu một Shorts, tốt nhất là 0.
- Trong trận không nhạc nền, chỉ giọng bình và tiếng quân. Nhạc chỉ có ở intro.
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
| `engine/co-tuong/` | Hội đồng engine cờ tướng, xem [`docs/ENGINE-CO-TUONG.md`](docs/ENGINE-CO-TUONG.md) | `python3 engine/co-tuong/cai.py` |
| `ky-pho/` | 147 ván cờ tướng, 174 ván cờ vua, tra ở `danh-sach.csv` | `python3 ky-pho/kiem.py` |

- Tên giọng chỉ là cấu hình: không đọc, không hiện trên hình, phụ đề hay mô tả. `doc.py` tự chặn.
- Ván có thật thì giữ nguyên từng nước, máy chỉ chấm điểm và nêu biến.
- Cờ tướng dùng mạng NNUE giấy phép CC0. Không dùng mạng của Pikafish vì cần xin phép khi làm thương mại.
- Kỳ phổ chỉ lấy nước đi, tên người, giải và kết quả. Không chép lời bình của nguồn. Ván `CT01`, `CT02`, `CT03` chưa đủ hai nguồn, khi làm video phải nói rõ "theo một nguồn".
- Nguồn: chuyển từ `cotuong-clip` (1b55614) và `covua-clip` (fcf548b) ngày 01/01/2027.

| Thành phần | Giấy phép |
|---|---|
| VieNeu-TTS v3 Turbo, MOSS Audio Tokenizer | Apache-2.0 |
| Fairy-Stockfish, Duffish, Pikafish-HCE, Stockfish 19, pyffish, python-chess | GPL-3.0 |
| ElephantEye (luyện đấu) | LGPL-2.1 |
| Wukong Xiangqi, godogpaw (luyện đấu) | MIT |
| Mạng `xiangqi-c07e94a5c7cb.nnue` | CC0 |

Phông chữ Charm và Be Vietnam Pro dùng giấy phép OFL, kèm trong `ban-co/font`.

## Xưởng cờ úp

Engine, trọng tài, giải đấu và kho ván cờ úp. Chạy bằng CPU, không cần GPU, không gọi API trả phí.

| Có gì | Ở đâu |
|---|---|
| 7 engine mã nguồn mở, ghim theo commit, 3 engine có NNUE | `engine/co-up/engines.json` |
| Luật và trọng tài theo thông lệ Việt Nam | `dau_truong/co_up.py`, `docs/LUAT-CO-UP.md` |
| Kho ván, bảng Elo, Master Matrix | `ky-pho/co-up/` |
| Kỳ phổ JSON, PGN, WXF mở rộng | `docs/DINH-DANG-KY-PHO.md` |
| Kết quả kiểm định | `docs/BAO-CAO-QA.md` |
| Giấy phép từng engine | `docs/GIAY-PHEP.md` |
| Thêm môn cờ khác | `docs/THEM-MON-CO.md` |

```sh
pip install -r dau_truong/requirements.txt
python3 engine/co-up/cai.py                                   # tải và dựng engine
python3 -m dau_truong dau jqe maskfish --hat 7                # một ván, in kỳ phổ WXF
python3 -m dau_truong giai --engine jqe,maskfish --cap 20 --ms 100 --ra ra/giai.jsonl
python3 -m dau_truong elo ra/giai.jsonl                       # bảng Elo
python3 -m dau_truong xuat ky-pho/co-up/bo-1/phan-000.jsonl.gz 21 van.pgn
```

AB-JChess cần `gh` đã đăng nhập để tải mạng từ Release. Thiếu thì bộ cài bỏ qua và làm tiếp các engine khác.

**Chạy loạt trên GitHub.** Sửa `ky-pho/co-up/yeu-cau.json` rồi push, hoặc bấm Run workflow ở luồng `co-up`. Luồng qua cổng QA 200 ván trước, sau đó chia máy chạy song song, tự nối khi đứt, gộp, đi lại từng ván rồi mới commit.

## Skill bình cờ kiếm hiệp

Hai skill làm hai việc:

`skills/binh-co-tuong-co-up` dạy cách **kể**: tìm nghịch lý của ván, kết cấu Shorts và phim dài trọn một ván 12 tới 40 phút, khai cuộc thành tính cách, nhánh giả như, sổ quân và hồi hộp cờ úp, kho tên chiêu Đất Chín Bến. Rút từ 13 phim cờ tướng và 3 video cờ úp đã đọc phụ đề, chỉ học cách dựng, không chép lời. Bản cài sẵn: `skills/goi/binh-co-tuong-co-up.skill`.

`skills/wuxia-chess-commentator` biến kỳ phổ thành lời bình, SRT, timeline, tiếng động và máy quay. Mọi nước đi và con số bị soát lại với dữ kiện. Bản cài sẵn: `skills/goi/wuxia-chess-commentator.skill`.

```sh
python3 skills/wuxia-chess-commentator/scripts/lam_tap.py ky-pho/co-tuong/CT04.json --may .cache/engine/fairy --ti-le kythu --tieng -o ra/ct04
```

Tập mẫu đã soạn tay: `bao-cao/mau/`.
