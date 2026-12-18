#!/usr/bin/env bash
# V1.3 jüri girişi. Karar noktası Micro F1 üretir.
# Kutu F1 bu betikte yoktur. Ayrı komut: src/degerlendir.py --test-seti kutu-test-seti
# Ortam: TAKIM_DIZINI, TEST_SETI, CIKTI_DIZINI. Çıkış 0 yalnız geçerli sonuc.json yazılırsa geçerlidir.
set -euo pipefail

if [ -z "${TEST_SETI:-}" ] || [ -z "${CIKTI_DIZINI:-}" ]; then
  echo "TEST_SETI ve CIKTI_DIZINI gerekli" >&2
  exit 1
fi

if [ -n "${TAKIM_DIZINI:-}" ]; then
  cd "$TAKIM_DIZINI"
fi

python3 src/evaluation/calistir_v13.py --test-seti "$TEST_SETI" --cikti "$CIKTI_DIZINI"
