#!/usr/bin/env bash
# Một máy trong luồng co-up chạy phần của mình. Biến vào: YC (yeu-cau.json), M (số thứ tự máy), ENG (danh sách engine).
set -euo pipefail
v(){ jq -r ".$1" <<< "$YC"; }
mkdir -p manh
if [ "$1" = sinh ]; then
  n=$(v so_van); k=$(v may_sinh)
  python3 -m dau_truong sinh --bo "$(v bo)" --tu $((M * n / k)) --den $(((M + 1) * n / k)) --engine "$ENG" --nut "$(v nut)" --ra "manh/$M.jsonl" --han-phut 320
else  # đo giờ thì chỉ chạy một nửa số luồng, cho engine khỏi tranh máy
  python3 -m dau_truong giai --bo "$(v giai)" --cap "$(v cap)" --manh "$M/$(v may_giai)" --engine "$ENG" --ms "$(v ms)" --nhanh $(($(nproc) / 2)) --ra "manh/$M.jsonl" --han-phut 320
fi
python3 -m dau_truong kiem "manh/$M.jsonl"
