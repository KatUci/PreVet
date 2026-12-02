# Aplicación

Código fuente del sistema PreVet (Django 5.0 · Python 3.13), en dos formatos con el mismo contenido:

- **`PreVet_Codigo_Fuente.zip`**: los programas fuentes comprimidos, para descargar.
- **`sistema/`**: la misma carpeta sin comprimir, para revisarla directamente en GitHub.

Es una copia del código de la carpeta `sistema/` de la raíz del repositorio, actualizada al 02-12-2026. No incluye el archivo `.env` con la contraseña de la base de datos, ni la base local ni el entorno de Python: esos archivos nunca se suben a GitHub.

## Contenido

| Carpeta o archivo | Qué contiene |
|---|---|
| `prevet/` | Configuración del proyecto y conexión a la base de datos |
| `usuarios/` | Inicio de sesión con usuario o RUT, roles y permisos |
| `mascotas/` | Clientes con RUT, mascotas, tenencia, ficha, vacunas y fotos |
| `citas/` | Agenda, calendario, modelo de riesgo, confirmación, lista de espera y pagos |
| `core/` | Inicio, indicadores, horas en riesgo, importación desde Excel, planes de suscripción (página pública y contratación), uso del plan y personalización de marca |
| `portal/` | Mi PreVet: lo que ve el cliente |
| `templates/` y `static/` | Pantallas (HTML), estilos e imágenes |
| `Dockerfile` y `docker-compose.yml` | Instalación con Docker |
| `requirements.txt` | Librerías de Python que usa el sistema |

## Cómo ejecutarlo

Las instrucciones completas están en `INSTALACION.md`, en la raíz del repositorio. En resumen:

```bash
cd sistema
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Sin archivo `.env`, el sistema usa una base SQLite local. Para conectarse a PostgreSQL, se copia `.env.example` como `.env` y se completan los datos. Los scripts de la base de datos están en la carpeta `Base de datos`.

El sistema publicado está en https://prevet-delta.vercel.app
