/* Søk i vareveljaren (progressiv forbetring, UX-DR15): utan JS fungerer <select> som før.
   Byggjer lista opp på nytt ved kvart søk, sidan iOS Safari ikkje kan gøyme enkeltval. */
(function () {
  function norm(s) { return (s || "").toLowerCase().normalize("NFC").trim(); }
  document.querySelectorAll("select[data-sok]").forEach(function (sel) {
    var original = Array.prototype.map.call(sel.children, function (n) { return n.cloneNode(true); });
    var felt = document.createElement("input");
    felt.type = "search";
    felt.className = "vareveljar__sok";
    felt.placeholder = sel.dataset.sok || "Søk etter vare …";
    felt.setAttribute("aria-label", felt.placeholder);
    felt.setAttribute("autocomplete", "off");
    if (sel.getAttribute("form")) felt.setAttribute("form", "");
    sel.parentNode.insertBefore(felt, sel);
    felt.addEventListener("input", function () {
      var q = norm(felt.value), valt = sel.value, forste = null;
      while (sel.firstChild) sel.removeChild(sel.firstChild);
      original.forEach(function (n) {
        if (n.tagName === "OPTGROUP") {
          var g = n.cloneNode(false);
          Array.prototype.forEach.call(n.children, function (o) {
            if (!q || norm(o.textContent).indexOf(q) !== -1) { g.appendChild(o.cloneNode(true)); }
          });
          if (g.children.length) sel.appendChild(g);
        } else if (!q || !n.value || norm(n.textContent).indexOf(q) !== -1) {
          sel.appendChild(n.cloneNode(true));
        }
      });
      Array.prototype.forEach.call(sel.options, function (o) { if (!forste && o.value) forste = o; });
      if (q && forste && !Array.prototype.some.call(sel.options, function (o) { return o.value === valt; })) { sel.value = forste.value; }
      else { sel.value = valt; }
    });
  });
})();
