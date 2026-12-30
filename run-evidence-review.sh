#!/bin/sh
# Optional local MLX benchmark for noncommercial research. No background work.
set -eu
cd "$(dirname "$0")"
mkdir -p .tools/v3 validation
dest=.tools/v3/econ
rev=4cb97b20f693966f127ead3dd55846c461cfaed1
if [ ! -d "$dest/.git" ]; then
    git init -q "$dest"
    git -C "$dest" fetch --depth 1 https://github.com/econaikaist/econcausal-benchmark.git "$rev"
    git -C "$dest" checkout -q --detach FETCH_HEAD
fi
test "$(git -C "$dest" rev-parse HEAD)" = "$rev"
python3 -m venv .tools/ai
.tools/ai/bin/python -m pip install -r model.lock
HF_HOME="$PWD/.tools/hf" .tools/ai/bin/python - <<'PY'
from huggingface_hub import snapshot_download
from benchmark import engines
for name,rev in engines.values():
    snapshot_download('mlx-community/'+name,revision=rev,allow_patterns=['*.json','*.safetensors','*.txt','*.jinja'])
PY
for model in 4B 7B; do
    .tools/ai/bin/python evidence_review.py "$model"
    .tools/ai/bin/python saver_review.py "$model"
done
.tools/ai/bin/python evidence_review.py score
.tools/ai/bin/python rotating.py 4B
.tools/ai/bin/python rotating.py 7B
.tools/ai/bin/python rotating.py score
.tools/ai/bin/python evidence_report.py
