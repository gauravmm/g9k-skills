#!/usr/bin/env python3
"""Upload a raster image to Baidu's project workbench and save its SVG output."""

import argparse
import io
import json
import math
import sys
import time
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree

import requests
from PIL import Image

from convert import extract_svg, write_svg

DEMO_URL = "https://unlimited-svg.github.io/demo/"
RESOLUTION = 2048
MAX_UPLOAD_BYTES = 32 * 1024 * 1024


class WorkbenchPage(HTMLParser):
    source = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "iframe" and attrs.get("title") == "Unlimited SVG Works demo":
            self.source = attrs.get("src")


def discover_workbench(session, timeout):
    response = session.get(DEMO_URL, timeout=timeout)
    response.raise_for_status()
    page = WorkbenchPage()
    page.feed(response.text)
    if page.source:
        workbench = urlsplit(urljoin(DEMO_URL, page.source))
        if workbench.scheme == "https" and workbench.hostname and workbench.username is None:
            return f"https://{workbench.netloc}"
    raise RuntimeError("The official demo page did not name an HTTPS workbench.")


def generate(session, input_path, temperature, timeout):
    with input_path.open("rb") as input_file:
        original = input_file.read(MAX_UPLOAD_BYTES + 1)
    if len(original) > MAX_UPLOAD_BYTES:
        raise ValueError("The workbench supports images up to 32 MiB.")
    with Image.open(io.BytesIO(original)) as image:
        media_type = image.get_format_mimetype() or "application/octet-stream"

    workbench = discover_workbench(session, timeout)
    started = time.monotonic()
    with session.post(
        f"{workbench}/api/prepare",
        files={"image": (input_path.name, original, media_type)},
        data={"resolution": RESOLUTION},
        timeout=timeout,
        allow_redirects=False,
    ) as response:
        response.raise_for_status()
        if response.is_redirect:
            raise RuntimeError("The workbench redirected the preparation request.")
        prepared = response.content
        content_box = response.headers.get("x-content-box")

    jpeg = io.BytesIO()
    with Image.open(io.BytesIO(prepared)) as image:
        image.convert("RGB").save(jpeg, format="JPEG", quality=95)

    chunks = []
    first_text = None
    options = {
        "resolution": RESOLUTION,
        "temperature": temperature,
        "top_p": 1,
        "top_k": 0,
        "repetition_penalty": 1,
    }
    print("Waiting for the hosted workbench…", file=sys.stderr)
    with session.post(
        f"{workbench}/api/generate",
        files={"image": ("model-input.jpg", jpeg.getvalue(), "image/jpeg")},
        data=options,
        timeout=timeout,
        stream=True,
        allow_redirects=False,
    ) as response:
        response.raise_for_status()
        if response.is_redirect:
            raise RuntimeError("The workbench redirected the generation request.")
        for line in response.iter_lines(chunk_size=64):
            if not line.strip():
                continue
            event = json.loads(line)
            if not isinstance(event, dict):
                raise RuntimeError("The workbench returned an unexpected stream event.")
            if event.get("error"):
                raise RuntimeError(event["error"])
            if event.get("text"):
                if first_text is None:
                    first_text = time.monotonic() - started
                chunks.append(event["text"])
            if event.get("finish"):
                svg = extract_svg("".join(chunks))
                elapsed = time.monotonic() - started
                tokens = (event.get("usage") or {}).get("completion_tokens", "unknown")
                print(f"First SVG text after {first_text:.1f} s, completed in {elapsed:.1f} s, "
                      f"{tokens} output tokens.", file=sys.stderr)
                if content_box:
                    print(f"Content box on the 2048 × 2048 canvas is {content_box}.", file=sys.stderr)
                return svg
    raise RuntimeError("The workbench closed the stream before generation finished.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--timeout", type=float, default=180,
                        help="network idle timeout in seconds (default: %(default)s)")
    args = parser.parse_args()
    if not 0 <= args.temperature <= 2:
        parser.error("temperature must be between 0 and 2")
    if not math.isfinite(args.timeout) or args.timeout <= 0:
        parser.error("timeout must be finite and positive")
    if args.input.resolve() == args.output.resolve():
        parser.error("input and output must be different files")
    try:
        with requests.Session() as session:
            svg = generate(session, args.input, args.temperature, args.timeout)
        write_svg(args.output, svg)
    except (OSError, ValueError, RuntimeError, ElementTree.ParseError,
            Image.DecompressionBombError) as exc:
        parser.exit(1, f"Hosted conversion failed. {exc}\n")
    print(args.output)


if __name__ == "__main__":
    main()
