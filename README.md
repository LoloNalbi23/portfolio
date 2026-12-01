# Portfolio personal

Aplicación full stack de portfolio construida con Python 3.12, Flask 3, Jinja2 y MySQL. El contenido profesional se carga desde los datos reales del usuario; no se generan proyectos de muestra.

## Estructura

- `app/`: fábrica Flask, extensiones, modelos, servicios, formularios, rutas, plantillas y recursos estáticos.
- `datos_iniciales/`: plantilla vacía, archivo local con datos personales (ignorado por Git) y recursos para cargar en MySQL.
- `docs/schema.sql`: fuente de verdad del diseño físico; crea exactamente nueve tablas.
- `scripts/`: inicialización del esquema, creación del administrador y carga transaccional de datos.
- `run.py`: punto de entrada de Gunicorn.

## Requisitos

- Python 3.12.
- Una base MySQL 8 vacía, local para desarrollo o alojada en Clever Cloud.
- Para el despliegue: cuenta de Render conectada al repositorio.

## Instalación local en PowerShell

Desde la carpeta raíz del repositorio:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Editá `.env` con `SECRET_KEY`, `DATABASE_URL` y `FLASK_DEBUG=1`. No compartas ni subas ese archivo.

### Inicializar la base y cargar el contenido

1. Revisá que `datos_iniciales/datos_iniciales.json` tenga los datos que aprobaste y que los archivos referenciados estén en `datos_iniciales/archivos/`.
2. Ejecutá `python scripts/init_db.py --reset`. **El flag confirma el borrado y recreación de las nueve tablas; usalo solo la primera vez o cuando quieras destruir el contenido de la base.**
3. Ejecutá `python scripts/crear_admin.py`. El script pide usuario y contraseña en la terminal; no hay registro público.
4. Ejecutá `python scripts/cargar_datos.py`. Para reemplazar el contenido público existente, usá `python scripts/cargar_datos.py --reemplazar`; el usuario administrador se conserva.
5. Iniciá el servidor con `python run.py` y visitá `http://127.0.0.1:5000`.

El cargador valida el JSON y procesa las imágenes y el PDF antes de abrir una transacción. Si la carga falla, se revierte completa. Las imágenes se verifican con Pillow, se redimensionan y se guardan como WebP; el CV debe ser un PDF válido. Todos los binarios se almacenan en MySQL, no en el disco efímero del hosting.

La experiencia nueva se agrega automáticamente arriba; desde la página, el administrador puede reordenar las tarjetas con flechas o arrastrándolas. Las habilidades admiten tecnologías (`dura`), metodologías/herramientas ágiles (`agil`), habilidades blandas e idiomas. Las habilidades ágiles pueden vincularse a proyectos y se distinguen con una etiqueta violeta. El JSON de carga acepta una lista `tecnologias` con nombres simples; si una habilidad con el mismo nombre existe como `dura` y `agil`, indicá cada una como `{"nombre":"...", "tipo":"agil"}` o con su tipo correspondiente.

## Modelo de datos

El diseño lógico está en [docs/modelo_er.mermaid](docs/modelo_er.mermaid) y el físico en [docs/schema.sql](docs/schema.sql). No se usa `db.create_all()`: `init_db.py` ejecuta el SQL controlado. Cada fila de perfil referencia de forma opcional la foto y el CV; proyectos y educación pueden referenciar archivos. Proyectos y habilidades tienen relación muchos a muchos, y solo se asocian tecnologías duras o herramientas ágiles.

Si ya tenés una base creada con el enum de habilidades anterior, ejecutá una sola vez [docs/migraciones/001_agregar_tipo_agil.sql](docs/migraciones/001_agregar_tipo_agil.sql) antes de desplegar el código nuevo. Es una migración aditiva; no hace falta reiniciar la base ni borrar registros. Para una base nueva, `schema.sql` ya incluye el nuevo tipo.

## Flujo de una petición

En `GET /`, la ruta consulta el perfil y las colecciones mediante los modelos SQLAlchemy, ordena los resultados y pasa las entidades a `app/templates/pages/inicio.html`. Jinja2 comparte `base.html` e incluye una plantilla parcial para cada sección. El navegador carga los estilos y scripts de `app/static/`. Las imágenes y el CV se sirven desde `GET /archivo/<id>` leyendo el BLOB diferido de MySQL.

## Seguridad

- El único usuario se crea con `crear_admin.py`; no existe ruta de registro.
- Flask-WTF y CSRF protegen formularios y acciones de edición.
- Flask-Login mantiene la sesión. El hash de contraseña se genera y verifica con Werkzeug; la clave original no se guarda.
- Todas las rutas del módulo de edición requieren sesión y los borrados son POST.
- `.env`, los datos personales y los archivos de carga están excluidos de Git.
- Cookies `HttpOnly`, `SameSite=Lax` y `Secure` fuera del modo local.
- `GET /health` ejecuta `SELECT 1`; ante un error responde solo `{"estado":"error"}` con estado 503, sin filtrar detalles.

## Despliegue en Clever Cloud y Render

1. Creá la base MySQL en Clever Cloud y copiá sus datos de conexión. Desde tu computadora, configurá `DATABASE_URL` para esa base y ejecutá, en orden, `python scripts/init_db.py --reset`, `python scripts/crear_admin.py` y `python scripts/cargar_datos.py`.
2. Subí el repositorio a GitHub sin `.env` ni los datos personales. El archivo `.gitignore` ya los excluye.
3. En Render, creá un Web Service conectado al repositorio y configurá el comando de inicio `gunicorn run:app --workers 1 --threads 2`.
4. En las variables de entorno de Render cargá `SECRET_KEY`, `DATABASE_URL` y `FLASK_DEBUG=0`. Usá la misma URL MySQL de Clever Cloud.
5. Desplegá y comprobá `https://<tu-servicio>/health`; cuando la base esté disponible debe responder `{"estado":"ok"}`.

La aplicación no puede crear la base Clever Cloud ni publicar el servicio sin acceso a las cuentas externas. La guía con los pasos de credenciales está en [docs/GUIA_CREDENCIALES.md](docs/GUIA_CREDENCIALES.md).

## Diseño y accesibilidad

El frontend usa CSS propio, Outfit, Font Awesome y Devicon por CDN. Las vistas son mobile-first, con puntos de adaptación para mobile (hasta 639 px), tablet (640–1023 px) y escritorio (desde 1024 px). Se respetan `prefers-reduced-motion`, se declaran textos alternativos, foco visible y atributos accesibles. Los detalles de POO y animación para la defensa están en [docs/UBICACIONES.md](docs/UBICACIONES.md).

La documentación preliminar en PDF con planificación, objetivos, organización y descripción del desarrollo está en [output/pdf/documentacion_proyecto.pdf](output/pdf/documentacion_proyecto.pdf).

## Decisiones anotadas

- El perfil usa la fila fija `id = 1`; no se permite crear más de un perfil.
- El resumen numérico y el uso de cada tecnología se calculan a partir de las filas presentes, sin valores prefijados.
- Los campos opcionales vacíos se muestran vacíos o con el estado vacío indicado en la consigna.
- El banner de tecnologías solo aparece si una habilidad dura tiene una clase Devicon; no se asignan íconos inventados a los datos.
- Se cargan exactamente los proyectos incluidos en el JSON aprobado. No se agrega un séptimo proyecto sin datos reales.
- El modo edición no admite borrar una tecnología o herramienta ágil mientras siga asociada a proyectos.
