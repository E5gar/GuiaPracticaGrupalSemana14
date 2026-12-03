(function () {
  if (window.Api.leerToken()) {
    window.location.replace("dashboard.html");
    return;
  }

  var formulario = document.getElementById("formulario-acceso");
  var usuario = document.getElementById("usuario");
  var clave = document.getElementById("clave");
  var enviar = document.getElementById("enviar");
  var enviarTexto = document.getElementById("enviar-texto");
  var verClave = document.getElementById("ver-clave");
  var mensaje = document.getElementById("mensaje");
  var mensajeTexto = document.getElementById("mensaje-texto");
  var mensajeTraza = document.getElementById("mensaje-traza");

  var cuenta = null;
  var textoOriginal = enviarTexto.textContent;

  function mostrar(texto, espera, requestId) {
    mensaje.hidden = false;
    mensaje.classList.toggle("mensaje--espera", Boolean(espera));
    mensajeTexto.textContent = texto;
    mensajeTraza.textContent = requestId ? "Traza " + requestId : "";
  }

  function ocultar() {
    mensaje.hidden = true;
    usuario.removeAttribute("aria-invalid");
    clave.removeAttribute("aria-invalid");
  }

  function ocupado(si) {
    enviar.disabled = si;
    enviar.setAttribute("aria-busy", si ? "true" : "false");
    enviarTexto.textContent = si ? "Verificando" : textoOriginal;
  }

  function cuentaAtras(segundos) {
    var restante = segundos;
    enviar.disabled = true;

    function pintar() {
      mostrar("Demasiados intentos de acceso. Podrás reintentar en " + restante + " s.", true);
    }

    pintar();
    clearInterval(cuenta);
    cuenta = setInterval(function () {
      restante -= 1;
      if (restante <= 0) {
        clearInterval(cuenta);
        cuenta = null;
        ocultar();
        enviar.disabled = false;
        return;
      }
      pintar();
    }, 1000);
  }

  verClave.addEventListener("click", function () {
    var visible = clave.type === "text";
    clave.type = visible ? "password" : "text";
    verClave.setAttribute("aria-pressed", visible ? "false" : "true");
    verClave.setAttribute("aria-label", visible ? "Mostrar clave" : "Ocultar clave");
  });

  formulario.addEventListener("submit", async function (evento) {
    evento.preventDefault();
    if (cuenta) {
      return;
    }
    ocultar();

    var valorUsuario = usuario.value.trim();
    var valorClave = clave.value;

    if (!valorUsuario || !valorClave) {
      if (!valorUsuario) {
        usuario.setAttribute("aria-invalid", "true");
      }
      if (!valorClave) {
        clave.setAttribute("aria-invalid", "true");
      }
      mostrar("Completa tu usuario y tu clave para continuar.");
      (valorUsuario ? clave : usuario).focus();
      return;
    }

    ocupado(true);

    try {
      var resultado = await window.Api.peticion("auth", "/api/login/", {
        metodo: "POST",
        cuerpo: { usuario: valorUsuario, clave: valorClave },
        sinToken: true,
        sinRedireccion: true
      });

      if (!resultado.datos || !resultado.datos.token) {
        mostrar("El servicio respondió sin credenciales válidas.", false, resultado.requestId);
        ocupado(false);
        return;
      }

      window.Api.guardarToken(resultado.datos.token);
      window.location.href = "dashboard.html";
    } catch (error) {
      ocupado(false);

      if (error.estado === 401) {
        usuario.setAttribute("aria-invalid", "true");
        clave.setAttribute("aria-invalid", "true");
        clave.value = "";
        clave.focus();
        mostrar("Usuario o clave incorrectos.", false, error.requestId);
        return;
      }

      if (error.estado === 429) {
        cuentaAtras(error.reintentoEn || 30);
        return;
      }

      mostrar(window.Api.mensajeDe(error), false, error.requestId);
    }
  });
})();
