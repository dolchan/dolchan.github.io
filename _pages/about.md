---
permalink: /
title: "Seungchan Kim, Ph.D."
excerpt: "Chief Scientist & Executive Professor · Director, CRI Center for Computational Systems Biology"
author_profile: true
redirect_from:
  - /about/
  - /about.html
---

{% assign p = site.data.profile %}
{% assign sr = site.data.sync_report %}
{% assign ongoing_grants = site.data.grants | where: "status", "ongoing" %}
{% assign patents = site.data.publications | where: "category", "patent" %}

<p class="hub-lead"><strong>{{ p.role }}</strong> &middot; {{ p.director_title }}<br>
{{ p.department }}, {{ p.college }}, {{ p.institution }}</p>

<div class="hub-download-bar" role="navigation" aria-label="Curriculum vitae and biosketch downloads">
  <a class="hub-btn hub-btn--primary" href="{{ site.baseurl }}/files/Seungchan_Kim_CV.pdf"><i class="fas fa-file-pdf" aria-hidden="true"></i> Curriculum Vitae (PDF)</a>
  <a class="hub-btn" href="{{ site.baseurl }}/files/Seungchan_Kim_Resume.pdf"><i class="fas fa-file-lines" aria-hidden="true"></i> Executive Resume (PDF)</a>
  <a class="hub-btn" href="{{ site.baseurl }}/biosketch/"><i class="fas fa-id-card" aria-hidden="true"></i> ScienCV &amp; Biosketch</a>
</div>

<div class="hub-stats-strip" aria-label="Academic impact summary">
  <div class="hub-stat">
    <div class="hub-stat-value">{{ sr.counts.unified_total }}</div>
    <div class="hub-stat-label"><a href="{{ site.baseurl }}/publications/">Consolidated Works</a></div>
  </div>
  {% if p.metrics.citations_total %}
  <div class="hub-stat">
    <div class="hub-stat-value">{% assign c_num = p.metrics.citations_total | plus: 0 %}{% if c_num >= 1000 %}{{ c_num | divided_by: 1000 }},{% assign rem = c_num | modulo: 1000 %}{% if rem < 10 %}00{% elsif rem < 100 %}0{% endif %}{{ rem }}{% else %}{{ c_num }}{% endif %}</div>
    <div class="hub-stat-label">Scholar Citations</div>
  </div>
  <div class="hub-stat">
    <div class="hub-stat-value">{{ p.metrics.h_index }} / {{ p.metrics.i10_index }}</div>
    <div class="hub-stat-label">h-index / i10-index</div>
  </div>
  {% endif %}
  <div class="hub-stat">
    <div class="hub-stat-value">{{ p.funding_summary.pvamu_secured_total }}</div>
    <div class="hub-stat-label"><a href="{{ site.baseurl }}/grants/">PVAMU Funding ({{ ongoing_grants.size }} Active)</a></div>
  </div>
  <div class="hub-stat">
    <div class="hub-stat-value">{{ patents.size }}</div>
    <div class="hub-stat-label"><a href="{{ site.baseurl }}/publications/?category=patent">Patents &amp; Filings</a></div>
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
