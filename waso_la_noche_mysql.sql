-- WASO LA NOCHE
-- Esquema SQL base para MySQL / MariaDB (XAMPP)
-- Incluye solo las tablas del dominio del proyecto.
-- Las tablas internas de Django (por ejemplo django_session) deben crearse con:
-- python manage.py migrate

CREATE DATABASE IF NOT EXISTS waso_la_noche
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE waso_la_noche;

CREATE TABLE IF NOT EXISTS duenos (
    id_dueno INT AUTO_INCREMENT PRIMARY KEY,
    nombres VARCHAR(100) NOT NULL,
    apellidos VARCHAR(100) NOT NULL,
    correo VARCHAR(150) NOT NULL,
    contrasena VARCHAR(255) NOT NULL,
    telefono VARCHAR(30) NOT NULL DEFAULT '',
    UNIQUE KEY uq_duenos_correo (correo)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS discotecas (
    id_discoteca INT AUTO_INCREMENT PRIMARY KEY,
    id_dueno INT NOT NULL,
    nombre_discoteca VARCHAR(150) NOT NULL,
    url_logo VARCHAR(255) NOT NULL DEFAULT '',
    encuadre_logo_x SMALLINT UNSIGNED NOT NULL DEFAULT 50,
    encuadre_logo_y SMALLINT UNSIGNED NOT NULL DEFAULT 50,
    descripcion TEXT NOT NULL,
    bebidas_ofrecidas TEXT NOT NULL,
    ciudad VARCHAR(80) NOT NULL,
    zona VARCHAR(80) NOT NULL,
    direccion VARCHAR(200) NOT NULL,
    referencia_direccion VARCHAR(255) NOT NULL DEFAULT '',
    latitud DECIMAL(9,6) NULL,
    longitud DECIMAL(9,6) NULL,
    telefono_contacto VARCHAR(30) NOT NULL DEFAULT '',
    whatsapp_contacto VARCHAR(30) NOT NULL DEFAULT '',
    precio_entrada DECIMAL(8,2) NULL,
    hora_apertura TIME NULL,
    hora_cierre TIME NULL,
    KEY idx_discotecas_dueno (id_dueno),
    KEY idx_discotecas_ciudad (ciudad),
    KEY idx_discotecas_zona (zona),
    CONSTRAINT fk_discotecas_dueno
        FOREIGN KEY (id_dueno) REFERENCES duenos(id_dueno)
        ON DELETE CASCADE
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS configuracion_pagina_discoteca (
    id_discoteca INT PRIMARY KEY,
    color_primario VARCHAR(20) NOT NULL DEFAULT '#0d6efd',
    color_secundario VARCHAR(20) NOT NULL DEFAULT '#198754',
    color_fondo VARCHAR(20) NOT NULL DEFAULT '#ffffff',
    color_texto VARCHAR(20) NOT NULL DEFAULT '#212529',
    estilo_borde VARCHAR(30) NOT NULL DEFAULT 'redondeado',
    mostrar_eventos TINYINT(1) NOT NULL DEFAULT 1,
    mostrar_promociones TINYINT(1) NOT NULL DEFAULT 1,
    mostrar_galeria TINYINT(1) NOT NULL DEFAULT 1,
    CONSTRAINT fk_configuracion_discoteca
        FOREIGN KEY (id_discoteca) REFERENCES discotecas(id_discoteca)
        ON DELETE CASCADE
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS generos_musicales (
    id_genero_musical INT AUTO_INCREMENT PRIMARY KEY,
    nombre_genero VARCHAR(80) NOT NULL,
    UNIQUE KEY uq_generos_nombre (nombre_genero)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS discoteca_genero_musical (
    id_discoteca INT NOT NULL,
    id_genero_musical INT NOT NULL,
    PRIMARY KEY (id_discoteca, id_genero_musical),
    KEY idx_dgm_genero (id_genero_musical),
    CONSTRAINT fk_dgm_discoteca
        FOREIGN KEY (id_discoteca) REFERENCES discotecas(id_discoteca)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    CONSTRAINT fk_dgm_genero
        FOREIGN KEY (id_genero_musical) REFERENCES generos_musicales(id_genero_musical)
        ON DELETE CASCADE
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS eventos (
    id_evento INT AUTO_INCREMENT PRIMARY KEY,
    id_discoteca INT NOT NULL,
    titulo_evento VARCHAR(150) NOT NULL,
    descripcion_evento TEXT NOT NULL,
    fecha_hora_inicio DATETIME NOT NULL,
    fecha_hora_fin DATETIME NOT NULL,
    artista_invitado VARCHAR(120) NOT NULL DEFAULT '',
    precio_evento DECIMAL(8,2) NOT NULL,
    url_imagen_evento VARCHAR(255) NOT NULL DEFAULT '',
    KEY idx_eventos_discoteca (id_discoteca),
    KEY idx_eventos_fechas (fecha_hora_inicio, fecha_hora_fin),
    CONSTRAINT fk_eventos_discoteca
        FOREIGN KEY (id_discoteca) REFERENCES discotecas(id_discoteca)
        ON DELETE CASCADE
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS promociones (
    id_promocion INT AUTO_INCREMENT PRIMARY KEY,
    id_discoteca INT NOT NULL,
    titulo_promocion VARCHAR(150) NOT NULL,
    descripcion_promocion TEXT NOT NULL,
    fecha_hora_inicio DATETIME NOT NULL,
    fecha_hora_fin DATETIME NOT NULL,
    url_imagen_promocion VARCHAR(255) NOT NULL DEFAULT '',
    KEY idx_promociones_discoteca (id_discoteca),
    KEY idx_promociones_fechas (fecha_hora_inicio, fecha_hora_fin),
    CONSTRAINT fk_promociones_discoteca
        FOREIGN KEY (id_discoteca) REFERENCES discotecas(id_discoteca)
        ON DELETE CASCADE
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS multimedia_discoteca (
    id_multimedia INT AUTO_INCREMENT PRIMARY KEY,
    id_discoteca INT NOT NULL,
    tipo_multimedia VARCHAR(20) NOT NULL DEFAULT 'imagen',
    titulo_multimedia VARCHAR(120) NOT NULL,
    url_multimedia VARCHAR(255) NOT NULL,
    es_portada TINYINT(1) NOT NULL DEFAULT 0,
    orden_visualizacion INT UNSIGNED NOT NULL DEFAULT 1,
    KEY idx_multimedia_discoteca (id_discoteca),
    KEY idx_multimedia_orden (id_discoteca, orden_visualizacion),
    CONSTRAINT fk_multimedia_discoteca
        FOREIGN KEY (id_discoteca) REFERENCES discotecas(id_discoteca)
        ON DELETE CASCADE
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS resenas (
    id_resena INT AUTO_INCREMENT PRIMARY KEY,
    id_discoteca INT NOT NULL,
    apodo_visitante VARCHAR(80) NOT NULL,
    puntuacion_estrellas SMALLINT UNSIGNED NOT NULL,
    comentario_resena TEXT NOT NULL,
    fecha_resena DATETIME NOT NULL,
    KEY idx_resenas_discoteca (id_discoteca),
    KEY idx_resenas_fecha (fecha_resena),
    CONSTRAINT fk_resenas_discoteca
        FOREIGN KEY (id_discoteca) REFERENCES discotecas(id_discoteca)
        ON DELETE CASCADE
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS visitas_discoteca (
    id_visita INT AUTO_INCREMENT PRIMARY KEY,
    id_discoteca INT NOT NULL,
    fecha_visita DATETIME NOT NULL,
    KEY idx_visitas_discoteca (id_discoteca),
    KEY idx_visitas_fecha (fecha_visita),
    CONSTRAINT fk_visitas_discoteca
        FOREIGN KEY (id_discoteca) REFERENCES discotecas(id_discoteca)
        ON DELETE CASCADE
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
