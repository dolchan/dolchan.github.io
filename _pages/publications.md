---
layout: archive
title: "Publications & Patents"
permalink: /publications/
author_profile: true
enable_directory_js: true
---

{% include base_path %}
{% assign p = site.data.profile %}
{% assign sr = site.data.sync_report %}
{% assign journals = site.data.publications | where: "category", "journal" %}
{% assign confs = site.data.publications | where: "category", "conference" %}
{% assign patents = site.data.publications | where: "category", "patent" %}
{% assign books = site.data.publications | where: "category", "book" %}

<p>Unified bibliography consolidated from <a href="{{ p.links.myncbi }}" target="_blank" rel="noopener">MyNCBI ({{ sr.counts.myncbi }})</a>, <a href="{{ p.links.orcid }}" target="_blank" rel="noopener">ORCID ({{ sr.counts.orcid }})</a>, master CV records, and <a href="{{ p.links.googlescholar }}" target="_blank" rel="noopener">Google Scholar</a> citation counts (last synced {{ sr.last_updated }}).</p>

<div class="hub-download-bar" role="navigation" aria-label="Bibliography exports">
  <a class="hub-btn hub-btn--primary" href="{{ site.baseurl }}/files/publications.bib"><i class="fas fa-file-code" aria-hidden="true"></i> Download All BibTeX</a>
  <a class="hub-btn" href="{{ site.baseurl }}/files/publications.ris"><i class="fas fa-file-export" aria-hidden="true"></i> Download All RIS</a>
  <a class="hub-btn" href="{{ site.baseurl }}/files/patents.ris"><i class="fas fa-certificate" aria-hidden="true"></i> Patents RIS</a>
  <a class="hub-btn" href="{{ site.baseurl }}/biosketch/"><i class="ai ai-orcid" aria-hidden="true"></i> ORCID Backfill ({{ sr.counts.missing_from_orcid }})</a>
</div>

<div data-directory-root data-item-noun="works">
  <div class="hub-filter-bar" role="search" aria-label="Filter publications and patents">
    <div class="hub-filter-row">
      <div class="hub-field">
        <label for="pub-search">Search title, author, venue, DOI, or PMID</label>
        <input id="pub-search" type="search" data-filter-search placeholder="e.g. bladder, PBN, EDDY, Chan, 2024...">
      </div>
      <div class="hub-field" style="flex: 0 1 150px;">
        <label for="pub-source">Profile Source</label>
        <select id="pub-source" data-filter-source>
          <option value="all">All sources</option>
          <option value="myncbi">MyNCBI ({{ sr.counts.myncbi }})</option>
          <option value="orcid">ORCID ({{ sr.counts.orcid }})</option>
          <option value="cv">Master CV ({{ sr.counts.cv_seed }})</option>
          <option value="scholar">Matched Scholar ({{ sr.counts.scholar_matched }})</option>
        </select>
      </div>
      <div class="hub-field" style="flex: 0 1 165px;">
        <label for="pub-sort">Sort order</label>
        <select id="pub-sort" data-filter-sort>
          <option value="year-desc">Newest first</option>
          <option value="year-asc">Oldest first</option>
          <option value="citations-desc">Most cited</option>
        </select>
      </div>
    </div>
    <div class="hub-pill-group" role="group" aria-label="Filter by work category">
      <button type="button" class="hub-pill" data-filter-pill="all" aria-pressed="true">All ({{ site.data.publications.size }})</button>
      <button type="button" class="hub-pill" data-filter-pill="journal" aria-pressed="false">Journal Articles ({{ journals.size }})</button>
      <button type="button" class="hub-pill" data-filter-pill="conference" aria-pressed="false">Conference ({{ confs.size }})</button>
      <button type="button" class="hub-pill" data-filter-pill="patent" aria-pressed="false">Patents ({{ patents.size }})</button>
      <button type="button" class="hub-pill" data-filter-pill="book" aria-pressed="false">Books/Chapters ({{ books.size }})</button>
      <button type="button" class="hub-pill" data-filter-pill="preprint" aria-pressed="false">Preprints</button>
    </div>
  </div>

  <p class="hub-status-line" data-filter-status aria-live="polite">Showing {{ site.data.publications.size }} of {{ site.data.publications.size }} works</p>

  <div class="hub-list" data-directory-list>
    {% for pub in site.data.publications %}
    <article class="hub-item-card"
      data-directory-item
      data-category="{{ pub.category }}"
      data-year="{{ pub.year | default: 0 }}"
      data-citations="{{ pub.citations | default: 0 }}"
      data-sources="{{ pub.sources | join: ',' }}"
      data-search="{{ pub.title | escape }} {{ pub.authors | escape }} {{ pub.venue | escape }} {{ pub.year }} {{ pub.doi }} {{ pub.pmid }} {{ pub.patent_number }}">
      <h2 class="hub-item-title">{{ pub.title }}</h2>
      {% if pub.authors %}<div class="hub-item-authors">{{ pub.authors }}</div>{% endif %}
      <div class="hub-item-venue">
        {% if pub.venue %}<em>{{ pub.venue }}</em>{% endif %}
        {% if pub.year %} ({{ pub.year }}){% endif %}
        {% if pub.volume_issue_pages %}, {{ pub.volume_issue_pages }}{% endif %}
        {% if pub.patent_number %} &middot; <strong>{{ pub.patent_number }}</strong>{% if pub.patent_status %} ({{ pub.patent_status }}){% endif %}{% endif %}
      </div>
      <div class="hub-item-meta">
        <span class="hub-badge">{{ pub.category }}</span>
        {% if pub.citations and pub.citations > 0 %}
        <span class="hub-badge hub-badge--citations">Cited by {{ pub.citations }}</span>
        {% endif %}
        {% if pub.doi %}<a href="https://doi.org/{{ pub.doi }}" target="_blank" rel="noopener">DOI</a>{% endif %}
        {% if pub.pmid %}<a href="https://pubmed.ncbi.nlm.nih.gov/{{ pub.pmid }}/" target="_blank" rel="noopener">PMID:{{ pub.pmid }}</a>{% endif %}
        {% if pub.pmcid %}<a href="https://pmc.ncbi.nlm.nih.gov/articles/{{ pub.pmcid }}/" target="_blank" rel="noopener">{{ pub.pmcid }}</a>{% endif %}
        {% for src in pub.sources %}
        <span class="hub-badge hub-badge--source">{{ src }}</span>
        {% endfor %}
      </div>
      {% if pub.bibtex %}
      <details class="hub-details hub-details--compact">
        <summary>BibTeX</summary>
        <pre id="bib-{{ pub.id }}" class="hub-bib-pre">{{ pub.bibtex }}</pre>
        <button type="button" class="hub-btn hub-copy-btn" data-copy-bibtex="bib-{{ pub.id }}">Copy BibTeX</button>
      </details>
      {% endif %}
    </article>
    {% endfor %}
  </div>
</div>
