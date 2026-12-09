---
layout: archive
title: "Executive Resume"
permalink: /resume/
author_profile: true
---

{% assign p = site.data.profile %}
{% assign r = site.data.cv.resume %}
{% assign sr = site.data.sync_report %}

<p class="hub-lead"><strong>{{ r.headline }}</strong></p>

<div class="hub-download-bar" role="navigation" aria-label="Resume actions">
  <a class="hub-btn hub-btn--primary" href="{{ site.baseurl }}/files/Seungchan_Kim_Resume.pdf"><i class="fas fa-file-pdf" aria-hidden="true"></i> Download 2-Page Resume (PDF)</a>
  <a class="hub-btn" href="{{ site.baseurl }}/cv/"><i class="fas fa-scroll" aria-hidden="true"></i> Full Academic CV</a>
  <a class="hub-btn" href="{{ site.baseurl }}/files/Seungchan_Kim_CV.pdf"><i class="fas fa-download" aria-hidden="true"></i> Full CV PDF</a>
</div>

<div class="hub-stats-strip" aria-label="Executive metrics">
  <div class="hub-stat">
    <div class="hub-stat-value">{{ sr.counts.unified_total }}+</div>
    <div class="hub-stat-label">Consolidated Works</div>
  </div>
  <div class="hub-stat">
    <div class="hub-stat-value">{% if p.metrics.citations_total %}{% assign c_num = p.metrics.citations_total | plus: 0 %}{% if c_num >= 1000 %}{{ c_num | divided_by: 1000 }},{% assign rem = c_num | modulo: 1000 %}{% if rem < 10 %}00{% elsif rem < 100 %}0{% endif %}{{ rem }}{% else %}{{ c_num }}{% endif %}{% else %}10,400+{% endif %}</div>
    <div class="hub-stat-label">Citations (h-index {{ p.metrics.h_index | default: 33 }})</div>
  </div>
  <div class="hub-stat">
    <div class="hub-stat-value">{{ p.funding_summary.pvamu_secured_total }} / {{ p.funding_summary.prior_tgen_asu_total }}</div>
    <div class="hub-stat-label">PVAMU / Prior Funding</div>
  </div>
  <div class="hub-stat">
    <div class="hub-stat-value">2 Granted / 5 Pending</div>
    <div class="hub-stat-label">US Patents</div>
  </div>
</div>

<h2>Executive Summary</h2>
<p>{{ r.executive_summary }}</p>

<h2>Core Technical &amp; Leadership Competencies</h2>
<div class="hub-pillars-grid">
  {% for comp in r.core_competencies %}
  <div class="hub-pillar-card">
    <h3>{{ comp.area }}</h3>
    <p>{{ comp.items }}</p>
  </div>
  {% endfor %}
</div>

<h2>Key Leadership &amp; Academic Appointments</h2>
{% for appt in r.key_appointments %}
<div class="hub-timeline-row">
  <div class="hub-timeline-date">{{ appt.period }}</div>
  <div class="hub-timeline-body"><strong>{{ appt.role }}</strong>, {{ appt.org }}</div>
</div>
{% endfor %}

<h2>Highlighted Research &amp; Training Grants</h2>
<ul>
  {% for g in r.selected_grants %}
  <li><strong>{{ g.title }}</strong> ({{ g.period }}) — <em>{{ g.role }}</em>, {{ g.partner }}</li>
  {% endfor %}
</ul>

<h2>Selected Landmark Publications &amp; Patents</h2>
<ul>
  {% for s in r.selected_highlights %}
  <li>{{ s }}</li>
  {% endfor %}
</ul>

<h2>Education</h2>
{% for ed in site.data.cv.education %}
<div class="hub-timeline-row">
  <div class="hub-timeline-date">{{ ed.period }}</div>
  <div class="hub-timeline-body"><strong>{{ ed.degree }}</strong>, {{ ed.institution }}</div>
</div>
{% endfor %}
