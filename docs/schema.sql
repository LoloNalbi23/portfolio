-- =====================================================================
-- Portfolio - Diseño físico (MySQL 8, InnoDB, utf8mb4)
-- Ejecutar sobre la base creada en Clever Cloud (no usar CREATE DATABASE ahí).
-- =====================================================================

SET NAMES utf8mb4;

-- Orden de borrado inverso a las dependencias (útil para reiniciar en desarrollo)
DROP TABLE IF EXISTS proyecto_habilidad;
DROP TABLE IF EXISTS proyecto;
DROP TABLE IF EXISTS habilidad;
DROP TABLE IF EXISTS experiencia;
DROP TABLE IF EXISTS educacion;
DROP TABLE IF EXISTS red_social;
DROP TABLE IF EXISTS perfil;
DROP TABLE IF EXISTS usuario;
DROP TABLE IF EXISTS archivo;

-- ---------------------------------------------------------------------
-- usuario: solo el administrador (quien activa el modo edición)
-- ---------------------------------------------------------------------
CREATE TABLE usuario (
    id            INT UNSIGNED  NOT NULL AUTO_INCREMENT,
    username      VARCHAR(50)   NOT NULL,
    password_hash VARCHAR(255)  NOT NULL,          -- hash de werkzeug, nunca la contraseña
    creado_en     TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_usuario_username (username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ---------------------------------------------------------------------
-- archivo: foto de perfil, CV (PDF) e imágenes de proyectos y logos.
-- Se guardan en la base (Clever Cloud) porque el hosting gratuito tiene
-- sistema de archivos efímero. Límite de tamaño: se valida en la app (ej. 2 MB).
-- ---------------------------------------------------------------------
CREATE TABLE archivo (
    id              INT UNSIGNED  NOT NULL AUTO_INCREMENT,
    nombre_original VARCHAR(255)  NOT NULL,
    mime_type       VARCHAR(100)  NOT NULL,         -- image/webp, image/jpeg, application/pdf
    tamano          INT UNSIGNED  NOT NULL,         -- bytes
    contenido       MEDIUMBLOB    NOT NULL,         -- hasta 16 MB
    subido_en       TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ---------------------------------------------------------------------
-- perfil: una única fila (id = 1). Datos de Header y "Acerca de"
-- El logo y el banner de identidad son fijos y van en static/img (no se editan)
-- ---------------------------------------------------------------------
CREATE TABLE perfil (
    id          TINYINT UNSIGNED NOT NULL DEFAULT 1,
    nombre      VARCHAR(100)     NOT NULL,
    titulo      VARCHAR(100)     NOT NULL DEFAULT 'Full Stack Developer Jr',
    descripcion TEXT             NULL,             -- "sobre mí"
    email       VARCHAR(120)     NULL,
    foto_id     INT UNSIGNED     NULL,             -- foto de perfil (tabla archivo)
    cv_id       INT UNSIGNED     NULL,             -- CV en PDF (tabla archivo)
    PRIMARY KEY (id),
    CONSTRAINT ck_perfil_unico CHECK (id = 1),
    CONSTRAINT fk_perfil_foto FOREIGN KEY (foto_id)
        REFERENCES archivo (id) ON DELETE SET NULL ON UPDATE CASCADE,
    CONSTRAINT fk_perfil_cv FOREIGN KEY (cv_id)
        REFERENCES archivo (id) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ---------------------------------------------------------------------
-- red_social: íconos del Header
-- ---------------------------------------------------------------------
CREATE TABLE red_social (
    id        INT UNSIGNED     NOT NULL AUTO_INCREMENT,
    perfil_id TINYINT UNSIGNED NOT NULL DEFAULT 1,
    nombre    VARCHAR(50)      NOT NULL,           -- "GitHub", "LinkedIn"
    url       VARCHAR(255)     NOT NULL,
    icono     VARCHAR(60)      NOT NULL,           -- clase del ícono, ej. "fa-brands fa-github"
    orden     SMALLINT         NOT NULL DEFAULT 0,
    PRIMARY KEY (id),
    CONSTRAINT fk_red_perfil FOREIGN KEY (perfil_id)
        REFERENCES perfil (id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ---------------------------------------------------------------------
-- educacion: formación, cursos y certificaciones
-- anio_fin NULL = en curso
-- ---------------------------------------------------------------------
CREATE TABLE educacion (
    id          INT UNSIGNED  NOT NULL AUTO_INCREMENT,
    institucion VARCHAR(150)  NOT NULL,
    titulo      VARCHAR(150)  NOT NULL,            -- carrera o título
    anio_inicio SMALLINT      NOT NULL,
    anio_fin    SMALLINT      NULL,
    logo_id     INT UNSIGNED  NULL,                -- logo del instituto (tabla archivo)
    orden       SMALLINT      NOT NULL DEFAULT 0,
    PRIMARY KEY (id),
    CONSTRAINT ck_educacion_anios CHECK (anio_fin IS NULL OR anio_fin >= anio_inicio),
    CONSTRAINT fk_educacion_logo FOREIGN KEY (logo_id)
        REFERENCES archivo (id) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ---------------------------------------------------------------------
-- experiencia: puede quedar vacía, la estructura debe existir
-- fecha_fin NULL = trabajo actual
-- ---------------------------------------------------------------------
CREATE TABLE experiencia (
    id           INT UNSIGNED  NOT NULL AUTO_INCREMENT,
    empresa      VARCHAR(150)  NOT NULL,
    puesto       VARCHAR(150)  NOT NULL,
    descripcion  TEXT          NULL,
    fecha_inicio DATE          NOT NULL,
    fecha_fin    DATE          NULL,
    orden        SMALLINT      NOT NULL DEFAULT 0,
    PRIMARY KEY (id),
    CONSTRAINT ck_experiencia_fechas CHECK (fecha_fin IS NULL OR fecha_fin >= fecha_inicio)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ---------------------------------------------------------------------
-- habilidad: Hard & Soft Skills + idiomas, con su nivel (0-100) para el anillo
-- Solo las de tipo 'dura' se vinculan a proyectos (regla en la aplicación)
-- ---------------------------------------------------------------------
CREATE TABLE habilidad (
    id     INT UNSIGNED                      NOT NULL AUTO_INCREMENT,
    nombre VARCHAR(60)                       NOT NULL,
    tipo   ENUM('dura', 'blanda', 'idioma')  NOT NULL,
    nivel  TINYINT UNSIGNED                  NOT NULL DEFAULT 0,
    icono  VARCHAR(60)                       NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uq_habilidad_nombre_tipo (nombre, tipo),
    CONSTRAINT ck_habilidad_nivel CHECK (nivel BETWEEN 0 AND 100)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ---------------------------------------------------------------------
-- proyecto
-- ---------------------------------------------------------------------
CREATE TABLE proyecto (
    id                INT UNSIGNED  NOT NULL AUTO_INCREMENT,
    nombre            VARCHAR(120)  NOT NULL,
    fecha_realizacion DATE          NOT NULL,
    descripcion       TEXT          NOT NULL,
    enlace            VARCHAR(255)  NULL,            -- repositorio, demo o evidencia
    imagen_id         INT UNSIGNED  NULL,            -- imagen de evidencia (tabla archivo)
    orden             SMALLINT      NOT NULL DEFAULT 0,
    PRIMARY KEY (id),
    CONSTRAINT fk_proyecto_imagen FOREIGN KEY (imagen_id)
        REFERENCES archivo (id) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ---------------------------------------------------------------------
-- proyecto_habilidad: relación N:M (tecnologías usadas por proyecto)
-- ---------------------------------------------------------------------
CREATE TABLE proyecto_habilidad (
    proyecto_id  INT UNSIGNED NOT NULL,
    habilidad_id INT UNSIGNED NOT NULL,
    PRIMARY KEY (proyecto_id, habilidad_id),
    KEY idx_ph_habilidad (habilidad_id),
    CONSTRAINT fk_ph_proyecto  FOREIGN KEY (proyecto_id)
        REFERENCES proyecto (id)  ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_ph_habilidad FOREIGN KEY (habilidad_id)
        REFERENCES habilidad (id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ---------------------------------------------------------------------
-- Consulta de ejemplo: cuántos proyectos usan cada tecnología
-- SELECT h.nombre, h.nivel, COUNT(ph.proyecto_id) AS cant_proyectos
-- FROM habilidad h
-- LEFT JOIN proyecto_habilidad ph ON ph.habilidad_id = h.id
-- WHERE h.tipo = 'dura'
-- GROUP BY h.id, h.nombre, h.nivel
-- ORDER BY cant_proyectos DESC,
-- ---------------------------------------------------------------------
