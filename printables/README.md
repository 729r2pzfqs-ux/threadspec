# ThreadSpec.org printables

Print-ready PDFs built from the same data as the website (`build/threads.py`, `build/tables.py`,
`build/drills.py`), so the charts never disagree with the pages.

| Output | Size | Contents |
|---|---|---|
| `output/tap-drill-wall-chart.pdf` | 24 × 36 in poster | UNC, UNF, metric coarse and fine tap drills with % thread, clearance holes, NPT and BSP drills, drill decimal equivalents |
| `output/thread-identification-guide.pdf` | 8 pages, 5.5 × 8.5 in | Measuring, ID flowchart, metric vs inch, size tables, look-alike pairs, NPT vs BSP |
| `output/metric-imperial-thread-card.pdf` | 4 × 6 in, 2 sides | Closest equivalent and clean re-tap size, metric to inch and inch to metric |

## Build

```bash
python3 -m venv printables/.venv
printables/.venv/bin/pip install -r printables/requirements.txt
printables/.venv/bin/python printables/build_printables.py
```

WeasyPrint needs Pango (`brew install pango` on macOS).

## Layout

- `templates/` Jinja2 templates; `_parts.html` holds the logo and QR block, `_flow.html` the flowchart
- `styles/` print CSS with `@page` rules; `base.css` is shared, `diagrams.css` styles the site's SVG diagrams
- `fonts/` Inter (Latin subset, OFL) for text and JetBrains Mono NL 2.304 (OFL, `OFL-JetBrainsMono.txt`)
  for numbers, in weights 400 to 700. NL is the build without code ligatures. The build stops if a
  JetBrains Mono file is missing, so no system font ends up in the PDFs.

## Print notes

- All content is vector (text, tables, diagrams, QR codes); `dpi=300` caps any raster content.
- Each PDF carries an sRGB output intent.
- The card is duplex: flip on the long edge. The booklet prints two-up on letter paper and folds.
- QR codes point to `/tap-drill-chart/`, `/thread-identifier/` and `/npt-vs-bsp/`.
