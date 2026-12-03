(function () {
  Api.exigirSesion();

  var id = new URLSearchParams(window.location.search).get("id");
  var ruta = "/api/vulnerabilidades/" + encodeURIComponent(id) + "/";

  function nodo(nombre) {
    return document.getElementById(nombre);
  }

  function insignia(elemento, valor) {
    elemento.className = "insignia insignia--" + valor;
    elemento.textContent = valor;
  }

  function pintar(respuesta) {
    var v = respuesta.datos;
    nodo("cve").textContent = v.cve;
    nodo("titulo").textContent = v.titulo;
    insignia(nodo("severidad"), v.severidad);
    insignia(nodo("insignia-estado"), v.estado);
    nodo("cvss").textContent = v.cvss;
    nodo("sistema").textContent = v.sistema_afectado;
    nodo("fecha").textContent = v.fecha_publicacion;
    nodo("descripcion").textContent = v.descripcion;
    nodo("mitigacion").textContent = v.mitigacion;
    nodo("estado").value = v.estado;
    nodo("traza").textContent = "traza " + respuesta.requestId;
    nodo("ficha").hidden = false;
  }

  function fallar(error) {
    nodo("error-texto").textContent = Api.mensajeDe(error);
    nodo("error").hidden = false;
  }

  nodo("guardar").addEventListener("click", function () {
    Api.peticion("catalogo", ruta, { metodo: "PATCH", cuerpo: { estado: nodo("estado").value } })
      .then(function (respuesta) {
        pintar(respuesta);
        Api.aviso("Estado actualizado", "ok");
      })
      .catch(function (error) {
        Api.aviso(Api.mensajeDe(error), "error");
      });
  });

  if (id) {
    Api.peticion("catalogo", ruta).then(pintar).catch(fallar);
  } else {
    fallar({ message: "Falta el identificador" });
  }
})();
