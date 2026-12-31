# Định dạng kỳ phổ cờ úp

Ô bàn ghi kiểu ICCS: cột a tới i, hàng 0 tới 9 tính từ phía Đỏ. Quân: K Tướng, A Sĩ, B Tượng, N Mã, R Xe, C Pháo, P Tốt.

## JSON (đầy đủ nhất)

```json
{"id": 21, "bo": "bo-1", "v": "kythu-van-1", "mon": "co-up", "hat": "1234", "xep": ["RCPRPNPBABANCPP", "RPRPBPPABNCCANP"],
 "luat": "viet-nam", "do": "jqe", "den": "maskfish", "gh": "nodes 50000", "kq": "1-0", "ly": "chiếu bí", "n": 83,
 "nuoc": [{"m": "b2b9", "l": "N", "b": "B", "bu": true, "x": 0.1333, "s": 118, "p": 0.57, "d": 9}]}
```

| Khóa | Nghĩa |
|---|---|
| `hat`, `xep` | Hạt giống 64 bit và 15 quân mỗi bên theo thứ tự ô a0 b0 c0 d0 f0 g0 h0 i0 b2 h2 a3 c3 e3 g3 i3 (Đen đối xứng qua sông) |
| `m` | Nước đi |
| `l`, `x` | Quân lật ra và xác suất ra đúng quân đó, theo mắt người đi |
| `b`, `bu` | Quân bị bắt; `bu` nghĩa là lúc bị bắt còn úp |
| `s`, `p`, `d` | Điểm engine (phần trăm Tốt, theo bên đang đi; chiếu hết là ±(30000 trừ số lượt)), xác suất được điểm (thắng 1, hòa 0,5; đổi từ `s` theo thang trong `engine/co-up/thang.json`), độ sâu |

Kho lớn là `.jsonl.gz`, mỗi dòng một ván.

## PGN mở rộng

Thêm thẻ `Variant "Jieqi"`, `Rules`, `Seed`, `RedSetup`, `BlackSetup`. Nước đi viết `b2b9=N*B`: `=N` lật ra Mã, `*B` bắt quân úp là Tượng. Chú thích `[%eval]`, `[%win]`, `[%depth]`, `[%reveal]`.

## WXF mở rộng

Chưa có chuẩn WXF nào cho cờ úp, nên đây là quy ước của kho. Thêm dòng `VARIANT JIEQI`, `RULES`, `SEED`, `SETUP`.

- Quân úp thêm `x` phía trước và gọi theo vai của ô: `xC2+7=N*B` là quân úp ở ô Pháo lộ 2 tiến 7, lật ra Mã, bắt quân úp là Tượng. E là Tượng, H là Mã theo chữ của WXF.
- Hai quân ngửa cùng loại trên một lộ: `R+.5` quân trước, `R-.5` quân sau. Từ ba quân: `Pa`, `Pb`, `Pc` tính từ quân trước. Hai lộ cùng có quân chồng thì thêm số lộ: `P+3+1`.

Mọi file nhập vào đều được đi lại từ đầu. Sai một nước, một quân lật hay kết quả là bị từ chối.
