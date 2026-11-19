/* Anima los anillos y el contador cuando cada habilidad entra en pantalla. */
document.addEventListener("DOMContentLoaded", () => {
  const anillos = document.querySelectorAll(".skill-ring__progress[data-nivel]");
  if (!anillos.length) return;

  const reducirMovimiento = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const circunferencia = 2 * Math.PI * 49;
  const completar = (anillo) => {
    const nivel = Math.max(0, Math.min(100, Number(anillo.dataset.nivel) || 0));
    anillo.style.setProperty("--anillo-offset", String(circunferencia * (1 - nivel / 100)));
    anillo.style.removeProperty("stroke-dashoffset");
    anillo.classList.add("is-complete");
    const contador = anillo.parentElement.querySelector("[data-contador]");
    if (reducirMovimiento || !contador) {
      if (contador) contador.textContent = `${nivel}%`;
      return;
    }
    const inicio = performance.now();
    const duracion = 1200;
    const actualizar = (ahora) => {
      const avance = Math.min((ahora - inicio) / duracion, 1);
      contador.textContent = `${Math.round(nivel * avance)}%`;
      if (avance < 1) window.requestAnimationFrame(actualizar);
    };
    window.requestAnimationFrame(actualizar);
  };

  if (reducirMovimiento || !("IntersectionObserver" in window)) {
    anillos.forEach(completar);
    return;
  }

  anillos.forEach((anillo) => { anillo.style.strokeDashoffset = String(circunferencia); });
  const observador = new IntersectionObserver((entradas, instancia) => {
    entradas.forEach((entrada) => {
      if (!entrada.isIntersecting) return;
      const anillo = entrada.target;
      anillo.classList.add("is-animated");
      window.requestAnimationFrame(() => completar(anillo));
      instancia.unobserve(anillo);
    });
  }, { threshold: 0.45 });
  anillos.forEach((anillo) => observador.observe(anillo));
});
