#!/bin/bash
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 TheRealMatthew4
# Text call: downloads the speech engine and models and copies them to the phone. Run on a PC, after install.sh.
# Needs python3 with pip, curl, tar, ssh, and about 3 GB free. The phone needs about 1 GB.
#   SSH_KEY=~/key ./textcall-setup.sh [root@phone-address]
# Nothing here ships a model: each comes from its authors' release page, under their own licence.
set -euo pipefail
PHONE=${1:-root@10.55.0.1}
SSH=(ssh ${SSH_KEY:+-i "$SSH_KEY"} "$PHONE")
DEST=/usr/local/lib/vegas-textcall
B=https://github.com/k2-fsa/sherpa-onnx/releases/download
py=$("${SSH[@]}" 'python3 -c "import sys;print(\"%d.%d\" % sys.version_info[:2])"')
t=$(mktemp -d "${TMPDIR:-$HOME}/textcall.XXXXXX"); trap 'rm -rf "$t"' EXIT
mkdir -p "$t/dl" "$t/root/py" "$t/root/stt" "$t/root/stt2" "$t/root/tts"

echo "1/3  engine (sherpa-onnx; 2.x cannot read this voice)"
python3 -I -m pip download -q --only-binary=:all: --python-version "$py" --platform manylinux2014_aarch64 \
    --platform manylinux_2_17_aarch64 --platform manylinux_2_27_aarch64 --platform manylinux_2_28_aarch64 \
    -d "$t/dl" 'sherpa-onnx==1.13.8' numpy
for f in "$t"/dl/*.whl; do python3 -I -m zipfile -e "$f" "$t/root/py"; done

echo "2/3  models"
get() { curl -fL --progress-bar -o "$t/dl/model.tar.bz2" "$B/$1.tar.bz2"; }
get asr-models/sherpa-onnx-streaming-zipformer-en-2023-06-21
tar -xjf "$t/dl/model.tar.bz2" -C "$t/root/stt" --strip-components=1 --wildcards '*.int8.onnx' '*tokens.txt'
get asr-models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8
tar -xjf "$t/dl/model.tar.bz2" -C "$t/root/stt2" --strip-components=1
get tts-models/vits-piper-en_US-lessac-medium
tar -xjf "$t/dl/model.tar.bz2" -C "$t/root/tts" --strip-components=1

echo "3/3  copying to the phone"
tar -C "$t/root" -cf - . | "${SSH[@]}" "mkdir -p $DEST && tar -C $DEST --no-same-owner -xf - && chmod -R a+rX $DEST"
"${SSH[@]}" "cd $DEST && PYTHONPATH=py python3 -c 'import numpy, sherpa_onnx' && echo OK: text call is ready"
