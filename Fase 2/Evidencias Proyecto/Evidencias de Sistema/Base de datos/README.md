# Base de datos

PreVet usa **PostgreSQL** administrado en Supabase (base de datos como servicio), con conexión cifrada SSL/TLS a través del pooler de conexiones. En el entorno de desarrollo local, sin archivo `.env`, el sistema usa SQLite automáticamente.

| Archivo | Qué contiene |
|---|---|
| `01_usuario_y_base.sql` | Crea el usuario de la aplicación (`prevet_app`, sin permisos de superusuario) y la base `prevet` en UTF-8. Se ejecuta una vez como superusuario. |
| `02_tablas_y_datos.sql` | Esquema (DDL): crea las 34 tablas (22 propias de PreVet, 2 de relación y 10 de Django) con sus llaves primarias y foráneas, restricciones CHECK y UNIQUE e índices. Datos iniciales (DML): grupos Administración, Recepción y Veterinarios con sus permisos, especies, razas, etiquetas de alerta y la suscripción en periodo de prueba (plan Básico). |
| `Diccionario_Datos_PreVet.pdf` | Cada tabla con su descripción, columnas, tipos de dato, si admite nulos y sus llaves. |
| `Modelo_Entidad_Relacion_PreVet.png` / `.pdf` | Modelo entidad-relación con las 13 tablas principales y la cardinalidad de cada relación. |

## Cómo crear la base desde cero

```bash
psql -U postgres -f 01_usuario_y_base.sql
psql -U prevet_app -d prevet -f 02_tablas_y_datos.sql
```

Antes, cambia la contraseña de ejemplo `CAMBIAR_ESTA_CLAVE` del primer script. La contraseña real nunca se sube a GitHub: la aplicación la lee del archivo `.env`.

También se puede crear con las migraciones del sistema (52 propias): `python manage.py migrate`. Los scripts se generaron desde esas migraciones y se probaron sobre una base PostgreSQL vacía.

Los scripts no incluyen cuentas de personas ni contraseñas. La primera cuenta de administración se crea con `python manage.py createsuperuser`, y el resto desde el menú **Personal** del sistema.
