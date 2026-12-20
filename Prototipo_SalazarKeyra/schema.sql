-- Esquema relacional para MySQL 8.4 (InnoDB) - SICE
CREATE DATABASE IF NOT EXISTS sice_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE sice_db;

CREATE TABLE usuario (
    id_usuario INT AUTO_INCREMENT PRIMARY KEY,
    correo VARCHAR(120) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    rol ENUM('ADMIN', 'DOCENTE', 'ESTUDIANTE') NOT NULL
) ENGINE=InnoDB;

CREATE TABLE alumno (
    id_alumno INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario INT NOT NULL UNIQUE,
    matricula VARCHAR(30) NOT NULL UNIQUE,
    nombre_completo VARCHAR(150) NOT NULL,
    telefono VARCHAR(20),
    FOREIGN KEY (id_usuario) REFERENCES usuario(id_usuario) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE docente (
    id_docente INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario INT NOT NULL UNIQUE,
    num_empleado VARCHAR(30) NOT NULL UNIQUE,
    nombre_completo VARCHAR(150) NOT NULL,
    FOREIGN KEY (id_usuario) REFERENCES usuario(id_usuario) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE materia (
    id_materia INT AUTO_INCREMENT PRIMARY KEY,
    clave VARCHAR(20) NOT NULL UNIQUE,
    nombre VARCHAR(120) NOT NULL,
    creditos INT NOT NULL DEFAULT 6
) ENGINE=InnoDB;

CREATE TABLE prerrequisito (
    id_materia INT NOT NULL,
    id_materia_req INT NOT NULL,
    PRIMARY KEY (id_materia, id_materia_req),
    FOREIGN KEY (id_materia) REFERENCES materia(id_materia) ON DELETE CASCADE,
    FOREIGN KEY (id_materia_req) REFERENCES materia(id_materia) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE grupo (
    id_grupo INT AUTO_INCREMENT PRIMARY KEY,
    id_materia INT NOT NULL,
    id_docente INT NOT NULL,
    periodo VARCHAR(30) NOT NULL,
    cupo_maximo INT NOT NULL DEFAULT 35,
    fecha_fin_examenes DATE NULL,
    FOREIGN KEY (id_materia) REFERENCES materia(id_materia),
    FOREIGN KEY (id_docente) REFERENCES docente(id_docente)
) ENGINE=InnoDB;

CREATE TABLE inscripcion (
    id_inscripcion INT AUTO_INCREMENT PRIMARY KEY,
    id_alumno INT NOT NULL,
    id_grupo INT NOT NULL,
    fecha_inscripcion DATE NOT NULL,
    UNIQUE KEY uq_alumno_grupo (id_alumno, id_grupo),
    FOREIGN KEY (id_alumno) REFERENCES alumno(id_alumno),
    FOREIGN KEY (id_grupo) REFERENCES grupo(id_grupo)
) ENGINE=InnoDB;

CREATE TABLE asistencia (
    id_asistencia INT AUTO_INCREMENT PRIMARY KEY,
    id_inscripcion INT NOT NULL,
    fecha DATE NOT NULL,
    estado ENUM('PRESENTE', 'FALTA', 'RETARDO') NOT NULL DEFAULT 'PRESENTE',
    FOREIGN KEY (id_inscripcion) REFERENCES inscripcion(id_inscripcion) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE calificacion (
    id_calificacion INT AUTO_INCREMENT PRIMARY KEY,
    id_inscripcion INT NOT NULL UNIQUE,
    parcial_1 DECIMAL(4,2) DEFAULT NULL,
    parcial_2 DECIMAL(4,2) DEFAULT NULL,
    final DECIMAL(4,2) DEFAULT NULL,
    cerrada BOOLEAN NOT NULL DEFAULT FALSE,
    FOREIGN KEY (id_inscripcion) REFERENCES inscripcion(id_inscripcion) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE auditoria_calificacion (
    id_auditoria INT AUTO_INCREMENT PRIMARY KEY,
    id_calificacion INT NOT NULL,
    id_usuario INT NOT NULL,
    valor_anterior DECIMAL(4,2) NULL,
    valor_nuevo DECIMAL(4,2) NULL,
    fecha_cambio DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_calificacion) REFERENCES calificacion(id_calificacion) ON DELETE CASCADE,
    FOREIGN KEY (id_usuario) REFERENCES usuario(id_usuario)
) ENGINE=InnoDB;
