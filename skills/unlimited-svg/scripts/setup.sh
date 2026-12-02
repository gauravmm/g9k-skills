#!/usr/bin/env bash
set -euo pipefail
if [[ $# != 1 ]]; then
    echo "Usage: $0 VENV_DIRECTORY" >&2
    exit 2
fi
uv venv --allow-existing --python 3.12 "$1"
uv pip install --python "$1/bin/python" \
    torch==2.6.0 torchvision==0.21.0 transformers==4.46.3 tokenizers==0.20.3 \
    safetensors==0.8.0 pillow==13.0.0 einops==0.8.2 addict==2.4.0 \
    easydict==1.14 accelerate==1.16.0 requests==2.34.2 huggingface_hub==0.36.0
