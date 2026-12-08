# Seungchan Kim, Ph.D. — Consolidated Academic Hub (`dolchan.github.io`)

Live site: **https://dolchan.github.io**

This AcademicPages (Jekyll) site serves as a single source of truth consolidating Dr. Seungchan Kim's CV, 2-page Executive Resume, **MyNCBI Public Bibliography**, **ORCID**, **Google Scholar**, and **ScienCV / Biosketch** resources.

---

## Architecture

- **`_data/profile.yml`**: Bio, title, affiliations, research pillars, current projects, funding totals, and Google Scholar KPI metrics (`citations_total`, `h_index`, `i10_index`).
- **`_data/cv.yml`**: Education, appointments, honors, Contributions to Science, teaching, mentoring, service, invited talks, and curated 2-page Executive Resume sections.
- **`_data/grants.yml`**: Ongoing and completed research & training grants.
- **`_data/cv_works_seed.yml`**: Curated seed works (conferences, books, patents, journal articles) imported from the master CV DOCX and patents RIS.
- **`_data/publications.yml`** & **`_data/sync_report.yml`**: Auto-generated unified bibliography merged across MyNCBI, master CV seed, ORCID, and cached Google Scholar citation counts.
- **`files/`**:
  - `Seungchan_Kim_CV.pdf` — Full Academic CV (auto-generated)
  - `Seungchan_Kim_Resume.pdf` — 2-Page Executive Resume (auto-generated)
  - `Seungchan_Kim_NIH_Biosketch_Draft.pdf` — NIH Biosketch Companion Draft (auto-generated)
  - `publications.bib` / `publications.ris` — Full bibliography exports
  - `orcid_backfill.bib` / `orcid_backfill.ris` — Works missing from ORCID (for 1-click upload to ORCID → ScienCV)
  - `patents.ris` — Patents export
  - Optional official ScienCV exports: drop `files/nih_biosketch.pdf` or `files/nsf_biosketch.pdf` here and links appear automatically on `/biosketch/`.

---

## Maintenance Workflows

### 1. Automated Weekly Sync (GitHub Actions)
`.github/workflows/sync_profiles.yml` runs every Monday at 06:00 UTC (and via manual **Run workflow** in GitHub Actions):
1. Pulls updates from **MyNCBI** and **ORCID** (`scripts/sync_profiles.py --no-scholar`), preserving cached Google Scholar citation metrics.
2. Rebuilds all PDFs (`scripts/build_pdfs.py`) via headless Chromium.
3. Commits and pushes only if `_data/` or `files/` changed.

### 2. Local One-Command Refresh (Including Google Scholar Metrics)
Run from `/Users/sekim/GitHub/dolchan.github.io`:
```bash
./scripts/sync_all.sh
```
This refreshes Google Scholar metrics (`--scholar`), merges MyNCBI + ORCID + `_data/cv_works_seed.yml`, updates `_data/scholar_cache.yml` and `_data/profile.yml`, and regenerates all PDFs and BibTeX/RIS files. Review changes with `git diff --stat` and push when ready.

### 3. Updating Curated CV Sections (Grants, Teaching, Mentoring, Service)
Edit `_data/cv.yml`, `_data/grants.yml`, or `_data/profile.yml` directly (or re-run `python3 scripts/import_cv_docx.py` if updating from a new local DOCX), then run `python3 scripts/build_pdfs.py`.

### 4. Keeping ORCID & ScienCV Synchronized
1. Download `files/orcid_backfill.bib` (or visit `/biosketch/`).
2. In **ORCID** (`0000-0003-4183-4338`) → **Works** → **+ Add** → **Add BibTeX**, upload `orcid_backfill.bib`.
3. Refresh your **ScienCV** Common Forms biosketch (which pulls directly from ORCID and MyNCBI).

### 5. Local Jekyll Preview
```bash
bundle exec jekyll serve -l -H localhost
```
