(function () {
  const grid = document.getElementById("tool-list");
  if (!grid) return;

  const cards = Array.from(grid.querySelectorAll("[data-tool]"));
  const empty = document.getElementById("empty");
  const inputs = Array.from(document.querySelectorAll("[data-search-input]"));
  const chips = Array.from(document.querySelectorAll("[data-filter]"));
  let mode = "all";
  let cat = "all";

  function apply() {
    const term = ((inputs[0] && inputs[0].value) || "").trim().toLowerCase();
    inputs.forEach(function (el) {
      if (el.value !== (inputs[0] ? inputs[0].value : "")) {
        el.value = inputs[0] ? inputs[0].value : "";
      }
    });
    var shown = 0;
    cards.forEach(function (card) {
      var hay = card.getAttribute("data-search") || "";
      var price = (card.getAttribute("data-pricing") || "").toLowerCase();
      var api = card.getAttribute("data-api") === "1";
      var mcp = card.getAttribute("data-mcp") === "1";
      var cslug = card.getAttribute("data-category") || "";
      var ok = !term || hay.indexOf(term) !== -1;
      if (ok && cat !== "all") ok = cslug === cat;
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
          c.classList.remove("active");
        }
      });
      chip.classList.add("active");
      if (group === "category") {
        cat = chip.getAttribute("data-filter") || "all";
      } else {
        mode = chip.getAttribute("data-filter") || "all";
      }
      apply();
    });
  });

  inputs.forEach(function (input) {
    input.addEventListener("input", function () {
      if (inputs[0] && input !== inputs[0]) inputs[0].value = input.value;
      apply();
    });
  });
})();
