"""
HU-01 - Inicio de sesión
Como usuario registrado quiero iniciar sesión con mi usuario y contraseña
para acceder a mi directorio de contactos.
"""
import pytest

from pages.paginas import ContactosPage, LoginPage


@pytest.mark.feliz
def test_hu01_login_exitoso(driver, base_url):
    """[Camino feliz] Login con credenciales válidas redirige a la lista de contactos."""
    login = LoginPage(driver, base_url).abrir()
    login.iniciar_sesion("admin", "Admin123")

    contactos = ContactosPage(driver, base_url)
    assert "/contactos" in contactos.url_actual()
    assert contactos.usuario_logueado() == "admin"
    assert "Bienvenido, admin." in contactos.mensajes("exito")


@pytest.mark.negativa
def test_hu01_login_clave_incorrecta(driver, base_url):
    """[Negativa] Login con contraseña incorrecta muestra error y no da acceso."""
    login = LoginPage(driver, base_url).abrir()
    login.iniciar_sesion("admin", "ClaveMala99")

    assert login.esta_en_login()
    assert "Usuario o contraseña incorrectos." in login.mensajes("error")


@pytest.mark.negativa
def test_hu01_acceso_sin_login(driver, base_url):
    """[Negativa] Entrar a /contactos sin sesión redirige al login."""
    driver.get(f"{base_url}/contactos")
    login = LoginPage(driver, base_url)

    assert login.esta_en_login()
    assert "Debe iniciar sesión para continuar." in login.mensajes("error")


@pytest.mark.limites
def test_hu01_login_campos_vacios(driver, base_url):
    """[Límites] Usuario y contraseña vacíos (longitud 0) son rechazados."""
    login = LoginPage(driver, base_url).abrir()
    login.iniciar_sesion("", "")

    assert login.esta_en_login()
    assert "Usuario y contraseña son obligatorios." in login.mensajes("error")


@pytest.mark.limites
@pytest.mark.parametrize("largo, mensaje", [
    (20, "Usuario o contraseña incorrectos."),        # justo en el límite: se valida contra la BD
    (21, "El usuario no puede superar 20 caracteres."),  # un carácter por encima: se rechaza
], ids=["usuario_20_caracteres", "usuario_21_caracteres"])
def test_hu01_login_largo_usuario(driver, base_url, largo, mensaje):
    """[Límites] Usuario de 20 caracteres se acepta para validar; 21 se rechaza por longitud."""
    login = LoginPage(driver, base_url).abrir()
    login.iniciar_sesion("u" * largo, "Admin123")

    assert login.esta_en_login()
    assert mensaje in login.mensajes("error")
