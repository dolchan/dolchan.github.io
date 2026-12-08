---
layout: archive
title: "Invited Talks & Presentations"
permalink: /talks/
author_profile: true
---

{% include base_path %}

<p>Selected invited seminars, workshops, and keynote presentations consolidated from CV records. For full refereed conference proceedings, see the <a href="{{ site.baseurl }}/publications/?category=conference">Publications Directory</a>.</p>

<div class="hub-list">
  {% for t in site.data.cv.talks %}
  <article class="hub-item-card">
    <div class="hub-timeline-row" style="border-bottom: 0; padding: 0;">
      <div class="hub-timeline-date">{{ t.date | default: t.year }}</div>
      <div class="hub-timeline-body">
        <strong>{{ t.title }}</strong>
        {% if t.venue %}<div class="hub-item-venue" style="margin-bottom: 0;">{{ t.venue }}</div>{% endif %}
      </div>
    </div>
  </article>
  {% endfor %}
</div>
