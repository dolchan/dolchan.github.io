---
layout: archive
title: "Teaching & Mentoring"
permalink: /teaching/
author_profile: true
---

{% include base_path %}
{% assign cv = site.data.cv %}

<h2>Prairie View A&amp;M University (2017–Present)</h2>
<div tabindex="0" role="region" aria-labelledby="pvamu-courses-cap" class="table-wrapper">
  <table>
    <caption id="pvamu-courses-cap">Graduate Courses Taught at Prairie View A&amp;M University</caption>
    <thead>
      <tr>
        <th scope="col">Course</th>
        <th scope="col">Title</th>
        <th scope="col">Level</th>
        <th scope="col">Terms</th>
      </tr>
    </thead>
    <tbody>
      {% for c in cv.teaching.pvamu %}
      <tr>
        <th scope="row">{{ c.code }}</th>
        <td data-label="Title">{{ c.title }}{% if c.notes %}<br><span class="hub-item-venue">{{ c.notes }}</span>{% endif %}</td>
        <td data-label="Level">{{ c.level }}</td>
        <td data-label="Terms">{{ c.terms }}</td>
      </tr>
      {% endfor %}
    </tbody>
  </table>
</div>

<h2>Arizona State University (2004–2011)</h2>
<div tabindex="0" role="region" aria-labelledby="asu-courses-cap" class="table-wrapper">
  <table>
    <caption id="asu-courses-cap">Graduate and Undergraduate Courses Taught at Arizona State University</caption>
    <thead>
      <tr>
        <th scope="col">Course</th>
        <th scope="col">Title</th>
        <th scope="col">Level</th>
        <th scope="col">Terms &amp; Enrollment</th>
      </tr>
    </thead>
    <tbody>
      {% for c in cv.teaching.asu %}
      <tr>
        <th scope="row">{{ c.code }}</th>
        <td data-label="Title">{{ c.title }}</td>
        <td data-label="Level">{{ c.level }}</td>
        <td data-label="Terms">{{ c.terms }}</td>
      </tr>
      {% endfor %}
    </tbody>
  </table>
</div>

<h2>Research Mentoring &amp; Supervision</h2>
<ul>
  <li><strong>Postdoctoral Fellows ({{ cv.mentoring.postdocs.size }}):</strong> {% for m in cv.mentoring.postdocs %}{{ m.name }}{% unless forloop.last %}, {% endunless %}{% endfor %}</li>
  <li><strong>Ph.D. Dissertations ({{ cv.mentoring.phd_students.size }}):</strong> {% for m in cv.mentoring.phd_students %}{{ m.name }}{% unless forloop.last %}, {% endunless %}{% endfor %}</li>
  <li><strong>M.S. Theses ({{ cv.mentoring.ms_students.size }}):</strong> {% for m in cv.mentoring.ms_students %}{{ m.name }}{% unless forloop.last %}, {% endunless %}{% endfor %}</li>
  <li><strong>Undergraduate Research (FURI, {{ cv.mentoring.undergraduates.size }}):</strong> {% for m in cv.mentoring.undergraduates %}{{ m.name }} ({{ m.major }}){% unless forloop.last %}, {% endunless %}{% endfor %}</li>
</ul>
<p>See full alumni affiliations in the <a href="{{ site.baseurl }}/cv/#mentoring">Mentoring section of the CV</a>.</p>
