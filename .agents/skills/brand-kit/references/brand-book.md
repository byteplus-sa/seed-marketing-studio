# Brand book export

**Deliver a portable guide, editable source and a matching widescreen PDF.**
Generate all three from one validated kit. Keep example artwork, writing,
measurements and approval records out of new kits.

## Choose a reference

| Need | Example |
| --- | --- |
| Inspect a finished brand book | BytePlus internal sample · [HTML](../assets/example/byteplus/BytePlus-Brand-Book.html) · [PDF](../assets/example/byteplus/BytePlus-Brand-Book.pdf) · [page map and sources](../assets/example/byteplus/README.md) |
| Reproduce the standard layouts | VYLO fictional example · [kit](../assets/example/vylo/brand.json) · [notes](../assets/example/vylo/notes.json) |

The first example has custom layouts. Study how the diagram on page 4 shows
where to measure spacing, how page 7 separates two types of partnerships,
and how page 12 pairs a safe-area diagram with a finished vertical design.
For a different brand, use only its own source material. Preserve the original
unit and axis. A minimum width in millimeters does not establish a minimum
height in pixels. Carry such rules in a verified illustration with a caption.

## Make the guide

1. **Check the source.** Follow [the kit workflow](../SKILL.md) and reuse the
   campaign pin when present. Gather at least the brand name, one usable logo
   and one palette color. Obtain the original vector artwork, font terms, logo
   variants and any usage guide available. Never infer permission from a file.
2. **Prepare the pages.** Compare the supplied artwork with its usage rules.
   Write a short book notes file from verified material when there is enough
   for an illustrated guide. Keep source records and approval evidence separate.
   A brand book request includes this preparation. A data-only export can omit
   notes. Leave unsupported sections out and report missing inputs in the handoff.
3. **Export from the repository root.** Use a new directory for each revision.
   For example, substitute the kit and output paths below.

   ```bash
   uv run --locked python .agents/skills/brand-kit/scripts/brand_book.py \
     library/brands/acme-home/brand.json \
     --notes library/brands/acme-home/notes.json \
     --out exports/acme-home-v1
   ```

   Pass `--expect <campaign-kit-sha256>` for a campaign. An approved kit is
   required by default. For internal draft review, pass `--allow-draft` and
   keep the visible **DRAFT** labels. Export never approves a kit or changes a pin.
4. **Inspect every page** as described below. Deliver `brand-book.html` for
   offline viewing and `brand-book.pdf` for fixed pages. The portable HTML
   includes the CSS, artwork and any embedded fonts and license notices.
   Keep `index.html`, `book.css` and `assets/` together as editable source.
   Send those three in a ZIP if needed. Keep kit records and working notes
   private. Regenerate all outputs together after revising the kit or templates.

### Reproduce the example

Run this from the repository root with a fresh output path.

```bash
uv run --locked python .agents/skills/brand-kit/scripts/brand_book.py \
  .agents/skills/brand-kit/assets/example/vylo/brand.json \
  --notes .agents/skills/brand-kit/assets/example/vylo/notes.json \
  --include-fonts --allow-draft --out exports/vylo-review
```

PDF export uses a local Chrome, Chromium or Edge executable with an isolated
profile. Pass `--browser /path/to/executable` if necessary. Use `--html-only`
for both HTML formats without printing. It skips browser and PDF checks.
If PDF output is still needed, report that gap and resolve it before delivery.

## Page design

**Give each spread one job.** Use edge-to-edge color, oversized typography
and unmodified marks. Alternate artwork with compact spec tables, then show the
rules in use. The complete example has **14 landscape pages**. Use the same
sequence for other brands, allowing sections to drop out or expand with the data.

| Example pages | Purpose | Material to prepare |
| --- | --- | --- |
| 1–2 | Cover and linked contents | Separate symbol and name when both work on a shared background, or the supplied primary signature. Short principles and introduction. |
| 3–4 | Logo and variants | Large primary artwork, component labels and a tiled comparison of the available files. |
| 5–7 | Icon construction, proportional grid and wordmark | Authentic outlines, anchors or construction studies. Show dimensions in artwork units. Keep measured bounds distinct from design rules. |
| 8 | Lockups | Show the primary and up to two additional arrangements at their original aspect ratios. Describe where each belongs. |
| 9 | Color | Full-height swatches, names, roles, HEX, RGB and calculated contrast against black or white. |
| 10 | Typography | Set real words, mixed-case glyphs and body copy. Identify the font families and weights in the adjacent panel. |
| 11–13 | Usage | Illustrate documented clear space and minimum heights, permitted background combinations and explicitly prohibited treatments. |
| 14 | Close | Repeat a single mark with a short sign-off. |

The [HTML shell](../assets/brand-book/book.html), [page fragments](../assets/brand-book/pages.html)
and [stylesheet](../assets/brand-book/book.css) are the reusable templates.
The [exporter](../scripts/brand_book.py) fills escaped text, hash-checked local
assets, calculated dimensions and navigation. The screen layout scales with
width. Each printed page is **1920 × 1080 CSS px**, or **1440 × 810 PDF pt**.
Keep campaign-specific layout changes in an export copy. Recheck the PDF
after any edits to HTML or CSS.

## Book notes

Use a JSON object with `brand_id` and `kit_sha256` from
`brand_kit.py pin` (add `--allow-draft` for a draft). Recheck the notes and
drawings against the new kit whenever that digest changes. All other fields
are optional. Supply plain text. Use `\n` for deliberate line breaks.

| Field | Content |
| --- | --- |
| `edition`, `principles`, `intro`, `signoff` | Short edition label, two or three large lines, a short introduction and a one-line close. |
| `logos` | One object per kit logo, in the same order, with `label` and a one-line `usage`. Put the preferred variant first for each role. |
| `symbol`, `grid`, `letters` | Each accepts `description`, `facts` (a map of short label to text value) and optional `drawing`. Use `{"file":"assets/study.svg","sha256":"…"}` for a drawing. Paths resolve from the kit directory. |
| `lockups`, `type` | Each accepts `description` and `facts`. Keep each fact concise. |
| `sample`, `sentence` | Headline specimen and short body specimen. |
| `font_notices` | List of `file` and `sha256` objects for redistributable license notices in `assets/*.txt`. Included with `--include-fonts`. |
| `misuse` | List only documented restrictions selected from `stretch`, `compress`, `mirror`, `skew`, `fade`, `rotate`, `blur`, `shadow`. These effects appear only on the incorrect-use page. |
| `applications` | Optional list of illustrated pages after typography. Each requires a short `title` and `drawing` with a local `file` and `sha256`. Add a short `description` and `facts` as needed. |

**Application pages.** Choose a placement that needs an illustration, such as
an endorsement, label, light and dark comparison or vertical composition.
Use a complete, authorized image with its own intended background. Supply the
actual digest from the kit asset. This fragment illustrates the notes format.

```json
{
  "applications": [
    {
      "title": "Sleeve label",
      "description": "Align the woven label with the cuff seam.",
      "drawing": {"file": "assets/sleeve.png", "sha256": "<file SHA-256>"},
      "facts": {"Placement": "Outer cuff", "Artwork": "Woven mark"}
    }
  ]
}
```

The contents link points to the first application. Omit the section when
the brand supplies no suitable examples. For regular logo pages, the
`brand-color` restriction uses only primary, secondary and accent swatches.
If a mark is limited to photos, use a permitted solid-background variant for
the logo pages and supply the complete photograph as an application.

**Construction studies.** Use supplied diagrams or prepare separate SVG studies
from verifiable vector coordinates. Preserve the original mark. Overlay guides
for measured anchors, control points, baseline, cap height or angle where
applicable. Without studies, the exporter can show SVG viewBox dimensions.
These measure the artboard, which may include padding. Never derive a minimum
size or clear-space rule from that padding. Confirm that a supplied
`clear_space_ratio` is expressed relative to the logo height before depicting it.

**Files and rights.** Use static SVG with presentation attributes or PNG, JPEG
or WebP. Avoid scripts, style blocks, external resources and embedded images in
SVG. Request an authorized compatible export for unsupported artwork. Use
`--include-fonts` only with verified embedding and redistribution rights.
It includes local headline and body fonts in the CSS. Supply the required
license notices. Without those font files, the specimen identifies the system
substitution. Confirm any substitution before an approved handoff.

## Review and recovery

- Open `brand-book.html` by itself, away from the source folder. Test contents
  links and return links in HTML and PDF. Compare each rendered
  PDF page to the kit and source artwork. Inspect curves, proportions, logo
  polarity, caption fit, page numbering, margins, contrast and type at slide
  size. Check each background against the actual restrictions. A light/dark
  category alone cannot establish that a particular mark is legible.
- Check the page count and size with `pdfinfo` when available. Rasterize the
  PDF for inspection, for example with `pdftoppm -scale-to 1440 -png`. Compare
  printed diagrams and fonts to the editable version.
- On a layout error, inspect the named page with `--html-only`, shorten the
  relevant text or adjust the layout, then export again to a fresh directory.
  Preserve approved wording and supplied artwork. Report any unresolved page,
  browser or font issue. Never present an unchecked PDF as reviewed.
