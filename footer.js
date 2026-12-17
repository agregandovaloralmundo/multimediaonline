document.addEventListener("DOMContentLoaded", function () {
  if (!document.getElementById("footer-mobile-break-style")) {
    const style = document.createElement("style");
    style.id = "footer-mobile-break-style";
    style.textContent = `
      .footer-mobile-br {
        display: none;
      }
      @media (max-width: 767.98px) {
        .footer-mobile-br {
          display: block;
        }
      }
    `;
    document.head.appendChild(style);
  }

  const footerHTML = `
    <footer class="bg-primary text-white text-center py-3 mt-auto">
      <p class="mb-1">Derechos reservados © 2025 - 2032<span class="footer-mobile-br"></span> Agregando Valor Al Mundo 🌐</p>
      <p class="mb-0 small">
        <a href="politica-privacidad.html" class="text-white text-decoration-none">Política de Privacidad</a>
        <span class="mx-2">|</span>
        <a href="terminos-condiciones.html" class="text-white text-decoration-none">Términos y Condiciones</a>
      </p>
    </footer>
  `;

  const placeholder = document.getElementById("footer-placeholder");
  if (placeholder) {
    placeholder.innerHTML = footerHTML;
  } else {
    console.error("Error: Elemento con id 'footer-placeholder' no encontrado en el DOM.");
  }

  (function registrarVisitaSitio() {
    try {
      const pagina = window.location.pathname.split("/").pop() || "index.html";
      const claveSesion = "avm_visita_" + pagina;
      if (sessionStorage.getItem(claveSesion)) return;
      sessionStorage.setItem(claveSesion, "1");

      fetch("https://generador-ia.agregandovaloralmundo.arb.workers.dev/visita", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ pagina })
      }).catch(() => {});
    } catch {}
  })();
});