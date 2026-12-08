#!/usr/bin/env python3
"""
Read-only importer for Seungchan Kim's local master CV DOCX and Patents RIS.
Generates structured YAML files in _data/ inside the dolchan.github.io repo:
  - _data/profile.yml
  - _data/cv.yml
  - _data/grants.yml
  - _data/cv_works_seed.yml
"""

from __future__ import annotations

import datetime as dt
import os
import re
import sys
from pathlib import Path
from typing import Any

import docx
import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "_data"

DEFAULT_DOCX = Path(
    "/Users/sekim/Library/CloudStorage/GoogleDrive-dolchan@gmail.com/My Drive/Biosketch/SKim CV 2025-06.docx"
)
DEFAULT_PATENTS_RIS = Path(
    "/Users/sekim/Library/CloudStorage/GoogleDrive-dolchan@gmail.com/My Drive/Biosketch/SKIM-Patents-2026-04-13.ris"
)
TALKS_MD = REPO_ROOT / "_pages" / "talks.md"


def clean_text(s: str) -> str:
    if not s:
        return ""
    s = s.replace("\xa0", " ").replace("\u200b", "")
    s = re.sub(r"[ \t]+", " ", s)
    return s.strip()


def fix_typos(s: str) -> str:
    replacements = {
        "American Hear Association": "American Heart Association",
        "when he joined the founding members": "when I joined as a founding member",
        "Some of my research have produced": "My research has produced",
        "Multiple Myleoma": "Multiple Myeloma",
        "PI: Stephen Chen": "PI: Stephen Chan",
        "Kendall Van-Buren Jensen": "Kendall Van Keuren-Jensen",
        "Gwacheon Medical School": "Gachon University College of Medicine",
    }
    for old, new in replacements.items():
        s = s.replace(old, new)
    return s


def extract_ids(text: str) -> dict[str, str]:
    ids: dict[str, str] = {}
    m_doi = re.search(
        r"(?:https?://(?:dx\.)?doi\.org/|doi:\s*)(10\.\d{4,9}/[^\s,;]+)",
        text,
        re.I,
    )
    if m_doi:
        ids["doi"] = m_doi.group(1).rstrip(".").lower()

    m_pmid = re.search(r"PMID:\s*(\d+)", text, re.I)
    if m_pmid:
        ids["pmid"] = m_pmid.group(1)

    m_pmcid = re.search(r"PMCID:\s*(PMC\d+)", text, re.I)
    if m_pmcid:
        ids["pmcid"] = m_pmcid.group(1)

    m_pat = re.search(r"(US\s*\d[\d,]*\s*[A-Z]\d?)", text)
    if m_pat:
        ids["patent_number"] = re.sub(r"\s+", " ", m_pat.group(1)).strip()
    return ids


def parse_citation_line(raw: str, category: str) -> dict[str, Any]:
    text = clean_text(raw)
    ids = extract_ids(text)

    # Strip trailing PMID/PMCID/DOI metadata for cleaner title/venue parsing
    core = re.sub(r"\s*(?:PubMed\s+)?PMID:\s*\d+.*$", "", text, flags=re.I)
    core = re.sub(r"\s*https?://(?:dx\.)?doi\.org/\S+.*$", "", core, flags=re.I)
    core = re.sub(r"\s*doi:\s*\S+.*$", "", core, flags=re.I).strip()

    year = ""
    authors = ""
    title = core
    venue = ""

    # Pattern 1: Authors (YYYY) Title. Venue... or Authors (YYYY). Title. Venue...
    m = re.match(r"^(?P<authors>.+?)\s*\((?P<year>(?:19|20)\d{2})\)\.?\s*(?P<rest>.+)$", core)
    if m:
        authors = clean_text(m.group("authors")).rstrip(".,")
        year = m.group("year")
        rest = clean_text(m.group("rest"))
        # Split rest into title and venue at first period followed by space (or comma for conference)
        if ". " in rest:
            parts = rest.split(". ", 1)
            title = parts[0].strip().rstrip(".")
            venue = parts[1].strip().rstrip(".")
        elif ", " in rest and category == "conference":
            # Some conference items separate title and venue by comma
            parts = rest.split(", ", 1)
            title = parts[0].strip().rstrip(".")
            venue = parts[1].strip().rstrip(".")
        else:
            title = rest.rstrip(".")
    else:
        # Pattern 2: Authors. Title. Venue. YYYY...
        m_yr = re.search(r"\b((?:19|20)\d{2})\b", core)
        if m_yr:
            year = m_yr.group(1)
        segs = [s.strip() for s in re.split(r"\.\s+", core) if s.strip()]
        if len(segs) >= 3:
            authors = segs[0].rstrip(".,")
            title = segs[1].rstrip(".")
            venue = ". ".join(segs[2:]).rstrip(".")
        elif len(segs) == 2:
            authors = segs[0].rstrip(".,")
            title = segs[1].rstrip(".")

    # Normalize year fallback
    if not year:
        m_y2 = re.search(r"\b((?:19|20)\d{2})\b", text)
        if m_y2:
            year = m_y2.group(1)

    entry: dict[str, Any] = {
        "title": title,
        "authors": authors,
        "year": int(year) if year.isdigit() else None,
        "venue": venue,
        "category": category,
        "raw_citation": text,
    }
    entry.update(ids)
    return entry


def smart_title_case(text: str) -> str:
    if not text.isupper():
        return text
    minor = {"a", "an", "and", "as", "at", "between", "by", "for", "from", "in", "of", "on", "or", "the", "to", "via", "with"}
    acronyms = {"GBM", "DNA", "RNA", "MRNA", "MIRNA", "AI", "ML", "NIH", "NSF", "US", "UK", "PCR", "SNP", "CGH"}
    words = text.split()
    out = []
    for idx, w in enumerate(words):
        clean_w = re.sub(r"[^A-Z0-9]", "", w)
        if clean_w in acronyms:
            out.append(w)
        elif idx > 0 and w.lower() in minor:
            out.append(w.lower())
        else:
            out.append(w.capitalize())
    return " ".join(out)


def parse_patent_line(raw: str) -> dict[str, Any]:
    text = clean_text(raw)
    ids = extract_ids(text)
    status = "Granted" if "US " in ids.get("patent_number", "") and "Pending" not in text else "Pending"
    year_m = re.search(r"\b((?:19|20)\d{2})\b", text)
    title = re.sub(r"\s*\([^)]*\)\s*$", "", text).strip()
    title = smart_title_case(title)
    entry: dict[str, Any] = {
        "title": title,
        "authors": "Kim, Seungchan",
        "year": int(year_m.group(1)) if year_m else None,
        "venue": "US Patent Office",
        "category": "patent",
        "patent_status": status,
        "raw_citation": text,
    }
    entry.update(ids)
    return entry


def parse_ris_patents(ris_path: Path) -> list[dict[str, Any]]:
    if not ris_path.exists():
        return []
    entries: list[dict[str, Any]] = []
    cur: dict[str, Any] = {"authors": []}
    for line in ris_path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("ER  -"):
            if cur.get("title"):
                title = smart_title_case(cur["title"])
                entries.append(
                    {
                        "title": title,
                        "authors": "; ".join(cur.get("authors", [])),
                        "year": int(cur["year"]) if cur.get("year") else None,
                        "date": cur.get("date", ""),
                        "venue": cur.get("venue", "US Patent Office"),
                        "patent_number": cur.get("patent_number", ""),
                        "patent_status": cur.get("patent_status", ""),
                        "category": "patent",
                    }
                )
            cur = {"authors": []}
            continue
        m = re.match(r"^([A-Z0-9]{2})\s+-\s+(.*)$", line)
        if not m:
            continue
        tag, val = m.group(1), m.group(2).strip()
        if tag == "AU":
            cur["authors"].append(val)
        elif tag == "TI":
            cur["title"] = val
        elif tag == "PY":
            cur["date"] = val
            yr = val.split("/")[0]
            if yr.isdigit():
                cur["year"] = yr
        elif tag == "PB":
            cur["venue"] = val
        elif tag == "SN":
            cur["patent_number"] = val
        elif tag == "ST":
            cur["patent_status"] = val
    return entries


def parse_talks_md(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    talks: list[dict[str, Any]] = []
    current_year = ""
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    for i, raw in enumerate(lines):
        line = raw.strip()
        if re.match(r"^(19|20)\d{2}$", line):
            current_year = line
            continue
        if line.startswith("*") and "**" in line and current_year:
            m = re.match(r'^\*\s*\*\*([^:*]+):?\*\*\s*"([^"]+)"[,.]?\s*(.*)$', line)
            if m:
                date_str = m.group(1).strip().rstrip(":")
                title = m.group(2).strip()
                venue = m.group(3).strip().rstrip(".")
                talks.append(
                    {
                        "year": int(current_year),
                        "date": f"{date_str}, {current_year}",
                        "title": title,
                        "venue": venue,
                        "invited": True,
                    }
                )
    return talks


def parse_grants_block(paragraphs: list[str], start_idx: int, end_idx: int, default_status: str) -> list[dict[str, Any]]:
    grants: list[dict[str, Any]] = []
    i = start_idx
    date_line_re = re.compile(
        r"^(\d{2,4}[-/]\d{1,2}(?:[-/]\d{2,4})?)\s*[–-]\s*(\d{2,4}[-/]\d{1,2}(?:[-/]\d{2,4})?)"
    )

    def normalize_end_year(period: str) -> int:
        yrs = re.findall(r"\b((?:19|20)\d{2})\b", period)
        return int(yrs[-1]) if yrs else 0

    def normalize_start_year(period: str) -> int:
        yrs = re.findall(r"\b((?:19|20)\d{2})\b", period)
        return int(yrs[0]) if yrs else 0

    while i < end_idx:
        line = paragraphs[i]
        if line.startswith("Below are the grants"):
            i += 1
            continue
        # Check if i+1 looks like a date + agency line
        if i + 1 < end_idx and date_line_re.search(paragraphs[i + 1]):
            title = clean_text(line)
            period_agency = paragraphs[i + 1]
            # Split by 2+ spaces or tabs
            pa_parts = [clean_text(x) for x in re.split(r"\t+|\s{3,}", period_agency) if clean_text(x)]
            if len(pa_parts) >= 2:
                period = " ".join(pa_parts[:-1])
                agency = pa_parts[-1]
            else:
                period = clean_text(period_agency)
                agency = ""

            pi_line = ""
            role = ""
            pi = ""
            j = i + 2
            if j < end_idx and ("PI:" in paragraphs[j] or "MPI:" in paragraphs[j] or "Role:" in paragraphs[j]):
                pi_raw = fix_typos(paragraphs[j])
                j += 1
                m_role = re.search(r"Role:\s*(.+)$", pi_raw, re.I)
                if m_role:
                    role = clean_text(m_role.group(1))
                    pi_part = pi_raw[: m_role.start()].strip()
                else:
                    pi_part = pi_raw
                pi = re.sub(r"^(?:M?PI:\s*)", "", clean_text(pi_part)).strip()
                if not role and "Contact PI" in pi:
                    role = "Contact PI"

            desc_parts: list[str] = []
            while j < end_idx:
                nxt = paragraphs[j]
                if j + 1 < end_idx and date_line_re.search(paragraphs[j + 1]):
                    break
                if nxt.startswith("Below are the grants") or nxt == "Completed Research Support":
                    break
                desc_parts.append(fix_typos(clean_text(nxt)))
                j += 1

            description = " ".join(desc_parts).strip()
            if description.lower() == "abstract not available.":
                description = ""

            start_yr = normalize_start_year(period)
            end_yr = normalize_end_year(period)
            # Determine active status relative to Dec 2026
            status = default_status
            if default_status == "ongoing" and end_yr and end_yr < 2026:
                status = "completed"
            elif "11/21/2026" in period:
                status = "completed"

            # Extract grant number if present in agency (e.g., "1U01CA214254-01, NIH/NCI")
            grant_number = ""
            if "," in agency:
                maybe_num, rest_ag = [x.strip() for x in agency.split(",", 1)]
                if any(ch.isdigit() for ch in maybe_num):
                    grant_number = maybe_num
                    agency = rest_ag
            elif "#" in agency:
                ag_parts = agency.split("#", 1)
                if "NSF" in ag_parts[0] or "MJFF" in ag_parts[0]:
                    grant_number = "#" + ag_parts[1].strip()
                    agency = ag_parts[0].strip()

            slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:48]
            grants.append(
                {
                    "id": f"{start_yr or 'grant'}-{slug}",
                    "title": title,
                    "period": period,
                    "start_year": start_yr or None,
                    "end_year": end_yr or None,
                    "agency": agency,
                    "grant_number": grant_number,
                    "pi": pi,
                    "role": role or "PI",
                    "status": status,
                    "description": description,
                }
            )
            i = j
        else:
            i += 1
    return grants


def main() -> int:
    docx_path = Path(os.environ.get("CV_DOCX_PATH", str(DEFAULT_DOCX)))
    ris_path = Path(os.environ.get("PATENTS_RIS_PATH", str(DEFAULT_PATENTS_RIS)))
    if not docx_path.exists():
        print(f"ERROR: DOCX not found at {docx_path}", file=sys.stderr)
        return 1

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    doc = docx.Document(str(docx_path))
    paras = [p.text.strip() for p in doc.paragraphs if p.text.strip()]

    def find_idx(label: str, start: int = 0) -> int:
        for idx in range(start, len(paras)):
            if paras[idx] == label:
                return idx
        raise ValueError(f"Section marker not found: {label}")

    idx_summary = find_idx("Summary")
    idx_edu = find_idx("Education/Training")
    idx_contrib = find_idx("Contribution to Science")
    idx_teach = find_idx("Teaching Experience")
    idx_honors = find_idx("Honors & Awards")
    idx_prof = find_idx("Professional Activities")
    idx_pvamu = find_idx("University Services (at Prairie View A&M University; 2017 - current)")
    idx_asu = find_idx("University Services (at Arizona State University; 2003 - 2011)")
    idx_pubs = find_idx("Publications and Presentations")
    idx_journals = find_idx("Refereed Archived Journal Articles", idx_pubs)
    idx_confs = find_idx("Refereed Conference Articles", idx_pubs)
    idx_talks = find_idx("Conference Papers, Presentation, Abstracts and Invited Talks", idx_pubs)
    idx_patents = find_idx("Patents", idx_pubs)
    idx_books = find_idx("Book and Book Chapters", idx_pubs)
    idx_support = find_idx("Research Support")
    idx_ongoing = find_idx("Ongoing Research Support", idx_support)
    idx_completed = find_idx("Completed Research Support", idx_support)

    # 1. Profile
    summary_paras = [fix_typos(clean_text(p)) for p in paras[idx_summary + 1 : idx_edu]]
    # Preserve existing metrics if profile.yml already exists
    existing_metrics: dict[str, Any] = {}
    profile_yml_path = DATA_DIR / "profile.yml"
    if profile_yml_path.exists():
        old_prof = yaml.safe_load(profile_yml_path.read_text(encoding="utf-8")) or {}
        existing_metrics = old_prof.get("metrics", {}) or {}

    profile_data = {
        "name": "Seungchan Kim, Ph.D.",
        "short_name": "Seungchan Kim",
        "role": "Chief Scientist & Executive Professor",
        "director_title": "Director, CRI Center for Computational Systems Biology",
        "department": "Department of Electrical and Computer Engineering",
        "college": "Roy G. Perry College of Engineering",
        "institution": "Prairie View A&M University",
        "location": "Prairie View, TX 77446",
        "email": "sekim@pvamu.edu",
        "links": {
            "website": "https://dolchan.github.io",
            "orcid": "https://orcid.org/0000-0003-4183-4338",
            "orcid_id": "0000-0003-4183-4338",
            "myncbi": "https://www.ncbi.nlm.nih.gov/myncbi/seungchan.kim.1/bibliography/public/",
            "googlescholar": "https://scholar.google.com/citations?user=QbMhThUAAAAJ&hl=en",
            "scholar_id": "QbMhThUAAAAJ",
            "github": "https://github.com/dolchan",
        },
        "summary_paragraphs": summary_paras,
        "research_pillars": [
            {
                "title": "Mathematical Modeling of Molecular & Regulatory Networks",
                "description": (
                    "Boolean and Probabilistic Boolean Networks (PBNs), Markov chain interventions, "
                    "context-specific gene regulatory network inference, and differential dependency modeling (EDDY)."
                ),
            },
            {
                "title": "High-Throughput Multi-Omics Biomarker Discovery",
                "description": (
                    "Statistical pattern recognition and small-sample classification integrating bulk/single-cell RNA-seq, "
                    "exosomal noncoding RNAs, genomics, and clinical metadata across cancers and cardiopulmonary diseases."
                ),
            },
            {
                "title": "Translational & AI Precision Medicine",
                "description": (
                    "Predictive models for molecular disease subtyping, therapeutic drug repurposing, "
                    "and AI/ML workforce training in precision nutrition and health equity."
                ),
            },
        ],
        "current_projects": [
            {
                "title": "AI-Precision Nutrition Training Workforce (NIH/NIMHD T32)",
                "partners": "Prairie View A&M University & Baylor College of Medicine (CNRC)",
                "sponsor": "NIH/NIMHD",
            },
            {
                "title": "Cardiopulmonary Vascular-Brain & Pulmonary Hypertension Research",
                "partners": "University of Pittsburgh School of Medicine",
                "sponsor": "American Heart Association / United Therapeutics",
            },
            {
                "title": "Engineering Methanotrophy for Carbon Capture & Utilization",
                "partners": "Sandia National Laboratories",
                "sponsor": "Sandia National Lab",
            },
            {
                "title": "Diabesity Health Disparities via AI/ML",
                "partners": "PVAMU & University of North Texas / AIM-AHEAD",
                "sponsor": "NIH",
            },
            {
                "title": "Shoot Branching & Tillering Genomics in Sorghum and Wheat",
                "partners": "Cooperative Agricultural Research Center, PVAMU",
                "sponsor": "USDA/NIFA",
            },
        ],
        "funding_summary": {
            "pvamu_proposals_submitted": 62,
            "pvamu_pi_proposals": 39,
            "pvamu_secured_total": "~$10M",
            "pvamu_secured_breakdown": "~$4.0M PI, ~$3.0M co-PI, ~$3.0M co-I",
            "prior_tgen_asu_grants": 15,
            "prior_tgen_asu_total": "~$50M",
        },
        "metrics": existing_metrics
        or {
            "citations_total": None,
            "citations_since_2021": None,
            "h_index": None,
            "h_index_since_2021": None,
            "i10_index": None,
            "i10_index_since_2021": None,
            "scholar_updated": None,
        },
    }

    # 2. Education & Experience from Tables 0 & 1
    education = []
    for row in doc.tables[0].rows:
        period = clean_text(row.cells[0].text)
        lines = [clean_text(x) for x in row.cells[1].text.splitlines() if clean_text(x)]
        inst = lines[0] if lines else ""
        degree = lines[1] if len(lines) > 1 else ""
        details = lines[2:] if len(lines) > 2 else []
        education.append(
            {
                "period": period,
                "institution": inst,
                "degree": degree,
                "details": details,
            }
        )

    experience = []
    for row in doc.tables[1].rows:
        period = clean_text(row.cells[0].text)
        desc = clean_text(row.cells[1].text).replace("\n", " — ")
        experience.append({"period": period, "appointment": desc})
    experience_rev = list(reversed(experience))

    # 3. Contributions to Science
    contrib_intro = clean_text(paras[idx_contrib + 1])
    contrib_themes: list[dict[str, Any]] = []
    cur_theme: dict[str, Any] | None = None
    for idx in range(idx_contrib + 3, idx_teach):
        txt = clean_text(paras[idx])
        if not txt:
            continue
        if "–" in txt and len(txt) > 220 and not re.search(r"PubMed|PMID:|19\d\d|20\d\d;", txt[:180]):
            title_part, body_part = txt.split("–", 1)
            cur_theme = {
                "title": clean_text(title_part),
                "narrative": clean_text(body_part),
                "key_citations": [],
            }
            contrib_themes.append(cur_theme)
        elif cur_theme is not None:
            cur_theme["key_citations"].append(txt)

    # 4. Teaching Experience
    teaching_pvamu = [
        {
            "code": "ELEG 6380",
            "title": "Introduction to Bioinformatics",
            "level": "Graduate",
            "terms": "Spring 2023, Spring 2024",
            "notes": "Python-based computational biology, sequence analysis, differential expression, and regulatory networks.",
        },
        {
            "code": "ELEG 6381",
            "title": "Advanced Bioinformatics",
            "level": "Graduate",
            "terms": "Fall 2023",
            "notes": "Multi-omics integration, network inference, and translational machine learning.",
        },
        {
            "code": "ELEG 6913-P24",
            "title": "Special Topics: Computational Biology and Bioinformatics",
            "level": "Graduate",
            "terms": "Fall 2018, Spring 2021",
            "notes": "",
        },
    ]
    teaching_asu = [
        {
            "code": "CSE 591",
            "title": "Modeling and Analysis of Biological Interactions; Modeling and Inference of Gene Regulatory Networks",
            "level": "Graduate",
            "terms": "Spring 2005, Spring 2006, Fall 2006, Fall 2007, Spring 2009",
            "notes": "",
        },
        {
            "code": "CSE 485/486/461/462",
            "title": "Capstone Project",
            "level": "Undergraduate",
            "terms": "Fall 2009, Spring 2010 (~40 students)",
            "notes": "",
        },
        {
            "code": "CSE 110",
            "title": "Programming in Java",
            "level": "Undergraduate",
            "terms": "Fall 2008 (71 students)",
            "notes": "",
        },
        {
            "code": "CSE 310",
            "title": "Data Structures and Algorithms",
            "level": "Undergraduate",
            "terms": "Spring 2008 (34 students)",
            "notes": "",
        },
        {
            "code": "CSE 463/598",
            "title": "Introduction to Human-Computer Interaction",
            "level": "Undergraduate / Graduate",
            "terms": "Spring 2007 (22 students)",
            "notes": "",
        },
        {
            "code": "ECE 300",
            "title": "Intermediate Engineering Design",
            "level": "Undergraduate",
            "terms": "Fall 2004 (42 students), Fall 2005 (40 students)",
            "notes": "",
        },
    ]

    # 5. Honors
    honors = []
    for idx in range(idx_honors + 1, idx_prof):
        txt = clean_text(paras[idx])
        if not txt:
            continue
        m = re.match(r"^([A-Za-z]+\.?\s*\d{4})\s+(.+)$", txt)
        if m:
            honors.append({"date": m.group(1), "award": m.group(2)})
        else:
            honors.append({"date": "", "award": txt})
    honors.reverse()

    # 6. Mentoring from Table 2
    mentoring: dict[str, list[dict[str, str]]] = {
        "advisors": [],
        "postdocs": [],
        "phd_students": [],
        "ms_students": [],
        "undergraduates": [],
    }
    mode = ""
    for row in doc.tables[2].rows:
        c0 = clean_text(row.cells[0].text)
        c1 = clean_text(row.cells[1].text)
        if not c0 and not c1:
            continue
        if "Graduate Advisors and Postdoctoral Sponsors" in c0:
            mode = "advisors"
            continue
        if "Thesis Advisor and Postgraduate-Scholar Sponsor" in c0:
            continue
        if c0 == "Post-doctoral advisor" and c1 == "Post-doctoral advisor":
            mode = "postdocs"
            continue
        if "Undergraduate Research Mentor" in c0:
            mode = "undergraduates"
            continue
        if c0.startswith("Ph.D. advisor"):
            mode = "phd_students"
            name = c0.replace("Ph.D. advisor", "").strip(" |\n")
            mentoring["phd_students"].append({"name": fix_typos(name), "affiliation": fix_typos(c1)})
            continue
        if c0.startswith("MS advisor"):
            mode = "ms_students"
            name = c0.replace("MS advisor", "").strip(" |\n")
            mentoring["ms_students"].append({"name": fix_typos(name), "affiliation": fix_typos(c1)})
            continue
        if mode == "advisors":
            mentoring["advisors"].append({"role": c0, "name": c1})
        elif mode == "postdocs":
            mentoring["postdocs"].append({"name": fix_typos(c0), "affiliation": fix_typos(c1)})
        elif mode == "phd_students":
            mentoring["phd_students"].append({"name": fix_typos(c0), "affiliation": fix_typos(c1)})
        elif mode == "ms_students":
            mentoring["ms_students"].append({"name": fix_typos(c0), "affiliation": fix_typos(c1)})
        elif mode == "undergraduates":
            mentoring["undergraduates"].append({"name": fix_typos(c0), "major": fix_typos(c1)})

    # 7. Professional & University Service
    service_slice = paras[idx_prof + 1 : idx_pvamu]
    service: dict[str, Any] = {
        "societies": [
            "IEEE (Institute of Electrical and Electronics Engineers) — Computer Society, Signal Processing Society",
            "ISCB — International Society for Computational Biology",
        ],
        "editorial": {"associate_editor": [], "guest_editor": []},
        "journal_review": {"engineering_cs": [], "biomedical": []},
        "conference_committees": [],
        "advisory_boards": [],
        "grant_review": {"nih": [], "nsf": [], "other": []},
        "university_service": {"pvamu": [], "asu": []},
    }
    sub = ""
    for item in service_slice:
        if item in {
            "Professional Societies",
            "Journal Editor",
            "Associate Editor",
            "Guest Editor",
            "Journal Review",
            "Engineering/computer science/informatics journals",
            "Biomedical journals",
            "Conference Program Committee and Chair",
            "Scientific Advisory Group/Board",
            "NIH Grant Review",
            "NSF Grant Review",
            "Other Grant Review",
        }:
            sub = item
            continue
        if sub == "Associate Editor":
            service["editorial"]["associate_editor"].append(clean_text(item))
        elif sub == "Guest Editor":
            service["editorial"]["guest_editor"].append(clean_text(item))
        elif sub == "Engineering/computer science/informatics journals":
            val = clean_text(item)
            if val not in service["journal_review"]["engineering_cs"]:
                service["journal_review"]["engineering_cs"].append(val)
        elif sub == "Biomedical journals":
            val = clean_text(item)
            if val not in service["journal_review"]["biomedical"]:
                service["journal_review"]["biomedical"].append(val)
        elif sub == "Conference Program Committee and Chair":
            service["conference_committees"].append(clean_text(item))
        elif sub == "Scientific Advisory Group/Board":
            service["advisory_boards"].append(clean_text(item))
        elif sub == "NIH Grant Review":
            service["grant_review"]["nih"].append(clean_text(item))
        elif sub == "NSF Grant Review":
            service["grant_review"]["nsf"].append(clean_text(item))
        elif sub == "Other Grant Review":
            service["grant_review"]["other"].append(clean_text(item))

    cur_lvl = "University"
    for item in paras[idx_pvamu + 1 : idx_asu]:
        if item in {"University", "College", "Department"}:
            cur_lvl = item
            continue
        service["university_service"]["pvamu"].append(f"[{cur_lvl}] {clean_text(item)}")
    cur_lvl = "University"
    for item in paras[idx_asu + 1 : idx_pubs]:
        if item in {"University", "College", "Department"}:
            cur_lvl = item
            continue
        service["university_service"]["asu"].append(f"[{cur_lvl}] {clean_text(item)}")

    # 8. Invited Talks & Selected Presentations (DOCX + _pages/talks.md)
    talks: list[dict[str, Any]] = []
    seen_talk_titles: set[str] = set()
    for t in parse_talks_md(TALKS_MD):
        key = re.sub(r"[^a-z0-9]+", "", t["title"].lower())[:50]
        seen_talk_titles.add(key)
        talks.append(t)

    for raw in paras[idx_talks + 1 : idx_patents]:
        txt = clean_text(raw)
        is_invited = "invited" in txt.lower() or txt.startswith("S. Kim")
        yr_m = re.search(r"\b((?:19|20)\d{2})\b", txt)
        yr = int(yr_m.group(1)) if yr_m else 0
        # Normalize S. Kim invited talks
        key = re.sub(r"[^a-z0-9]+", "", txt.lower())[:50]
        # Check if title already in talks_md
        dup = False
        for sk in seen_talk_titles:
            if sk and sk in re.sub(r"[^a-z0-9]+", "", txt.lower()):
                dup = True
                break
        if not dup and is_invited:
            talks.append(
                {
                    "year": yr,
                    "date": str(yr) if yr else "",
                    "title": txt,
                    "venue": "",
                    "invited": "invited" in txt.lower(),
                }
            )
    talks.sort(key=lambda x: (-int(x.get("year") or 0), x.get("title", "")))

    # 9. Grants
    ongoing_grants = parse_grants_block(paras, idx_ongoing + 1, idx_completed, "ongoing")
    completed_grants = parse_grants_block(paras, idx_completed + 1, len(paras), "completed")
    all_grants = ongoing_grants + completed_grants
    # Sort ongoing first, then descending start_year
    all_grants.sort(
        key=lambda g: (
            0 if g["status"] == "ongoing" else 1,
            -(g.get("start_year") or 0),
            g["title"],
        )
    )

    # 10. Publications Seed (Journals, Conferences, Books, Patents from DOCX + RIS)
    seed_works: list[dict[str, Any]] = []
    for raw in paras[idx_journals + 1 : idx_confs]:
        seed_works.append(parse_citation_line(raw, "journal"))
    for raw in paras[idx_confs + 1 : idx_talks]:
        seed_works.append(parse_citation_line(raw, "conference"))
    for raw in paras[idx_books + 1 : idx_support]:
        seed_works.append(parse_citation_line(raw, "book"))

    ris_patents = parse_ris_patents(ris_path)
    docx_patents = [parse_patent_line(raw) for raw in paras[idx_patents + 1 : idx_books]]
    # Merge RIS patents first (richer metadata & 2026 updates), then non-duplicate DOCX patents
    seen_pat_nums: set[str] = set()
    seen_pat_titles: set[str] = set()
    for p in ris_patents:
        pn = re.sub(r"[^A-Z0-9]", "", p.get("patent_number", "").upper())
        if pn:
            seen_pat_nums.add(pn)
        seen_pat_titles.add(re.sub(r"[^a-z0-9]", "", p["title"].lower())[:40])
        seed_works.append(p)
    for p in docx_patents:
        pn = re.sub(r"[^A-Z0-9]", "", p.get("patent_number", "").upper())
        tk = re.sub(r"[^a-z0-9]", "", p["title"].lower())[:40]
        if (pn and pn in seen_pat_nums) or tk in seen_pat_titles:
            continue
        seed_works.append(p)

    # 11. Curated 2-Page Executive / Consulting Resume Block
    resume_data = {
        "headline": "Chief Scientist, Executive Professor & Computational Systems Biology Director",
        "executive_summary": (
            "Computational systems biologist and AI/bioinformatics leader with 25+ years of academic, "
            "translational research institute, and cross-institutional leadership experience. Directed "
            "computational biology centers at PVAMU and TGen, secured ~$10M in research and training grants "
            "at PVAMU (and contributed to ~$50M in prior multi-institutional awards), authored 125+ "
            "peer-reviewed articles (10,400+ citations), and co-invented granted U.S. bioinformatics patents."
        ),
        "core_competencies": [
            {
                "area": "Computational & AI Methods",
                "items": "Probabilistic Boolean Networks, Differential Dependency Networks (EDDY), Multi-Omics Integration, Single-Cell RNA-seq, Explainable ML/AI Biomarker Discovery",
            },
            {
                "area": "Translational Domains",
                "items": "Oncology (Bladder, Pancreatic, Glioblastoma, Myeloma), Pulmonary Hypertension & Vascular Biology, Neurodegenerative Biomarkers, Precision Nutrition & Microbiome",
            },
            {
                "area": "Leadership & Governance",
                "items": "Research Center Direction, Multi-PI NIH/DOD/NSF/AHA Program Management, Graduate Curriculum Design, Federal Study Section Review (NIH, NSF, DOD, INSERM)",
            },
        ],
        "key_appointments": [
            {"period": "2016 – Present", "role": "Chief Scientist & Executive Professor; Director, CRI Center for Computational Systems Biology", "org": "Prairie View A&M University"},
            {"period": "2011 – 2016", "role": "Associate Professor, Integrated Cancer Genomics Division", "org": "Translational Genomics Research Institute (TGen)"},
            {"period": "2011 – 2016", "role": "Key Faculty, Center for Evolutionary Medicine & Informatics", "org": "Arizona State University (Biodesign Institute)"},
            {"period": "2004 – 2011", "role": "Assistant Professor, Computer Science & Engineering", "org": "Arizona State University"},
            {"period": "2001 – 2003", "role": "Visiting Fellow, Cancer Genetics & Computational Biology", "org": "National Human Genome Research Institute (NIH/NHGRI)"},
        ],
        "selected_grants": [
            {
                "title": "NIH/NIMHD T32: Increasing & Diversifying Future AI-Precision Nutrition Research Workforce",
                "period": "2023 – 2028",
                "role": "Contact PI",
                "partner": "PVAMU & Baylor College of Medicine",
            },
            {
                "title": "Center for Cardiopulmonary Vascular-Brain Research (CCVBR)",
                "period": "2024 – 2028",
                "role": "Co-Investigator",
                "partner": "American Heart Association / U. Pittsburgh",
            },
            {
                "title": "Single-Cell RNA-seq & Network Analysis of Tyvaso in Group 3 Pulmonary Hypertension",
                "period": "2023 – 2026",
                "role": "Co-PI (Sub-PI)",
                "partner": "U. Pittsburgh / United Therapeutics",
            },
            {
                "title": "Engineering Methanotrophy for Carbon Capture and Utilization",
                "period": "2022 – 2024",
                "role": "PI",
                "partner": "Sandia National Laboratories",
            },
            {
                "title": "Development of Classifiers for Novel Bladder Cancer Subtypes (W81XWH-19-1-0149)",
                "period": "2019 – 2024",
                "role": "PI (MPI)",
                "partner": "DOD/CDMRP & Johns Hopkins",
            },
        ],
        "selected_highlights": [
            "Shmulevich I, Dougherty ER, Kim S, Zhang W. Probabilistic Boolean Networks: a rule-based uncertainty model for gene regulatory networks. Bioinformatics. 2002;18(2):261-274. (2,100+ citations)",
            "Choi W, Porten S, Kim S, et al. Identification of distinct basal and luminal subtypes of muscle-invasive bladder cancer. Cancer Cell. 2014;25(2):152-165.",
            "Jung S, Kim S. EDDY: a novel statistical gene set test method to detect differential genetic dependencies. Nucleic Acids Res. 2014;42(7):e60.",
            "Negi V, Yang J, Speyer G, ..., Kim S, Chan SY. Computational repurposing of therapeutic small molecules from cancer to pulmonary hypertension. Science Advances. 2021;7(43):eabh3794.",
            "Tai YY, Yu Q, Tang Y, ..., Kim S, Chan SY. Allele-specific control of lncRNA KMT2E-AS1 promotes hypoxic endothelial pathology in pulmonary hypertension. Science Translational Medicine. 2024;16(729):eadd2029.",
            "US Patent 8,911,940 B2 (2014): Methods of Assessing A Risk Of Cancer Progression; US Patent 7,003,403 B1 (2006): Quantifying Gene Relatedness via Nonlinear Prediction.",
        ],
    }

    cv_data = {
        "education": education,
        "experience": experience_rev,
        "contributions_intro": contrib_intro,
        "contributions_to_science": contrib_themes,
        "teaching": {"pvamu": teaching_pvamu, "asu": teaching_asu},
        "honors": honors,
        "mentoring": mentoring,
        "service": service,
        "talks": talks,
        "resume": resume_data,
    }

    def dump_yml(path: Path, data: Any) -> None:
        path.write_text(
            yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=100),
            encoding="utf-8",
        )

    dump_yml(profile_yml_path, profile_data)
    dump_yml(DATA_DIR / "cv.yml", cv_data)
    dump_yml(DATA_DIR / "grants.yml", all_grants)
    dump_yml(DATA_DIR / "cv_works_seed.yml", seed_works)

    print(
        f"Imported DOCX + RIS -> education={len(education)}, experience={len(experience_rev)}, "
        f"grants={len(all_grants)} (ongoing={sum(1 for g in all_grants if g['status']=='ongoing')}), "
        f"seed_works={len(seed_works)}, talks={len(talks)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
