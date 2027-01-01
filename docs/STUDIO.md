# KỲ THỦ STUDIO

Xưởng làm video bình luận cờ 2D: đưa vào mã trận, nhận về bộ video hoàn chỉnh. Ba môn: cờ vua, cờ tướng, cờ úp. Chạy bằng CPU, không gọi API trả phí, không tự đăng YouTube.

Mục lục: [Làm một video](#làm-một-video) · [Làm hàng loạt](#làm-hàng-loạt) · [Chạy trên GitHub](#chạy-trên-github) · [Các kiểu video](#các-kiểu-video) · [Viết kịch bản tay](#viết-kịch-bản-tay) · [Thêm kỳ phổ](#thêm-kỳ-phổ) · [QA 100 điểm](#qa-100-điểm) · [Điều kiện gọi tên đòn](#điều-kiện-gọi-tên-đòn) · [Đổi giao diện](#đổi-giao-diện) · [Bản đồ mã](#bản-đồ-mã) · [Khi gặp lỗi](#khi-gặp-lỗi)

## Cài máy, một lần

```sh
sudo apt install fonts-noto-cjk ffmpeg
pip install -r studio/requirements.txt
bash engine/cai.sh                       # Stockfish 19 và Fairy-Stockfish
python3 engine/co-tuong/cai.py           # hai engine phản biện cho cờ tướng, thiếu vẫn chạy
python3 engine/co-up/cai.py jqe          # engine cờ úp
bash giong/cai.sh                        # máy đọc, khoảng 1 GB, để trong .cache
bash studio/cai-nghe.sh                  # tùy chọn: máy nghe lại để chấm độ rõ chữ
```

## Làm một video

```sh
python3 -m studio van --mon co-tuong                                  # xem mã trận
python3 -m studio lam --van TH02 --kieu shorts-50-59 --kho ngang
```

| Tùy chọn | Giá trị |
|---|---|
| `--van` | Mã trận: `AMS1889_LASBAU`, `TH02`, `UP504`; kho cờ úp lớn ghi `bo-1:123` |
| `--kieu` | Một trong các kiểu ở dưới |
| `--kho` | `ngang` 1920x1080, `doc` 1080x1920 chừa chỗ cho nút Shorts, `doc-day` bàn rộng hết khổ |
| `--fps` | 24, 25, 30, 50, 60. Mặc định 30 |
| `--chat-luong` | `nhap`, `chuan`, `cao` |
| `--phong-cach` | `kiem-hiep` hoặc `thanh` (bớt hiệu ứng) |
| `--muc` | `preview` 20 nghìn nút, `standard` 200 nghìn, `deep` 1,5 triệu nút mỗi thế. Cờ tướng chấm bằng hội đồng ba engine, mỗi mức ba bậc nút: xem `docs/ENGINE-CO-TUONG.md` |
| `--giong` | `kenh` là giọng của kênh; `khong` là bản nháp câm, QA sẽ giữ lại |
| `--luot` | Nước cần phân tích hoặc ra đố, cho kiểu `phan-tich-the` và `giai-do` |
| `--intro` | Để trống là đúng: phim dài khổ ngang luôn có intro, Shorts không có. Ghi ngược lại thì máy báo lỗi |
| `--tu-viet` | Bỏ qua kịch bản tay, để máy tự viết lời |

Kết quả nằm ở `ra/<mã video>/`:

`video.mp4` · `subtitle.srt` · `thumbnail.jpg` · `seo.json` · `commentary.txt` · `timeline.json` · `analysis.json` · `moves.json` · `qa-report.json` · `manifest.json` · `contact-sheet.jpg`

Phim dài có thêm `ban-dang.mp4`, `ban-dang.srt`, `ban-dang-seo.json`: bản đã gắn intro, dùng để đăng. Soát bộ SEO (SRT, JPG, JSON) của một video: `python3 -m studio seo ra/<mã video>`.

Thư mục con `lam/` là đồ làm dở để nối lại khi ngắt giữa chừng, xóa được bằng `--don`.

**Duyệt hình.** Máy chấm 87 điểm. 13 điểm còn lại phải có người, hoặc agent, mở `contact-sheet.jpg` và video ra xem rồi ghi phiếu:

```sh
python3 -m studio duyet ra/TH02_shorts-50-59_ngang --thiet-ke 5.5 --chuyen-dong 3.5 --hieu-ung 2.5 --nguoi "Tên người duyệt"
python3 -m studio lam --van TH02 --kho ngang          # chạy lại rất nhanh, QA ghi điểm cuối
```

Phiếu buộc vào dấu vân tay của timeline. Video đổi thì phiếu cũ hết hiệu lực.

## Làm hàng loạt

Viết một tệp yêu cầu:

```json
{
  "ten": "Loạt tháng 1",
  "chung": {"kieu": "shorts-50-59", "muc": "deep"},
  "video": [{"van": "TH02", "kho": "doc"}, {"van": "CT04", "kho": "ngang"}],
  "tu_dong": {"mon": "co-vua", "so": 5, "bo_qua": ["AMS1889_LASBAU"]}
}
```

```sh
python3 -m studio cong --van 100          # cổng QA bắt buộc
python3 -m studio loat loat-1.json        # làm tuần tự
python3 -m studio loat loat-1.json --manh 0/3    # máy thứ nhất trong ba máy
python3 -m studio bang                    # ra/bang-theo-doi.html
```

- Chưa qua cổng 100 ván mỗi môn thì loạt từ hai video trở lên không chạy.
- `tu_dong` chọn ván có thắng thua, dài 24 tới 140 nước, nhiều đòn thật.
- Video đã đạt với đúng yêu cầu cũ thì bỏ qua. Trùng mã thì chỉ làm một lần.
- Lỗi máy thì thử lại tối đa hai lần. Lỗi nội dung (sai luật, lời sai) thì dừng luôn vì chạy lại cũng vậy.
- Hình cắt đoạn 10 giây, mỗi đoạn một tệp. Ngắt ở đâu làm tiếp từ đó.

## Chạy trên GitHub

Luồng `san-xuat`, có hai cách:

1. Tab **Actions**, chọn **san-xuat**, bấm **Run workflow**, chọn môn, mã trận, khổ, kiểu. Nút này chỉ hiện khi luồng đã nằm trên nhánh `main`.
2. Sửa `studio/yeu-cau.json` rồi push. Nhánh nào cũng chạy.

Lấy video ở mục **Artifacts** cuối trang của lượt chạy, mỗi video một gói, giữ 30 ngày. Bảng tóm tắt điểm hiện ngay trên trang. Lượt chạy hỏng thì bấm **Re-run failed jobs**, phần đã xong được lấy lại.

## Các kiểu video

Phim dài theo lệnh chủ kênh ngày 01/01/2027: mỗi ván trọn vẹn là một phim, không chia phần, không gộp ván, có intro. Thời lượng ghi ở đây đã tính 10 giây intro. Studio báo lỗi nếu lời nhảy quá 12 nước hoặc dừng trước nước cuối.

| Mã | Dài | Khổ mặc định | Lời |
|---|---|---|---|
| `shorts-30-45` | 30 tới 45 giây | dọc | máy viết |
| `shorts-50-59` | 50 tới 59 giây | dọc | kịch bản tay nếu có, không thì máy viết |
| `doc-150-175` | 150 tới 175 giây | dọc | máy viết |
| `dai-12-40` | 12 tới 40 phút, trọn một ván | ngang | kịch bản tay `<mã ván>-dai.txt`, không có thì máy viết nháp |
| `dai-40-60` | 40 tới 60 phút, chỉ cho ván từ 201 nước | ngang | như trên |
| `phan-tich-the` | 30 tới 240 giây | ngang | mẫu câu dựng từ số của engine |
| `giai-do` | 20 tới 60 giây | dọc | mẫu câu, có đếm ngược |
| `tuyen-tap` | 1 tới 30 phút | ngang | mẫu câu, nhiều ván. Chỉ làm khi chủ kênh bảo |

Sửa khoảng thời lượng ở `studio/cau-hinh/kieu.json`. Lời ngắn quá hay dài quá thì studio báo lỗi để thêm bớt câu, không kéo nhanh chậm giọng đọc.

## Viết kịch bản tay

Đặt ở `studio/kich-ban/<mã trận>.txt`. Lời viết tay luôn hay hơn lời máy. Ba tệp có sẵn là mẫu.

```
@tieu_de: Bỏ Mã Dâng Pháo
@bia: Bỏ Mã | Dâng Pháo | Vẫn Thắng
@bia_luot: 34
@bia_phu: Hồ Vinh Hoa, 1962
@seo_tieu_de: Bỏ Mã, dâng Pháo mà vẫn thắng: Hồ Vinh Hoa năm 1962
23|CK|cao|^Pháo 6 tiến 5. Hồng Soái chĩa thẳng nòng vào con Mã đen.
31|C|phan|Đáng lẽ Đỏ nên né: ^Pháo 5 bình 7 thì còn gỡ được.|bien=30:e2c2
```

Ghi `@bia_phu: -` thì ảnh bìa chỉ còn chữ lớn, không có dòng nhỏ.

Mỗi dòng là `lượt|loại|vai|câu|chỉ dẫn`.

| Cột | Ý nghĩa |
|---|---|
| lượt | Đếm từng nước, đỏ 1, đen 2. Quân trên bàn chạy tới đúng nước này |
| loại | `C` chuyên môn, `CK` nước đi kể giọng kiếm hiệp, `K` kiếm hiệp, `X` cảm xúc |
| vai | `ke` kể, `phan` phân tích, `cao` cao trào |
| `^` | Đặt trước mệnh đề mà quân phải xuất phát. Một câu nhiều nước thì nhiều dấu |
| `\|` trong `@bia` | Chỗ được xuống dòng trên ảnh bìa |

| Chỉ dẫn | Vẽ gì |
|---|---|
| `mui=e2-h5` `thu=a1-a8` | Mũi tên tấn công, phòng thủ |
| `doa=d8-g8` | Đường đe dọa |
| `vong=h7,g8` `ho=e5` | Vòng mục tiêu, vòng quân không ai giữ |
| `nguy=g7,h7` | Vùng nguy hiểm |
| `ghim=a4-c6-e8` | Quân ghim, quân bị ghim, quân sau lưng |
| `so=a1,b1` | Đánh số các quân phối hợp |
| `bien=30:e2c2,...` | Biến giả định rẽ từ thế sau nước 30, xong tự trở về ván thật |
| `lai=29` | Quay chậm lại nước 29 |
| `gan=h7,g8` `toan` | Phóng nhẹ vào hai ô, trở về toàn cảnh |
| `cho=1.5` | Dừng thêm 1,5 giây |
| `ten=Tên_chiêu` | Đổi tên chiêu trên bảng |

Studio chấm lời trước khi dựng: gọi sai quân, sai bên đi, bịa số, nói trước quân úp đều bị chặn. Muốn nhắc một quân mà nước đó không đụng tới thì chỉ đúng ô của nó bằng `vong=`, `doa=` hoặc `mui=`; chỉ nhầm ô thì vẫn bị trừ điểm.

## Thêm kỳ phổ

1. **Cờ vua**: bỏ tệp `.pgn` một ván vào `ky-pho/co-vua/`.
2. **Cờ tướng**: tệp `.json` như `ky-pho/co-tuong/TH02.json`, nước đi viết tọa độ `h3e3`.
3. **Cờ úp**: chỉ nhận ván có thế xếp gốc (`hat` hoặc `xep`), định dạng ở `docs/DINH-DANG-KY-PHO.md`, bỏ vào `ky-pho/co-up/mau/`.
4. Kiểm: `python3 ky-pho/kiem.py` rồi `python3 -m studio anh <mã> 20 -o thu.png` để xem thế sau nước 20.

Ván có thật giữ nguyên từng nước. Nước sai luật thì studio báo đúng số nước rồi dừng.

## QA 100 điểm

| Mục | Điểm | Đo bằng gì |
|---|---|---|
| Luật và trạng thái bàn cờ | 20 | Trọng tài từng nước; đọc ngược thế cờ từ khung hình của `video.mp4` |
| Thiết kế | 15 | Vùng an toàn, tâm quân, tương phản, phông chữ: 9 điểm máy, 6 điểm mắt |
| Chuyển động | 12 | Nhịp, liền mạch, nước nào cũng thấy động: 8 máy, 4 mắt |
| Máy quay, hiệu ứng | 8 | 5 máy, 3 mắt |
| Phân tích | 10 | Tính lại từng nhãn đòn từ đầu |
| Lời bình | 10 | Bộ chấm của skill |
| Giọng | 8 | Nhịp, đuôi câu, khoảng lặng, nghe lại bằng máy |
| Đồng bộ | 7 | Mốc trong câu so với quân xuất phát; dựng lại khung hình để dò độ lệch với video |
| Âm thanh | 5 | LUFS, đỉnh thật, 48 kHz, giọng nổi trên nền |
| Kỹ thuật | 5 | Mã hóa, hình đen, màu, đủ tệp |

- **PASS** từ 85 và không vướng lỗi giữ. **HOLD** khi dính một trong các lỗi: lời nhắc máy quá mức, bình luận dưới 9/10, sai luật, sai quân, sai tọa độ, sai kỳ phổ, lộ quân úp, sai kết quả, quân biến mất, lời trái thế cờ, hình đen, đứng hình, mất tiếng, cắt lời, lỗi phông, lỗi tệp.
- **CHỜ DUYỆT HÌNH** nghĩa là máy chấm xong nhưng chưa ai xem. Đó không phải là PASS.

## Điều kiện gọi tên đòn

Tên đòn chỉ hiện khi luật xác nhận trên đúng thế cờ đó.

| Đòn | Điều kiện |
|---|---|
| Chiếu mở | Quân chiếu không phải quân vừa đi |
| Chiếu đôi | Từ hai quân chiếu cùng lúc |
| Ghim | Quân địch vừa bị ghim cứng vào Vua, trước nước này thì chưa |
| Xiên | Quân quý đứng trước, sau lưng cùng đường là quân kém hơn |
| Đòn đôi | Nhắm từ hai quân đáng giá và quân ra đòn không bị bắt có lời |
| Pháo đầu | Pháo bình vào lộ giữa trong 5 hiệp đầu |
| Song Pháo | Pháo chiếu dùng chính Pháo nhà làm ngòi |
| Song Xe | Một Xe chiếu, Xe kia khóa hàng hoặc cột sát Tướng |
| Mã ngọa tào | Mã ở chân Tượng địch, chiếu Tướng còn ở gốc |
| Xe Pháo phối hợp | Một quân chiếu, quân kia áp sát hoặc cùng hàng, cột với Tướng |
| Thí Xe, Pháo, Mã | Engine xác nhận mất quân thật mà vẫn đúng ý. Cờ úp mất quân chưa lật thì không gọi là thí |
| Sát cục | Engine đã tính ra chiếu hết từ trước nước đó và ván đi đúng nước ấy |
| Phản sát | Chậm một nhịp thì chính mình bị chiếu hết ngay |
| Bẫy khai cuộc | Trong 24 lượt đầu, đối phương vừa mất từ 25 phần trăm cửa thắng và bị phạt đúng nước |
| Nước xuất sắc | Thí quân, đúng nước engine chọn, cửa thắng vẫn từ 55 phần trăm |

## Đổi giao diện

Mọi thứ nằm trong `studio/cau-hinh/`, không cần sửa mã:

| Tệp | Chỉnh gì |
|---|---|
| `kho.json` | Vị trí bàn, bảng, vùng an toàn từng khổ |
| `giao-dien.json` | Màu, tên nhân vật, phong cách |
| `chuyen-dong.json` | Mili giây của từng loại nước, có khoảng cho phép |
| `may-quay.json` | Mức phóng tối đa, khoảng cách giữa hai lần phóng |
| `am-thanh.json` | Âm lượng, tiếng trận lúc ăn, đi, lật, chuẩn LUFS. Trong trận không có nhạc nền |
| `kieu.json` | Các kiểu video |
| `kenh.json` | Tên, địa chỉ, hashtag của kênh |

Giọng: `giong/cau-hinh.json`. Phát âm: `giong/tu_dien.json` theo nhóm và `giong/phien_am.json`. Tên giọng chỉ là cấu hình, không đọc lên, không hiện ra.

## Bản đồ mã

| Phần | Tệp trong `studio/` |
|---|---|
| Bàn, quân, thế cờ, luật | `ban_ve.py` `quan_ve.py` `van.py`, trọng tài ở `dau_truong/` |
| Engine, nhận đòn | `phan_tich.py` `don_the.py` |
| Đòn ăn quân, tiếng trận, intro, clip mẫu | `don_danh.py` `tieng_tran.py` `mo_dau.py` `mau_don.py` |
| Bảng kênh | `kenh.py` |
| Chuyển động, máy quay, dấu, hiệu ứng, bảng | `chuyen_dong.py` `may_quay.py` `chien_thuat.py` `hieu_ung.py` `hud.py` |
| Lời, giọng, âm thanh, timeline | `loi_binh.py` `tu_soan.py` `giong_khop.py` `am_thanh.py` `dao_dien.py` |
| Dựng hình | `dung_hinh.py`: `khung(t)` là hàm thuần theo thời gian, nên cắt đoạn và chạy song song được |
| Ảnh bìa, SEO, QA | `anh_bia.py` `seo.py` `kiem.py` `nghe_lai.py` |
| Sản xuất, loạt, tài sản, bảng theo dõi | `san_xuat.py` `loat.py` `tai_san.py` `bang.py` |

Test: `python3 tests/chay.py` chạy tất cả và ghi `bao-cao/test-studio.json`.

## Khi gặp lỗi

Lỗi luôn ghi tên công đoạn, ví dụ `LỖI kỳ phổ: ...`.

| Báo | Cách xử lý |
|---|---|
| `kỳ phổ: không tìm thấy ván` | Xem mã đúng bằng `python3 -m studio van` |
| `SaiLuat ... nước 23` | Kỳ phổ sai ở nước 23, sửa kỳ phổ theo nguồn, đừng sửa cho khớp |
| `timeline: video dài ... giây` | Thêm hoặc bớt câu trong kịch bản |
| `lời bình: chỉ dẫn lạ` | Sai chính tả ở cột cuối của kịch bản |
| `HOLD: Mất tiếng` | Chưa cài máy đọc: `bash giong/cai.sh` |
| `CHỜ DUYỆT HÌNH` | Không phải lỗi, cần người xem rồi ghi phiếu duyệt |

Số đo tốc độ: `docs/HIEU-SUAT.md`. Điểm từng video và những gì chưa làm được: `docs/BAO-CAO-STUDIO.md`.
