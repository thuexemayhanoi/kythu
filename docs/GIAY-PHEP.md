# Giấy phép và ghi nguồn phần cờ úp

Danh sách máy đọc được, kèm commit: `engine/co-up/engines.json`.

| Thành phần | Tác giả | Giấy phép | Kho này dùng thế nào |
|---|---|---|---|
| jqe: engine, mạng it014, trọng tài C++, JQE Results | Devin O'Keefe | MIT | Tải và dựng lúc chạy. Phần xét đuổi dai trong `dau_truong/co_up.py` chuyển từ `native/chase.cpp`, thuật toán xáo quân làm trùng để đọc được kho ván. Bản quyền: `engine/co-up/LICENSE-jqe-MIT.txt` |
| Maskfish và mạng | nguyenhungitc | GPL-3.0 | Chạy như tiến trình riêng |
| AB-JChess và mạng | Huorongrong, Laoxu | GPL-3.0 | Chạy như tiến trình riêng. Lời chào của engine ghi thêm "Resale is prohibited" |
| Pikafish `jieqi_old` | The Pikafish developers | GPL-3.0 | Chạy như tiến trình riêng, không dùng mạng NNUE của Pikafish vì cấm thương mại |
| Mistboard PikaJieQi | Brian Liou | GPL-3.0 | Như trên |
| PikaJieQi Enhanced | CoderYiXin | GPL-3.0 theo Pikafish; kho nguồn không kèm tệp giấy phép | Như trên, chỉ dựng `src/`, không chạy bot của kho ấy |
| Musesfish | Miao Si | GPL-3.0 | Như trên, gọi qua bộ nối MIT của jqe |
| Fairy-Stockfish, pyffish | Fabian Fichter và cộng sự | GPL-3.0 | Thư viện luật cho các môn khác |

- Kho không chứa mã nguồn, bản chạy hay mạng của engine nào. `cai.py` tải từ kho gốc theo commit đã ghim.
- Ba engine jqe, Maskfish, AB-JChess có hằng số hòa 80 lượt. `cai.py` đổi thành 120 trên máy đang chạy cho đúng luật Việt Nam. Nếu sau này phát hành bản đã sửa của engine GPL thì phải công bố mã nguồn kèm theo.
- **JQE Results** nằm trong kho jqe, giấy phép MIT, nên được dùng lại nếu giữ dòng bản quyền. Kho này chỉ dùng để kiểm trọng tài, không chép sang.
- Kho ván tự sinh (`ky-pho/co-up/`) là dữ liệu do dự án này tạo ra.

# Giấy phép phần cờ tướng

Danh sách máy đọc được, kèm commit, căn cứ thương mại và engine đã loại: `engine/co-tuong/engines.json`. Cách chọn và kết quả đấu: `docs/ENGINE-CO-TUONG.md`.

| Thành phần | Tác giả | Giấy phép | Kho này dùng thế nào |
|---|---|---|---|
| Fairy-Stockfish | Fabian Fichter và cộng sự | GPL-3.0 | Tiến trình riêng, chủ lực |
| Mạng `xiangqi-c07e94a5c7cb.nnue` | Cộng đồng Fairy-Stockfish | CC0 | Dùng chung cho Fairy-Stockfish và Duffish |
| Duffish | lxsgx23 | GPL-3.0 | Tiến trình riêng. Mạng riêng của Duffish không ghi giấy phép nên không tải |
| Pikafish-HCE | skystarspython | GPL-3.0 | Tiến trình riêng, không có mạng nào. Bộ cài từ chối nếu thấy tệp `.nnue` |
| ElephantEye | Hoàng Thần, nhóm xqbase | LGPL-2.1 | Chỉ luyện đấu, không nạp sách khai cuộc |
| Wukong Xiangqi | Maksim Korzh | MIT | Chỉ luyện đấu |
| godogpaw | Mingang He | MIT | Chỉ luyện đấu |

- Engine nào cũng dựng từ mã nguồn lúc cài, theo commit đã ghim. Git không chứa mã, bản chạy hay mạng.
- GPL không ràng buộc video làm ra khi chạy engine. Nếu phát hành lại chính engine thì phải kèm mã nguồn.
- **Không dùng mạng của Pikafish**: giấy phép mạng cấm dùng thương mại khi chưa xin phép.
