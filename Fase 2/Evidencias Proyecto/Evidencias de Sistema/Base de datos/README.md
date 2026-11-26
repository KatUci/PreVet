# Base de datos

PreVet usa **PostgreSQL** (en producción, Supabase, región São Paulo, con conexión cifrada SSL). Para trabajar sin conexión, el sistema usa SQLite automáticamente.

| Archivo | Qué contiene |
|---|---|
| `01_usuario_y_base.sql` | Crea el usuario de la aplicación (`prevet_app`, sin permisos de superusuario) y la base `prevet` en UTF-8. Se ejecuta una vez como superusuario. |
| `02_tablas_y_datos.sql` | Crea las 33 tablas (21 propias de PreVet, 2 de relación y 10 de Django) con sus llaves primarias y foráneas, restricciones e índices, y carga los datos iniciales: grupos Administración, Recepción y Veterinarios con sus permisos, especies, razas, etiquetas de alerta y la suscripción en prueba gratis. |
| `Diccionario_Datos_PreVet.pdf` | Cada tabla con su descripción, columnas, tipos, si puede quedar vacía y sus llaves. |
| `Modelo_Entidad_Relacion_PreVet.png` / `.pdf` | Modelo entidad-relación con las 13 tablas principales y la cardinalidad de cada relación. |

## Cómo crear la base desde cero

```bash
psql -U postgres -f 01_usuario_y_base.sql
psql -U prevet_app -d prevet -f 02_tablas_y_datos.sql
```

Antes, cambia la contraseña de ejemplo `CAMBIAR_ESTA_CLAVE` del primer script. La contraseña real nunca se sube a GitHub: la aplicación la lee del archivo `.env`.

También se puede crear con las migraciones del sistema (49 propias): `python manage.py migrate`. Los scripts se generaron desde esas migraciones y se probaron sobre una base PostgreSQL vacía.

Los scripts no incluyen cuentas de personas ni contraseñas. La primera cuenta de administración se crea con `python manage.py createsuperuser`, y el resto desde el menú **Personal** del sistema.
