# Slide citations, principles and blocks

Adapted from the AI for Leaders instructor deck in `ai-for-clm` (commit
`94fc080369219b033acfc35e40ab83ebc55f643e`), whose rendered slides are distributed
in [OcelliQ/ai-for-leaders](https://github.com/OcelliQ/ai-for-leaders).

Copy the needed helpers from this skill's `assets/` into the target project.
Match citation imports to the project's existing Touying version and slide theme;
the bundled citation helper uses Touying 0.7.4's built-in Metropolis. For example,
a Metropolyst 0.1.0 deck on Touying 0.6.1 imports `config-common` from Touying and
`slide` from Metropolyst, then calls `slide` instead of `themes.metropolis.slide`.
Keep one Touying version throughout a deck. Include helper files in PDF build
prerequisites and formatting checks.

## Audience and presenter-note PDFs

Use native Touying notes so the audience PDF retains presenter metadata and the
notes build renders each slide on the left with notes on the right. Wire the
same input used by the Makefile into the existing theme configuration:

```typ
#import "@preview/touying:0.7.4": config-common, config-methods, speaker-note, utils

#let notes(body) = speaker-note(
  setting: body => {
    set text(size: 16pt)
    set par(leading: 0.45em, spacing: 0.7em)
    body
  },
  body,
)

// Add these arguments to the deck's existing theme.with(...):
// config-common(show-notes-on-second-screen:
//   if sys.inputs.at("notes", default: "false") == "true" { right } else { none }),
// config-methods(show-notes: presenter-notes),
#let presenter-notes(self: none, width: 0pt, height: 0pt) = block(
  fill: luma(245),
  width: width,
  height: height,
  inset: (x: 32pt, y: 24pt),
  {
    set align(left + top)
    text(size: 12pt, weight: 700)[PRESENTER NOTES]
    v(12pt)
    utils.current-slide-note
    utils.slide-note-state.update(none)
  },
)

// Inside a slide:
// #notes[Timing, delivery cues, sources and evidence limits.]
```

Match the import version to the existing deck. Declare `presenter-notes` before
passing it to the theme. Resetting the slide-note state prevents notes from
leaking onto subsequent slides without notes. Keep lengthy notes within the
available panel and inspect the notes PDF for clipping. Both PDFs remain
ignored build outputs. CI's `make check` compiles both, and the release workflow
attaches both when the presenter material is intended for publication.

## Citations

Write the full reference at the claim. The marker is a linked superscript;
references are numbered by first use and repeated URLs reuse their number,
including copies produced by Touying pauses.

```typ
#import "citations.typ": cite-source, reference-slides

#slide(title: [A claim])[
  The claim.#cite-source("https://example.org/report")[
    Author or organisation. _Report title_. Publication date. Relevant section.
  ]
]

// After the talk and any appendix:
#reference-slides()
```

Supply `key:` when different URLs identify the same work. The first occurrence
supplies the collected reference text and destination. Use `display: false` to
register a source without a marker. Put registrations outside `speaker-note`:
hidden notes are not reliably included in the audience document's metadata
query. Keep notes themselves as ordinary content; do not emit speaker-note
markers from headings or context-generated citation content.

Use the same source key and full reference when citing screenshots and their
underlying claims. Keep image credits readable and inside the image boundary.
Preserve evidence limits and incident outcomes in the notes/reference text.
References paginate automatically: 18pt text, 0.4em paragraph leading, bold
numbers in a 26pt column with an 8pt gutter, and 12pt between unbroken entries.
Check that long individual references fit a slide. Numbering comes from document
metadata rather than a counter, so duplicate overlays do not advance it.

## Principles

```typ
#import "principles.typ": principle

#slide(title: [Design principles])[
  #stack(
    dir: ttb,
    spacing: 0.7em,
    principle(1, [Constrain], [Limit access and authority.]),
    principle(2, [Observe], [Verify actual outcomes.],
      example: [Inspect the delivered test email.]),
  )
]
```

Each row pairs a bold 3em grey number (`luma(140)`) with a bold title and a
short body on the next line. The optional example is 0.85em in `luma(100)`.
Column spacing is 0.7em; use the containing stack or grid to space the rows.
Keep the helpers content-neutral so new decks can retain their own palette,
fonts and wording.

Build the audience and notes variants. Inspect a cited claim, a repeated source,
references spanning multiple pages, and a principle with an example. Confirm
links, numbering and readability in the rendered PDF.

## Grey and outlined blocks

```typ
#import "blocks.typ": gblock, lblock

#gblock[Grey background, inherited alignment.]
#gblock(center: true)[Horizontally centered content.]
#lblock[White background with a light grey outline.]
#lblock(center: true, height: 4em, fill: luma(250))[Centered content.]
```

Both helpers default to `width: 100%` and `center: false`. Both accept `inset`
and `outset`; `lblock` also accepts `height` and `fill`. Centering is horizontal
and scoped to the block body, so surrounding content keeps its alignment.
The saved alignment constants avoid shadowing Typst's `center` alignment with
the boolean parameter. With `center: false`, content inherits its caller's
alignment. Keep the original grey fills, light border and 0.4em corner radius
unless adapting the deck's palette.
