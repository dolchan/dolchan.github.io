---
permalink: /
title: "Seungchan Kim, Ph.D."
excerpt: "Chief Scientist & Executive Professor · Director, CRI Center for Computational Systems Biology"
author_profile: true
redirect_from:
  - /about/
  - /about.html
---

{% include base_path %}
{% assign p = site.data.profile %}
{% assign sr = site.data.sync_report %}
{% assign ongoing_grants = site.data.grants | where: "status", "ongoing" %}
{% assign patents = site.data.publications | where: "category", "patent" %}

<p class="hub-item-authors"><strong>{{ p.role }}</strong> &middot; {{ p.director_title }}<br>
{{ p.department }}, {{ p.college }}, {{ p.institution }}</p>

<div class="hub-download-bar" role="navigation" aria-label="Quick downloads and profiles">
  <a class="hub-btn hub-btn--primary" href="{{ site.baseurl }}/files/Seungchan_Kim_CV.pdf"><i class="fas fa-file-pdf" aria-hidden="true"></i> Full Academic CV (PDF)</a>
  <a class="hub-btn" href="{{ site.baseurl }}/files/Seungchan_Kim_Resume.pdf"><i class="fas fa-file-lines" aria-hidden="true"></i> 2-Page Resume (PDF)</a>
  <a class="hub-btn" href="{{ site.baseurl }}/biosketch/"><i class="fas fa-id-card" aria-hidden="true"></i> ScienCV &amp; Biosketch</a>
  <a class="hub-btn" href="{{ p.links.orcid }}" target="_blank" rel="noopener"><i class="ai ai-orcid" aria-hidden="true"></i> ORCID</a>
  <a class="hub-btn" href="{{ p.links.myncbi }}" target="_blank" rel="noopener"><i class="ai ai-pubmed" aria-hidden="true"></i> MyNCBI</a>
  <a class="hub-btn" href="{{ p.links.googlescholar }}" target="_blank" rel="noopener"><i class="ai ai-google-scholar" aria-hidden="true"></i> Google Scholar</a>
</div>

<div class="hub-metrics-grid" aria-label="Academic impact summary">
  <div class="hub-metric-card">
    <div class="hub-metric-value">{{ sr.counts.unified_total }}</div>
    <div class="hub-metric-label"><a href="{{ site.baseurl }}/publications/">Consolidated Works</a></div>
  </div>
  {% if p.metrics.citations_total %}
  <div class="hub-metric-card">
    <div class="hub-metric-value">{{ p.metrics.citations_total }}</div>
    <div class="hub-metric-label">Google Scholar Citations</div>
  </div>
  <div class="hub-metric-card">
    <div class="hub-metric-value">{{ p.metrics.h_index }} / {{ p.metrics.i10_index }}</div>
    <div class="hub-metric-label">h-index / i10-index</div>
  </div>
  {% endif %}
  <div class="hub-metric-card">
    <div class="hub-metric-value">{{ p.funding_summary.pvamu_secured_total }}</div>
    <div class="hub-metric-label"><a href="{{ site.baseurl }}/grants/">PVAMU Funding ({{ ongoing_grants.size }} Active)</a></div>
  </div>
  <div class="hub-metric-card">
    <div class="hub-metric-value">{{ patents.size }}</div>
    <div class="hub-metric-label"><a href="{{ site.baseurl }}/publications/?category=patent">Patents &amp; Filings</a></div>
  </div>
</div>

<h2>Biography &amp; Research Mission</h2>
{% for para in p.summary_paragraphs %}
<p>{{ para }}</p>
{% endfor %}

<h2>Research Pillars</h2>
<div class="hub-pillars-grid">
  {% for pillar in p.research_pillars %}
  <div class="hub-pillar-card">
    <h3>{{ pillar.title }}</h3>
    <p>{{ pillar.description }}</p>
  </div>
  {% endfor %}
</div>

<h2>Active &amp; Recent Research Programs</h2>
<ul>
  {% for proj in p.current_projects %}
  <li><strong>{{ proj.title }}</strong> — {{ proj.partners }} (<em>{{ proj.sponsor }}</em>)</li>
  {% endfor %}
</ul>
<p><a href="{{ site.baseurl }}/grants/">Explore all {{ site.data.grants.size }} funded research &amp; training grants &rarr;</a></p>

<h2>Recent News &amp; Announcements</h2>
<ul>
  {% for post in site.posts limit:3 %}
  <li><strong>{{ post.date | date: "%Y-%m-%d" }}</strong>: <a href="{{ site.baseurl }}{{ post.url }}">{{ post.title }}</a></li>
  {% endfor %}
</ul>
<p><a href="{{ site.baseurl }}/talks/">View invited talks &amp; presentations &rarr;</a></p>
