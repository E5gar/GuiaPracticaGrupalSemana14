(function () {
  function consultar(clave) {
    var tarjeta = document.getElementById(clave);
    var punto = tarjeta.querySelector(".punto");
    var estado = tarjeta.querySelector(".servicio__estado");
    var cuerpo = tarjeta.querySelector(".servicio__cuerpo");
    var control = new AbortController();
    var temporizador = setTimeout(function () {
      control.abort();
    }, Api.config.espera);

    fetch(Api.config[clave] + "/health/", { signal: control.signal })
      .then(function (respuesta) {
        return respuesta.json().then(function (datos) {
          punto.className = "punto " + (respuesta.ok ? "punto--vivo" : "punto--caido");
          estado.textContent = "HTTP " + respuesta.status + " " + datos.status;
          cuerpo.textContent = JSON.stringify(datos, null, 2);
        });
      })
      .catch(function () {
        punto.className = "punto punto--caido";
        estado.textContent = "Sin respuesta";
        cuerpo.textContent = "";
      })
      .finally(function () {
        clearTimeout(temporizador);
      });
  }

  function actualizar() {
    consultar("auth");
    consultar("catalogo");
  }

  document.getElementById("actualizar").addEventListener("click", actualizar);
  actualizar();
})();
