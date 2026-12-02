---
name: typst-project-scaffold
description: Impose a standard shape on a Typst project - a Makefile, typstyle, cspell, vendored fonts, and GitHub CI that builds audience and presenter-note PDFs and attaches them to tagged releases. Use when starting a Typst document or slide deck, when adding formatting, spell-check or CI to an existing one, or when asked to scaffold or standardize a Typst repo.
---

# typst-project-scaffold

Every file below is the whole thing, not a starting point. Add a config key when a run fails without it, never in advance.

## Steps

1. Read the repo first. An existing deck already has a shape; the tooling fits it, not the other way round.
2. Get the current versions from the registries - `curl -s https://api.github.com/repos/typst/typst/releases/latest`, the same for `typstyle-rs/typstyle`, `npm view cspell version`, and the GitHub Marketplace pins for the actions. The versions written below are stale by the time you read them.
3. Format soft-wrapped: `--line-width 100000 --wrap-text=fill`. Typst joins source lines into a paragraph anyway, so a hard wrap only decides where diffs land, and a one-word edit reflows a paragraph. Run it once over the existing file and check the PDF text is unchanged (`pdftotext` both and diff) before keeping the result.
4. Write the files, then run `make check` and fix what it reports.

## Layout

- One `.typ` at the root named for the document. No `src/`, no per-slide files until the deck is genuinely unmanageable in one buffer.
- `assets/` for images and generated plots. Generated charts are committed - the generator usually lives in another repo, and CI must not need it.
- `.fonts/` for every font the document names, vendored. Without it a CI build silently substitutes and the PDF differs from what was on screen.
- Built PDFs are gitignored, including the presenter-note PDF. They are release artifacts, not source files.

## Slide designs

For slide decks needing audience/presenter-note modes, citations, numbered principles or styled blocks, read
[designs.md](designs.md). Copy the reusable [citation helper](assets/citations.typ)
[principles helper](assets/principles.typ), and [block helpers](assets/blocks.typ)
as needed, adapting imports to the
existing theme and Touying version. Include copied helpers in the PDF target
prerequisites and formatting checks.

## Makefile

The single entry point. CI runs the same targets, so there is one definition of "correct".

```make
# Fonts are vendored under .fonts/, so a local build matches CI byte for byte.
FONTS  := --font-path .fonts
# Soft wrap: a width nothing reaches, plus fill to join prose that arrived wrapped.
TYPSTYLE := typstyle --line-width 100000 --wrap-text=fill
CSPELL := npx -y cspell@10.4.0 lint --no-progress --dot
ASSETS := $(shell find assets -type f)
SOURCES := <doc>.typ

<doc>.pdf: $(SOURCES) $(ASSETS)
	typst compile $(FONTS) <doc>.typ

notes: <doc>-notes.pdf

<doc>-notes.pdf: $(SOURCES) $(ASSETS)
	typst compile $(FONTS) --input notes=true <doc>.typ <doc>-notes.pdf

watch:
	typst watch $(FONTS) <doc>.typ

fmt:
	$(TYPSTYLE) -i $(SOURCES)

check: <doc>.pdf <doc>-notes.pdf
	$(TYPSTYLE) --check $(SOURCES)
	$(CSPELL) .

install-hooks:
	git config core.hooksPath .githooks

.PHONY: notes watch fmt check install-hooks
```

The audience PDF target is first, so bare `make` builds it incrementally.
`make notes` builds the presenter version; `make check` builds both before
formatting and spelling checks. List imported helpers in `SOURCES` so edits
rebuild both PDFs. For documents without slides/notes, omit the notes target.

## .githooks/pre-commit

Keep the tracked hook as a wrapper around the same check CI runs:

```sh
#!/bin/sh
set -eu

exec make check
```

Make it executable and run `make install-hooks` after cloning to activate it.

## cspell.json

```jsonc
{
  "$schema": "https://raw.githubusercontent.com/streetsidesoftware/cspell/main/cspell.schema.json",
  "version": "0.2",
  // Both dictionaries, when British prose carries American technical terms.
  "language": "en,en-GB",
  "ignorePaths": [".fonts/**", "assets/**", "*.pdf", "LICENSE", ".git/**"],
  "ignoreRegExpList": ["Urls", "HexValues"],
  "words": [],
}
```

Fill `words` from the run, not from imagination: `npx -y cspell@10.4.0 lint --dot --words-only --unique .` prints exactly what to paste, lowercased and sorted. `Urls` and `HexValues` come first - without them the list fills up with URL slugs and palette hex, and stops being a vocabulary anyone reads. cspell has no Typst parser, so it reads the file as text and flags identifiers; that is the cost of covering prose, and the word list absorbs it.

Do not reach for a Typst linter. `typst compile` is the linter: an undefined function or a bad argument is a compile error, and there is no third-party rule set worth the pin.

## .github/workflows/ci.yml

```yaml
name: CI

on:
  push:
  pull_request:

jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7.0.1
      - uses: typst-community/setup-typst@v5.3.0
        with:
          typst-version: "<ver>"
      # typstyle's npm package lags the releases, so take the release binary.
      - name: Install typstyle
        run: |
          sudo curl -fsSL -o /usr/local/bin/typstyle \
            https://github.com/typstyle-rs/typstyle/releases/download/v<ver>/typstyle-x86_64-unknown-linux-musl
          sudo chmod +x /usr/local/bin/typstyle
      - run: make check
```

## .github/workflows/release.yml

A tag builds and attaches both PDF modes through the same Makefile targets.
The notes PDF includes presenter material; publish it only when that material
is intended for release. For audience-only releases, attach only `<doc>.pdf`.

```yaml
name: release

on:
  push:
    tags: ["v*"]

permissions:
  contents: write

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7.0.1
      - uses: typst-community/setup-typst@v5.3.0
        with:
          typst-version: "<ver>"
      - run: make <doc>.pdf <doc>-notes.pdf
      - uses: softprops/action-gh-release@v3.0.3
        with:
          files: |
            <doc>.pdf
            <doc>-notes.pdf
```

## Skipped on purpose

- **A typstyle config file.** 0.15 ignores `typstyle.toml`; the flags live in the Makefile, where CI reads them too.
- **markdownlint.** Worth it once the repo carries real prose in `.md`. A README does not qualify. Markdown gets soft-wrapped by hand for the same reason as the deck.

## Typst friction

- `typst watch` reloads on save, but a package version bump needs a restart.
- Package imports pin a version (`@preview/touying:0.6.1`). A minor bump can move layout, so bump one package at a time and look at the PDF.
- Fonts resolve from `--font-path` plus the system set. If a font is installed locally but not vendored, CI is the first place you learn.
