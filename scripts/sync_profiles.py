#!/usr/bin/env python3
"""
Consolidate Seungchan Kim's bibliography and profile metrics across:
  - MyNCBI Public Bibliography (REST/HTML scraping)
  - ORCID Public Record API v3.0
  - Local CV Seed (_data/cv_works_seed.yml)
  - Google Scholar (optional --scholar; cached in _data/scholar_cache.yml)

Outputs:
  - _data/publications.yml
  - _data/sync_report.yml
  - _data/scholar_cache.yml (when --scholar succeeds)
  - _data/profile.yml (metrics updated when --scholar succeeds)
  - files/publications.bib & files/publications.ris
  - files/orcid_backfill.bib & files/orcid_backfill.ris
  - files/patents.ris
"""

from __future__ import annotations

import argparse
import datetime as dt
import difflib
import hashlib
import html as html_lib
import re
import sys
import time
import unicodedata
from pathlib import Path
from typing import Any

import requests
import yaml
from bs4 import BeautifulSoup

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "_data"
FILES_DIR = REPO_ROOT / "files"

ORCID_ID = "0000-0003-4183-4338"
MYNCBI_BASE = "https://www.ncbi.nlm.nih.gov/myncbi/seungchan.kim.1/bibliography/public/"
SCHOLAR_ID = "QbMhThUAAAAJ"
SCHOLAR_BASE = f"https://scholar.google.com/citations?user={SCHOLAR_ID}&hl=en"

HEADERS_BROWSER = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}


def clean_ws(s: str | None) -> str:
    if not s:
        return ""
    s = html_lib.unescape(html_lib.unescape(s)).replace("\xa0", " ").replace("\u200b", "")
    s = re.sub(r"</?title>", "", s, flags=re.I)
    return re.sub(r"\s+", " ", s).strip()


def norm_doi(doi: str | None) -> str:
    if not doi:
        return ""
    d = clean_ws(doi).lower()
    d = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", d)
    d = re.sub(r"^doi:\s*", "", d)
    return d.rstrip(".")


def norm_patent(pat: str | None) -> str:
    if not pat:
        return ""
    return re.sub(r"[^A-Z0-9]", "", pat.upper())


def norm_title(title: str | None) -> str:
    if not title:
        return ""
    t = unicodedata.normalize("NFKD", html_lib.unescape(title)).encode("ascii", "ignore").decode("ascii")
    t = t.lower()
    t = re.sub(r"[^a-z0-9\s]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def infer_category(venue: str, raw_type: str = "", title: str = "") -> str:
    v = (venue or "").lower()
    t = (title or "").lower()
    rt = (raw_type or "").lower()
    if rt in {"patent"} or "patent" in v or "patent" in rt:
        return "patent"
    if rt in {"book", "book-chapter", "edited-book"}:
        return "book"
    if any(k in v for k in ["arxiv", "biorxiv", "medrxiv", "preprint"]):
        return "preprint"
    if rt in {"conference-paper", "conference-abstract"} or any(
        k in v
        for k in [
            "proceedings",
            "conference",
            "symposium",
            "workshop",
            "gensips",
            "ijcai",
            "icmla",
            "bibm",
            "recomb",
            "spie",
            "euromicro",
            "pac symp biocomput",
            "pacific symposium on biocomputing",
        ]
    ):
        # Pacific Symposium on Biocomputing is indexed in PubMed too; keep conference if explicitly seeded or conference-paper
        if "pac symp biocomput" in v and rt != "conference-paper":
            return "journal"
        return "conference"
    if "preprint" in t:
        return "preprint"
    return "journal"


def fetch_myncbi() -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    max_pages = 15
    discovered_max = 1
    page = 1
    while page <= max_pages and (page == 1 or page <= discovered_max):
        url = f"{MYNCBI_BASE}?page={page}"
        resp = requests.get(url, headers=HEADERS_BROWSER, timeout=25)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "lxml")

        for a in soup.select("a[href*='?page=']"):
            m = re.search(r"\?page=(\d+)", a.get("href", ""))
            if m:
                discovered_max = max(discovered_max, int(m.group(1)))

        docs = soup.select(".ncbi-docsum")
        if not docs:
            break

        for doc in docs:
            authors = clean_ws(doc.select_one(".authors").get_text(" ", strip=True) if doc.select_one(".authors") else "")
            authors = authors.rstrip(".")
            a_title = doc.select_one("a[href*='pubmed']") or doc.select_one("a")
            span_title = doc.select_one("span.title")
            if a_title and clean_ws(a_title.get_text()):
                title = clean_ws(a_title.get_text()).rstrip(".")
                pubmed_url = clean_ws(a_title.get("href", ""))
            elif span_title:
                title = clean_ws(span_title.get_text()).rstrip(".")
                pubmed_url = ""
            else:
                continue

            venue_el = (
                doc.select_one(".source")
                or doc.select_one(".journalname")
                or doc.select_one(".conferencetitle")
                or doc.select_one(".booktitle")
                or doc.select_one(".confloc")
            )
            venue = clean_ws(venue_el.get_text(" ", strip=True) if venue_el else "").lstrip("; ").rstrip(".")
            date_el = doc.select_one(".pubdate") or doc.select_one(".displaydate")
            date_txt = clean_ws(date_el.get_text(" ", strip=True) if date_el else "")
            yr_m = re.search(r"\b(?:c)?((?:19|20)\d{2})\b", date_txt or doc.get_text(" ", strip=True))
            year = int(yr_m.group(1)) if yr_m else None

            vol = clean_ws(doc.select_one(".volume").get_text(strip=True) if doc.select_one(".volume") else "")
            iss = clean_ws(doc.select_one(".issue").get_text(strip=True) if doc.select_one(".issue") else "")
            pages = clean_ws(doc.select_one(".pages").get_text(strip=True) if doc.select_one(".pages") else "")
            citation_tail = ""
            if vol or iss or pages:
                citation_tail = f"{vol}{iss}{pages}".strip()

            doi_raw = doc.select_one(".doi").get_text(" ", strip=True) if doc.select_one(".doi") else ""
            doi = norm_doi(doi_raw)

            pmid_raw = doc.select_one(".pmid").get_text(" ", strip=True) if doc.select_one(".pmid") else ""
            pmid_m = re.search(r"(\d+)", pmid_raw)
            pmid = pmid_m.group(1) if pmid_m else ""
            if not pmid and pubmed_url:
                m_url = re.search(r"/(\d+)/?$", pubmed_url)
                if m_url:
                    pmid = m_url.group(1)

            pmcid_raw = doc.select_one(".pmcid").get_text(" ", strip=True) if doc.select_one(".pmcid") else ""
            pmcid_m = re.search(r"(PMC\d+)", pmcid_raw)
            pmcid = pmcid_m.group(1) if pmcid_m else ""

            raw_type = "conference-paper" if doc.select_one(".conferencetitle") or doc.select_one(".confloc") else ""
            records.append(
                {
                    "title": title,
                    "authors": authors,
                    "year": year,
                    "pubdate": date_txt.rstrip("; "),
                    "venue": venue,
                    "volume_issue_pages": citation_tail,
                    "doi": doi,
                    "pmid": pmid,
                    "pmcid": pmcid,
                    "pubmed_url": pubmed_url,
                    "category": infer_category(venue, raw_type=raw_type, title=title),
                    "source": "myncbi",
                }
            )
        page += 1
        time.sleep(0.3)

    return records


def fetch_orcid() -> tuple[list[dict[str, Any]], dict[str, int]]:
    url = f"https://pub.orcid.org/v3.0/{ORCID_ID}/record"
    resp = requests.get(url, headers={"Accept": "application/json", **HEADERS_BROWSER}, timeout=25)
    resp.raise_for_status()
    data = resp.json()
    act = data.get("activities-summary", {})

    counts = {
        "orcid_educations": len(act.get("educations", {}).get("affiliation-group", [])),
        "orcid_employments": len(act.get("employments", {}).get("affiliation-group", [])),
        "orcid_fundings": len(act.get("fundings", {}).get("group", [])),
        "orcid_peer_reviews": len(act.get("peer-reviews", {}).get("group", [])),
    }

    records: list[dict[str, Any]] = []
    for grp in act.get("works", {}).get("group", []):
        summaries = grp.get("work-summary", [])
        if not summaries:
            continue
        # Prefer summary with highest display-index or first
        summaries_sorted = sorted(summaries, key=lambda s: int(s.get("display-index") or 0), reverse=True)
        ws = summaries_sorted[0]
        title = clean_ws(((ws.get("title") or {}).get("title") or {}).get("value"))
        if not title:
            continue
        venue = clean_ws((ws.get("journal-title") or {}).get("value"))
        pub_year_raw = ((ws.get("publication-date") or {}).get("year") or {}).get("value")
        year = int(pub_year_raw) if (pub_year_raw and str(pub_year_raw).isdigit()) else None
        raw_type = clean_ws(ws.get("type"))
        work_url = clean_ws((ws.get("url") or {}).get("value"))

        doi = ""
        pmid = ""
        pmcid = ""
        patent_number = ""
        ext_ids = (grp.get("external-ids") or {}).get("external-id", []) or (ws.get("external-ids") or {}).get("external-id", [])
        for eid in ext_ids:
            etype = (eid.get("external-id-type") or "").lower()
            eval_ = clean_ws(eid.get("external-id-value"))
            if etype == "doi" and not doi:
                doi = norm_doi(eval_)
            elif etype == "pmid" and not pmid:
                m_p = re.search(r"(\d+)", eval_)
                if m_p:
                    pmid = m_p.group(1)
            elif etype == "pmc" and not pmcid:
                pmcid = eval_.upper() if eval_.upper().startswith("PMC") else f"PMC{eval_}"
            elif etype == "pat" and not patent_number:
                patent_number = eval_

        records.append(
            {
                "title": title.rstrip("."),
                "authors": "",
                "year": year,
                "venue": venue,
                "doi": doi,
                "pmid": pmid,
                "pmcid": pmcid,
                "patent_number": patent_number,
                "orcid_url": work_url,
                "orcid_put_code": ws.get("put-code"),
                "category": infer_category(venue, raw_type=raw_type, title=title),
                "source": "orcid",
            }
        )

    return records, counts


def fetch_scholar() -> tuple[dict[str, Any] | None, list[dict[str, Any]] | None]:
    metrics: dict[str, Any] | None = None
    works: list[dict[str, Any]] = []
    cstart = 0
    pagesize = 100
    while cstart <= 500:
        url = f"{SCHOLAR_BASE}&cstart={cstart}&pagesize={pagesize}"
        try:
            resp = requests.get(url, headers=HEADERS_BROWSER, timeout=20)
        except Exception as exc:
            print(f"[warn] Google Scholar request failed ({exc}); preserving cache.", file=sys.stderr)
            return None, None

        if resp.status_code != 200:
            print(f"[warn] Google Scholar returned HTTP {resp.status_code}; preserving cache.", file=sys.stderr)
            return None, None

        soup = BeautifulSoup(resp.text, "lxml")
        if cstart == 0:
            stats_cells = [clean_ws(td.get_text()) for td in soup.select("#gsc_rsb_st td.gsc_rsb_std")]
            if len(stats_cells) < 6:
                print("[warn] Google Scholar metrics table not present (possible rate limit/captcha); preserving cache.", file=sys.stderr)
                return None, None
            metrics = {
                "citations_total": int(stats_cells[0]),
                "citations_since_2021": int(stats_cells[1]),
                "h_index": int(stats_cells[2]),
                "h_index_since_2021": int(stats_cells[3]),
                "i10_index": int(stats_cells[4]),
                "i10_index_since_2021": int(stats_cells[5]),
                "scholar_updated": dt.date.today().isoformat(),
            }

        rows = soup.select("tr.gsc_a_tr")
        if not rows:
            break

        for row in rows:
            title_el = row.select_one("a.gsc_a_at")
            if not title_el:
                continue
            title = clean_ws(title_el.get_text()).rstrip(".")
            href = title_el.get("href", "")
            scholar_url = f"https://scholar.google.com{href}" if href.startswith("/") else href
            gray_divs = row.select("td.gsc_a_t div.gs_gray")
            authors = clean_ws(gray_divs[0].get_text()) if len(gray_divs) > 0 else ""
            venue = clean_ws(gray_divs[1].get_text()) if len(gray_divs) > 1 else ""
            cit_el = row.select_one("a.gsc_a_ac")
            cit_txt = clean_ws(cit_el.get_text()) if cit_el else ""
            citations = int(cit_txt) if cit_txt.isdigit() else 0
            yr_el = row.select_one("span.gsc_a_h")
            yr_txt = clean_ws(yr_el.get_text()) if yr_el else ""
            year = int(yr_txt) if yr_txt.isdigit() else None

            works.append(
                {
                    "title": title,
                    "authors": authors,
                    "venue": venue,
                    "year": year,
                    "citations": citations,
                    "scholar_url": scholar_url,
                    "category": infer_category(venue, title=title),
                    "source": "scholar",
                }
            )

        if len(rows) < pagesize:
            break
        cstart += pagesize
        time.sleep(2.0)

    return metrics, works


def is_same_work(a: dict[str, Any], b: dict[str, Any]) -> bool:
    if a.get("doi") and b.get("doi") and a["doi"] == b["doi"]:
        return True
    if a.get("pmid") and b.get("pmid") and a["pmid"] == b["pmid"]:
        return True
    pa = norm_patent(a.get("patent_number"))
    pb = norm_patent(b.get("patent_number"))
    if pa and pb and pa == pb:
        return True

    ta = norm_title(a.get("title"))
    tb = norm_title(b.get("title"))
    if not ta or not tb:
        return False
    if ta == tb:
        return True

    ya = a.get("year")
    yb = b.get("year")
    if ya and yb and abs(int(ya) - int(yb)) > 2:
        return False

    # Handle CV citations where comma separated title from journal/venue (e.g. "Probabilistic Boolean Networks..., Bioinformatics, 18...")
    ta_no_art = re.sub(r"^(?:a|an|the)\s+", "", ta)
    tb_no_art = re.sub(r"^(?:a|an|the)\s+", "", tb)
    shorter, longer = (ta_no_art, tb_no_art) if len(ta_no_art) <= len(tb_no_art) else (tb_no_art, ta_no_art)
    if len(shorter) >= 24 and longer.startswith(shorter):
        return True

    ratio = difflib.SequenceMatcher(None, ta_no_art, tb_no_art).ratio()
    if ratio >= 0.88:
        return True
    # Also handle single-word CV typos (e.g. "subsets" vs "subtypes")
    if ratio >= 0.82 and ya and yb and int(ya) == int(yb):
        return True
    return False


def choose_better_authors(cur: str, cand: str, title: str = "", existing_in_myncbi: bool = False) -> str:
    if not cur:
        return cand
    if not cand:
        return cur
    if title:
        title_prefix = norm_title(title)[:22]
        if title_prefix and title_prefix in norm_title(cand) and title_prefix not in norm_title(cur):
            return cur
    if existing_in_myncbi and "..." not in cur:
        return cur
    # Prefer non-truncated author lists over Scholar's '...'
    if "..." in cur and "..." not in cand:
        return cand
    if "..." in cand and "..." not in cur:
        return cur
    return cand if len(cand) > len(cur) + 10 else cur


def choose_better_venue(cur: str, cand: str) -> str:
    if not cur:
        return cand
    if not cand:
        return cur
    return cur if len(cur) >= len(cand) else cand


def make_bibtex_key(work: dict[str, Any], used_keys: set[str]) -> str:
    authors = work.get("authors", "")
    first = "kim"
    if authors:
        first_chunk = re.split(r"[,;]", authors)[0].strip()
        tok = re.findall(r"[A-Za-z]+", first_chunk)
        if tok:
            # Prefer family name (if "First Last" vs "Last F")
            first = tok[0].lower() if len(tok[0]) > 2 else tok[-1].lower()
    yr = str(work.get("year") or "nd")
    words = [w for w in norm_title(work.get("title")).split() if w not in {"a", "an", "the", "of", "for", "in", "on", "to", "and", "with"}]
    slug = words[0] if words else "work"
    base = f"{first}{yr}{slug}"
    key = base
    suffix = ord("a")
    while key in used_keys:
        key = f"{base}{chr(suffix)}"
        suffix += 1
    used_keys.add(key)
    return key


def tex_escape(s: str) -> str:
    if not s:
        return ""
    for ch, rep in [("&", r"\&"), ("%", r"\%"), ("_", r"\_"), ("#", r"\#")]:
        s = s.replace(ch, rep)
    return s


def render_bibtex(works: list[dict[str, Any]]) -> str:
    used_keys: set[str] = set()
    entries: list[str] = []
    for w in works:
        cat = w.get("category", "journal")
        btype = {
            "journal": "article",
            "conference": "inproceedings",
            "book": "incollection",
            "patent": "misc",
            "preprint": "misc",
        }.get(cat, "misc")
        key = w.get("bibtex_key") or make_bibtex_key(w, used_keys)
        w["bibtex_key"] = key
        fields = [
            f"  title = {{{tex_escape(w.get('title', ''))}}}",
        ]
        if w.get("authors"):
            fields.append(f"  author = {{{tex_escape(w['authors'])}}}")
        if w.get("year"):
            fields.append(f"  year = {{{w['year']}}}")
        if w.get("venue"):
            venue_field = "journal" if cat == "journal" else ("booktitle" if cat in {"conference", "book"} else "howpublished")
            fields.append(f"  {venue_field} = {{{tex_escape(w['venue'])}}}")
        if w.get("doi"):
            fields.append(f"  doi = {{{w['doi']}}}")
        if w.get("pmid"):
            fields.append(f"  note = {{PMID: {w['pmid']}}}")
        elif w.get("patent_number"):
            fields.append(f"  note = {{Patent {w['patent_number']} ({w.get('patent_status', 'Patent')})}}")
        if w.get("pubmed_url"):
            fields.append(f"  url = {{{w['pubmed_url']}}}")
        elif w.get("doi"):
            fields.append(f"  url = {{https://doi.org/{w['doi']}}}")

        entries.append(f"@{btype}{{{key},\n" + ",\n".join(fields) + "\n}")
    return "\n\n".join(entries) + "\n"


def render_ris(works: list[dict[str, Any]]) -> str:
    blocks: list[str] = []
    for w in works:
        cat = w.get("category", "journal")
        ty = {
            "journal": "JOUR",
            "conference": "CONF",
            "book": "CHAP",
            "patent": "PAT",
            "preprint": "UNPB",
        }.get(cat, "GEN")
        lines = [f"TY  - {ty}", f"TI  - {w.get('title', '')}"]
        if w.get("authors"):
            # Split cleanly on semicolon or comma-separated author blocks
            raw_au = w["authors"]
            if ";" in raw_au:
                aus = [x.strip() for x in raw_au.split(";") if x.strip()]
            else:
                aus = [x.strip() for x in raw_au.split(",") if x.strip() and x.strip() != "..."]
            for au in aus[:30]:
                lines.append(f"AU  - {au}")
        if w.get("year"):
            lines.append(f"PY  - {w['year']}")
        if w.get("venue"):
            lines.append(f"JO  - {w['venue']}")
        if w.get("doi"):
            lines.append(f"DO  - {w['doi']}")
        if w.get("pmid"):
            lines.append(f"AN  - PMID:{w['pmid']}")
        if w.get("patent_number"):
            lines.append(f"SN  - {w['patent_number']}")
        if w.get("pubmed_url"):
            lines.append(f"UR  - {w['pubmed_url']}")
        elif w.get("doi"):
            lines.append(f"UR  - https://doi.org/{w['doi']}")
        lines.append("ER  -")
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks) + "\n"


def content_hash(obj: Any) -> str:
    dumped = yaml.safe_dump(obj, sort_keys=True, allow_unicode=True)
    return hashlib.sha256(dumped.encode("utf-8")).hexdigest()[:16]


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync MyNCBI, ORCID, CV seed, and Google Scholar into _data/.")
    parser.add_argument("--orcid", dest="use_orcid", action="store_true", default=True)
    parser.add_argument("--no-orcid", dest="use_orcid", action="store_false")
    parser.add_argument("--myncbi", dest="use_myncbi", action="store_true", default=True)
    parser.add_argument("--no-myncbi", dest="use_myncbi", action="store_false")
    parser.add_argument("--scholar", dest="use_scholar", action="store_true", default=False)
    parser.add_argument("--no-scholar", dest="use_scholar", action="store_false")
    args = parser.parse_args()

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    FILES_DIR.mkdir(parents=True, exist_ok=True)

    cv_seed_path = DATA_DIR / "cv_works_seed.yml"
    cv_seed: list[dict[str, Any]] = []
    if cv_seed_path.exists():
        cv_seed = yaml.safe_load(cv_seed_path.read_text(encoding="utf-8")) or []
        for item in cv_seed:
            item["source"] = "cv"
            if item.get("doi"):
                item["doi"] = norm_doi(item["doi"])

    myncbi_works: list[dict[str, Any]] = []
    if args.use_myncbi:
        myncbi_works = fetch_myncbi()

    orcid_works: list[dict[str, Any]] = []
    orcid_counts: dict[str, int] = {}
    if args.use_orcid:
        orcid_works, orcid_counts = fetch_orcid()

    scholar_cache_path = DATA_DIR / "scholar_cache.yml"
    scholar_works: list[dict[str, Any]] = []
    profile_path = DATA_DIR / "profile.yml"
    profile_data = yaml.safe_load(profile_path.read_text(encoding="utf-8")) if profile_path.exists() else {}

    if args.use_scholar:
        metrics, fetched_scholar = fetch_scholar()
        if metrics and fetched_scholar is not None:
            metrics["citations_display"] = f"{int(metrics['citations_total']):,}"
            scholar_works = fetched_scholar
            scholar_cache_path.write_text(
                yaml.safe_dump(
                    {"updated": dt.date.today().isoformat(), "metrics": metrics, "works": scholar_works},
                    sort_keys=False,
                    allow_unicode=True,
                ),
                encoding="utf-8",
            )
            if profile_data:
                profile_data["metrics"] = metrics
                profile_path.write_text(
                    yaml.safe_dump(profile_data, sort_keys=False, allow_unicode=True, width=100),
                    encoding="utf-8",
                )

    if not scholar_works and scholar_cache_path.exists():
        cached = yaml.safe_load(scholar_cache_path.read_text(encoding="utf-8")) or {}
        scholar_works = cached.get("works", []) or []

    if profile_data and profile_data.get("metrics") and profile_data["metrics"].get("citations_total"):
        m = profile_data["metrics"]
        expected_disp = f"{int(m['citations_total']):,}"
        if m.get("citations_display") != expected_disp:
            m["citations_display"] = expected_disp
            profile_path.write_text(
                yaml.safe_dump(profile_data, sort_keys=False, allow_unicode=True, width=100),
                encoding="utf-8",
            )

    # Merge verified sources in richness order: myncbi -> cv -> orcid
    # Then attach Scholar citation counts & URLs onto verified works without importing Scholar homonyms/noise.
    unified: list[dict[str, Any]] = []
    scholar_unmatched: list[dict[str, Any]] = []

    def merge_into_unified(incoming: list[dict[str, Any]], source_name: str, attach_only: bool = False) -> None:
        for rec in incoming:
            title = clean_ws(rec.get("title"))
            if not title:
                continue
            matched = None
            for existing in unified:
                if is_same_work(existing, rec):
                    matched = existing
                    break
            if matched is None:
                if attach_only:
                    scholar_unmatched.append(
                        {
                            "title": title,
                            "authors": clean_ws(rec.get("authors")),
                            "year": rec.get("year"),
                            "venue": clean_ws(rec.get("venue")),
                            "citations": rec.get("citations") or 0,
                        }
                    )
                    continue
                new_entry: dict[str, Any] = {
                    "id": "",
                    "title": title,
                    "authors": clean_ws(rec.get("authors")),
                    "year": rec.get("year"),
                    "venue": clean_ws(rec.get("venue")),
                    "volume_issue_pages": clean_ws(rec.get("volume_issue_pages")),
                    "category": rec.get("category") or "journal",
                    "doi": norm_doi(rec.get("doi")),
                    "pmid": clean_ws(rec.get("pmid")),
                    "pmcid": clean_ws(rec.get("pmcid")),
                    "pubmed_url": clean_ws(rec.get("pubmed_url")),
                    "orcid_url": clean_ws(rec.get("orcid_url")),
                    "scholar_url": clean_ws(rec.get("scholar_url")),
                    "patent_number": clean_ws(rec.get("patent_number")),
                    "patent_status": clean_ws(rec.get("patent_status")),
                    "citations": rec.get("citations"),
                    "sources": [source_name],
                    "in_myncbi": source_name == "myncbi",
                    "in_orcid": source_name == "orcid",
                    "in_cv": source_name == "cv",
                    "in_scholar": source_name == "scholar",
                }
                unified.append(new_entry)
            else:
                if source_name not in matched["sources"]:
                    matched["sources"].append(source_name)
                matched[f"in_{source_name}"] = True
                if not attach_only:
                    matched["authors"] = choose_better_authors(
                        matched["authors"],
                        clean_ws(rec.get("authors")),
                        title=matched["title"],
                        existing_in_myncbi=bool(matched.get("in_myncbi")),
                    )
                    matched["venue"] = choose_better_venue(matched["venue"], clean_ws(rec.get("venue")))
                if not matched.get("year") and rec.get("year"):
                    matched["year"] = rec["year"]
                if not matched.get("volume_issue_pages") and rec.get("volume_issue_pages"):
                    matched["volume_issue_pages"] = clean_ws(rec["volume_issue_pages"])
                for k in ["doi", "pmid", "pmcid", "pubmed_url", "orcid_url", "scholar_url", "patent_number", "patent_status"]:
                    if not matched.get(k) and rec.get(k):
                        matched[k] = clean_ws(rec[k]) if k != "doi" else norm_doi(rec[k])
                # CV seed category is explicitly curated (conference/book/patent)
                if source_name == "cv" and rec.get("category") in {"conference", "book", "patent"}:
                    matched["category"] = rec["category"]
                if source_name == "scholar" and rec.get("citations") is not None:
                    prev_cit = matched.get("citations") or 0
                    matched["citations"] = max(int(prev_cit), int(rec["citations"]))

    merge_into_unified(myncbi_works, "myncbi")
    merge_into_unified(cv_seed, "cv")
    merge_into_unified(orcid_works, "orcid")
    merge_into_unified(scholar_works, "scholar", attach_only=True)

    cat_order = {"journal": 0, "conference": 1, "book": 2, "patent": 3, "preprint": 4}
    unified.sort(key=lambda w: (-(int(w.get("year") or 0)), cat_order.get(w.get("category", "journal"), 9), w["title"].lower()))

    # Assign stable deterministic IDs, BibTeX keys, and per-item BibTeX snippets
    used_keys: set[str] = set()
    for w in unified:
        w["sources"] = sorted(w["sources"])
        bkey = make_bibtex_key(w, used_keys)
        w["bibtex_key"] = bkey
        w["id"] = bkey
        w["bibtex"] = render_bibtex([w]).strip()

    # Generate BibTeX & RIS files
    pubs_bib_text = render_bibtex(unified)
    pubs_ris_text = render_ris(unified)
    missing_orcid = [w for w in unified if not w.get("in_orcid")]
    backfill_bib_text = render_bibtex(missing_orcid) if missing_orcid else ""
    backfill_ris_text = render_ris(missing_orcid) if missing_orcid else ""
    patents_only = [w for w in unified if w.get("category") == "patent"]
    patents_ris_text = render_ris(patents_only) if patents_only else ""

    # Check if underlying works changed before bumping sync_report date
    pubs_yml_path = DATA_DIR / "publications.yml"
    old_pubs = yaml.safe_load(pubs_yml_path.read_text(encoding="utf-8")) if pubs_yml_path.exists() else None
    new_hash = content_hash(unified)
    old_hash = content_hash(old_pubs) if old_pubs is not None else ""

    report_path = DATA_DIR / "sync_report.yml"
    old_report = yaml.safe_load(report_path.read_text(encoding="utf-8")) if report_path.exists() else {}
    last_updated = dt.date.today().isoformat() if (new_hash != old_hash or not old_report.get("last_updated")) else old_report["last_updated"]

    by_cat: dict[str, int] = {}
    for w in unified:
        c = w.get("category", "journal")
        by_cat[c] = by_cat.get(c, 0) + 1

    sync_report = {
        "last_updated": last_updated,
        "content_hash": new_hash,
        "counts": {
            "unified_total": len(unified),
            "myncbi": len(myncbi_works),
            "orcid": len(orcid_works),
            "cv_seed": len(cv_seed),
            "scholar_cached": len(scholar_works),
            "scholar_matched": sum(1 for w in unified if w.get("in_scholar")),
            "missing_from_orcid": len(missing_orcid),
            "by_category": by_cat,
            **orcid_counts,
        },
        "missing_from_orcid_sample": [
            {
                "title": w["title"],
                "year": w.get("year"),
                "category": w.get("category"),
                "doi": w.get("doi") or None,
                "pmid": w.get("pmid") or None,
            }
            for w in missing_orcid[:25]
        ],
    }

    pubs_yml_path.write_text(
        yaml.safe_dump(unified, sort_keys=False, allow_unicode=True, width=100),
        encoding="utf-8",
    )
    report_path.write_text(
        yaml.safe_dump(sync_report, sort_keys=False, allow_unicode=True, width=100),
        encoding="utf-8",
    )
    (FILES_DIR / "publications.bib").write_text(pubs_bib_text, encoding="utf-8")
    (FILES_DIR / "publications.ris").write_text(pubs_ris_text, encoding="utf-8")
    (FILES_DIR / "orcid_backfill.bib").write_text(backfill_bib_text, encoding="utf-8")
    (FILES_DIR / "orcid_backfill.ris").write_text(backfill_ris_text, encoding="utf-8")
    (FILES_DIR / "patents.ris").write_text(patents_ris_text, encoding="utf-8")

    print(
        f"Sync complete: unified={len(unified)} (myncbi={len(myncbi_works)}, orcid={len(orcid_works)}, "
        f"cv={len(cv_seed)}, scholar={len(scholar_works)}), categories={by_cat}, missing_from_orcid={len(missing_orcid)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
