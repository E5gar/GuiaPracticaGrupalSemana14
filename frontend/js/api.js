(function () {
  var config = {
    auth: "http://localhost:8001",
    catalogo: "http://localhost:8002",
    reintentos: 2,
    espera: 3000
  };

  var claveToken = "securitywanka-token";

  function leerToken() {
    try {
      return sessionStorage.getItem(claveToken);
    } catch (e) {
      return null;
    }
  }

  function guardarToken(token) {
    try {
      sessionStorage.setItem(claveToken, token);
    } catch (e) {}
  }

  function borrarToken() {
    try {
      sessionStorage.removeItem(claveToken);
    } catch (e) {}
  }

  function nuevoId() {
    if (window.crypto && window.crypto.randomUUID) {
      return window.crypto.randomUUID();
    }
    return String(Date.now()) + "-" + Math.random().toString(16).slice(2);
  }

  function pausa(ms) {
    return new Promise(function (resolver) {
      setTimeout(resolver, ms);
    });
  }

  function ErrorApi(estado, mensaje, requestId, reintentoEn) {
    this.estado = estado;
    this.message = mensaje;
    this.requestId = requestId;
    this.reintentoEn = reintentoEn || null;
  }
  ErrorApi.prototype = Object.create(Error.prototype);

  async function peticion(servicio, ruta, opciones) {
    opciones = opciones || {};
    var base = config[servicio];
    var requestId = nuevoId();
    var cabeceras = { "Content-Type": "application/json", "X-Request-ID": requestId };
    var token = leerToken();
    if (token && !opciones.sinToken) {
      cabeceras.Authorization = "Bearer " + token;
    }

    var parametros = {
      method: opciones.metodo || "GET",
      headers: cabeceras
    };
    if (opciones.cuerpo) {
      parametros.body = JSON.stringify(opciones.cuerpo);
    }

    var intento = 0;
    while (true) {
      var control = new AbortController();
      var temporizador = setTimeout(function () {
        control.abort();
      }, config.espera);
      parametros.signal = control.signal;

      try {
        var respuesta = await fetch(base + ruta, parametros);
        clearTimeout(temporizador);

        var datos = null;
        try {
          datos = await respuesta.json();
        } catch (e) {
          datos = null;
        }

        if (respuesta.ok) {
          return { datos: datos, requestId: respuesta.headers.get("X-Request-ID") || requestId };
        }

        if (respuesta.status === 401 || respuesta.status === 403) {
          borrarToken();
          if (!opciones.sinRedireccion) {
            window.location.href = "login.html";
          }
          throw new ErrorApi(respuesta.status, (datos && datos.error) || "Sesion no valida", requestId);
        }

        if (respuesta.status === 429) {
          var espera = Number(respuesta.headers.get("Retry-After")) || 0;
          throw new ErrorApi(429, "Demasiadas solicitudes", requestId, espera);
        }

        if (respuesta.status >= 500 && intento < config.reintentos) {
          intento += 1;
          await pausa(500 * Math.pow(2, intento));
          continue;
        }

        throw new ErrorApi(respuesta.status, (datos && datos.error) || "Error del servicio", requestId);
      } catch (error) {
        clearTimeout(temporizador);
        if (error instanceof ErrorApi) {
          throw error;
        }
        if (intento < config.reintentos) {
          intento += 1;
          await pausa(500 * Math.pow(2, intento));
          continue;
        }
        throw new ErrorApi(503, "Servicio no disponible", requestId);
      }
    }
  }

  function aviso(mensaje, tipo) {
    var contenedor = document.querySelector(".avisos");
    if (!contenedor) {
      contenedor = document.createElement("div");
      contenedor.className = "avisos";
      contenedor.setAttribute("role", "status");
      contenedor.setAttribute("aria-live", "polite");
      document.body.appendChild(contenedor);
    }

    var iconos = { error: "octagon-alert", ok: "circle-check", alerta: "triangle-alert", info: "info" };
    var nodo = document.createElement("div");
    nodo.className = "aviso" + (tipo ? " aviso--" + tipo : "");
    nodo.innerHTML = '<i data-lucide="' + (iconos[tipo] || "info") + '"></i><span></span>';
    nodo.querySelector("span").textContent = mensaje;
    contenedor.appendChild(nodo);

    if (window.Tema) {
      window.Tema.pintarIconos();
    }

    setTimeout(function () {
      nodo.remove();
    }, 5000);
  }

  function mensajeDe(error) {
    if (error && error.estado === 429) {
      return error.reintentoEn
        ? "Demasiadas solicitudes, reintenta en " + error.reintentoEn + " s"
        : "Demasiadas solicitudes, espera un momento";
    }
    if (error && error.estado === 503) {
      return "El servicio no responde por ahora";
    }
    return (error && error.message) || "Ocurrio un error inesperado";
  }

  function exigirSesion() {
    if (!leerToken()) {
      window.location.href = "login.html";
    }
  }

  function cerrarSesion() {
    borrarToken();
    window.location.href = "login.html";
  }

  window.Api = {
    config: config,
    peticion: peticion,
    leerToken: leerToken,
    guardarToken: guardarToken,
    borrarToken: borrarToken,
    exigirSesion: exigirSesion,
    cerrarSesion: cerrarSesion,
    aviso: aviso,
    mensajeDe: mensajeDe
  };
})();
