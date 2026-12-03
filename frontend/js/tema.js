(function () {
  var raiz = document.documentElement;
  var clave = "securitywanka-tema";
  var guardado = null;

  try {
    guardado = localStorage.getItem(clave);
  } catch (e) {
    guardado = null;
  }

  var preferido = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  raiz.setAttribute("data-theme", guardado || preferido);

  function alternar() {
    var siguiente = raiz.getAttribute("data-theme") === "dark" ? "light" : "dark";
    raiz.setAttribute("data-theme", siguiente);
    try {
      localStorage.setItem(clave, siguiente);
    } catch (e) {}
  }

  function pintarIconos() {
    if (window.lucide && typeof window.lucide.createIcons === "function") {
      window.lucide.createIcons();
    }
  }

  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll("[data-tema-toggle]").forEach(function (boton) {
      boton.addEventListener("click", alternar);
    });
    pintarIconos();
  });

  window.Tema = { alternar: alternar, pintarIconos: pintarIconos };
})();
