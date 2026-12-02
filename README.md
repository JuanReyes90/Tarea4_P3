# Tarea 4 – Pruebas Automatizadas con Selenium

**Estudiante:** Juan E. Reyes Morillo · **Matrícula:** 20231104
**Asignatura:** Programación III – ITLA · **Profesor:** Kelyn Tejada

Pruebas automatizadas con **Selenium WebDriver + Python (pytest)** sobre una aplicación web
propia: un **Directorio de Contactos** con inicio de sesión y CRUD completo (Flask + SQLite).

> No se usa Selenium IDE. Todas las pruebas están escritas en código Python.

## Enlaces
| Entregable | Enlace |
|---|---|
| Historias de usuario (Jira) | https://juanreyes90.atlassian.net/browse/T4P3-1 |
| Video demostrativo (YouTube) | https://youtu.be/0EKKfIQV2s0 |
| Reporte HTML | [`reports/reporte.html`](reports/reporte.html) |
| Capturas de pantalla | [`reports/screenshots/`](reports/screenshots/) |

## Estructura
```
Tarea4_P3/
├── app/                      # Aplicación base (Flask + SQLite)
│   ├── app.py                # Login + CRUD de contactos
│   ├── templates/            # Vistas HTML
│   └── static/style.css
├── tests/                    # Pruebas automatizadas con Selenium
│   ├── conftest.py           # Servidor de pruebas, navegador, capturas y reporte
│   ├── pages/paginas.py      # Page Object Model (una clase por pantalla)
│   ├── test_hu01_login.py
│   ├── test_hu02_crear_contacto.py
│   ├── test_hu03_consultar_contactos.py
│   ├── test_hu04_editar_contacto.py
│   └── test_hu05_eliminar_contacto.py
├── reports/
│   ├── reporte.html          # Reporte HTML con resultados y capturas incrustadas
│   └── screenshots/          # Una captura PNG automática por escenario
├── HISTORIAS_DE_USUARIO.md   # Texto fuente de las HU (documentadas en el tablero)
├── pytest.ini
└── requirements.txt
```

## Cobertura de pruebas
5 historias de usuario · 32 casos ejecutados · cada flujo tiene camino feliz, prueba negativa y prueba de límites.

| HU | Flujo | Camino feliz | Negativa | Límites |
|---|---|---|---|---|
| HU-01 | Inicio de sesión | Login válido | Clave incorrecta · acceso sin login | Campos vacíos · usuario 20/21 caracteres |
| HU-02 | Crear contacto | Datos válidos | Campos vacíos · correo inválido | Nombre 1/2/50/51 · teléfono 6/7/15/16 |
| HU-03 | Consultar / buscar | Listar · buscar | Búsqueda sin resultados | Lista vacía · búsqueda 50/51 |
| HU-04 | Editar contacto | Edición válida | Teléfono con letras · ID inexistente | Nombre 50/51 |
| HU-05 | Eliminar contacto | Confirmar | Cancelar · ID inexistente | Eliminar el último contacto |

## Cómo ejecutar
Requisitos: **Python 3.10+** y **Google Chrome**. Selenium Manager descarga el ChromeDriver correcto solo.

```bash
python -m venv venv
venv\Scripts\activate          # Windows  (en Linux/Mac: source venv/bin/activate)
pip install -r requirements.txt

# Ejecutar todas las pruebas (abre Chrome, genera reporte y capturas)
pytest

# Modo demostración: más lento para que se vea en el video
set DEMO_PAUSA=0.7 && pytest    # Windows CMD
$env:DEMO_PAUSA="0.7"; pytest   # Windows PowerShell

# Sin abrir ventana del navegador
set HEADLESS=1 && pytest
```

Al terminar se generan:
- `reports/reporte.html` → resultados, descripción de cada prueba y la captura incrustada.
- `reports/screenshots/*.png` → una captura por escenario (`_PASS` o `_FAIL` en el nombre).

Las pruebas levantan la aplicación solas en el puerto 5055 con una base de datos temporal,
así que no hace falta iniciarla aparte.

### Ejecutar la aplicación manualmente
```bash
python app/app.py
```
Abrir http://127.0.0.1:5000 · usuario: `admin` · contraseña: `Admin123`
