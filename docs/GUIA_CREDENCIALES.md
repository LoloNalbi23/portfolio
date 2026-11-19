# Guía de credenciales

Las credenciales reales se configuran en tu computadora o en el panel del servicio. No las pegues en chats, prompts ni archivos versionados.

## Variables de entorno

| Variable | Qué es | De dónde sale | Dónde se carga |
|---|---|---|---|
| `DATABASE_URL` | Cadena de conexión de MySQL con PyMySQL | Panel de Clever Cloud: host, nombre de base, usuario, contraseña y puerto | `.env` local y variables de entorno de Render |
| `SECRET_KEY` | Secreto para firmar sesiones y proteger formularios | Generala localmente con `python -c "import secrets; print(secrets.token_hex(32))"` | `.env` local y variables de entorno de Render; generá valores propios |
| `FLASK_DEBUG` | Activa detalles de desarrollo y cookies no seguras para local | Valor fijo según el entorno | `1` solo en `.env` local; `0` en Render |

Ejemplo de formato con valores completamente falsos:

```text
DATABASE_URL=mysql+pymysql://demo_user:demo_pass@mysql-demo.example.invalid:3306/demo_db?charset=utf8mb4
```

## Secuencia de configuración

1. Copiá `.env.example` como `.env` y editá las variables para el entorno local.
2. Con la URL de Clever Cloud configurada desde tu computadora, ejecutá `python scripts/init_db.py --reset` **solo la primera vez**. Este comando borra y crea las tablas.
3. Ejecutá `python scripts/crear_admin.py`; la terminal pide usuario y contraseña. No las escribas en ningún archivo: solo se guarda el hash en MySQL.
4. Ejecutá `python scripts/cargar_datos.py` para importar el JSON y los archivos.
5. En Render, cargá `SECRET_KEY`, `DATABASE_URL` y `FLASK_DEBUG=0` en la sección de variables de entorno del servicio.
6. Desplegá y probá `/health`.

## Protección

- `.env` nunca se sube al repositorio.
- No compartas credenciales reales en chats, issues, repositorios o prompts.
- Si alguna credencial se filtra, regenerala en Clever Cloud y actualizá la variable en Render.
- No vuelvas a ejecutar `init_db.py --reset` sobre una base con datos que quieras conservar.
