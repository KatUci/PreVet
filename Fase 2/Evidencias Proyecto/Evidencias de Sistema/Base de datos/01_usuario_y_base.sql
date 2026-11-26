-- =============================================================
-- PreVet · 1 de 2 · Usuario y base de datos (PostgreSQL)
-- Proyecto APT Capstone · Duoc UC · Katalina Mora y Uciell Madrid
--
-- Se ejecuta UNA vez, conectado como superusuario (postgres):
--   psql -U postgres -f 01_usuario_y_base.sql
--
-- Crea el usuario con el que se conecta la aplicación y la base "prevet".
-- Antes de ejecutarlo, cambia la contraseña de ejemplo por una segura.
-- La contraseña real nunca va en el código: la aplicación la lee del archivo
-- .env (variables DB_NAME, DB_USER, DB_PASSWORD, DB_HOST y DB_PORT).
-- =============================================================

-- Usuario de la aplicación: puede conectarse, pero no es superusuario
-- ni puede crear otras bases o usuarios.
CREATE ROLE prevet_app WITH LOGIN PASSWORD 'CAMBIAR_ESTA_CLAVE'
    NOSUPERUSER NOCREATEDB NOCREATEROLE;

-- Base de datos de PreVet, con codificación UTF-8 (tildes y ñ).
CREATE DATABASE prevet
    WITH OWNER = prevet_app
         ENCODING = 'UTF8'
         TEMPLATE = template0;

-- Solo el dueño (prevet_app) puede entrar a la base.
REVOKE ALL ON DATABASE prevet FROM PUBLIC;
GRANT CONNECT, TEMPORARY ON DATABASE prevet TO prevet_app;
