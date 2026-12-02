---
name: unlimited-svg
description: Convert a raster image into editable SVG with Baidu Unlimited-SVG. Use for vectorizing an existing illustration, logo, labeled chart, or diagram when the user wants SVG paths, shapes, groups, or editable text.
---

# Unlimited-SVG

Run the commands from the installed skill directory. Keep the source image for comparison. For a page from a PDF, first render the requested page to a raster image with legible labels.

## Local conversion

Use x86-64 Linux with uv and a visible BF16-capable NVIDIA GPU. The setup creates a Python 3.12 environment. The first conversion also downloads approximately 6.7 GB of model files and runs the custom model code at the revision pinned in the converter. Reuse the environment and model cache across conversions.

```sh
venv="$HOME/.local/share/unlimited-svg/venv"
bash scripts/setup.sh "$venv"
"$venv/bin/python" scripts/convert.py input.png output.svg
```

The converter applies EXIF orientation, composites transparency onto white, and centers the image on a 2048-pixel square. Inspect the output viewport and background when matching the original aspect ratio or delivering a transparent asset. Start with greedy decoding. If a pattern repeats, retry with `--temperature 0.2`. If generation hits the length limit before closing the SVG, a larger `--max-new-tokens` budget may help.

## Hosted conversion

When the image may be sent to Baidu’s public workbench, run the hosted converter without installing CUDA or downloading weights. This command uploads the source image and its prepared copy. Use local conversion for images that must stay on the machine.

```sh
uv run --no-project --with pillow --with requests python scripts/hosted.py input.png output.svg
```

Shared-service queueing can dominate elapsed time. The CLI reports the content box for locating the original image within the square canvas. [Project workbench](https://unlimited-svg.github.io/demo/)

## Check the result

Render the SVG and compare it to the source at the intended display size. For charts, read every label and value and match each series to its legend. For diagrams, check where arrows start and end. For a logo, inspect contours and negative space. A valid SVG can still omit details or change their meaning.

See [benchmark results](references/benchmark.md) for observed fidelity, runtime, image sources, and inference conditions. Upstream also documents its Transformers and vLLM configurations. [Baidu Unlimited-SVG](https://github.com/baidu/Unlimited-SVG)
