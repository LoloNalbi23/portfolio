/* Menú móvil, navegación activa, aparición de secciones y controles de nivel. */
document.addEventListener("DOMContentLoaded", () => {
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const menuButton = document.querySelector(".menu-toggle");
  const menu = document.querySelector("#menu-principal");

  const experienceList = document.querySelector(".experience-list");
  const experienceOrderForm = document.querySelector("#experience-reorder-form");
  if (experienceList && experienceOrderForm) {
    let draggedCard = null;
    const dragHandles = experienceList.querySelectorAll("[data-experience-drag]");
    dragHandles.forEach((handle) => {
      handle.addEventListener("dragstart", (event) => {
        draggedCard = handle.closest(".experience-card");
        if (!draggedCard) return;
        event.dataTransfer.effectAllowed = "move";
        event.dataTransfer.setData("text/plain", draggedCard.dataset.experienceId);
        draggedCard.classList.add("is-dragging");
      });
      handle.addEventListener("dragend", () => {
        draggedCard?.classList.remove("is-dragging");
        experienceList.querySelectorAll(".is-drop-target").forEach((card) => card.classList.remove("is-drop-target"));
        draggedCard = null;
      });
    });

    experienceList.querySelectorAll(".experience-card").forEach((card) => {
      card.addEventListener("dragover", (event) => {
        if (!draggedCard || draggedCard === card) return;
        event.preventDefault();
        event.dataTransfer.dropEffect = "move";
        card.classList.add("is-drop-target");
      });
      card.addEventListener("dragleave", (event) => {
        if (!card.contains(event.relatedTarget)) card.classList.remove("is-drop-target");
      });
      card.addEventListener("drop", (event) => {
        if (!draggedCard || draggedCard === card) return;
        event.preventDefault();
        const before = event.clientY < card.getBoundingClientRect().top + card.offsetHeight / 2;
        experienceList.insertBefore(draggedCard, before ? card : card.nextSibling);
        card.classList.remove("is-drop-target");
        const ids = [...experienceList.querySelectorAll(".experience-card")].map((item) => item.dataset.experienceId);
        const inputs = experienceOrderForm.querySelectorAll('input[name="orden_ids"]');
        ids.forEach((id, index) => { inputs[index].value = id; });
        document.querySelector("#experience-reorder-help").textContent = "Guardando el nuevo orden...";
        experienceOrderForm.requestSubmit();
      });
    });
  }

  if (menuButton && menu) {
    const cerrarMenu = () => {
      menu.classList.remove("is-open");
      menuButton.setAttribute("aria-expanded", "false");
      menuButton.setAttribute("aria-label", "Abrir menú");
      menuButton.innerHTML = '<i class="fa-solid fa-bars" aria-hidden="true"></i>';
    };
    menuButton.addEventListener("click", () => {
      const abierto = menuButton.getAttribute("aria-expanded") === "true";
      if (abierto) cerrarMenu();
      else {
        menu.classList.add("is-open");
        menuButton.setAttribute("aria-expanded", "true");
        menuButton.setAttribute("aria-label", "Cerrar menú");
        menuButton.innerHTML = '<i class="fa-solid fa-xmark" aria-hidden="true"></i>';
      }
    });
    menu.querySelectorAll("a").forEach((enlace) => enlace.addEventListener("click", cerrarMenu));
    window.addEventListener("resize", () => { if (window.innerWidth >= 640) cerrarMenu(); });
  }

  const numero = document.querySelector("#year");
  if (numero) numero.textContent = new Date().getFullYear();

  const nivelNumero = document.querySelectorAll("[data-nivel-numero]");
  const nivelRango = document.querySelectorAll("[data-nivel-rango]");
  nivelNumero.forEach((campo, indice) => {
    const rango = nivelRango[indice];
    const salida = campo.parentElement.querySelector("[data-nivel-salida]");
    const sincronizar = (valor) => {
      campo.value = valor;
      rango.value = valor;
      salida.value = `${valor}%`;
      salida.textContent = `${valor}%`;
    };
    campo.addEventListener("input", () => sincronizar(campo.value));
    rango.addEventListener("input", () => sincronizar(rango.value));
  });

  if (!reduceMotion && "IntersectionObserver" in window) {
    document.documentElement.classList.add("js-enabled");
    const observador = new IntersectionObserver((entradas, instancia) => {
      entradas.forEach((entrada) => {
        if (entrada.isIntersecting) {
          entrada.target.classList.add("is-visible");
          instancia.unobserve(entrada.target);
        }
      });
    }, { threshold: 0.12 });
    document.querySelectorAll(".section-reveal").forEach((seccion) => observador.observe(seccion));

    const enlaces = document.querySelectorAll("[data-nav]");
    const secciones = [...enlaces].map((enlace) => document.getElementById(enlace.dataset.nav)).filter(Boolean);
    const observadorNav = new IntersectionObserver((entradas) => {
      entradas.forEach((entrada) => {
        if (!entrada.isIntersecting) return;
        enlaces.forEach((enlace) => enlace.classList.toggle("is-active", enlace.dataset.nav === entrada.target.id));
      });
    }, { rootMargin: "-35% 0px -55% 0px" });
    secciones.forEach((seccion) => observadorNav.observe(seccion));
  } else {
    document.querySelectorAll(".section-reveal").forEach((seccion) => seccion.classList.add("is-visible"));
  }
});
