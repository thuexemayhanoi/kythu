---
name: wuxia-chess-commentator
description: Viết lời bình ván cờ theo giọng tiểu thuyết kiếm hiệp, võ hiệp cho video Shorts 30-60 giây và video dài 12-60 phút, có SRT, timeline, tiếng động, máy quay và chấm QA chống bịa nước. Dùng khi cần bình luận cờ tướng, cờ úp, cờ vua, cờ vây, Shogi, Janggi, Othello; khi có kỳ phổ PGN, SGF, JSON hay điểm engine cần biến thành lời kể; khi nhắc kênh Kỳ Thủ, kythu, cotuong-clip, covua-clip, truyện chưởng, tên chiêu, lồng tiếng ván cờ, kể cả khi chỉ nói "bình ván này đi" hoặc "làm tập cờ tiếp". Wuxia-style chess, xiangqi and jieqi commentary with verified facts.
---

# Bình cờ kiếm hiệp

Khán giả tới vì truyện, ở lại vì cờ. Một câu bịa nước đi là mất người biết cờ, một đoạn khô như biên bản là mất phần còn lại. Vì vậy việc chia làm hai lớp: máy lo **dữ kiện** (nước đi, điểm, xác suất, ai bắt gì), bạn lo **lời kể**, và bộ chấm so lại từng câu với dữ kiện.

## Làm một tập

```sh
python3 scripts/lam_tap.py <kỳ phổ> --may <engine> --kieu shorts --giay 45 --so <sổ câu.jsonl> -o ra/ten-tap
```

Lệnh này phân tích ván, viết lời, tự thử tới 12 bản cho tới khi đạt QA, rồi ghi vào `-o`. Video dài: `--kieu dai --giay 1200`. Kênh Đế Chế Cờ kể mỗi ván trọn vẹn trong một phim 12 tới 40 phút, ván quá dài tới 60 phút: không chia phần, không gộp ván. Trong kho kythu thêm `--tieng` để thu giọng và khớp phụ đề luôn.

| Môn | Kỳ phổ nhận | `--may` |
|---|---|---|
| Cờ úp | JSON, `.jsonl.gz` kèm `--id`, PGN có `Variant Jieqi` | mã engine như `jqe`, `maskfish` trong kythu; nơi khác: đường dẫn file chạy kèm `--mang` |
| Cờ tướng | JSON của kythu, cotuong-clip | Fairy-Stockfish; trong kythu, studio dùng hội đồng ba engine |
| Cờ vua | PGN | Stockfish |
| Shogi, Janggi, Othello | JSON `{"mon","ben","nuoc","kq"}`, nước viết kiểu UCI | Fairy-Stockfish |
| Cờ vây | SGF | không kèm engine; chạy `phan_tich.py --diem` với cửa thắng lấy từ KataGo |

Không có engine vẫn viết được, nhưng lời chỉ kể nước đi và quân bị bắt, không khen chê. Đừng tự khen chê thay máy.

## Trau lời

Bản máy viết là bản nháp đúng, chưa phải bản hay. Máy biết nước nào nặng nhưng không thấy *vì sao*. Việc của bạn là tìm ra điều đó:

1. **Nhìn thế cờ ở lượt nặng nhất.** Bày bàn cờ ra (kythu: `CoUp(...).b`, môn khác: FEN) rồi tự hỏi: quân nào vướng, quân nào làm ngòi, lối thoát nào bị bịt? Đọc `bien` và `ten_tot` ở lượt đó trong `phan-tich-1.json` để biết nước đúng cứu được cái gì. Một chi tiết nhìn thấy được trên bàn đáng giá hơn mười câu tả gươm đao.
2. **Chọn một chuyện để kể.** Shorts chỉ đủ chỗ cho một bước ngoặt. Bỏ các cảnh không dẫn tới nó.
3. **Mở bằng nghịch lý của ván**, ví dụ bên hơn 99 phần trăm lại sắp thua. Câu kết trả lời đúng nghịch lý ấy.
4. **Thở.** Trước nước quyết định nên có một câu rất ngắn.

Viết lại trong `ban-thao.txt` (mỗi dòng `lượt|loại|vai|câu`, thêm bớt thoải mái), dựng lại rồi chấm, chưa đạt thì chưa giao. Ví dụ thật từ nháp tới bản cuối: `references/vi-du.md`.

```sh
python3 scripts/soan.py ra/ten-tap ra/ten-tap/ban-thao.txt --pt ra/ten-tap/phan-tich-1.json
python3 scripts/cham_qa.py ra/ten-tap --pt ra/ten-tap/phan-tich-1.json --so <sổ câu.jsonl> --ghi-so
```

Bộ chấm chỉ biết đếm và đối chiếu. Nó không biết câu có duyên hay không, nên hãy nói rõ với người dùng rằng điểm là do máy chấm và mời họ nghe thử.

## Luật giữ sự thật

- Chỉ nói nước đi, con số, quân bị bắt, quân lật ra có trong file phân tích của đúng lượt đó.
- Cờ úp có may rủi. Nước lật quân ra yếu không phải sai lầm; máy không gắn nhãn `sai` cho nước lật, bạn cũng đừng trách người chơi.
- Trong cờ úp, bên bị bắt không biết mình mất quân gì. Người kể biết hết, nhưng đừng để nhân vật bên kia "biết" điều đó.
- Kỳ phổ dừng mà không ghi lý do thì nói "ván dừng ở lượt", không đoán là xin thua hay hết giờ.
- Tên chiêu là áo khoác của nước cờ, không thay được lời giải thích. Mỗi 35 từ nhiều nhất một tên chiêu; quá nữa là nhàm.
- Không mượn nhân vật, môn phái, tên võ công, câu văn của tác giả nào. Kho có sẵn 300 tên tự đặt; cần tên mới thì đặt theo cách ở `references/kiem-hiep.md`.

## Chuyên gia nói, không phải máy nói

Máy là cố vấn ngồi sau lưng, người bình mới là người ngồi trước bàn cờ. Người xem muốn nghe vì sao, không muốn nghe đọc bảng điểm.

- Phim dài tối đa 3 câu nhắc máy, AI, phần mềm hay công bố số máy chấm; Shorts tối đa 1. Nhắm tới 0. Gọi máy bằng tên khác, hay đọc số mà không nói của ai, vẫn bị tính.
- Đổi số thành lý do trên bàn. "Cửa thắng 82 phần trăm" thành "Cặp Xe đỏ đã đứng trong cung, mà đen chưa có quân nào về đỡ".
- Phân tích bên trong thì không giới hạn. Cứ hỏi máy thật kỹ rồi nói bằng lời mình.
- Cửa lật quân úp đếm từ số quân chưa lộ, không phải số của máy, nên được nói.

`scripts/nhac_may.py` đếm theo từ khóa và theo ý, `scripts/chuyen_gia.py` đọc lý do từ thế cờ để viết câu thay. Cả hai chạy tự động trong `lam_tap.py` và trong studio.

```sh
python3 scripts/nhac_may.py loi-binh.txt --kieu dai      # hoặc tệp .srt
```

## Tỉ lệ giọng

Mặc định 80 chuyên môn và diễn biến, 15 kiếm hiệp, 5 cảm xúc, cho mọi môn. Câu nêu nước đi vẫn nói bằng giọng giang hồ nhưng mang đủ dữ kiện, và được tính là chuyên môn. Bộ chấm trừ điểm khi câu chỉ có không khí vượt 25 phần trăm, hoặc khi cả bài khô tới mức gần như không còn giọng kiếm hiệp. Tự đặt: `--ti-le 75/20/5`.

## Khi nào mở tài liệu nào

| Cần | Mở |
|---|---|
| Hiểu thể loại, đặt tên chiêu mới, chỉnh giọng văn | `references/kiem-hiep.md` |
| Biết nhãn nào gắn khi nào, thế cờ nào ứng với chiêu nào, thêm môn cờ | `references/anh-xa.md` |
| Định dạng vào ra, ghép với kythu, cotuong-clip, covua-clip, TTS khác | `references/dinh-dang.md` |
| Cách tính điểm QA, sửa ngưỡng | `references/qa.md` |

Kho câu nằm ở `kho/*.txt`, mỗi dòng một câu, sửa bằng tay được. Thêm câu xong chạy `python3 scripts/kiem_thu.py` để bắt câu trùng, chỗ trống sai tên và tên có bản quyền.
