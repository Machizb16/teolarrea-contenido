#!/bin/bash
# Baja los modelos de voz (unos 200 MB) y crea las voces que falten en assets/voces/. Si no falta ninguna, no hace nada.
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; D="${VOCES_MODELOS:-/tmp/teolarrea/voces}"
if python3 "$ROOT/src/voces.py" faltan | grep -q "sin voz: 0$"; then echo "todas las voces están listas"; exit 0; fi
python3 -c "import sherpa_onnx, phonemizer, espeakng_loader" 2>/dev/null || pip install -q --break-system-packages sherpa-onnx==2.0.4 phonemizer espeakng-loader
mkdir -p "$D"; B=https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models
for m in sherpa-onnx-supertonic-3-tts-int8-2026-05-11 vits-piper-es_ES-davefx-medium; do [ -d "$D/$m" ] || curl -sL --retry 3 "$B/$m.tar.bz2" | tar xj -C "$D"; done
python3 "$ROOT/src/voces.py" generar
