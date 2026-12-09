---
layout: archive
title: "Research Support & Grants"
permalink: /grants/
author_profile: true
enable_directory_js: true
---

{% assign p = site.data.profile %}
{% assign ongoing = site.data.grants | where: "status", "ongoing" %}
{% assign completed = site.data.grants | where: "status", "completed" %}

<div class="hub-stats-strip" aria-label="Funding portfolio summary">
  <div class="hub-stat">
    <div class="hub-stat-value">{{ p.funding_summary.pvamu_secured_total }}</div>
    <div class="hub-stat-label">Secured at PVAMU ({{ p.funding_summary.pvamu_secured_breakdown }})</div>
  </div>
  <div class="hub-stat">
    <div class="hub-stat-value">{{ p.funding_summary.pvamu_proposals_submitted }}</div>
    <div class="hub-stat-label">Proposals Submitted at PVAMU ({{ p.funding_summary.pvamu_pi_proposals }} PI)</div>
  </div>
  <div class="hub-stat">
    <div class="hub-stat-value">{{ p.funding_summary.prior_tgen_asu_total }}</div>
    <div class="hub-stat-label">Prior TGen / ASU Grants ({{ p.funding_summary.prior_tgen_asu_grants }} awards)</div>
  </div>
  <div class="hub-stat">
    <div class="hub-stat-value">{{ ongoing.size }} / {{ completed.size }}</div>
    <div class="hub-stat-label">Ongoing / Completed</div>
  </div>
</div>

<div data-directory-root data-item-noun="grants">
  <div class="hub-filter-bar" role="search" aria-label="Filter research grants">
    <div class="hub-filter-grid hub-filter-grid--2col">
      <div class="hub-field">
        <label for="grant-search">Search title, agency, PI, or keywords</label>
        <input id="grant-search" type="search" data-filter-search placeholder="e.g. NIH, DOD, NSF, nutrition, bladder, pulmonary...">
      </div>
      <div class="hub-field">
        <label for="grant-role">Role</label>
        <select id="grant-role" data-filter-role>
          <option value="all">All roles</option>
          <option value="PI">PI / Contact PI / MPI</option>
          <option value="co-PI">co-PI</option>
          <option value="co-I">co-I / Co-Investigator</option>
        </select>
      </div>
    </div>
    <div class="hub-pill-group" role="group" aria-label="Filter by grant status">
      <button type="button" class="hub-pill" data-filter-pill="all" aria-pressed="true">All Grants ({{ site.data.grants.size }})</button>
      <button type="button" class="hub-pill" data-filter-pill="ongoing" aria-pressed="false">Ongoing ({{ ongoing.size }})</button>
      <button type="button" class="hub-pill" data-filter-pill="completed" aria-pressed="false">Completed ({{ completed.size }})</button>
    </div>
  </div>

  <p class="hub-status-line" data-filter-status aria-live="polite">Showing {{ site.data.grants.size }} of {{ site.data.grants.size }} grants</p>

  <div class="hub-list" data-directory-list>
    {% for g in site.data.grants %}
    <article class="hub-item-card"
      data-directory-item
      data-status="{{ g.status }}"
      data-year="{{ g.start_year | default: 0 }}"
      data-role="{{ g.role }}"
      data-search="{{ g.title | escape }} {{ g.agency | escape }} {{ g.grant_number | escape }} {{ g.pi | escape }} {{ g.role | escape }} {{ g.description | escape }}">
      <h2 class="hub-item-title">{{ g.title }}</h2>
      <div class="hub-item-venue">
        <strong>{{ g.agency }}</strong>{% if g.grant_number and g.grant_number != "" %} &middot; {{ g.grant_number }}{% endif %} &middot; {{ g.period }}
      </div>
      <div class="hub-item-meta">
        <span class="hub-badge {% if g.status == 'ongoing' %}hub-badge--ongoing{% endif %}">{{ g.status }}</span>
        <span class="hub-badge">Role: {{ g.role }}</span>
        <span class="hub-item-authors" style="margin: 0;">PI: {{ g.pi }}</span>
      </div>
      {% if g.description and g.description != "" %}
      <details class="hub-bib-inline">
        <summary>Project Summary</summary>
        <p style="margin: 0.45rem 0 0.2rem 0; font-size: 0.85rem;">{{ g.description }}</p>
      </details>
      {% endif %}
    </article>
    {% endfor %}
  </div>
</div>
