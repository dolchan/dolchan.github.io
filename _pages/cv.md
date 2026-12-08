---
layout: archive
title: "Curriculum Vitae"
permalink: /cv/
author_profile: true
---

{% include base_path %}
{% assign p = site.data.profile %}
{% assign cv = site.data.cv %}
{% assign ongoing_grants = site.data.grants | where: "status", "ongoing" %}
{% assign completed_grants = site.data.grants | where: "status", "completed" %}

<div class="hub-download-bar" role="navigation" aria-label="CV and Resume exports">
  <a class="hub-btn hub-btn--primary" href="{{ site.baseurl }}/files/Seungchan_Kim_CV.pdf"><i class="fas fa-file-pdf" aria-hidden="true"></i> Download Full CV (PDF)</a>
  <a class="hub-btn" href="{{ site.baseurl }}/resume/"><i class="fas fa-id-badge" aria-hidden="true"></i> Executive 2-Page Resume</a>
  <a class="hub-btn" href="{{ site.baseurl }}/files/Seungchan_Kim_Resume.pdf"><i class="fas fa-download" aria-hidden="true"></i> Resume PDF</a>
  <a class="hub-btn" href="{{ site.baseurl }}/files/publications.bib"><i class="fas fa-book" aria-hidden="true"></i> BibTeX ({{ site.data.publications.size }})</a>
  <button type="button" class="hub-btn" onclick="window.print()"><i class="fas fa-print" aria-hidden="true"></i> Print Page</button>
</div>

<nav class="hub-cv-toc" aria-label="Curriculum Vitae sections">
  <a href="#education">Education</a>
  <a href="#appointments">Appointments</a>
  <a href="#honors">Honors</a>
  <a href="#contributions">Contributions to Science</a>
  <a href="#grants-summary">Research Support</a>
  <a href="#teaching-summary">Teaching</a>
  <a href="#mentoring">Mentoring</a>
  <a href="#service">Service</a>
  <a href="#outputs">Publications &amp; Talks</a>
</nav>

<h2 id="education">Education &amp; Training</h2>
{% for ed in cv.education %}
<div class="hub-timeline-row">
  <div class="hub-timeline-date">{{ ed.period }}</div>
  <div class="hub-timeline-body">
    <strong>{{ ed.institution }}</strong> — {{ ed.degree }}
    {% for d in ed.details %}<br><span class="hub-item-venue">{{ d }}</span>{% endfor %}
  </div>
</div>
{% endfor %}

<h2 id="appointments">Academic &amp; Research Appointments</h2>
{% for exp in cv.experience %}
<div class="hub-timeline-row">
  <div class="hub-timeline-date">{{ exp.period }}</div>
  <div class="hub-timeline-body">{{ exp.appointment }}</div>
</div>
{% endfor %}

<h2 id="honors">Honors &amp; Awards</h2>
{% for h in cv.honors %}
<div class="hub-timeline-row">
  <div class="hub-timeline-date">{{ h.date }}</div>
  <div class="hub-timeline-body">{{ h.award }}</div>
</div>
{% endfor %}

<h2 id="contributions">Contributions to Science</h2>
<p>{{ cv.contributions_intro }}</p>
{% for c in cv.contributions_to_science %}
<details class="hub-details" {% if forloop.first %}open{% endif %}>
  <summary>{{ forloop.index }}. {{ c.title }}</summary>
  <p>{{ c.narrative }}</p>
  {% if c.key_citations.size > 0 %}
  <ul>
    {% for cit in c.key_citations %}
    <li>{{ cit }}</li>
    {% endfor %}
  </ul>
  {% endif %}
</details>
{% endfor %}

<h2 id="grants-summary">Research Support Overview</h2>
<p>Secured <strong>{{ p.funding_summary.pvamu_secured_total }}</strong> at PVAMU ({{ p.funding_summary.pvamu_secured_breakdown }}) across {{ p.funding_summary.pvamu_proposals_submitted }} submitted proposals, following participation in {{ p.funding_summary.prior_tgen_asu_grants }} multi-institutional grants totaling <strong>{{ p.funding_summary.prior_tgen_asu_total }}</strong> at TGen and ASU. <a href="{{ site.baseurl }}/grants/">View interactive Research Support directory ({{ site.data.grants.size }} grants) &rarr;</a></p>

<h3>Ongoing Research Support ({{ ongoing_grants.size }})</h3>
<ul>
  {% for g in ongoing_grants %}
  <li><strong>{{ g.title }}</strong> ({{ g.period }}) — {{ g.agency }} | PI: {{ g.pi }} | Role: <strong>{{ g.role }}</strong></li>
  {% endfor %}
</ul>

<details class="hub-details">
  <summary>Completed Research Support ({{ completed_grants.size }} grants)</summary>
  <ul>
    {% for g in completed_grants %}
    <li><strong>{{ g.title }}</strong> ({{ g.period }}) — {{ g.agency }} | PI: {{ g.pi }} | Role: <strong>{{ g.role }}</strong></li>
    {% endfor %}
  </ul>
</details>

<h2 id="teaching-summary">Teaching Experience</h2>
<p>Graduate and undergraduate instruction in Bioinformatics, Computational Systems Biology, Gene Regulatory Networks, Data Structures, and Engineering Design. <a href="{{ site.baseurl }}/teaching/">View full course history &rarr;</a></p>
<ul>
  {% for t in cv.teaching.pvamu %}
  <li><strong>{{ t.code }}:</strong> {{ t.title }} ({{ t.terms }})</li>
  {% endfor %}
  {% for t in cv.teaching.asu limit:2 %}
  <li><strong>{{ t.code }}:</strong> {{ t.title }} ({{ t.terms }})</li>
  {% endfor %}
</ul>

<h2 id="mentoring">Mentoring &amp; Advising</h2>
<details class="hub-details">
  <summary>Postdoctoral Fellows ({{ cv.mentoring.postdocs.size }}), Ph.D. ({{ cv.mentoring.phd_students.size }}), M.S. ({{ cv.mentoring.ms_students.size }}), &amp; Undergraduates ({{ cv.mentoring.undergraduates.size }})</summary>
  <h3>Postdoctoral Fellows Supervised</h3>
  <ul>{% for m in cv.mentoring.postdocs %}<li><strong>{{ m.name }}</strong>{% if m.affiliation %} — {{ m.affiliation }}{% endif %}</li>{% endfor %}</ul>
  <h3>Ph.D. Dissertations Supervised</h3>
  <ul>{% for m in cv.mentoring.phd_students %}<li><strong>{{ m.name }}</strong>{% if m.affiliation %} — {{ m.affiliation }}{% endif %}</li>{% endfor %}</ul>
  <h3>M.S. Theses Supervised</h3>
  <ul>{% for m in cv.mentoring.ms_students %}<li><strong>{{ m.name }}</strong>{% if m.affiliation %} — {{ m.affiliation }}{% endif %}</li>{% endfor %}</ul>
  <h3>Undergraduate Researchers (FURI)</h3>
  <ul>{% for m in cv.mentoring.undergraduates %}<li>{{ m.name }} ({{ m.major }})</li>{% endfor %}</ul>
</details>

<h2 id="service">Professional, Editorial &amp; University Service</h2>
<details class="hub-details">
  <summary>Editorial Boards, NIH/NSF/International Study Sections, Journal Reviews &amp; University Committees</summary>
  <h3>Professional Societies</h3>
  <ul>{% for s in cv.service.societies %}<li>{{ s }}</li>{% endfor %}</ul>
  <h3>Editorial Roles</h3>
  <ul>
    {% for e in cv.service.editorial.associate_editor %}<li>Associate Editor: {{ e }}</li>{% endfor %}
    {% for e in cv.service.editorial.guest_editor %}<li>Guest Editor: {{ e }}</li>{% endfor %}
  </ul>
  <h3>NIH, NSF &amp; International Grant Review Panels</h3>
  <ul>
    {% for r in cv.service.grant_review.nih %}<li>NIH: {{ r }}</li>{% endfor %}
    {% for r in cv.service.grant_review.nsf %}<li>NSF: {{ r }}</li>{% endfor %}
    {% for r in cv.service.grant_review.other %}<li>Other: {{ r }}</li>{% endfor %}
  </ul>
  <h3>Journal Reviewing &amp; Conference Program Committees</h3>
  <p><strong>Engineering/CS/Informatics:</strong> {{ cv.service.journal_review.engineering_cs | join: ", " }}</p>
  <p><strong>Biomedical Journals:</strong> {{ cv.service.journal_review.biomedical | join: ", " }}</p>
  <p><strong>Conference Committees:</strong> {{ cv.service.conference_committees | join: "; " }}</p>
  <h3>University Service (PVAMU &amp; ASU)</h3>
  <ul>
    {% for u in cv.service.university_service.pvamu %}<li>PVAMU {{ u }}</li>{% endfor %}
    {% for u in cv.service.university_service.asu %}<li>ASU {{ u }}</li>{% endfor %}
  </ul>
</details>

<h2 id="outputs">Publications, Patents &amp; Invited Talks</h2>
<ul>
  <li><a href="{{ site.baseurl }}/publications/">Interactive Publications &amp; Patents Directory ({{ site.data.publications.size }} works)</a></li>
  <li><a href="{{ site.baseurl }}/talks/">Invited Talks &amp; Presentations ({{ cv.talks.size }} talks)</a></li>
  <li><a href="{{ site.baseurl }}/biosketch/">NIH/NSF Biosketch &amp; ScienCV Synchronization Hub</a></li>
</ul>
