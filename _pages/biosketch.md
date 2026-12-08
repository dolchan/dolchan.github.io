---
layout: archive
title: "ScienCV, Biosketch & Profile Sync Hub"
permalink: /biosketch/
author_profile: true
---

{% include base_path %}
{% assign p = site.data.profile %}
{% assign sr = site.data.sync_report %}
{% assign has_official_nih = site.static_files | where: "path", "/files/nih_biosketch.pdf" %}
{% assign has_official_nsf = site.static_files | where: "path", "/files/nsf_biosketch.pdf" %}

<p>Because <strong>ScienCV</strong> pulls works directly from <strong>ORCID</strong> and <strong>MyNCBI</strong>, keeping those profiles synchronized with this GitHub Pages repository keeps your CV, resume, and federal biosketches aligned from one central hub.</p>

<div class="hub-download-bar" role="navigation" aria-label="Biosketch and backfill downloads">
  <a class="hub-btn hub-btn--primary" href="{{ site.baseurl }}/files/Seungchan_Kim_NIH_Biosketch_Draft.pdf"><i class="fas fa-file-pdf" aria-hidden="true"></i> NIH Biosketch Companion Draft (PDF)</a>
  {% if has_official_nih.size > 0 %}
  <a class="hub-btn hub-btn--primary" href="{{ site.baseurl }}/files/nih_biosketch.pdf"><i class="fas fa-file-shield" aria-hidden="true"></i> Official ScienCV NIH Biosketch (PDF)</a>
  {% endif %}
  {% if has_official_nsf.size > 0 %}
  <a class="hub-btn hub-btn--primary" href="{{ site.baseurl }}/files/nsf_biosketch.pdf"><i class="fas fa-file-shield" aria-hidden="true"></i> Official ScienCV NSF Biosketch (PDF)</a>
  {% endif %}
  <a class="hub-btn" href="{{ site.baseurl }}/files/orcid_backfill.bib"><i class="fas fa-upload" aria-hidden="true"></i> ORCID Backfill BibTeX ({{ sr.counts.missing_from_orcid }})</a>
  <a class="hub-btn" href="{{ site.baseurl }}/files/orcid_backfill.ris"><i class="fas fa-file-export" aria-hidden="true"></i> ORCID Backfill RIS</a>
  <a class="hub-btn" href="https://www.ncbi.nlm.nih.gov/sciencv/" target="_blank" rel="noopener"><i class="fas fa-external-link-alt" aria-hidden="true"></i> Open ScienCV</a>
</div>

<h2>External Profile Reconciliation</h2>
<p>Last automated check: <strong>{{ sr.last_updated }}</strong> (content hash <code>{{ sr.content_hash }}</code>).</p>

<div tabindex="0" role="region" aria-labelledby="sync-table-cap" class="table-wrapper">
  <table>
    <caption id="sync-table-cap">Cross-Platform Profile Coverage Summary</caption>
    <thead>
      <tr>
        <th scope="col">Source Profile</th>
        <th scope="col">Role in Hub</th>
        <th scope="col">Records Found</th>
        <th scope="col">Sync Mode</th>
        <th scope="col">Direct Link</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <th scope="row">MyNCBI Bibliography</th>
        <td data-label="Role">Authoritative PubMed &amp; bibliography feed</td>
        <td data-label="Records">{{ sr.counts.myncbi }}</td>
        <td data-label="Sync">Weekly GitHub Action + CLI</td>
        <td data-label="Link"><a href="{{ p.links.myncbi }}" target="_blank" rel="noopener">Open MyNCBI</a></td>
      </tr>
      <tr>
        <th scope="row">ORCID (<code>{{ p.links.orcid_id }}</code>)</th>
        <td data-label="Role">Public works, education ({{ sr.counts.orcid_educations }}), employment ({{ sr.counts.orcid_employments }}), peer review ({{ sr.counts.orcid_peer_reviews }})</td>
        <td data-label="Records">{{ sr.counts.orcid }} works</td>
        <td data-label="Sync">Weekly GitHub Action + CLI</td>
        <td data-label="Link"><a href="{{ p.links.orcid }}" target="_blank" rel="noopener">Open ORCID</a></td>
      </tr>
      <tr>
        <th scope="row">Master CV &amp; Patents Seed</th>
        <td data-label="Role">Grants ({{ site.data.grants.size }}), patents, books, conferences, teaching, mentoring</td>
        <td data-label="Records">{{ sr.counts.cv_seed }} works</td>
        <td data-label="Sync">Versioned in <code>_data/</code></td>
        <td data-label="Link"><a href="{{ site.baseurl }}/cv/">View Full CV</a></td>
      </tr>
      <tr>
        <th scope="row">Google Scholar</th>
        <td data-label="Role">Profile h-index ({{ p.metrics.h_index }}), total citations ({{ p.metrics.citations_total }}), per-paper counts</td>
        <td data-label="Records">{{ sr.counts.scholar_matched }} matched works</td>
        <td data-label="Sync">Local CLI (<code>./scripts/sync_all.sh</code>)</td>
        <td data-label="Link"><a href="{{ p.links.googlescholar }}" target="_blank" rel="noopener">Open Scholar</a></td>
      </tr>
      <tr>
        <th scope="row">ScienCV (NIH / NSF)</th>
        <td data-label="Role">Consumes ORCID + MyNCBI for Common Forms</td>
        <td data-label="Records">{{ sr.counts.unified_total }} unified works</td>
        <td data-label="Sync">Backfill via ORCID BibTeX</td>
        <td data-label="Link"><a href="https://www.ncbi.nlm.nih.gov/sciencv/" target="_blank" rel="noopener">Open ScienCV</a></td>
      </tr>
    </tbody>
  </table>
</div>

<h2>How to Backfill Missing Works into ORCID &amp; ScienCV</h2>
<p>Currently <strong>{{ sr.counts.missing_from_orcid }}</strong> verified works from your MyNCBI bibliography or master CV are not yet listed on your public ORCID record (plus {{ sr.counts.orcid_fundings }} funding awards on ORCID). To batch-import them into ORCID in under 2 minutes:</p>
<ol>
  <li>Download <a href="{{ site.baseurl }}/files/orcid_backfill.bib"><code>orcid_backfill.bib</code></a> (contains the {{ sr.counts.missing_from_orcid }} works missing from ORCID).</li>
  <li>Sign in to <a href="{{ p.links.orcid }}" target="_blank" rel="noopener">ORCID</a> &rarr; <strong>Works</strong> &rarr; <strong>+ Add</strong> &rarr; <strong>Add BibTeX</strong>, upload <code>orcid_backfill.bib</code>, and save.</li>
  <li>In <strong>ScienCV</strong>, link your ORCID iD and refresh your NIH/NSF Biographical Sketch — newly added ORCID works and your MyNCBI bibliography appear automatically.</li>
  <li>Optionally export your finalized ScienCV PDFs to <code>files/nih_biosketch.pdf</code> and <code>files/nsf_biosketch.pdf</code> in the GitHub repo, and download links will appear automatically at the top of this page.</li>
</ol>

{% if sr.missing_from_orcid_sample.size > 0 %}
<details class="hub-details">
  <summary>Preview works currently missing from ORCID (first {{ sr.missing_from_orcid_sample.size }} of {{ sr.counts.missing_from_orcid }})</summary>
  <ul>
    {% for item in sr.missing_from_orcid_sample %}
    <li><strong>{{ item.title }}</strong>{% if item.year %} ({{ item.year }}){% endif %} — <em>{{ item.category }}</em>{% if item.doi %} · DOI: {{ item.doi }}{% endif %}{% if item.pmid %} · PMID: {{ item.pmid }}{% endif %}</li>
    {% endfor %}
  </ul>
</details>
{% endif %}
