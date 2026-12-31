#!/usr/bin/env bash
# Cài máy nhận tiếng nói faster-whisper (MIT, chạy CPU) để nghe lại giọng đọc. Bước phụ: không cài thì video vẫn làm được, QA chỉ thiếu 1 điểm.
set -euo pipefail
cd "$(dirname "$0")/.."; V=.cache/nghe/venv
[ -x $V/bin/python ] || python3 -m venv $V
$V/bin/python -c "import faster_whisper" 2>/dev/null || $V/bin/python -m pip install -q faster-whisper numpy
$V/bin/python -c "from faster_whisper import WhisperModel; WhisperModel('large-v3-turbo', device='cpu', compute_type='int8')" && echo "Máy nghe đã sẵn sàng"
