#!/usr/bin/env bash
# Cài máy đọc VieNeu-TTS v3 Turbo (Apache-2.0), chạy CPU, không cần mạng khi đọc. Mô hình để ở .cache/giong, không đưa vào Git.
set -euo pipefail
cd "$(dirname "$0")/.."
C=.cache/giong; REV=b5daee790bf7f94da74232259b4d8388dd2b80a7
mkdir -p $C/model/onnx_int8 $C/codec
if [ ! -x $C/venv/bin/python ]; then
  python3 -m venv $C/venv
  $C/venv/bin/python -m pip install -q vieneu==3.8.7 soundfile
  $C/venv/bin/python -m pip install -q --no-deps tokenizers==0.22.2
fi
tai(){ test -s "$1" || { curl --retry 3 -fLsS "https://huggingface.co/$2/resolve/$3/$4" -o "$1.part" && mv "$1.part" "$1"; }; }
for f in config.json tokenizer.json onnx_int8/{config.json,tokenizer.json,vieneu_acoustic_cached.onnx,vieneu_backbone_shared.data,vieneu_decode_step.onnx,vieneu_prefill.onnx,vieneu_v3_heads.npz}; do
  tai $C/model/$f pnnbao-ump/VieNeu-TTS-v3-Turbo $REV "$f"
done
for f in moss_audio_tokenizer_decode_{full.onnx,shared.data,step.onnx} codec_browser_onnx_meta.json; do
  tai $C/codec/$f OpenMOSS-Team/MOSS-Audio-Tokenizer-Nano-ONNX main "$f"
done
sha256sum -c --quiet giong/model.sha256 && echo "Máy đọc đã sẵn sàng"
