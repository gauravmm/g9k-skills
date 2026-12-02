#!/usr/bin/env python3
"""Convert a raster image with Baidu Unlimited-SVG on a BF16-capable NVIDIA GPU."""

import argparse
import math
import re
import tempfile
from pathlib import Path
from xml.etree import ElementTree

MODEL = "baidu/Unlimited-SVG"
REVISION = "b639846504cd82058351bd2db65da17c4a848b6c"


def prepare(source, target):
    from PIL import Image, ImageOps

    with Image.open(source) as image:
        rgba = ImageOps.exif_transpose(image).convert("RGBA")
        white = Image.new("RGB", rgba.size, "white")
        white.paste(rgba, mask=rgba.getchannel("A"))
        ImageOps.pad(
            white, (2048, 2048), method=Image.Resampling.BICUBIC, color=(127, 127, 127)
        ).save(target)


def predict(args, prepared, workspace):
    import torch
    from huggingface_hub import snapshot_download
    from safetensors import safe_open
    from safetensors.torch import load_file
    from transformers import AutoModel, AutoTokenizer

    if not torch.cuda.is_available() or not torch.cuda.is_bf16_supported():
        raise RuntimeError("Local inference requires a visible BF16-capable CUDA GPU.")
    path = snapshot_download(MODEL, revision=REVISION)
    tokenizer = AutoTokenizer.from_pretrained(path, trust_remote_code=True)
    weights = list(Path(path).glob("model*.safetensors"))
    load_options = {"low_cpu_mem_usage": True}
    if len(weights) == 1:
        with safe_open(weights[0], framework="pt", device="cpu") as shard:
            metadata = shard.metadata()
        if metadata is None:
            load_options = {"low_cpu_mem_usage": False, "state_dict": load_file(weights[0])}

    model = AutoModel.from_pretrained(
        path, trust_remote_code=True, use_safetensors=True, torch_dtype=torch.bfloat16,
        attn_implementation="eager", **load_options,
    ).eval().cuda()
    generate = model.generate

    def configured_generate(*inputs, **options):
        options.pop("temperature", None)
        options.update(max_new_tokens=args.max_new_tokens, no_repeat_ngram_size=0,
                       repetition_penalty=1, do_sample=args.temperature > 0)
        if args.temperature > 0:
            options["temperature"] = args.temperature
        return generate(*inputs, **options)

    model.generate = configured_generate
    with torch.inference_mode():
        return model.infer(
            tokenizer, prompt="<image> SVG:", image_file=str(prepared), output_path=workspace,
            base_size=2048, image_size=2048, crop_mode=False, eval_mode=True,
        )


def extract_svg(text):
    match = re.search(r"<svg\b.*</svg\s*>", text or "", re.DOTALL)
    if match is None:
        raise ValueError("Incomplete SVG. Try a larger token budget or adjust temperature.")
    svg = match.group()
    root = ElementTree.fromstring(svg)
    if root.tag not in ("svg", "{http://www.w3.org/2000/svg}svg"):
        raise ValueError("Unexpected root element in generated SVG.")
    return svg


def write_svg(output, svg):
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as directory:
        staged = Path(directory) / "result.svg"
        staged.write_text(svg, encoding="utf-8")
        staged.replace(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--max-new-tokens", type=int, default=30000)
    parser.add_argument("--temperature", type=float, default=0.0)
    args = parser.parse_args()
    if args.max_new_tokens < 1 or not math.isfinite(args.temperature) or args.temperature < 0:
        parser.error("token budget must be positive and temperature finite and nonnegative")
    if args.input.resolve() == args.output.resolve():
        parser.error("input and output must be different files")
    try:
        with tempfile.TemporaryDirectory() as directory:
            prepared = Path(directory) / "input.png"
            prepare(args.input, prepared)
            svg = extract_svg(predict(args, prepared, directory))
        write_svg(args.output, svg)
    except (OSError, ValueError, RuntimeError, ImportError, ElementTree.ParseError) as exc:
        parser.exit(1, f"Conversion failed: {exc}\n")
    print(args.output)


if __name__ == "__main__":
    main()
