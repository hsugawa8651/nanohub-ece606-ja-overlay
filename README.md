# nanohub-ece606-ja-overlay

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.19399274.svg)](https://doi.org/10.5281/zenodo.19399274)

Japanese terminology overlay for the Purdue ECE606 "Solid State Devices" lecture slides by Prof. Gerhard Klimeck.

## What is this?

This repository provides **annotated PDF versions** of the
[ECE 606: Solid State Devices I](https://nanohub.org/courses/ECE606)
lecture slides (Fall 2020, Purdue University).
Each English technical term is underlined in cyan, with its Japanese translation
displayed directly below in cyan. Cyan was chosen for consistent visibility
on both light and dark slide backgrounds.

The overlay is generated automatically from a glossary CSV using a Python script
(PyMuPDF). The same workflow can be adapted for other languages — see
[WORKFLOW.md](WORKFLOW.md) for details.

## Contents

| Path | Description |
|------|-------------|
| `ja-overlay/` | 115 annotated PDF files (Sections S01–S32) |
| `ja-glossary.csv` | English–Japanese glossary (~380 terms; subject to additions and corrections) |
| `overlay_terms_v3.py` | Overlay generation script (Python 3 + PyMuPDF) |
| `WORKFLOW.md` | Full workflow documentation |

## Quick Start

The `ja-overlay/` directory contains pre-built PDFs ready for use.
No software installation is required to view them.

To regenerate or customize the overlays:

```bash
pip install PyMuPDF
# Place source PDFs in src/ (download from nanohub.org)
python3 overlay_terms_v3.py ECE606-S04.1-Klimeck-F20-v6.pdf ja-glossary.csv
```

## Overlay Format

- Each matched English term (e.g., "Quantum Mechanics" in "Elements of Quantum Mechanics") is **underlined in cyan**
- The Japanese translation is displayed **directly below in cyan**
- A **license/attribution header** is inserted at the top-left corner of every page

## Original Course Materials

| Item | Value |
|------|-------|
| Course | ECE 606: Solid State Devices I |
| Instructor | Gerhard Klimeck, Purdue University |
| Semester | Fall 2020 |
| Platform | [nanoHUB.org](https://nanohub.org/courses/ECE606) |
| Also available on | [edX](https://www.edx.org/), [YouTube](https://www.youtube.com/) |

## License

The original lecture slides are licensed under
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)
by Gerhard Klimeck, Purdue University / nanoHUB.org.

This derivative work (Japanese terminology overlay) is also licensed under
**CC BY-NC-SA 4.0**.

- Non-commercial, educational use only
- Third-party images within slides retain their original licenses as cited

## Contributing

Contributions are welcome — glossary improvements (corrections, missing terms,
better translations), script enhancements, or any other suggestions.
Please open an issue on GitHub or contact the author by email.

## Author

Copyright (c) 2026 Hiroharu Sugawara \<hsugawa@tmu.ac.jp\>, Tokyo Metropolitan University
