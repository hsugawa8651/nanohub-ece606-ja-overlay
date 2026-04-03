# ECE606 Slide Terminology Overlay — Workflow

This document describes how to add terminology overlays to the
Purdue ECE606 (Solid State Devices, Klimeck, Fall 2020) English lecture slides.
While the current overlay is in Japanese, the workflow is language-agnostic:
create a `<lang>-glossary.csv` and run the same script.

## Overview

```
[1] Download PDFs (nanohub.org)
        │
        ▼
[2] Extract terms (read PDF → add to <lang>-glossary.csv)
        │
        ▼
[3] Run overlay (overlay_terms_v3.py)
        │
        ▼
[4] Review & refine (check output PDF → adjust glossary → re-run)
```

## File Structure

```
.
├── src/                        # English source PDFs (not distributed)
│   └── ECE606-S*.pdf
├── ja-overlay/                 # Overlaid PDFs (output)
│   └── *-overlay.pdf
├── ja-glossary.csv             # English–Japanese glossary
├── overlay_terms_v3.py         # Overlay script (v3: license headers)
├── NotoSansJP-Medium.ttf       # Japanese font (embedded in PDFs)
├── download-list-all.csv       # PDF URLs, filenames, download status
├── WORKFLOW.md                 # This file
├── LICENSE                     # CC BY-NC-SA 4.0
└── README.md
```

---

## [1] Downloading PDFs

### Source

All 115 PDF files (Sections S01–S32) are available from:
<https://nanohub.org/courses/ECE606/2020x/outline>

### download-list-all.csv format

```csv
url,filename,status
https://nanohub.org/courses/ECE606/2020x/asset/33930,ECE606-S01.1-Klimeck-F20-v8.pdf,downloaded
```

- `status`: `pending` → `downloaded` (or `existing` if already present)

### Download command

```bash
# Single file
curl -L -o ECE606-S01.1-Klimeck-F20-v8.pdf \
  https://nanohub.org/courses/ECE606/2020x/asset/33930

# Batch download (all pending entries)
while IFS=, read -r url filename status; do
  [ "$status" = "pending" ] && curl -L -o "src/$filename" "$url" && echo "OK: $filename"
done < <(tail -n +2 download-list-all.csv)
```

---

## [2] Glossary

### Format

```csv
english,japanese,corrected
carrier concentration,キャリア密度
Brillouin zone,ブリルアン帯（ゾーン）
Orthorobmic,斜方,orthorhombic
```

| Column | Description |
|--------|-------------|
| `english` | English term (matching the PDF text) |
| `japanese` | Target-language translation (empty = exclusion marker) |
| `corrected` | Correct spelling for typos in slides (optional) |

### Rules

1. **Longer phrases take priority**: The script sorts by length (longest first), so registration order does not matter.
2. **Case-insensitive matching**: `search_for()` is case-insensitive. Do not register both upper- and lower-case variants.
3. **Exclusion entries**: Leave the translation column empty to mark a position as "used", preventing shorter terms from false-matching at that location.
   ```csv
   Brillouin zone viewer,
   reciprocal lattice recipe,
   ```
4. **Corrected column**: When a slide contains a typo (e.g., `Orthorobmic` → `orthorhombic`), record the correct spelling in the third column. This does not affect overlay rendering but serves as documentation.
5. **Sorting**: Maintain alphabetical order (`env LC_ALL=C sort`).

### Sorting command

```bash
head -1 ja-glossary.csv > /tmp/glossary-header.csv
tail -n +2 ja-glossary.csv | env LC_ALL=C sort -t, -k1,1 -f > /tmp/glossary-body.csv
cat /tmp/glossary-header.csv /tmp/glossary-body.csv > ja-glossary.csv
```

### Adding a new language

To create an overlay in another language (e.g., Korean):

1. Copy `ja-glossary.csv` to `ko-glossary.csv`
2. Replace the Japanese translations with Korean
3. Provide a suitable font file (e.g., `NotoSansKR-Medium.ttf`)
4. Run the overlay script with `--font NotoSansKR-Medium.ttf` and the new glossary

---

## [3] Running the Overlay

See the script docstring for full usage. Basic examples:

### Single file

```bash
python3 overlay_terms_v3.py ECE606-S04.1-Klimeck-F20-v6.pdf ja-glossary.csv \
  --download-csv download-list-all.csv
```

The script resolves bare filenames to `src/` automatically.
Output goes to `ja-overlay/<basename>-overlay.pdf`.

### Batch processing

```bash
for pdf in src/ECE606-S*.pdf; do
  python3 overlay_terms_v3.py "$pdf" ja-glossary.csv \
    --download-csv download-list-all.csv
done
```

To skip already-generated files:

```bash
for pdf in src/ECE606-S*.pdf; do
  base=$(basename "${pdf%.pdf}")
  [ -f "ja-overlay/${base}-overlay.pdf" ] && continue
  python3 overlay_terms_v3.py "$pdf" ja-glossary.csv \
    --download-csv download-list-all.csv
done
```

### Page range

```bash
python3 overlay_terms_v3.py ECE606-S04.1-Klimeck-F20-v6.pdf ja-glossary.csv --pages 1-4
```

---

## [4] Review & Refinement

1. Open the output PDF and visually check the overlaid terms.
2. If issues are found, edit the glossary:
   - False match → add an exclusion entry
   - Wrong translation → fix the `japanese` column
   - Missing term → add a new entry
3. Re-run the overlay for the affected file(s).

---

## How the Overlay Works

The script (`overlay_terms_v3.py`) uses PyMuPDF (fitz) to:

1. Search for each glossary term on each page using `page.search_for()` (case-insensitive)
2. Process terms longest-first to prevent partial matches
3. Skip white text (RGB > 240) and footer regions (bottom 10% containing "Klimeck" or "nanoHUB")
4. Draw an cyan underline beneath the English term
5. Render the translation directly below in cyan, center-aligned
6. Insert a license header at the top-left of every page

### License header (inserted automatically)

```
ECE606, Solid State Devices I - Original: G. Klimeck, Purdue Univ. / nanoHUB.org
Source: <asset URL>
License: CC BY-NC-SA 4.0 (https://creativecommons.org/licenses/by-nc-sa/4.0/)
Modification: Japanese terminology overlay added. (2026)
by Hiroharu Sugawara <hsuagwa@tmu.ac.jp>, Tokyo Metropolitan University
Third-party images retain their original licenses as cited in slides.
```

---

## License

### Original materials

| Item | Value |
|------|-------|
| Course | ECE 606: Solid State Devices I |
| Author | Gerhard Klimeck, Purdue University |
| Platform | nanoHUB.org (Network for Computational Nanotechnology) |
| Course URL | <https://nanohub.org/courses/ECE606> |
| License | CC BY-NC-SA 4.0 |

The course materials are also available on edX and YouTube, indicating
the author's intent to share them broadly for educational use.

### This project (terminology overlay)

- Non-commercial, educational derivative work
- Licensed under CC BY-NC-SA 4.0 (ShareAlike)
- Third-party images within slides retain their original licenses as cited

---

## Notes

- S29.3 has two versions (asset/34138 and asset/34142 with the same filename) — the duplicate is saved as `-alt.pdf`.
- S30.1 does not exist in the download list (only S30.2–S30.4).
- Total: 115 source PDFs across Sections S01–S32.
