# Unlimited-SVG benchmark

On 2 December 2026, Baidu Unlimited-SVG produced editable SVGs for an icon, a labeled chart, a finite-state diagram, and a Sudoku photograph. The chart retained all six printed values, but the local run drew a gap between two segments of a stacked bar. Both diagram outputs changed one transition label. The Sudoku photograph needed a higher token budget to produce valid SVG, and the result changed the puzzle grid.

| Public input | Backend | Wall time | Output | Paths / groups / text | RGB error |
| --- | --- | ---: | ---: | ---: | ---: |
| 72 × 72 rocket icon | Local CLI | 95.8 s | 1,575 bytes | 9 / 6 / 0 | 10.8 |
| 640 × 480 penguin bar chart | Local CLI | 78.0 s | 2,627 bytes | 12 / 12 / 20 | 5.7 |
| 640 × 480 penguin bar chart | Project workbench | 78.8 s | 2,532 bytes | 8 / 12 / 20 | 3.2 |
| 672 × 286 finite-state machine | Local CLI | 201.2 s | 3,183 bytes | 16 / 6 / 23 | 9.6 |
| 672 × 286 finite-state machine | Project workbench | 74.1 s | 3,183 bytes | 16 / 6 / 23 | 6.4 |
| 512 × 512 astronaut portrait | Local CLI | 92.8 s | Incomplete SVG | — | — |
| 558 × 563 Sudoku photograph, 2,048-token cap | Local CLI | 109.9 s | Incomplete SVG | — | — |
| 558 × 563 Sudoku photograph, 8,192-token cap | Local CLI | 104.9 s | 8,461 bytes | 37 / 14 / 37 | 38.9 |

- **Rocket icon.** With its alpha channel composited onto white, the local output recreated the silhouette, colors, and cockpit as editable shapes and groups. The model added gradient shading and the returned background was opaque. [Twemoji v14.0.2 PNG](https://raw.githubusercontent.com/twitter/twemoji/v14.0.2/assets/72x72/1f680.png)
- **Stacked bar chart.** Both SVGs retained the chart title, legend, category names, tick labels, and six printed values. The local result also shortened the Gentoo stack visually even though its labels still read 61 and 58. [Matplotlib gallery](https://matplotlib.org/stable/gallery/lines_bars_and_markers/bar_label_demo.html), [input PNG](https://matplotlib.org/stable/_images/sphx_glr_bar_label_demo_001.png)
- **Finite-state machine.** Both SVGs retained the nine numbered states and separate text, arrow, and state groups. The label on transition `1 → 3` changed from `S($end)` to `S(fend)` locally and `S(bend)` in the workbench. [Graphviz gallery and DOT source](https://graphviz.org/Gallery/directed/fsm.html), [input PNG](https://graphviz.org/Gallery/directed/fsm.png)
- **Astronaut portrait.** The local CLI reported incomplete SVG with temperature 0.6 and a 2,048-token cap. [scikit-image v0.25.2 input PNG](https://raw.githubusercontent.com/scikit-image/scikit-image/v0.25.2/skimage/data/astronaut.png)
- **Sudoku photograph.** Greedy decoding produced incomplete SVG at 2,048 tokens. The 8,192-token retry rendered an eight-row grid in place of the original nine-row grid. It retained 24 of 26 printed digit instances, shifted some digits into the wrong cells, and altered the margin instructions. [OpenCV 4.12.0 input PNG](https://raw.githubusercontent.com/opencv/opencv/4.12.0/samples/data/sudoku.png)

## Method

Local runs used the skill's CLI, the pinned model revision `b639846504cd82058351bd2db65da17c4a848b6c`, PyTorch 2.6.0, BF16 inference, and eager attention on a shared WSL NVIDIA GeForce RTX 4080 SUPER with 16 GB of dedicated VRAM. Local wall time includes opening the input, loading the cached model into a fresh process, inference, and writing the SVG. The original model download is excluded.

Both backends used a 2048 × 2048 image, the `<image> SVG:` prompt, and greedy decoding for the icon, chart, and diagram. The [Baidu project workbench](https://unlimited-svg.github.io/demo/) allowed 31,708 output tokens for the two successful requests. The chart used 784 generated tokens and produced its first SVG text after 77.4 seconds. The diagram used 998 and produced its first SVG text after 72.1 seconds. Hosted wall time includes uploads, preparation, queueing, and inference. The first workbench rocket request timed out after waiting 100 seconds for a generation response. These are individual timings from shared environments.

Complete SVGs contained a closing tag, parsed as XML, and rendered with librsvg. The viewport was cropped to remove input padding when comparing SVGs to the source raster. RGB error is the mean absolute difference across 8-bit color channels at a 320-pixel long edge (0–255, lower is closer). Small RGB error can coexist with significant label or geometry errors.

A separate public [Hugging Face Space](https://huggingface.co/spaces/baidu/Unlimited-SVG) returned a 345-token rocket SVG in 72.7 seconds when given the original transparent PNG directly. The result had a green background. The next Space request was rejected by its anonymous ZeroGPU quota.

## Reproduce with the local converter

Run from the skill directory. Set `venv` to the Python environment from `scripts/setup.sh`, and save the PNGs linked above with the filenames below.

```sh
"$venv/bin/python" scripts/convert.py rocket.png rocket.svg --temperature 0 --max-new-tokens 2048
"$venv/bin/python" scripts/convert.py chart.png chart.svg --temperature 0 --max-new-tokens 2048
"$venv/bin/python" scripts/convert.py fsm.png fsm.svg --temperature 0 --max-new-tokens 2048
"$venv/bin/python" scripts/convert.py astronaut.png astronaut.svg --temperature 0.6 --max-new-tokens 2048
"$venv/bin/python" scripts/convert.py sudoku.png sudoku.svg --temperature 0 --max-new-tokens 2048
"$venv/bin/python" scripts/convert.py sudoku.png sudoku-8192.svg --temperature 0 --max-new-tokens 8192
```
