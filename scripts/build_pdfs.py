#!/usr/bin/env python3
"""
Render print-ready PDFs into files/ from _data/*.yml via Playwright Chromium:
  - files/Seungchan_Kim_CV.pdf
  - files/Seungchan_Kim_Resume.pdf (verified <= 2 pages)
  - files/Seungchan_Kim_NIH_Biosketch_Draft.pdf
"""

from __future__ import annotations

import datetime as dt
import html
import re
import sys
from pathlib import Path
from typing import Any

import yaml
from jinja2 import Environment, FileSystemLoader
from playwright.sync_api import sync_playwright

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "_data"
FILES_DIR = REPO_ROOT / "files"
TEMPLATES_DIR = Path(__file__).resolve().parent / "templates"


def highlight_self_author(authors: str) -> str:
    if not authors:
        return ""
    escaped = html.escape(authors)
    # Bold Kim S, Kim, S., Seungchan Kim, S. Kim
    patterns = [
        r"\bSeungchan Kim\b",
        r"\bKim,\s*Seungchan\b",
        r"\bKim,\s*S\.?",
        r"\bKim S\b",
        r"\bS\.?\s*Kim\b",
    ]
    combined = re.compile("|".join(patterns))
    return combined.sub(lambda m: f"<strong>{m.group(0)}</strong>", escaped)


def count_pdf_pages(pdf_path: Path) -> int:
    data = pdf_path.read_bytes()
    # Count leaf /Type /Page objects (exclude /Type /Pages)
    matches = re.findall(rb"/Type\s*/Page\b(?!s)", data)
    return len(matches)


def main() -> int:
    FILES_DIR.mkdir(parents=True, exist_ok=True)
    profile = yaml.safe_load((DATA_DIR / "profile.yml").read_text(encoding="utf-8"))
    cv = yaml.safe_load((DATA_DIR / "cv.yml").read_text(encoding="utf-8"))
    grants = yaml.safe_load((DATA_DIR / "grants.yml").read_text(encoding="utf-8"))
    pubs = yaml.safe_load((DATA_DIR / "publications.yml").read_text(encoding="utf-8"))
    sync_report = yaml.safe_load((DATA_DIR / "sync_report.yml").read_text(encoding="utf-8"))

    for p in pubs:
        p["authors_html"] = highlight_self_author(p.get("authors", ""))

    ongoing_grants = [g for g in grants if g.get("status") == "ongoing"]
    completed_grants = [g for g in grants if g.get("status") != "ongoing"]

    journals = [p for p in pubs if p.get("category") == "journal"]
    conferences = [p for p in pubs if p.get("category") == "conference"]
    patents = [p for p in pubs if p.get("category") == "patent"]
    books = [p for p in pubs if p.get("category") == "book"]
    preprints = [p for p in pubs if p.get("category") == "preprint"]

    env = Environment(loader=FileSystemLoader(str(TEMPLATES_DIR)), autoescape=True)
    ctx: dict[str, Any] = {
        "profile": profile,
        "cv": cv,
        "ongoing_grants": ongoing_grants,
        "completed_grants": completed_grants,
        "journals": journals,
        "conferences": conferences,
        "patents": patents,
        "books": books,
        "preprints": preprints,
        "counts": sync_report.get("counts", {}),
        "generated_date": sync_report.get("last_updated") or dt.date.today().isoformat(),
    }

    jobs = [
        (
            "cv_pdf.html",
            FILES_DIR / "Seungchan_Kim_CV.pdf",
            f"{profile['name']} — Curriculum Vitae",
        ),
        (
            "resume_pdf.html",
            FILES_DIR / "Seungchan_Kim_Resume.pdf",
            f"{profile['name']} — Executive Resume",
        ),
        (
            "biosketch_draft_pdf.html",
            FILES_DIR / "Seungchan_Kim_NIH_Biosketch_Draft.pdf",
            "Auto-generated companion draft from dolchan.github.io (align with ScienCV Common Forms)",
        ),
    ]

    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page()
        for tpl_name, out_pdf, footer_label in jobs:
            rendered_html = env.get_template(tpl_name).render(**ctx)
            page.set_content(rendered_html, wait_until="load")
            footer_tpl = (
                "<div style='width:100%;font-family:-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,sans-serif;"
                "font-size:7.5pt;color:#64748b;padding:0 0.55in;display:flex;justify-content:space-between;'>"
                f"<span>{html.escape(footer_label)}</span>"
                "<span>Page <span class='pageNumber'></span> of <span class='totalPages'></span></span>"
                "</div>"
            )
            page.pdf(
                path=str(out_pdf),
                format="Letter",
                print_background=True,
                display_header_footer=True,
                header_template="<div></div>",
                footer_template=footer_tpl,
            )
            pages = count_pdf_pages(out_pdf)
            size_kb = out_pdf.stat().st_size / 1024
            print(f"Built {out_pdf.name}: {pages} page(s), {size_kb:.1f} KB")
            if tpl_name == "resume_pdf.html" and pages > 2:
                print(
                    f"ERROR: {out_pdf.name} overflowed to {pages} pages (must be <= 2).",
                    file=sys.stderr,
                )
                browser.close()
                return 2
        browser.close()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
