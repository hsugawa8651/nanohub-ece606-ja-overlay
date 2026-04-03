#!/usr/bin/env python3
# SPDX-License-Identifier: CC-BY-NC-SA-4.0
# Copyright (c) 2026 Hiroharu Sugawara <hsugawa@tmu.ac.jp>
"""
PDF terminology overlay tool v3

Detects English technical terms in PDF slides and overlays
target-language translations directly below each term.
Inserts CC BY-NC-SA 4.0 license/attribution header on every page.

Usage:
    python overlay_terms_v3.py ECE606-S01.1-Klimeck-F20-v8.pdf ja-glossary.csv
    -> reads src/ECE606-S01.1-Klimeck-F20-v8.pdf, outputs to ja-overlay/

    python overlay_terms_v3.py src/ECE606-S01.1-Klimeck-F20-v8.pdf ja-glossary.csv
    -> same (full path also accepted)
"""

import argparse
import csv
import os
import sys

import fitz  # PyMuPDF


# --- Default directories ---
DEFAULT_SRC_DIR = "src"
DEFAULT_OUT_DIR = "ja-overlay"

# --- Font (TrueType, embedded as CIDFontType2) ---
# Noto Sans JP Medium TTF: renders correctly in pdf.js (VS Code) as well
DEFAULT_FONT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "NotoSansJP-Medium.ttf")

# --- License information ---
LICENSE_TEXT = "Original: G. Klimeck, Purdue Univ. / nanoHUB.org"
LICENSE_URL = "https://creativecommons.org/licenses/by-nc-sa/4.0/"


def lookup_source_url(download_csv, pdf_filename):
    """Look up the source URL for a PDF filename from download-list-all.csv."""
    basename = os.path.basename(pdf_filename)
    with open(download_csv, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["filename"].strip() == basename:
                return row["url"].strip()
    return None


def insert_license_header(page, source_url=None):
    """Insert license/attribution text at the top-left of the page."""
    fontsize = 7
    y_top = 3 - fontsize * 1.0  # shift up by 1 character height
    x_left = 20
    line_height = fontsize + 3
    color = (1, 1, 0)  # yellow

    lines = [f"ECE606, Solid State Devices I - {LICENSE_TEXT}"]
    if source_url:
        lines.append(f"Source: {source_url}")
    lines.append(f"License: CC BY-NC-SA 4.0 ({LICENSE_URL})")
    lines.append("Modification: Japanese terminology overlay added. (2026)")
    lines.append("by Hiroharu Sugawara <hsugawa@tmu.ac.jp>, Tokyo Metropolitan University")
    lines.append("Third-party images retain their original licenses as cited in slides.")

    for i, line in enumerate(lines):
        page.insert_text(
            (x_left, y_top + (i + 1) * line_height),
            line,
            fontsize=fontsize,
            color=color,
            overlay=True,
        )


def insert_license_footer(page, font_path):
    """Insert license details at the bottom of the last page."""
    page_width = page.rect.width
    page_height = page.rect.height
    fontsize = 7
    margin = 20
    line_height = fontsize + 3

    lines = [
        LICENSE_TEXT,
        f"License: {LICENSE_URL}",
        "Japanese terminology overlay added for educational use.",
    ]

    # Place above the existing footer area
    y_start = page_height - margin - len(lines) * line_height - 30

    for i, line in enumerate(lines):
        page.insert_text(
            (margin, y_start + i * line_height),
            line,
            fontsize=fontsize,
            color=(0.4, 0.4, 0.4),
            overlay=True,
        )


def load_glossary(csv_path):
    """Load glossary from CSV. Returns entries sorted by phrase length (longest first)."""
    entries = []
    with open(csv_path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            en = row["english"].strip()
            ja = row["japanese"].strip() or None  # empty string -> None (exclusion marker)
            corrected = (row.get("corrected") or "").strip() or None
            if en:
                # For typos: display "correct spelling, translation"
                if corrected and ja:
                    ja = f"{corrected}, {ja}"
                entries.append((en, ja))
    # Sort longest first to prevent partial matches
    entries.sort(key=lambda x: len(x[0]), reverse=True)
    return entries


def parse_page_range(page_range_str, total_pages):
    """Parse a page range string. Examples: "1-4", "1,3,5", "all"."""
    if page_range_str.lower() == "all":
        return list(range(total_pages))

    pages = set()
    for part in page_range_str.split(","):
        part = part.strip()
        if "-" in part:
            start, end = part.split("-", 1)
            start = max(1, int(start))
            end = min(total_pages, int(end))
            pages.update(range(start - 1, end))  # 0-indexed
        else:
            p = int(part) - 1  # 0-indexed
            if 0 <= p < total_pages:
                pages.add(p)
    return sorted(pages)


def annotate_page(page, glossary, font_path):
    """
    Search for glossary terms on a page and add translated annotations.

    Processing flow:
    1. Search for each English term using page.search_for() (case-insensitive)
    2. Record positions of longer phrases first to prevent shorter-phrase false matches
    3. Draw the translation below the English text, center-aligned
    """
    annotated_rects = []
    count = 0

    # Build white-text region list (skip white text on dark backgrounds)
    white_rects = []
    text_dict = page.get_text("dict")
    for block in text_dict["blocks"]:
        if block["type"] != 0:  # text blocks only
            continue
        for line in block["lines"]:
            for span in line["spans"]:
                color = span["color"]
                # Skip white (0xFFFFFF) or very bright colors
                r_val = (color >> 16) & 0xFF
                g_val = (color >> 8) & 0xFF
                b_val = color & 0xFF
                if r_val > 240 and g_val > 240 and b_val > 240:
                    white_rects.append(fitz.Rect(span["bbox"]))

    # Detect nanoHUB footer: if "Klimeck" appears in the bottom 10%
    page_height = page.rect.height
    footer_y = None
    bottom_region = page_height * 0.90
    for marker in ["Klimeck", "nanoHUB"]:
        for r in page.search_for(marker):
            if r.y0 >= bottom_region:
                footer_y = bottom_region
                break
        if footer_y:
            break

    for en_term, ja_term in glossary:
        rects = page.search_for(en_term)

        # Exclude matches in the footer region
        if footer_y:
            rects = [r for r in rects if r.y0 < footer_y]

        if ja_term is None:
            # Exclusion entry: record position only, skip annotation
            for rect in rects:
                annotated_rects.append(rect)
            continue

        # Exclude matches overlapping white text
        rects = [r for r in rects
                 if not any(r.intersects(wr) for wr in white_rects)]

        # Exclude matches overlapping already-annotated regions
        found = [r for r in rects
                 if not any(r.intersects(ar) for ar in annotated_rects)]
        if not found:
            continue

        for rect in found:
            annotated_rects.append(rect)

            # Draw cyan underline beneath the English term
            shape = page.new_shape()
            baseline_y = rect.y1 - rect.height * 0.18
            shape.draw_line((rect.x0, baseline_y), (rect.x1, baseline_y))
            shape.finish(color=(0, 0.8, 0.8), width=0.5)
            shape.commit(overlay=True)

            # Font size: 40% of English text height (minimum 8pt)
            fontsize = max(rect.height * 0.40, 8)
            ja_height = fontsize * 2.0 + 4

            # Position slightly overlapping the English text
            y_offset = fontsize * 0.3
            # Estimate required width (CJK characters are ~1.5x wider)
            est_width = sum(fontsize * (1.2 if ord(c) > 0x2E80 else 0.6) for c in ja_term)
            box_width = max(rect.width, est_width)
            ja_rect = fitz.Rect(
                rect.x0,
                rect.y1 - y_offset,
                rect.x0 + box_width,
                rect.y1 - y_offset + ja_height,
            )

            # Draw translated text
            page.insert_textbox(
                ja_rect,
                ja_term,
                fontname="NotoSansJP",
                fontfile=font_path,
                fontsize=fontsize,
                color=(0, 0.8, 0.8),
                align=fitz.TEXT_ALIGN_CENTER,
            )
            count += 1

    return count


def main():
    parser = argparse.ArgumentParser(
        description="Overlay translated terminology on PDF slides (v3: with license headers)")
    parser.add_argument("input_pdf", help="Input PDF filename (bare name resolves to src/)")
    parser.add_argument("glossary_csv", help="Glossary CSV file")
    parser.add_argument("-o", "--output", help="Output PDF file (default: ja-overlay/<name>-overlay.pdf)")
    parser.add_argument("--src-dir", default=DEFAULT_SRC_DIR, help="Source PDF directory")
    parser.add_argument("--out-dir", default=DEFAULT_OUT_DIR, help="Output directory")
    parser.add_argument("--pages", default="all", help="Page range (e.g., 1-4, 1,3,5, all)")
    parser.add_argument("--font", default=DEFAULT_FONT_PATH, help="Font file path")
    parser.add_argument("--download-csv", default=None,
                        help="download-list-all.csv path (for source URL insertion)")
    args = parser.parse_args()

    # Resolve input file path: prepend src/ if bare filename
    input_pdf = args.input_pdf
    if not os.path.exists(input_pdf):
        candidate = os.path.join(args.src_dir, os.path.basename(input_pdf))
        if os.path.exists(candidate):
            input_pdf = candidate
        else:
            print(f"Error: {input_pdf} not found", file=sys.stderr)
            sys.exit(1)

    # Output filename: ja-overlay/<basename>-overlay.pdf
    if args.output:
        output_pdf = args.output
    else:
        os.makedirs(args.out_dir, exist_ok=True)
        basename = os.path.basename(input_pdf).rsplit(".", 1)[0]
        output_pdf = os.path.join(args.out_dir, f"{basename}-overlay.pdf")

    # Load glossary
    glossary = load_glossary(args.glossary_csv)
    print(f"Glossary: {len(glossary)} entries loaded")

    # Look up source URL
    source_url = None
    if args.download_csv:
        source_url = lookup_source_url(args.download_csv, input_pdf)
        if source_url:
            print(f"Source: {source_url}")
        else:
            print(f"Warning: URL not found for {input_pdf}")

    # Process PDF
    doc = fitz.open(input_pdf)
    pages = parse_page_range(args.pages, len(doc))
    print(f"Pages: {len(pages)} ({args.pages})")

    total = 0
    for i in pages:
        page = doc[i]
        # Annotate terms first (before inserting header, to avoid false matches)
        n = annotate_page(page, glossary, args.font)
        # Then insert license header
        insert_license_header(page, source_url)
        if n > 0:
            print(f"  Page {i+1}: {n} annotations")
        total += n

    doc.subset_fonts()
    doc.save(output_pdf, garbage=4, deflate=True)
    doc.close()
    print(f"\nTotal: {total} annotations added")
    print(f"Saved: {output_pdf}")


if __name__ == "__main__":
    main()
