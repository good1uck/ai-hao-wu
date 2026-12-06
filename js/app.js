(function () {
  "use strict";

  /* —— color-scheme toggle (2-state override with system fallback + ⌘⇧D) —— */
  (function bindTheme() {
    var meta = document.querySelector('meta[name="color-scheme"]');
    var mql = window.matchMedia ? window.matchMedia("(prefers-color-scheme: dark)") : null;

    function systemScheme() {
      return mql && mql.matches ? "dark" : "light";
    }

    function applyScheme(stored) {
      var effective = stored === "dark" || stored === "light" ? stored : systemScheme();
      if (meta) {
        meta.content = stored === "dark" || stored === "light" ? stored : "light dark";
      }
      document.documentElement.classList.toggle("dark", effective === "dark");
    }

    function toggleTheme() {
      var current = document.documentElement.classList.contains("dark") ? "dark" : "light";
      var target = current === "dark" ? "light" : "dark";
      var sys = systemScheme();
      try {
        if (target === sys) {
          localStorage.removeItem("color-scheme");
          applyScheme(null);
        } else {
          localStorage.setItem("color-scheme", target);
          applyScheme(target);
        }
      } catch (e) {
        applyScheme(target);
      }
    }

    Array.prototype.forEach.call(document.querySelectorAll("[data-theme-toggle]"), function (btn) {
      btn.addEventListener("click", toggleTheme);
    });

    if (mql && typeof mql.addEventListener === "function") {
      mql.addEventListener("change", function () {
        var stored = null;
        try {
          stored = localStorage.getItem("color-scheme");
        } catch (e) {}
        if (!stored) applyScheme(null);
      });
    }

    window.addEventListener("storage", function (e) {
      if (e.key === "color-scheme") {
        applyScheme(e.newValue);
      }
    });

    document.addEventListener("keydown", function (e) {
      if ((e.metaKey || e.ctrlKey) && e.shiftKey && (e.key === "d" || e.key === "D")) {
        e.preventDefault();
        toggleTheme();
      }
    });
  })();

  /* —— mobile menu drawer —— */
  (function bindMobileMenu() {
    var btn = document.getElementById("mobile-menu-btn");
    var menu = document.getElementById("mobile-menu");
    if (!btn || !menu) return;
    btn.addEventListener("click", function () {
      var open = !menu.classList.contains("hidden");
      menu.classList.toggle("hidden", open);
      btn.setAttribute("aria-expanded", open ? "false" : "true");
    });
  })();

  /* —— hero 3-tab widget —— */
  (function bindHeroTabs() {
    var tabs = Array.prototype.slice.call(document.querySelectorAll('[role="tab"]'));
    if (!tabs.length) return;

    function activate(tab) {
      tabs.forEach(function (t) {
        var on = t === tab;
        t.setAttribute("aria-selected", on ? "true" : "false");
        var panelId = t.getAttribute("aria-controls");
        var panel = panelId ? document.getElementById(panelId) : null;
        if (panel) panel.classList.toggle("hidden", !on);
      });
    }

    tabs.forEach(function (tab, idx) {
      tab.addEventListener("click", function () {
        activate(tab);
      });
      tab.addEventListener("keydown", function (e) {
        if (e.key === "ArrowRight") {
          e.preventDefault();
          var next = tabs[(idx + 1) % tabs.length];
          activate(next);
          next.focus();
        } else if (e.key === "ArrowLeft") {
          e.preventDefault();
          var prev = tabs[(idx - 1 + tabs.length) % tabs.length];
          activate(prev);
          prev.focus();
        }
      });
    });
  })();

  /* —— sidebar category expand —— */
  (function bindSidebarMore() {
    var btn = document.getElementById("sidebar-cat-more");
    if (!btn) return;
    var extras = Array.prototype.slice.call(document.querySelectorAll('[data-cat-extra="1"]'));
    btn.addEventListener("click", function () {
      var expanded = btn.getAttribute("aria-expanded") === "true";
      var next = !expanded;
      btn.setAttribute("aria-expanded", next ? "true" : "false");
      var label = btn.querySelector("span");
      if (label) {
        label.textContent = next ? "收起分类" : "展开更多 (+" + extras.length + ")";
      }
      extras.forEach(function (el) {
        el.classList.toggle("md:hidden", !next);
      });
    });
  })();

  /* —— directory filters + load more pagination —— */
  (function bindDirectory() {
    var grid = document.getElementById("tool-list");
    if (!grid) return;

    var cards = Array.prototype.slice.call(grid.querySelectorAll("[data-tool]"));
    var empty = document.getElementById("empty");
    var statusEl = document.getElementById("result-status");
    var resetBtn = document.getElementById("filter-reset");
    var loadMoreBtn = document.getElementById("load-more");
    var filterBtns = Array.prototype.slice.call(document.querySelectorAll("[data-filter-btn]"));
    var jumpBtns = Array.prototype.slice.call(document.querySelectorAll("[data-jump-filter]"));
    var paginate = grid.getAttribute("data-paginate") === "1";
    var visibleLimit = 24;
    var activeFilter = "all";

    var FILTER_LABELS = {
      all: "全部工具",
      free: "免费工具",
      freemium: "免费增值",
      paid: "付费工具",
      api: "支持 API",
      mcp: "支持 MCP",
    };

    function matches(card, key) {
      if (key === "all") return true;
      var price = (card.getAttribute("data-pricing") || "").toLowerCase();
      if (key === "free") return price === "free";
      if (key === "freemium") return price === "freemium";
      if (key === "paid") return price === "paid";
      if (key === "api") return card.getAttribute("data-api") === "1";
      if (key === "mcp") return card.getAttribute("data-mcp") === "1";
      return true;
    }

    function apply() {
      var matched = [];
      cards.forEach(function (card) {
        if (matches(card, activeFilter)) matched.push(card);
      });

      var useLimit = paginate && activeFilter === "all";
      var shownCount = 0;

      cards.forEach(function (card) {
        var idx = matched.indexOf(card);
        var show = idx !== -1 && (!useLimit || idx < visibleLimit);
        card.classList.toggle("hidden", !show);
        if (show) shownCount += 1;
      });

      filterBtns.forEach(function (btn) {
        var on = btn.getAttribute("data-filter-btn") === activeFilter;
        btn.setAttribute("data-active", on ? "true" : "false");
      });

      if (empty) empty.classList.toggle("hidden", matched.length > 0);
      if (resetBtn) resetBtn.classList.toggle("hidden", activeFilter === "all");

      if (statusEl) {
        if (activeFilter === "all") {
          statusEl.textContent = "共 " + matched.length + " 款工具 · 按收录时间排序";
        } else {
          statusEl.textContent =
            (FILTER_LABELS[activeFilter] || activeFilter) + " · 共 " + matched.length + " 款工具";
        }
      }

      if (loadMoreBtn) {
        var remaining = matched.length - shownCount;
        if (useLimit && remaining > 0) {
          loadMoreBtn.classList.remove("hidden");
          loadMoreBtn.textContent = "加载更多工具（剩余 " + remaining + " 款）";
        } else {
          loadMoreBtn.classList.add("hidden");
        }
      }
    }

    filterBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        activeFilter = btn.getAttribute("data-filter-btn") || "all";
        apply();
      });
    });

    jumpBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        activeFilter = btn.getAttribute("data-jump-filter") || "all";
        apply();
        var dir = document.getElementById("directory");
        if (dir) dir.scrollIntoView({ behavior: "smooth" });
      });
    });

    if (resetBtn) {
      resetBtn.addEventListener("click", function () {
        activeFilter = "all";
        apply();
      });
    }

    if (loadMoreBtn) {
      loadMoreBtn.addEventListener("click", function () {
        var batch = parseInt(loadMoreBtn.getAttribute("data-batch") || "24", 10);
        visibleLimit += batch;
        apply();
      });
    }

    // Read initial filter from URL query params (?pricing=free|freemium|paid, ?api=1, ?mcp=1)
    try {
      var params = new URLSearchParams(window.location.search);
      var pricing = (params.get("pricing") || "").toLowerCase();
      if (pricing === "free" || pricing === "freemium" || pricing === "paid") {
        activeFilter = pricing;
      } else if (params.get("api") === "1") {
        activeFilter = "api";
      } else if (params.get("mcp") === "1") {
        activeFilter = "mcp";
      }
    } catch (e) {}

    apply();
  })();

  /* —— command palette (⌘K) —— */
  var dialog = document.getElementById("cmdk");
  var input = document.getElementById("cmd-input");
  var list = document.getElementById("cmd-list");
  var emptyEl = document.getElementById("cmd-empty");
  var dataEl = document.getElementById("cmd-data");
  if (!dialog || !input || !list || !dataEl) return;

  var tools = [];
  try {
    tools = JSON.parse(dataEl.textContent || "[]");
  } catch (e) {
    tools = [];
  }

  var active = -1;
  var filtered = [];
  var lastFocus = null;

  function isOpen() {
    return !dialog.classList.contains("hidden");
  }

  function escapeHtml(s) {
    return String(s || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function render() {
    var q = (input.value || "").trim().toLowerCase();
    filtered = !q
      ? tools.slice(0, 30)
      : tools
          .filter(function (t) {
            return (t.search || "").indexOf(q) !== -1;
          })
          .slice(0, 30);
    list.innerHTML = "";
    active = filtered.length ? 0 : -1;
    filtered.forEach(function (t, i) {
      var li = document.createElement("li");
      li.setAttribute("role", "option");
      li.id = "cmd-opt-" + i;
      li.setAttribute("aria-selected", i === active ? "true" : "false");
      li.className =
        "flex cursor-pointer items-center justify-between gap-3 rounded-md px-3 py-2.5 text-sm transition-colors " +
        (i === active ? "bg-[var(--hover)]" : "hover:bg-[var(--hover)]");
      li.innerHTML =
        '<span class="flex min-w-0 items-start gap-3">' +
        '<span class="inline-grid h-7 w-7 shrink-0 place-items-center rounded border border-[var(--border)] bg-[var(--subtle)] font-mono text-[11px] font-semibold text-[var(--ink)]">' +
        escapeHtml((t.name || "?").charAt(0).toUpperCase()) +
        "</span>" +
        '<span class="min-w-0">' +
        '<span class="block truncate font-medium text-[var(--ink)]">' +
        escapeHtml(t.name) +
        "</span>" +
        '<span class="mt-0.5 block truncate text-xs text-[var(--ink-faint)]">' +
        escapeHtml(t.summary || "") +
        "</span></span></span>" +
        '<span class="shrink-0 font-mono text-[11px] text-[var(--ink-faint)]">' +
        escapeHtml(t.category || "") +
        "</span>";
      li.addEventListener("mouseenter", function () {
        setActive(i);
      });
      li.addEventListener("click", function () {
        go(t.href);
      });
      list.appendChild(li);
    });
    if (emptyEl) emptyEl.classList.toggle("hidden", filtered.length > 0);
    list.classList.toggle("hidden", filtered.length === 0);
    input.setAttribute("aria-activedescendant", active >= 0 ? "cmd-opt-" + active : "");
  }

  function setActive(i) {
    active = i;
    var items = list.querySelectorAll('[role="option"]');
    items.forEach(function (el, idx) {
      var on = idx === active;
      el.setAttribute("aria-selected", on ? "true" : "false");
      el.classList.toggle("bg-[var(--hover)]", on);
      if (on) el.scrollIntoView({ block: "nearest" });
    });
    input.setAttribute("aria-activedescendant", active >= 0 ? "cmd-opt-" + active : "");
  }

  function go(href) {
    if (!href) return;
    close();
    window.location.href = href;
  }

  function open() {
    if (isOpen()) return;
    lastFocus = document.activeElement;
    dialog.classList.remove("hidden");
    document.documentElement.classList.add("overflow-hidden");
    input.value = "";
    render();
    setTimeout(function () {
      input.focus();
    }, 0);
  }

  function close() {
    if (!isOpen()) return;
    dialog.classList.add("hidden");
    document.documentElement.classList.remove("overflow-hidden");
    if (lastFocus && typeof lastFocus.focus === "function") {
      try {
        lastFocus.focus();
      } catch (e) {}
    }
  }

  document.addEventListener("keydown", function (e) {
    var metaK = (e.metaKey || e.ctrlKey) && (e.key === "k" || e.key === "K");
    if (metaK) {
      e.preventDefault();
      if (isOpen()) close();
      else open();
      return;
    }
    if (!isOpen()) return;
    if (e.key === "Escape") {
      e.preventDefault();
      close();
      return;
    }
    if (e.key === "ArrowDown") {
      e.preventDefault();
      if (!filtered.length) return;
      setActive((active + 1) % filtered.length);
      return;
    }
    if (e.key === "ArrowUp") {
      e.preventDefault();
      if (!filtered.length) return;
      setActive((active - 1 + filtered.length) % filtered.length);
      return;
    }
    if (e.key === "Enter") {
      e.preventDefault();
      if (active >= 0 && filtered[active]) go(filtered[active].href);
    }
  });

  input.addEventListener("input", render);
  Array.prototype.forEach.call(document.querySelectorAll("#cmd-open, #cmd-open-mobile"), function (btn) {
    btn.addEventListener("click", open);
  });
  Array.prototype.forEach.call(document.querySelectorAll("[data-cmd-dismiss]"), function (el) {
    el.addEventListener("click", close);
  });

  dialog.addEventListener("keydown", function (e) {
    if (!isOpen() || e.key !== "Tab") return;
    var focusables = dialog.querySelectorAll("input, button, [href], [tabindex]:not([tabindex='-1'])");
    focusables = Array.prototype.filter.call(focusables, function (el) {
      return !el.hasAttribute("disabled") && el.offsetParent !== null;
    });
    if (!focusables.length) return;
    var first = focusables[0];
    var last = focusables[focusables.length - 1];
    if (e.shiftKey && document.activeElement === first) {
      e.preventDefault();
      last.focus();
    } else if (!e.shiftKey && document.activeElement === last) {
      e.preventDefault();
      first.focus();
    }
  });
})();
