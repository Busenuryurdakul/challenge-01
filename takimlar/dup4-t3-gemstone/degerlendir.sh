#!/usr/bin/env bash
set -euo pipefail
: "${TEST_SETI:?Test dizini gerekli}" "${CIKTI_DIZINI:?Çıktı dizini gerekli}"
python3 -m src.vision.score "$TEST_SETI" "$CIKTI_DIZINI"
