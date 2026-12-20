document.addEventListener("DOMContentLoaded", () => {
  // Configuración de la escala institucional (ajústala si usas otra)
  const NOTA_MIN = 0.0;
  const NOTA_MAX = 5.0;
  const NOTA_APROBACION = 3.0;

  /* -----------------------------------------------------------
   * 1. CÁLCULO AUTOMÁTICO Y VALIDACIÓN DE NOTAS (calificaciones.html)
   * ----------------------------------------------------------- */
  const inputsNota = document.querySelectorAll('input[type="number"][name^="nota_"]');

  inputsNota.forEach((input) => {
    input.addEventListener("input", () => {
      const fila = input.closest("tr");
      if (!fila) return;

      const valor = parseFloat(input.value);
      const celdaPromedio = fila.querySelector("td:nth-child(4) strong");
      const badgeEstado = fila.querySelector("td:nth-child(5) .badge");

      // Validar si el campo está vacío o fuera de rango
      if (isNaN(valor)) {
        if (celdaPromedio) celdaPromedio.textContent = "0.00";
        if (badgeEstado) {
          badgeEstado.textContent = "Sin nota";
          badgeEstado.className = "badge badge-warning";
        }
        input.style.borderColor = "";
        return;
      }

      if (valor < NOTA_MIN || valor > NOTA_MAX) {
        input.style.borderColor = "#dc2626";
        if (badgeEstado) {
          badgeEstado.textContent = `Rango: ${NOTA_MIN} - ${NOTA_MAX}`;
          badgeEstado.className = "badge badge-danger";
        }
        return;
      }

      // Nota válida: quitar borde de error y actualizar promedio + estado
      input.style.borderColor = "";
      if (celdaPromedio) {
        celdaPromedio.textContent = valor.toFixed(2);
      }

      if (badgeEstado) {
        if (valor >= NOTA_APROBACION) {
          badgeEstado.textContent = "Aprobado";
          badgeEstado.className = "badge badge-success";
        } else {
          badgeEstado.textContent = "Reprobado";
          badgeEstado.className = "badge badge-danger";
        }
      }
    });
  });

  /* -----------------------------------------------------------
   * 2. BÚSQUEDA EN TIEMPO REAL EN ESTUDIANTES (estudiantes.html)
   * ----------------------------------------------------------- */
  const inputBuscar = document.getElementById("buscar");
  if (inputBuscar) {
    inputBuscar.addEventListener("keyup", () => {
      const texto = inputBuscar.value.toLowerCase().trim();
      const filas = document.querySelectorAll("table tbody tr");

      filas.forEach((fila) => {
        const contenido = fila.textContent.toLowerCase();
        fila.style.display = contenido.includes(texto) ? "" : "none";
      });
    });
  }

  /* -----------------------------------------------------------
   * 3. VALIDACIÓN ANTES DE ENVIAR FORMULARIOS DE CALIFICACIONES
   * ----------------------------------------------------------- */
  const formNotas = document.querySelector('form[method="post"]');
  if (formNotas && inputsNota.length > 0) {
    formNotas.addEventListener("submit", (e) => {
      let hayError = false;

      inputsNota.forEach((input) => {
        const valor = parseFloat(input.value);
        if (input.value !== "" && (isNaN(valor) || valor < NOTA_MIN || valor > NOTA_MAX)) {
          hayError = true;
          input.style.borderColor = "#dc2626";
        }
      });

      if (hayError) {
        e.preventDefault();
        alert(`Por favor corrige las notas fuera de la escala (${NOTA_MIN} a ${NOTA_MAX}).`);
      }
    });
  }
});