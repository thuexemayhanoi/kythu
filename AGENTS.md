# Hướng dẫn cho agent làm việc trong kho kythu

Kênh Đế Chế Cờ (@dechecocacloai): cờ tướng, cờ úp, cờ vua, bình luận kiểu kiếm hiệp. Nói với chủ kênh bằng tiếng Việt, ngắn, nêu kết quả trước.

## Bản đồ

| Thư mục | Việc | Đọc trước |
|---|---|---|
| `studio/` | Làm video: hình, chuyển động, giọng, âm thanh, QA, loạt | `docs/STUDIO.md` |
| `kenh/` | Bảng clip của kênh, lệnh kênh, bảng gốc hai kênh cũ | `docs/LENH-KENH.md` |
| `dau_truong/` | Luật, trọng tài, engine, kỳ phổ, Elo, chạy loạt | `docs/LUAT-CO-UP.md` |
| `engine/co-up/` | Danh sách engine cờ úp đã ghim và bộ cài | `docs/GIAY-PHEP.md` |
| `engine/co-tuong/` | Hội đồng engine cờ tướng: danh sách ghim, bộ cài, engine đã loại và lý do | `docs/ENGINE-CO-TUONG.md` |
| `ky-pho/co-up/` | Kho ván, bảng Elo, Master Matrix, `yeu-cau.json` | `docs/DINH-DANG-KY-PHO.md` |
| `skills/binh-co-tuong-co-up/` | Viết kịch bản cờ tướng, cờ úp: chọn chuyện, kết cấu, giọng, sổ quân úp | `SKILL.md` trong đó |
| `skills/wuxia-chess-commentator/` | Dữ kiện máy, lời nháp, chấm QA cho mọi môn | `SKILL.md` trong đó |
| `ban-co/`, `giong/`, `engine/`, `ky-pho/` | Hình, giọng, engine và kỳ phổ cờ tướng, cờ vua | `README.md` |

## Không được phá

1. Engine không bao giờ được thấy danh tính quân úp ngoài những gì bên đó được biết. Đổi `vi_tri()`, `fen()` hay `van.py` thì phải chạy lại test che giấu.
2. Không nhận nước sai luật, quân lật sai, hay ván không tái hiện được. Gặp thì ghi lỗi và dừng, không sửa bản ghi cho khớp.
3. Mỗi bên một tiến trình engine, mở mới cho từng ván.
4. Chưa qua cổng QA (ít nhất 100 ván) thì không chạy hàng loạt.
5. Không đưa vào Git: mã nguồn hay bản chạy của engine, mạng NNUE, giọng đọc, video.
6. Giữ giấy phép và nguồn của từng engine khi thêm, bớt.
7. Tên giọng đọc không được đọc lên hay hiện ra. Không tự đăng video.
8. Lời bình không mượn nhân vật, võ công của tác giả nào.
9. Phong cách hình đã chốt ở `ban-co/anh/`: bàn, quân, màu, bố cục. Muốn đổi phải hỏi chủ kênh.
10. Video chỉ là PASS khi đã dựng thật và có phiếu duyệt hình trong `studio/duyet/` khớp dấu vân tay timeline. Máy chấm xong mà chưa ai xem thì gọi là CHỜ DUYỆT HÌNH. Người duyệt là agent thì ghi rõ là agent.
11. Sửa phép đo trong `studio/kiem.py` thì phải kèm test cài lỗi cố ý để chứng minh phép đo còn bắt được lỗi.
12. Quân cờ úp chưa lật thì ăn quân bằng tiếng và hiệu ứng chung (`an-co-tuong-X`, `don-X`). Không đặt tiếng riêng của quân trước lúc lật.
13. Thế cờ và biến lý thuyết trong `ky-pho/the/` không phải ván đấu thật, lời và mô tả phải nói rõ. Ván có cờ `tam_giu` thì để lại tới khi chủ kênh quyết.
14. Ván có kỳ thủ dính án kỷ luật: nhắc một câu bối cảnh, không nói ván dàn xếp.
15. Mỗi trận đấu trọn vẹn là một phim dài. Không chia phần, không gộp nhiều trận.
16. Phim dài của cả ba môn bắt buộc có intro. Shorts không có intro.
17. Video nào cũng phải giao kèm bộ SEO ba tệp: SRT, JPG, JSON.
18. Engine là cố vấn phía sau, MC là người bình. Câu nhắc máy, AI, phần mềm hay công bố số máy chấm: phim dài tối đa 3, Shorts tối đa 1, tốt nhất là 0. Không lách bằng từ đồng nghĩa.
19. Trong trận không nhạc nền. Nhạc chỉ có ở intro.
20. Không dùng engine, mạng hay dữ liệu chưa rõ quyền thương mại. Cờ úp không bao giờ chấm bằng engine cờ tướng thường.

Các luật 15 tới 20 do chủ kênh chốt ngày 01/01/2027. Chi tiết ở mục dưới. Tài liệu hay skill nào nói khác thì theo mục này.

## Chuẩn video của kênh

Chỉ có hai loại để đăng, giống nhau cho cờ vua, cờ tướng, cờ úp:

| | Shorts | Phim dài |
|---|---|---|
| Nội dung | Một bước ngoặt của ván | **Trọn một ván**, từ nước đầu tới nước cuối |
| Số ván | 1 | Đúng 1 |
| Thời lượng | 30 tới 45 hoặc 50 tới 59 giây | **12 tới 40 phút**. Ván quá dài, từ 201 nước, thì tối đa **60 phút** |
| Kiểu | `shorts-30-45`, `shorts-50-59` | `dai-12-40`; ván quá dài dùng `dai-40-60` |
| Khổ | Dọc 1080x1920 | Ngang 1920x1080 |
| Intro | Không | Bắt buộc, 10 giây, đã tính trong thời lượng |
| Kịch bản | `studio/kich-ban/<mã clip hoặc mã ván>.txt` | `studio/kich-ban/<mã ván>-dai.txt` |
| Video đem đăng | `video.mp4` | `ban-dang.mp4` |
| Phụ đề SRT | `subtitle.srt` | `ban-dang.srt` |
| Ảnh bìa JPG | `thumbnail.jpg` | `thumbnail.jpg` |
| SEO JSON | `seo.json` | `ban-dang-seo.json` |

`phan-tich-the`, `giai-do`, `doc-150-175`, `tuyen-tap` là kiểu phụ, chỉ làm khi chủ kênh bảo.

### Một trận, một phim

- Ván dài mấy cũng nằm gọn trong một phim. Không có "phần 1, phần 2", không để dành đoạn cuối cho phim sau.
- Một phim chỉ kể một ván. Không ghép hai ván cho đủ phút.
- Bàn cờ đi đủ mọi nước, không nhảy cóc. Khai cuộc và đoạn yên thì gộp vài nước vào một câu, đừng bỏ.
- Nhịp thường là 8 tới 12 giây một nước. Ván dưới 50 nước khó đủ 12 phút mà không độn lời: làm Shorts, đừng kéo cho đủ giờ.
- Shorts lấy một đoạn hay của ván, không tính là chia nhỏ phim dài. Không cắt phim dài thành nhiều khúc rồi đăng nối nhau.
- Lời phim dài phải viết tay theo skill `binh-co-tuong-co-up` (cờ vua theo `wuxia-chess-commentator`). Máy tự viết đúng nước nhưng lấy câu từ một kho chung: thử ba ván dài, 38 tới 50 phần trăm lời giống phim khác. Chỉ dùng làm nháp.
- Kiểu cũ `dai-8-15`, `dai-15-30`, `dai-30-60`, `ca-van` đã bỏ. Máy báo lỗi nếu gọi lại.

### Lời bình: chuyên gia nói, không phải máy nói

Áp dụng cho cờ tướng, cờ vua, cờ úp, cả phim dài lẫn Shorts.

- **80 tới 90 phần trăm** là chuyên môn, diễn biến, tâm lý nhìn từ nước đi, chiến thuật. **10 tới 20 phần trăm** là ngôn ngữ kiếm hiệp. Vẫn là giọng truyện chưởng, nhưng chữ kiếm hiệp phục vụ nước cờ chứ không thay nó.
- Nói **lý do nhìn thấy trên bàn**: quân nào kẹt, lộ nào hở, hơn kém quân gì, Tướng trống phía nào. Không đọc "cửa thắng 82 phần trăm", không "máy chấm", "theo phân tích", "độ sâu".
- Cứ phân tích bằng máy thoải mái, càng kỹ càng tốt. Giới hạn nằm ở lời nói ra, không nằm ở việc phân tích.
- Nên có dự đoán, phản biện, câu hỏi cho người xem, nhánh "nếu đi khác thì sao". Nhánh nào cũng phải đi được bằng luật cờ, studio kiểm trước khi thu giọng.
- Không bịa suy nghĩ của kỳ thủ. Không lộ kết quả sớm. Không dùng lại câu của phim khác.
- Cửa lật quân úp ("cửa ra Xe chỉ 14 phần trăm") đếm được từ số quân chưa lộ nên không tính là nhắc máy.
- Ván máy đấu máy: phần mô tả video tự ghi rõ, lời bình không cần nhắc.

Cổng `nhac_may.py` chạy hai lần: trước khi thu giọng (vượt mức thì tự viết lại rồi kiểm lại, không viết được thì dừng) và trên SRT cuối cùng cộng tiêu đề. Bình luận phải từ **9/10**, cả video từ **8/10** (studio đang giữ mức 85/100). Soát tay một kịch bản:

```sh
python3 skills/wuxia-chess-commentator/scripts/nhac_may.py studio/kich-ban/KT003.txt --kieu shorts
```

### Engine cờ tướng

Cờ tướng chấm bằng hội đồng: Fairy-Stockfish là chủ lực, Duffish và Pikafish-HCE phản biện. Chỗ bất đồng hay hệ trọng thì tự hỏi sâu thêm hai bậc. Thiếu engine phụ thì vẫn chạy, thiếu cả ba thì báo. Muốn đổi chủ lực phải chạy lại giải nội bộ, không dựa vào lời giới thiệu. Kỳ phổ gốc chỉ đọc, không sửa.

### Intro phim dài

- Mỗi môn một intro riêng. Không lấy intro môn này gắn cho môn kia.
- Máy tự gắn khi dựng bằng `studio lam`. `--intro khong` bị từ chối với phim dài. Phim dựng từ trước thì gắn bù: `python3 -m studio intro --gan ra/<mã video>`.
- `video.mp4` của phim dài là bản chưa gắn, chỉ để chấm QA. Đăng nhầm tệp này là mất intro và lệch phụ đề 10 giây.
- Intro chỉ có nhạc và tiếng trận, không giọng đọc, không phụ đề. Tên kênh lấy ở `studio/cau-hinh/kenh.json`, không gõ tay.
- Hết intro là hết nhạc. Từ lúc vào trận chỉ có giọng bình và tiếng trận (ngựa, xe, pháo, tốt, tiếng đặt quân), không nhạc nền, cả phim dài lẫn Shorts. Chủ kênh chốt 01/01/2027.
- Intro đã nói tên kênh, nên câu đầu của phim không chào lại. Vào thẳng nghịch lý của ván.

### Bộ SEO ba tệp

| Tệp | Phải có |
|---|---|
| **SRT** | Phụ đề đồng bộ lời thoại: đúng từng chữ, lệch không quá 0,05 giây, không đốt vào hình |
| **JPG** | Thumbnail đúng khổ, dưới 2 MB, chữ lớn đọc được trên điện thoại, không lộ quân úp chưa lật |
| **JSON** | Tiêu đề (tối đa 100 ký tự), mô tả, từ khóa (cộng lại tối đa 500 ký tự), hashtag (3 tới 15), và metadata: ngôn ngữ, danh mục, danh sách phát, thời lượng, khổ hình, không dành cho trẻ em, nhãn nội dung tổng hợp bằng máy |

- Máy tự ghi cả ba khi dựng, rồi tự soát. Thiếu hay sai một mục thì video không được tính là xong.
- Tiêu đề viết tay ở dòng `@seo_tieu_de:` của kịch bản, hoặc cột `tieu_de` trong `kenh/clip.csv`: có tên môn cờ, có điểm lạ của ván, không hứa điều ván không có.
- Câu đầu của kịch bản thành dòng đầu của mô tả, nên câu ấy vừa là móc của video vừa là móc trên trang tìm kiếm.
- Chỉ dùng dữ kiện của chính ván. Không bịa giải, năm, kỳ thủ. Ván máy đấu máy thì mô tả nói rõ.

### Trước khi giao một video

```sh
python3 -m studio seo ra/<mã video>        # phải ra chữ ĐỦ
```

Rồi mở tệp đem đăng xem: đúng môn, đúng tên Đế Chế Cờ, phim dài thì có intro và đi tới nước cuối. Gửi chủ kênh đủ bốn tệp: video, SRT, JPG, JSON.

## Lệnh hay dùng

```sh
pip install -r dau_truong/requirements.txt
python3 engine/co-up/cai.py                      # cài engine cờ úp
python3 engine/co-tuong/cai.py                   # cài hội đồng engine cờ tướng (tat-ca: thêm engine luyện đấu)
python3 -m dau_truong.hoi_dong HD043 deep        # thời điểm đáng kể của một ván cờ tướng
python3 -m dau_truong.giai_tuong --cap 10 --ms 100   # giải đấu nội bộ, tính lại Elo
python3 tests/chay.py                            # toàn bộ test, ghi bao-cao/test-studio.json
python3 -m studio kenh                           # kênh tới đâu, clip nào làm tiếp
python3 -m studio kenh lam KV007                 # làm một clip theo bảng kênh
python3 -m studio lam --van HD043 --kieu dai-12-40   # phim dài trọn một ván, tự gắn intro
python3 -m studio kenh viet HD043                # hồ sơ từng nước để viết kịch bản
python3 -m studio seo ra/<mã video>              # soát bộ SRT, JPG, JSON
python3 -m studio don && python3 -m studio intro # clip mẫu đòn ăn quân, intro ba môn
python3 -m studio cong --van 100                 # cổng QA của studio
python3 -m studio tai-san && python3 -m studio bao-cao    # ghi lại Master Matrix và báo cáo
python3 -m dau_truong.qa --van 100               # cổng QA
python3 -m dau_truong kiem ky-pho/co-up/bo-1     # tái hiện cả kho
python3 -m dau_truong matrix                     # ghi lại Master Matrix
python3 skills/wuxia-chess-commentator/scripts/kiem_thu.py
python3 skills/binh-co-tuong-co-up/scripts/soat_loi.py studio/kich-ban/KU030.txt    # soát giọng kịch bản
python3 skills/binh-co-tuong-co-up/scripts/so_quan.py KU030 --tu 33        # cờ úp: đếm quân chưa lộ
```

Chạy loạt mới: sửa `ky-pho/co-up/yeu-cau.json` (đổi tên `bo` để không đè bộ cũ), commit, push. Luồng `co-up` tự chạy và tự commit kết quả.

Làm video trên GitHub: sửa `studio/yeu-cau.json` rồi push, luồng `san-xuat` tự chạy, video nằm ở Artifacts.

## Trước khi báo xong

Chạy test, chạy QA, đọc số trong file kết quả rồi mới viết vào báo cáo. Số nào chưa đo thì nói là chưa đo.
