# Hội đồng engine cờ tướng

Cập nhật 01/01/2027. Số liệu máy đọc được: `engine/co-tuong/engines.json`, `ky-pho/co-tuong-giai/bang-elo.json`, từng ván ở `ky-pho/co-tuong-giai/van.jsonl`.

## Kết luận

- **Chủ lực: Fairy-Stockfish**, giữ nguyên bản và mạng đang dùng. Đứng đầu giải nội bộ, hơn người thứ nhì khoảng 200 Elo.
- **Phản biện: Duffish** (mạng CC0, hay tìm đòn thí quân) và **Pikafish-HCE** (không mạng, chấm thế bằng công thức nên độc lập với hai engine kia).
- **Luyện đấu, dự phòng:** ElephantEye, Wukong Xiangqi, godogpaw.
- Cờ vua vẫn dùng Stockfish 19, cờ úp vẫn dùng jqe. Hội đồng này không đụng tới hai môn ấy.

## Engine đã tích hợp

| Engine | Mã | Mạng | Giao thức | Vai trò |
|---|---|---|---|---|
| Fairy-Stockfish | GPL-3.0 | CC0 | UCI | Chủ lực |
| Duffish | GPL-3.0 | CC0, lấy mạng của Fairy-Stockfish | UCI | Phản biện |
| Pikafish-HCE | GPL-3.0 | Không có | UCI | Phản biện |
| ElephantEye | LGPL-2.1 | Không có | UCCI | Luyện đấu |
| Wukong Xiangqi | MIT | Không có | UCI | Luyện đấu |
| godogpaw | MIT | Không có | UCCI | Luyện đấu |

Căn cứ dùng cho kênh kiếm tiền ghi ở trường `thuong_mai` của từng engine. Người viết tài liệu này không phải luật sư; đây là điều đọc được trong giấy phép của từng kho.

## Engine đã loại

| Engine | Vì sao |
|---|---|
| [Pikafish](https://github.com/official-pikafish/Pikafish) | Mã GPL-3.0 nhưng engine chỉ chạy được với mạng pikafish.nnue, mà giấy phép mạng ghi 'No commercial use without permission'. Kênh kiếm tiền là thương mại. Muốn dùng phải xin phép nhóm Pikafish. |
| [ElephantArt](https://github.com/CGLemon/ElephantArt) | Mã GPL-3.0 nhưng kho không phát hành trọng số nào, người dùng phải tự huấn luyện. Không có trọng số thì engine đi gần như ngẫu nhiên. |
| [Chess98](https://github.com/StarlightChessOrg/Chess98) | Mã GPL-3.0, dựng được, nhưng bản 286dbfc ở thế khai cuộc chọn Pháo đổi Mã (b2b9) và chấm 0 điểm ở mọi độ sâu. Chưa đủ tin để chấm ván. |
| [XiangMind](https://github.com/zeddiewannabexrdev/XiangMind) | Mã GPL-3.0 nhưng cần C++26 và thư viện đồ họa, chỉ kèm bản Windows; mạng đi kèm không ghi huấn luyện từ dữ liệu nào. |
| [CCStockfish](https://github.com/leedavid/CCStockFish) | Mạng lấy từ Pikafish, dính điều khoản cấm thương mại. |
| [orange-xiangqi](https://github.com/danieltan1517/orange-xiangqi) | Kho không có giấy phép, mặc định là giữ toàn quyền. |
| [hsuper, hsuperchange, nanomini](https://github.com/huangyitang123) | Không có giấy phép. |
| [starfish](https://github.com/xwen99/starfish) | LGPL-2.1 nhưng viết cho MSVC trên Windows, chép sách khai cuộc BOOK.DAT, và cùng họ ElephantEye nên không thêm ý kiến độc lập. |

## Thi đấu nội bộ

300 ván, không ván nào có nước sai luật.

| Hạng | Engine | Elo tương đối | Khoảng tin cậy 95% | Ván |
|---|---|---|---|---|
| 1 | Fairy-Stockfish | +496 | +453 tới +550 | 100 |
| 2 | Duffish | +291 | +252 tới +338 | 100 |
| 3 | Pikafish-HCE | +118 | +55 tới +172 | 100 |
| 4 | ElephantEye | -64 | -100 tới -16 | 100 |
| 5 | Wukong Xiangqi | -379 | -432 tới -341 | 100 |
| 6 | godogpaw | -463 | -517 tới -410 | 100 |

Tỉ lệ điểm đối đầu, hàng gặp cột, 20 ván một cặp:

| | Fairy-Stockfish | Duffish | Pikafish-HCE | ElephantEye | Wukong Xiangqi | godogpaw |
|---|---|---|---|---|---|---|
| Fairy-Stockfish |  | 85% | 97.5% | 100% | 100% | 100% |
| Duffish | 15% |  | 82.5% | 97.5% | 100% | 100% |
| Pikafish-HCE | 2.5% | 17.5% |  | 87.5% | 100% | 100% |
| ElephantEye | 0% | 2.5% | 12.5% |  | 100% | 100% |
| Wukong Xiangqi | 0% | 0% | 0% | 0% |  | 67.5% |
| godogpaw | 0% | 0% | 0% | 0% | 32.5% |  |

Ván kết thúc: 268 chiếu bí, 12 hết nước đi, 18 lặp thế hoặc quá số lượt, 2 quá 300 lượt.

Cách đấu: vòng tròn, 10 thế mở màn lấy 8 nước đầu từ 10 ván thật, mỗi thế đánh hai ván đổi màu, 100 mili giây một nước, mỗi engine một luồng. Trọng tài là thư viện luật, không phải engine đang đấu.

Đọc bảng cho đúng:

- Elo là tương đối trong nhóm này, ở mức giờ rất ngắn. Không so được với bảng Elo nơi khác.
- 20 ván một cặp là ít, nên khoảng tin cậy rộng. Thứ hạng thì rõ, khoảng cách chính xác thì chưa.
- Máy vừa đấu vừa chạy việc khác trong một phần thời gian. Hai bên của mỗi ván chịu như nhau.
- Duffish dùng chung mạng với chủ lực, nên hai engine dễ sai giống nhau. Vì vậy mới cần thêm Pikafish-HCE.

Đấu lại: `python3 engine/co-tuong/cai.py tat-ca`, rồi `python3 -m dau_truong.giai_tuong --cap 10 --ms 100`.

## Hội đồng làm việc thế nào

1. Cả ba engine chấm mọi thế của ván ở bậc nút thường.
2. Thế bất đồng (lệch từ 12 điểm phần trăm) hoặc hệ trọng (một nước làm thế trận đổi từ 12 điểm) được hỏi lại ở bậc hai. Nước của engine này đưa cho engine kia chấm.
3. Hai engine có mạng còn trái ý thì hỏi tới bậc ba.
4. Nước bị nghi là sai phải đối chứng: so nó với nước tốt nhất **trong cùng một thế**. Xác nhận rồi mới gọi là sai. Xét từ cuối ván ngược lên.
5. Chủ lực quyết con số. Ai thấy chiếu bí thì tin người ấy, vì đường chiếu bí đi lại được. Không lấy trung bình cộng: trung bình với máy yếu làm mờ sai lầm thật.

| Mức | Bậc thường | Hệ trọng | Bất đồng | Dùng khi |
|---|---|---|---|---|
| `preview` | 20 nghìn | 60 nghìn | 150 nghìn | Xem nhanh, chạy thử. Không dùng để viết lời |
| `standard` | 100 nghìn | 400 nghìn | 1 triệu | Hồ sơ viết lời |
| `deep` | 375 nghìn | 1,5 triệu | 4,5 triệu | Dựng video |

Số nút tính cho chủ lực. Duffish chậm hơn nên nhận 40 phần trăm số ấy.

Kết quả từng thế nằm trong cache `.cache/phan-tich/`, hỏi lại không tốn máy. Mỗi nước trong file phân tích có `y_kien` của từng engine, `khac` (nước thay thế), `dong_thuan`, `doi_chung`. Danh sách `moc` gom: sai lầm, thí quân, diệu thủ, nước duy nhất, bẫy sập, phản đòn, đảo chiều, bỏ lỡ hoặc bắt đầu sát cục.

Engine hỏng giữa chừng thì mở lại một lần, hỏng nữa thì bỏ khỏi hội đồng và ghi vào `may_hong`. Còn một engine vẫn làm tiếp.

## Thử trên ván thật

Mức `deep`, máy 2 lõi, không GPU.

| Ván | Điều tìm ra |
|---|---|
| HD043, Trềnh A Sáng thắng Trang Hoành Minh, 112 nước | Ba chỗ Đỏ đánh rơi thế trận: nước 39, 47, 71. Nước 71 đúng là bước ngoặt mà kịch bản đang kể. Cả hai bên đều bỏ lỡ cơ hội giữa nước 38 và 52 |
| TH02, Vương Gia Lương gặp Hồ Vinh Hoa, 56 nước | Nước 23 đánh rơi ván cờ. Nhận ra Hồ Vinh Hoa bỏ Mã ở nước 24 là thí quân đúng, không phải mất quân. Xác nhận câu trong kịch bản cũ: nước 31 Đỏ nên đi Pháo 5 bình 7 |
| LD01, Lâm Dịch Tiên gặp Vương Hạo Nhiên, 39 nước | Gốc thua ở nước 14: Đen đem Pháo đổi Mã, nhường trung lộ. Kịch bản KT029 đã thêm chi tiết này |

HD043 mất khoảng 10 phút khi cache còn một phần; lần sau lấy lại gần như tức thì. Mức `preview` bỏ sót hoặc báo nhầm vài nước ở hai ván đã so (HD043, TH02), nên chỉ để xem nhanh.

## Thêm một engine

1. Đọc giấy phép của mã, của mạng, của dữ liệu kèm theo. Thiếu một thứ thì ghi vào `loai` kèm lý do, dừng ở đó.
2. Thêm mục vào `engine/co-tuong/engines.json`: commit đủ 40 ký tự, lệnh dựng, `hang` (hàng dưới cùng là 0 hay 1), cách kiểm.
3. `python3 engine/co-tuong/cai.py <mã>`, rồi `python3 -m dau_truong.giai_tuong`.
4. Engine không khai thắng hòa thua thì chạy `python3 -m dau_truong.hoi_dong hieu-chuan` để khớp thang điểm.
5. Chỉ đưa vào `hoi_dong` khi kết quả đấu cho phép.
