"""
Configuración común de las pruebas (fixtures y hooks de pytest).

- Levanta la aplicación Flask en un puerto de pruebas con una base de datos temporal.
- Crea el navegador Chrome con Selenium WebDriver.
- Toma una captura de pantalla automática al final de CADA prueba
  (pase o falle), la guarda en reports/screenshots/ y la incrusta en el reporte HTML.
"""
import base64
import os
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service

RAIZ = Path(__file__).resolve().parent.parent
CARPETA_CAPTURAS = RAIZ / "reports" / "screenshots"
PUERTO = int(os.environ.get("PUERTO_PRUEBAS", "5055"))


# ------------------------------------------------------------------ servidor
def _esperar_puerto(puerto, segundos=15):
    limite = time.time() + segundos
    while time.time() < limite:
        with socket.socket() as s:
            if s.connect_ex(("127.0.0.1", puerto)) == 0:
                return True
        time.sleep(0.2)
    return False


@pytest.fixture(scope="session")
def base_de_datos():
    carpeta = tempfile.mkdtemp(prefix="contactos_test_")
    return os.path.join(carpeta, "contactos_test.db")


@pytest.fixture(scope="session")
def base_url(base_de_datos):
    """Inicia la app en segundo plano y devuelve su URL."""
    entorno = dict(os.environ, CONTACTOS_DB=base_de_datos, PORT=str(PUERTO))
    proceso = subprocess.Popen(
        [sys.executable, str(RAIZ / "app" / "app.py")],
        env=entorno, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    if not _esperar_puerto(PUERTO):
        proceso.kill()
        pytest.exit("No se pudo iniciar la aplicación Flask para las pruebas.")
    yield f"http://127.0.0.1:{PUERTO}"
    proceso.terminate()
    proceso.wait(timeout=10)


@pytest.fixture(autouse=True)
def limpiar_contactos(base_de_datos, base_url):
    """Cada prueba empieza con la tabla de contactos vacía (pruebas independientes)."""
    db = sqlite3.connect(base_de_datos)
    db.execute("DELETE FROM contactos")
    db.commit()
    db.close()


# ------------------------------------------------------------------ navegador
@pytest.fixture
def driver():
    opciones = webdriver.ChromeOptions()
    if os.environ.get("HEADLESS", "").strip() == "1":
        opciones.add_argument("--headless=new")
    opciones.add_argument("--window-size=1280,900")
    opciones.add_argument("--no-sandbox")
    opciones.add_argument("--disable-dev-shm-usage")
    if os.environ.get("CHROME_BINARY"):
        opciones.binary_location = os.environ["CHROME_BINARY"]

    # Selenium Manager descarga el driver correcto automáticamente.
    # CHROMEDRIVER_PATH solo se usa si quieres forzar un driver específico.
    if os.environ.get("CHROMEDRIVER_PATH"):
        servicio = Service(os.environ["CHROMEDRIVER_PATH"], service_args=["--disable-build-check"])
    else:
        servicio = Service()
    navegador = webdriver.Chrome(options=opciones, service=servicio)
    navegador.implicitly_wait(3)
    yield navegador
    navegador.quit()


# ------------------------------------------------------------------ capturas + reporte
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    resultado = yield
    reporte = resultado.get_result()
    reporte.description = (item.function.__doc__ or "").strip()

    if reporte.when != "call":
        return
    navegador = item.funcargs.get("driver")
    if navegador is None:
        return

    CARPETA_CAPTURAS.mkdir(parents=True, exist_ok=True)
    estado = "PASS" if reporte.passed else "FAIL"
    nombre = item.name.replace("[", "_").replace("]", "").replace("/", "_")
    ruta = CARPETA_CAPTURAS / f"{nombre}_{estado}.png"
    navegador.save_screenshot(str(ruta))

    plugin_html = item.config.pluginmanager.getplugin("html")
    if plugin_html is not None:
        imagen = base64.b64encode(ruta.read_bytes()).decode()
        extras = getattr(reporte, "extras", [])
        extras.append(plugin_html.extras.image(imagen, mime_type="image/png"))
        reporte.extras = extras


# Columnas extra en el reporte HTML: descripción de la prueba y hora
def pytest_html_report_title(report):
    report.title = "Reporte de Pruebas Automatizadas - Directorio de Contactos (Tarea 4)"


def pytest_html_results_table_header(cells):
    cells.insert(2, "<th>Descripción</th>")
    cells.insert(3, '<th class="sortable time" data-column-type="time">Hora</th>')


def pytest_html_results_table_row(report, cells):
    cells.insert(2, f"<td>{getattr(report, 'description', '')}</td>")
    cells.insert(3, f'<td class="col-time">{datetime.now().strftime("%H:%M:%S")}</td>')


def pytest_configure(config):
    """Datos del proyecto que aparecen en la sección 'Environment' del reporte."""
    try:
        from pytest_metadata.plugin import metadata_key
        meta = config.stash[metadata_key]
    except Exception:
        return
    meta["Proyecto"] = "Directorio de Contactos (Flask + SQLite)"
    meta["Autor"] = "Juan E. Reyes Morillo - 20231104"
    meta["Herramienta"] = "Selenium WebDriver + pytest (Python)"


# ------------------------------------------------------------------ fixtures de negocio
USUARIO_VALIDO = "admin"
CLAVE_VALIDA = "Admin123"


@pytest.fixture
def sesion(driver, base_url):
    """Abre el navegador ya con la sesión iniciada y devuelve la página de contactos."""
    from pages.paginas import ContactosPage, LoginPage
    LoginPage(driver, base_url).abrir().iniciar_sesion(USUARIO_VALIDO, CLAVE_VALIDA)
    return ContactosPage(driver, base_url)


@pytest.fixture
def crear_contacto(sesion):
    """Crea un contacto desde la interfaz y vuelve a la lista."""
    def _crear(nombre, telefono, email):
        lista = sesion.abrir()
        formulario = lista.ir_a_nuevo()
        formulario.llenar(nombre, telefono, email)
        return formulario.guardar()
    return _crear
