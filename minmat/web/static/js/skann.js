document.querySelectorAll("form[data-skann]").forEach(function (f) { var k = f.querySelector("button[type=submit]"), t = k.textContent;
  f.addEventListener("submit", function () { k.disabled = true; k.textContent = "Les kvitteringa …"; });
  window.addEventListener("pageshow", function () { k.disabled = false; k.textContent = t; }); });
