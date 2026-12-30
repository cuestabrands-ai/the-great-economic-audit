#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 -m venv .tools/ai
.tools/ai/bin/python -m pip install -r model.lock
HF_HOME="$PWD/.tools/hf" .tools/ai/bin/python - <<'PY'
from huggingface_hub import snapshot_download
from reviewers import models
for name,rev in models.values():
    snapshot_download('mlx-community/'+name,revision=rev,allow_patterns=['*.json','*.safetensors','*.txt','*.jinja'])
PY
.tools/ai/bin/python reviewers.py baseline
.tools/ai/bin/python reviewers.py upgrade
.tools/ai/bin/python evaluate_reviews.py
