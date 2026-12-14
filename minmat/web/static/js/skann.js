document.querySelectorAll("form[data-skann]").forEach(function (f) { f.addEventListener("submit", function () {
  var k = f.querySelector("button[type=submit]"); k.disabled = true; k.textContent = "Les kvitteringa …";
}); });
