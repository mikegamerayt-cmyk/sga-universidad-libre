DROP DATABASE IF EXISTS sga_universidad;

CREATE DATABASE sga_universidad
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE sga_universidad;

CREATE TABLE estudiantes (
  id        VARCHAR(20)  PRIMARY KEY,
  nombre    VARCHAR(120) NOT NULL,
  email     VARCHAR(120) NOT NULL,
  codigo    VARCHAR(30)  NOT NULL,
  programa  VARCHAR(120)
);

CREATE TABLE docentes (
  id            VARCHAR(20)  PRIMARY KEY,
  nombre        VARCHAR(120) NOT NULL,
  email         VARCHAR(120) NOT NULL,
  especialidad  VARCHAR(120),
  titulo        VARCHAR(80)
);

CREATE TABLE cursos (
  codigo       VARCHAR(20)  PRIMARY KEY,
  nombre       VARCHAR(120) NOT NULL,
  creditos     INT DEFAULT 3,
  cupo_maximo  INT DEFAULT 30,
  docente_id   VARCHAR(20),
  FOREIGN KEY (docente_id) REFERENCES docentes(id)
);

CREATE TABLE matriculas (
  id             INT AUTO_INCREMENT PRIMARY KEY,
  estudiante_id  VARCHAR(20) NOT NULL,
  curso_codigo   VARCHAR(20) NOT NULL,
  FOREIGN KEY (estudiante_id) REFERENCES estudiantes(id),
  FOREIGN KEY (curso_codigo)  REFERENCES cursos(codigo),
  UNIQUE KEY uq_mat (estudiante_id, curso_codigo)
);

CREATE TABLE calificaciones (
  id            INT AUTO_INCREMENT PRIMARY KEY,
  matricula_id  INT NOT NULL,
  actividad     VARCHAR(80) NOT NULL,
  nota          DECIMAL(3,1) NOT NULL,
  CONSTRAINT chk_nota CHECK (nota >= 0.0 AND nota <= 5.0),
  FOREIGN KEY (matricula_id) REFERENCES matriculas(id) ON DELETE CASCADE
);

SHOW TABLES;