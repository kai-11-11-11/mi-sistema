# WASO LA NOCHE

Sistema web monolítico en Django para información, promoción y administración de discotecas de La Paz y El Alto.

## Stack

- Django Templates + Bootstrap 5
- MySQL local con XAMPP
- PyMySQL
- Sesiones propias para dueños

## Configuración rápida

1. Crear entorno virtual:
   - `python -m venv .venv`
   - `.venv\Scripts\activate`
2. Instalar dependencias:
   - `pip install -r requirements.txt`
3. Crear `.env` a partir de `.env.example`
4. Crear la base de datos MySQL:
   - `CREATE DATABASE waso_la_noche CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;`
5. Generar y aplicar migraciones:
   - `python manage.py makemigrations`
   - `python manage.py migrate`
6. Cargar catálogos base:
   - `python manage.py cargar_catalogos_iniciales`
7. Ejecutar el servidor:
   - `python manage.py runserver`

## Credenciales y acceso

- Los visitantes no inician sesión.
- Los dueños se registran en `/duenos/registro/`.
- El panel privado está en `/panel/`.

