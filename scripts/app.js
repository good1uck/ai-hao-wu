(function () {
  "use strict";

  /* —— list filters —— */
  (function bindFilters() {
    var grid = document.getElementById("tool-list");
    if (!grid) return;
    var cards = Array.prototype.slice.call(grid.querySelectorAll("[data-tool]"));
    var empty = document.getElementById("empty");
    var chips = Array.prototype.slice.call(document.querySelectorAll("[data-filter]"));
    var mode = "all";
    var cat = "all";

    function apply() {
      var shown = 0;
      cards.forEach(function (card) {
        var price = (card.getAttribute("data-pricing") || "").toLowerCase();
        var api = card.getAttribute("data-api") === "1";
        var mcp = card.getAttribute("data-mcp") === "1";
        var cslug = card.getAttribute("data-category") || "";
        var ok = true;
        if (cat !== "all") ok = cslug === cat;
        if (ok && mode === "free") ok = price === "free" || price === "freemium";
        if (ok && mode === "paid") ok = price === "paid";
        if (ok && mode === "api") ok = api;
        if (ok && mode === "mcp") ok = mcp;
        card.classList.toggle("hidden", !ok);
        if (ok) shown += 1;
      });
      if (empty) empty.classList.toggle("hidden", shown > 0);
    }

    chips.forEach(function (chip) {
      chip.addEventListener("click", function () {
        var group = chip.getAttribute("data-group") || "filter";
        chips.forEach(function (c) {
          if ((c.getAttribute("data-group") || "filter") === group) {
            c.classList.remove("chip-active");
          }
        });
        chip.classList.add("chip-active");
        if (group === "category") cat = chip.getAttribute("data-filter") || "all";
        else mode = chip.getAttribute("data-filter") || "all";
        apply();
      });
    });
  })();

  /* —— category row expand (display only; does not change filters) —— */
  (function bindCatExpand() {
    var row = document.getElementById("categories");
    var btn = document.getElementById("cat-expand");
    if (!row || !btn) return;
    btn.addEventListener("click", function () {
      var open = row.getAttribute("data-expanded") === "true";
      var next = !open;
      row.setAttribute("data-expanded", next ? "true" : "false");
      btn.setAttribute("aria-expanded", next ? "true" : "false");
      btn.textContent = next ? "收起" : "展开全部";
      var extras = row.querySelectorAll(".cat-extra");
      for (var i = 0; i < extras.length; i++) {
        extras[i].classList.toggle("hidden", !next);
      }
    });
  })();

  /* —— command palette —— */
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

  function render() {
    var q = (input.value || "").trim().toLowerCase();
    filtered = !q
      ? tools.slice(0, 40)
      : tools.filter(function (t) {
          return (t.search || "").indexOf(q) !== -1;
        }).slice(0, 40);
    list.innerHTML = "";
    active = filtered.length ? 0 : -1;
    filtered.forEach(function (t, i) {
      var li = document.createElement("li");
      li.setAttribute("role", "option");
      li.id = "cmd-opt-" + i;
      li.setAttribute("aria-selected", i === active ? "true" : "false");
      li.className =
        "flex cursor-pointer items-start gap-3 rounded-md px-3 py-2.5 text-sm " +
        (i === active ? "bg-soft" : "hover:bg-soft");
      li.innerHTML =
        '<span class="mono-mark mt-0.5 h-7 w-7 text-[11px]">' +
        escapeHtml((t.name || "?").charAt(0).toUpperCase()) +
        "</span>" +
        '<span class="min-w-0 flex-1">' +
        '<span class="block truncate font-medium text-ink">' +
        escapeHtml(t.name) +
        "</span>" +
        '<span class="mt-0.5 block truncate text-xs text-mute">' +
        escapeHtml(t.category || "") +
        (t.summary ? " · " + escapeHtml(t.summary) : "") +
        "</span></span>";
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

  function escapeHtml(s) {
    return String(s || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function setActive(i) {
    active = i;
    var items = list.querySelectorAll('[role="option"]');
    items.forEach(function (el, idx) {
      var on = idx === active;
      el.setAttribute("aria-selected", on ? "true" : "false");
      el.classList.toggle("bg-soft", on);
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

  function onKey(e) {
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
  }

  document.addEventListener("keydown", onKey);
  input.addEventListener("input", render);
  Array.prototype.forEach.call(document.querySelectorAll("#cmd-open, #cmd-open-mobile"), function (btn) {
    btn.addEventListener("click", open);
  });
  Array.prototype.forEach.call(document.querySelectorAll("[data-cmd-dismiss]"), function (el) {
    el.addEventListener("click", close);
  });

  // focus trap while open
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
