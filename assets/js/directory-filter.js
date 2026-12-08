(function () {
  "use strict";

  function initDirectory(root) {
    var list = root.querySelector("[data-directory-list]");
    if (!list) return;

    var items = Array.prototype.slice.call(list.querySelectorAll("[data-directory-item]"));
    var searchInput = root.querySelector("[data-filter-search]");
    var yearSelect = root.querySelector("[data-filter-year]");
    var roleSelect = root.querySelector("[data-filter-role]");
    var sourceSelect = root.querySelector("[data-filter-source]");
    var sortSelect = root.querySelector("[data-filter-sort]");
    var pills = Array.prototype.slice.call(root.querySelectorAll("[data-filter-pill]"));
    var statusEl = root.querySelector("[data-filter-status]");
    var noun = root.getAttribute("data-item-noun") || "items";

    var activePill = "all";
    var announceTimer = null;

    // Apply URL query parameters if present (e.g. ?category=patent or ?status=ongoing)
    var params = new URLSearchParams(window.location.search);
    var qParam = params.get("q");
    if (qParam && searchInput) searchInput.value = qParam;

    var catParam = params.get("category") || params.get("status");
    if (catParam && pills.length) {
      var target = catParam.toLowerCase();
      var found = pills.some(function (p) {
        return p.getAttribute("data-filter-pill") === target;
      });
      if (found) activePill = target;
    }

    function syncPills() {
      pills.forEach(function (btn) {
        var val = btn.getAttribute("data-filter-pill");
        btn.setAttribute("aria-pressed", val === activePill ? "true" : "false");
      });
    }

    function applyFilterAndSort() {
      var query = searchInput ? searchInput.value.trim().toLowerCase() : "";
      var yearVal = yearSelect ? yearSelect.value : "all";
      var roleVal = roleSelect ? roleSelect.value : "all";
      var sourceVal = sourceSelect ? sourceSelect.value : "all";
      var sortVal = sortSelect ? sortSelect.value : "year-desc";

      if (sortSelect) {
        items.sort(function (a, b) {
          var ya = parseInt(a.getAttribute("data-year") || "0", 10);
          var yb = parseInt(b.getAttribute("data-year") || "0", 10);
          var ca = parseInt(a.getAttribute("data-citations") || "0", 10);
          var cb = parseInt(b.getAttribute("data-citations") || "0", 10);
          if (sortVal === "year-asc") return ya - yb;
          if (sortVal === "citations-desc") return cb - ca || yb - ya;
          return yb - ya;
        });
        items.forEach(function (el) {
          list.appendChild(el);
        });
      }

      var visibleCount = 0;
      items.forEach(function (el) {
        var cat = (el.getAttribute("data-category") || el.getAttribute("data-status") || "").toLowerCase();
        var yr = el.getAttribute("data-year") || "";
        var role = (el.getAttribute("data-role") || "").toLowerCase();
        var sources = (el.getAttribute("data-sources") || "").toLowerCase();
        var hay = (el.getAttribute("data-search") || el.textContent || "").toLowerCase();

        var okPill = activePill === "all" || cat === activePill;
        var okYear = yearVal === "all" || yr === yearVal;
        var okRole = roleVal === "all" || role.indexOf(roleVal.toLowerCase()) !== -1;
        var okSource = sourceVal === "all" || sources.split(",").indexOf(sourceVal.toLowerCase()) !== -1;
        var okQuery = !query || hay.indexOf(query) !== -1;

        var show = okPill && okYear && okRole && okSource && okQuery;
        el.hidden = !show;
        if (show) visibleCount += 1;
      });

      if (statusEl) {
        window.clearTimeout(announceTimer);
        announceTimer = window.setTimeout(function () {
          statusEl.textContent = "Showing " + visibleCount + " of " + items.length + " " + noun;
        }, 120);
      }
    }

    pills.forEach(function (btn) {
      btn.addEventListener("click", function () {
        activePill = btn.getAttribute("data-filter-pill") || "all";
        syncPills();
        applyFilterAndSort();
      });
    });

    [searchInput, yearSelect, roleSelect, sourceSelect, sortSelect].forEach(function (ctrl) {
      if (!ctrl) return;
      ctrl.addEventListener("input", applyFilterAndSort);
      ctrl.addEventListener("change", applyFilterAndSort);
    });

    // Copy BibTeX buttons
    root.addEventListener("click", function (e) {
      var btn = e.target.closest("[data-copy-bibtex]");
      if (!btn) return;
      var targetId = btn.getAttribute("data-copy-bibtex");
      var pre = document.getElementById(targetId);
      if (!pre) return;
      var text = pre.textContent || "";
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(function () {
          var orig = btn.textContent;
          btn.textContent = "Copied!";
          window.setTimeout(function () {
            btn.textContent = orig;
          }, 1600);
        });
      }
    });

    syncPills();
    applyFilterAndSort();
  }

  document.addEventListener("DOMContentLoaded", function () {
    var dirs = document.querySelectorAll("[data-directory-root]");
    Array.prototype.forEach.call(dirs, initDirectory);
  });
})();
