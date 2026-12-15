/* Søk i vareveljaren (progressiv forbetring, UX-DR15): utan JS fungerer <select> som før.
   Forslag blir viste under søkjefeltet medan du skriv (<datalist>, Android og iOS).
   Når eit forslag blir valt, blir same vare vald i lista. Lista blir òg filtrert. */
(function () {
  var nr = 0;
  function norm(s) { return (s || "").toLowerCase().normalize("NFC").trim(); }
  document.querySelectorAll("select[data-sok]").forEach(function (sel) {
    var original = Array.prototype.map.call(sel.children, function (n) { return n.cloneNode(true); });
    var alle = Array.prototype.filter.call(sel.options, function (o) { return o.value; })
      .map(function (o) { return { verdi: o.value, tekst: o.textContent.trim() }; });
    var liste = document.createElement("datalist");
    liste.id = "vareforslag-" + (++nr);
    alle.forEach(function (a) { var o = document.createElement("option"); o.value = a.tekst; liste.appendChild(o); });
    var felt = document.createElement("input");
    felt.type = "search";
    felt.className = "vareveljar__sok";
    felt.placeholder = sel.dataset.sok || "Søk etter vare …";
    felt.setAttribute("aria-label", felt.placeholder);
    felt.setAttribute("autocomplete", "off");
    felt.setAttribute("list", liste.id);
    sel.parentNode.insertBefore(felt, sel);
    sel.parentNode.insertBefore(liste, sel);

    function filtrer(q) {
      var valt = sel.value;
      while (sel.firstChild) sel.removeChild(sel.firstChild);
      original.forEach(function (n) {
        if (n.tagName === "OPTGROUP") {
          var g = n.cloneNode(false);
          Array.prototype.forEach.call(n.children, function (o) {
            if (!q || norm(o.textContent).indexOf(q) !== -1) g.appendChild(o.cloneNode(true));
          });
          if (g.children.length) sel.appendChild(g);
        } else if (!q || !n.value || norm(n.textContent).indexOf(q) !== -1) {
          sel.appendChild(n.cloneNode(true));
        }
      });
      var finst = Array.prototype.some.call(sel.options, function (o) { return o.value === valt; });
      if (finst) { sel.value = valt; }
      else { var f = Array.prototype.find.call(sel.options, function (o) { return o.value; }); if (f) sel.value = f.value; }
    }

    function oppdater() {
      var q = norm(felt.value);
      var eksakt = alle.find(function (a) { return norm(a.tekst) === q; });
      if (eksakt) { filtrer(""); sel.value = eksakt.verdi; return; }  // forslag valt
      filtrer(q);
    }
    felt.addEventListener("input", oppdater);
    felt.addEventListener("change", oppdater);
  });
})();
