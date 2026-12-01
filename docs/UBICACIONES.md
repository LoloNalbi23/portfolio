# Ubicaciones para la defensa

Las referencias usan líneas de la versión entregada.

## Pilares de POO

| Pilar | Archivo y línea | Qué mostrar |
|---|---|---|
| Abstracción | `app/models/base.py:8-25` | `EntidadBase` es una clase ORM abstracta. En las líneas 13–20 define `id` y `to_dict()`; `resumen()` en las líneas 23–25 lanza `NotImplementedError` como contrato común. El comentario explícito está en la línea 11. |
| Herencia | `app/models/proyecto.py:18` | `Proyecto` hereda de `EntidadBase`. También heredan `Usuario`, `Habilidad`, `Educacion`, `Experiencia` y `RedSocial`. |
| Encapsulamiento | `app/models/usuario.py:16` | `_password_hash` es privado por convención y se mapea a `password_hash`. La propiedad `password` permite asignar una clave, pero no leerla; el setter guarda el hash con Werkzeug. |
| Polimorfismo | `app/models/proyecto.py:32` | `Proyecto.resumen()` redefine el método de la base. También se redefine en `app/models/usuario.py:35`, `app/models/habilidad.py:32`, `app/models/educacion.py:24`, `app/models/experiencia.py:22` y `app/models/red_social.py:22`. Las plantillas invocan `item.resumen()` en `app/templates/partials/proyectos.html:6`, `app/templates/partials/educacion.html:7` y `app/templates/partials/experiencia.html:7`. |

## Animaciones y transiciones

| Efecto | Archivo y línea | Descripción |
|---|---|---|
| Anillos de habilidades | `app/static/js/skills.js:34-40` y `app/static/css/skills.css:8-9` | `IntersectionObserver` inicia el anillo al entrar en pantalla. El trazo tarda 1,2 s y el porcentaje cuenta desde cero. |
| Movimiento reducido para anillos | `app/static/css/skills.css:11-12` y `app/static/js/skills.js:6,28` | Con `prefers-reduced-motion`, se omite el conteo y se muestra el nivel final. |
| Aparición de secciones | `app/static/js/main.js:46-56`, `app/static/css/style.css:71-72` | Las secciones aparecen suavemente al entrar en el viewport. |
| Hover de tarjetas de proyectos | `app/static/css/style.css:150,153` | La tarjeta se eleva y la imagen amplía ligeramente. |
| Flecha de enlaces | `app/static/css/style.css:91` | La flecha se desplaza al pasar el cursor. |
| Preferencia de movimiento reducido del sitio | `app/static/css/style.css:264-266` | Reduce transiciones y animaciones para usuarios que lo solicitan. |

## Funcionalidades de edición

| Funcionalidad | Archivos | Qué mostrar |
|---|---|---|
| Experiencia nueva al inicio | `app/routes/edicion.py`, función `nueva_experiencia()` | El formulario ya no solicita un número de orden; la ruta desplaza los registros y asigna la posición inicial a la nueva experiencia. |
| Reordenar experiencia | `app/routes/edicion.py`, endpoints `mover_experiencia()` y `reordenar_experiencias()`; `app/templates/partials/experiencia.html`; `app/static/js/main.js` | Las flechas hacen POST protegido por CSRF. El arrastre actualiza la lista de IDs; el servidor comprueba que coincidan con todos los registros existentes antes de persistir el orden. |
| Categoría ágil | `app/models/habilidad.py`, `app/forms/__init__.py`, `app/routes/edicion.py`, `scripts/cargar_datos.py`, `docs/schema.sql` | `agil` agrupa metodologías y herramientas; puede asociarse a proyectos y aparece con color propio en las etiquetas del proyecto. Bases existentes requieren la migración `docs/migraciones/001_agregar_tipo_agil.sql`. |
