#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 -m venv .tools/ai
.tools/ai/bin/python -m pip install -r model.lock
HF_HOME="$PWD/.tools/hf" .tools/ai/bin/python - <<'PY'
from huggingface_hub import snapshot_download
snapshot_download('mlx-community/Qwen3-0.6B-4bit',revision='73e3e38d981303bc594367cd910ea6eb48349da8',allow_patterns=['*.json','*.safetensors','*.txt','*.jinja'])
PY
.tools/ai/bin/python review.py
