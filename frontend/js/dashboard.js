(function () {
  if (!window.Api.leerToken()) {
    window.Api.exigirSesion();
    return;
  }

  var ETIQUETA_SEV = { critica: "Crítica", alta: "Alta", media: "Media", baja: "Baja" };
  var ETIQUETA_EST = { abierta: "Abierta", mitigando: "Mitigando", mitigada: "Mitigada" };
  var ORDEN_SEV = ["critica", "alta", "media", "baja"];
  var ESTADOS = ["abierta", "mitigando", "mitigada"];
  var ANCHOS_ESQUELETO = ["90px", "230px", "70px", "100px", "180px", "110px", "90px"];

  var datos = { todo: [] };
  var secuencia = 0;
  var pausaBusqueda = null;

  function $(id) {
    return document.getElementById(id);
  }

  function crear(etiqueta, clase, texto) {
    var nodo = document.createElement(etiqueta);
    if (clase) {
      nodo.className = clase;
    }
    if (texto !== undefined && texto !== null) {
      nodo.textContent = texto;
    }
    return nodo;
  }

  function formatearFecha(iso) {
    var fecha = new Date(iso + "T00:00:00");
    return fecha.toLocaleDateString("es-PE", { day: "2-digit", month: "short", year: "numeric" });
  }

  function saludoHora() {
    var hora = new Date().getHours();
    if (hora < 12) {
      return "Buenos días";
    }
    if (hora < 19) {
      return "Buenas tardes";
    }
    return "Buenas noches";
  }

  function leerCarga() {
    try {
      var parte = window.Api.leerToken().split(".")[1].replace(/-/g, "+").replace(/_/g, "/");
      var texto = decodeURIComponent(
        atob(parte)
          .split("")
          .map(function (c) {
            return "%" + ("00" + c.charCodeAt(0).toString(16)).slice(-2);
          })
          .join("")
      );
      return JSON.parse(texto);
    } catch (e) {
      return null;
    }
  }

  function iniciarSesionUi() {
    var carga = leerCarga();
    if (!carga) {
      window.Api.cerrarSesion();
      return;
    }

    $("usuario-nombre").textContent = carga.nombre || carga.usuario;
    $("usuario-rol").textContent = carga.rol || "analista";
    $("saludo").textContent = saludoHora() + ". Esto es lo que sigue abierto en la infraestructura.";
    $("fecha-hoy").textContent = new Date().toLocaleDateString("es-PE", {
      weekday: "long",
      day: "numeric",
      month: "long",
      year: "numeric"
    });

    var reloj = null;

    function tic() {
      var resto = carga.exp * 1000 - Date.now();
      if (resto <= 0) {
        clearInterval(reloj);
        window.Api.aviso("La sesión venció, vuelve a ingresar", "alerta");
        setTimeout(window.Api.cerrarSesion, 1200);
        return;
      }
      var minutos = Math.floor(resto / 60000);
      var segundos = Math.floor((resto % 60000) / 1000);
      $("sesion-restante").textContent = minutos + ":" + (segundos < 10 ? "0" : "") + segundos;
    }

    tic();
    reloj = setInterval(tic, 1000);
  }

  function registrarTraza(requestId) {
    if (!requestId) {
      return;
    }
    $("traza").textContent = requestId.slice(0, 8);
    $("traza").title = requestId;
  }

  function renderResumen() {
    var todo = datos.todo;
    var pendientes = todo.filter(function (v) {
      return v.estado !== "mitigada";
    });
    var mitigadas = todo.length - pendientes.length;

    $("cifra-pendientes").textContent = pendientes.length;
    $("total-registros").textContent = "de " + todo.length + " vulnerabilidades registradas";

    var cuentas = { critica: 0, alta: 0, media: 0, baja: 0 };
    pendientes.forEach(function (v) {
      cuentas[v.severidad] += 1;
    });
    ORDEN_SEV.forEach(function (sev) {
      $("tramo-" + sev).style.flexGrow = cuentas[sev];
      $("cuenta-" + sev).textContent = cuentas[sev];
    });

    $("dato-criticas").textContent = cuentas.critica;
    $("dato-mitigando").textContent = todo.filter(function (v) {
      return v.estado === "mitigando";
    }).length;

    var porcentaje = todo.length ? Math.round((mitigadas / todo.length) * 100) : 0;
    $("pct-mitigadas").textContent = porcentaje + "%";
    $("barra-mitigadas").style.width = porcentaje + "%";

    var cola = $("cola");
    cola.replaceChildren();
    pendientes
      .slice()
      .sort(function (a, b) {
        return b.cvss - a.cvss;
      })
      .slice(0, 4)
      .forEach(function (v) {
        var enlace = crear("a", "cola__item");
        enlace.href = "detalle.html?id=" + v.id;
        enlace.appendChild(crear("span", "cola__cve", v.cve));
        enlace.appendChild(crear("span", "cola__sistema", v.sistema_afectado));
        enlace.appendChild(crear("span", "insignia insignia--" + v.severidad, v.cvss.toFixed(1)));
        cola.appendChild(enlace);
      });

    if (!pendientes.length) {
      cola.appendChild(crear("p", "texto-suave", "No quedan vulnerabilidades pendientes."));
    }
  }

  function crearFilaCvss(v) {
    var caja = crear("div", "cvss cvss--" + v.severidad);
    caja.appendChild(crear("span", "cvss__num", v.cvss.toFixed(1)));
    var barra = crear("div", "cvss__barra");
    var relleno = crear("span");
    relleno.style.setProperty("--nivel", Math.round(v.cvss * 10) + "%");
    barra.appendChild(relleno);
    caja.appendChild(barra);
    return caja;
  }

  function crearSelectorEstado(v) {
    var selector = crear("select", "selector selector--estado");
    selector.setAttribute("aria-label", "Estado de " + v.cve);
    selector.dataset.estado = v.estado;
    ESTADOS.forEach(function (estado) {
      var opcion = crear("option", null, ETIQUETA_EST[estado]);
      opcion.value = estado;
      if (estado === v.estado) {
        opcion.selected = true;
      }
      selector.appendChild(opcion);
    });
    selector.addEventListener("change", function () {
      cambiarEstado(selector, v);
    });
    return selector;
  }

  function crearFila(v) {
    var fila = crear("tr");

    var celdaCve = crear("td");
    var enlace = crear("a", "tabla__cve", v.cve);
    enlace.href = "detalle.html?id=" + v.id;
    celdaCve.appendChild(enlace);
    fila.appendChild(celdaCve);

    fila.appendChild(crear("td", "tabla__titulo", v.titulo));

    var celdaSev = crear("td");
    celdaSev.appendChild(crear("span", "insignia insignia--" + v.severidad, ETIQUETA_SEV[v.severidad]));
    fila.appendChild(celdaSev);

    var celdaCvss = crear("td");
    celdaCvss.appendChild(crearFilaCvss(v));
    fila.appendChild(celdaCvss);

    fila.appendChild(crear("td", "tabla__sistema", v.sistema_afectado));

    var celdaEstado = crear("td");
    celdaEstado.appendChild(crearSelectorEstado(v));
    fila.appendChild(celdaEstado);

    fila.appendChild(crear("td", "tabla__fecha", formatearFecha(v.fecha_publicacion)));

    return fila;
  }

  function renderTabla(lista) {
    var cuerpo = $("filas");
    cuerpo.replaceChildren();
    $("error").hidden = true;
    $("vacio").hidden = lista.length > 0;
    $("contador").textContent = lista.length + (lista.length === 1 ? " registro" : " registros");
    lista.forEach(function (v) {
      cuerpo.appendChild(crearFila(v));
    });
    window.Tema.pintarIconos();
  }

  function mostrarEsqueleto() {
    var cuerpo = $("filas");
    cuerpo.replaceChildren();
    for (var i = 0; i < 6; i += 1) {
      var fila = crear("tr");
      ANCHOS_ESQUELETO.forEach(function (ancho) {
        var celda = crear("td");
        var bloque = crear("div", "esqueleto");
        bloque.style.height = "14px";
        bloque.style.width = ancho;
        celda.appendChild(bloque);
        fila.appendChild(celda);
      });
      cuerpo.appendChild(fila);
    }
  }

  function mostrarError(error) {
    $("filas").replaceChildren();
    $("vacio").hidden = true;
    $("error").hidden = false;
    $("error-texto").textContent = window.Api.mensajeDe(error);
    $("contador").textContent = "Sin datos";
    window.Tema.pintarIconos();
  }

  function consultaActual() {
    var parametros = new URLSearchParams();
    var texto = $("q").value.trim();
    if (texto) {
      parametros.set("q", texto);
    }
    if ($("severidad").value) {
      parametros.set("severidad", $("severidad").value);
    }
    if ($("estado").value) {
      parametros.set("estado", $("estado").value);
    }
    var cadena = parametros.toString();
    return "/api/vulnerabilidades/" + (cadena ? "?" + cadena : "");
  }

  async function cargarLista() {
    var mia = ++secuencia;
    mostrarEsqueleto();
    $("error").hidden = true;
    $("vacio").hidden = true;

    try {
      var resultado = await window.Api.peticion("catalogo", consultaActual());
      if (mia !== secuencia) {
        return;
      }
      registrarTraza(resultado.requestId);
      renderTabla(resultado.datos || []);
    } catch (error) {
      if (mia !== secuencia) {
        return;
      }
      mostrarError(error);
    }
  }

  async function cargarResumen() {
    try {
      var resultado = await window.Api.peticion("catalogo", "/api/vulnerabilidades/");
      datos.todo = resultado.datos || [];
      registrarTraza(resultado.requestId);
      renderResumen();
      window.Tema.pintarIconos();
    } catch (error) {
      window.Api.aviso(window.Api.mensajeDe(error), error.estado === 429 ? "alerta" : "error");
    }
  }

  async function cambiarEstado(selector, v) {
    var anterior = v.estado;
    selector.disabled = true;

    try {
      var resultado = await window.Api.peticion("catalogo", "/api/vulnerabilidades/" + v.id + "/", {
        metodo: "PATCH",
        cuerpo: { estado: selector.value }
      });
      v.estado = resultado.datos.estado;
      selector.dataset.estado = v.estado;
      datos.todo.forEach(function (item) {
        if (item.id === v.id) {
          item.estado = v.estado;
        }
      });
      registrarTraza(resultado.requestId);
      renderResumen();
      window.Tema.pintarIconos();
      window.Api.aviso(v.cve + " ahora figura como " + ETIQUETA_EST[v.estado].toLowerCase(), "ok");
    } catch (error) {
      selector.value = anterior;
      window.Api.aviso(window.Api.mensajeDe(error), error.estado === 429 ? "alerta" : "error");
    } finally {
      selector.disabled = false;
    }
  }

  function recargar() {
    cargarResumen();
    cargarLista();
  }

  $("q").addEventListener("input", function () {
    clearTimeout(pausaBusqueda);
    pausaBusqueda = setTimeout(cargarLista, 300);
  });

  $("severidad").addEventListener("change", cargarLista);
  $("estado").addEventListener("change", cargarLista);

  $("filtros").addEventListener("submit", function (evento) {
    evento.preventDefault();
    cargarLista();
  });

  $("filtros").addEventListener("reset", function () {
    setTimeout(cargarLista, 0);
  });

  $("reintentar").addEventListener("click", recargar);
  $("salir").addEventListener("click", window.Api.cerrarSesion);

  iniciarSesionUi();
  recargar();
})();
