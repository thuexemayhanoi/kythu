#!/usr/bin/env bash
# Dựng hai engine từ mã nguồn đã ghim vào .cache/engine (không đưa bản chạy vào Git). Chạy lại vô hại.
#   bash engine/cai.sh            dựng cả hai
#   bash engine/cai.sh co-tuong   chỉ cờ tướng
#   bash engine/cai.sh co-vua     chỉ cờ vua
set -euo pipefail
cd "$(dirname "$0")/.."
C=$PWD/.cache/engine; mkdir -p "$C"; J=$(nproc)
co(){ grep -qwm1 "$1" /proc/cpuinfo; }
if co avx512_vnni; then SF=x86-64-vnni512; FS=x86-64-vnni256
elif co bmi2 && co avx2; then SF=x86-64-bmi2; FS=x86-64-bmi2
elif co avx2; then SF=x86-64-avx2; FS=x86-64-avx2
else SF=x86-64; FS=x86-64; fi

co_tuong(){  # Fairy-Stockfish (GPL-3.0) + mạng NNUE cờ tướng giấy phép CC0
  local rev=4779441312a5ddfbee5e340ce46a6b95d23cd421 net=xiangqi-c07e94a5c7cb.nnue
  if [ ! -x "$C/fairy" ]; then
    [ -d "$C/fairy-src" ] || git clone -q https://github.com/fairy-stockfish/Fairy-Stockfish.git "$C/fairy-src"
    git -C "$C/fairy-src" checkout -q --detach $rev
    make -C "$C/fairy-src/src" -j"$J" build ARCH=$FS largeboards=yes nnue=no load_net= EXE=fs5
    cp "$C/fairy-src/src/fs5" "$C/fairy"
  fi
  [ -s "$C/$net" ] || curl -fsSL --retry 3 "https://raw.githubusercontent.com/fairy-stockfish/Fairy-Stockfish-NNUE/5fbbb9e15fd882cec18a2a5c3d4bfa25dc07169b/$net" -o "$C/$net"
  echo "c07e94a5c7cbeae443ed79a8fa412875d833a7f8e04333815e39729c59d52e11  $C/$net" | sha256sum -c -
}
co_vua(){  # Stockfish 19 (GPL-3.0), mạng NNUE nằm sẵn trong bản chạy
  if [ ! -x "$C/stockfish" ]; then
    [ -d "$C/stockfish-src" ] || git clone -q --depth 1 --branch sf_19 https://github.com/official-stockfish/Stockfish "$C/stockfish-src"
    make -C "$C/stockfish-src/src" -j"$J" profile-build ARCH=$SF COMP=gcc
    cp "$C/stockfish-src/src/stockfish" "$C/stockfish"
  fi
}
case "${1:-ca-hai}" in co-tuong) co_tuong;; co-vua) co_vua;; ca-hai) co_tuong; co_vua;; *) echo "dùng: co-tuong | co-vua"; exit 2;; esac
ls -la "$C" | grep -E 'fairy$|stockfish$|nnue$'
