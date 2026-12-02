"""
HU-02 - Crear contacto
Como usuario autenticado quiero registrar un contacto con nombre, teléfono y correo
para tenerlo guardado en mi directorio.
"""
import pytest

from pages.paginas import FormularioPage


@pytest.mark.feliz
def test_hu02_crear_contacto_valido(crear_contacto):
    """[Camino feliz] Crear un contacto con datos válidos lo muestra en la lista."""
    lista = crear_contacto("Ana Martínez", "8095551234", "ana@correo.com")

    assert "Contacto creado correctamente." in lista.mensajes("exito")
    assert lista.datos_de("Ana Martínez") == {
        "nombre": "Ana Martínez", "telefono": "8095551234", "email": "ana@correo.com",
    }


@pytest.mark.negativa
def test_hu02_crear_contacto_campos_vacios(sesion):
    """[Negativa] Guardar el formulario vacío muestra los 3 errores obligatorios."""
    formulario = sesion.abrir().ir_a_nuevo()
    formulario.guardar()

    errores = formulario.mensajes("error")
    assert formulario.sigue_en_formulario()
    assert "El nombre es obligatorio." in errores
    assert "El teléfono es obligatorio." in errores
    assert "El correo es obligatorio." in errores


@pytest.mark.negativa
def test_hu02_crear_contacto_email_invalido(crear_contacto, driver, base_url):
    """[Negativa] Un correo sin formato válido no se guarda."""
    crear_contacto("Pedro Gómez", "8095550000", "pedro-sin-arroba")
    formulario = FormularioPage(driver, base_url)

    assert formulario.sigue_en_formulario()
    assert "El correo no tiene un formato válido." in formulario.mensajes("error")


@pytest.mark.limites
@pytest.mark.parametrize("largo, aceptado", [(1, False), (2, True), (50, True), (51, False)],
                         ids=["nombre_1", "nombre_2", "nombre_50", "nombre_51"])
def test_hu02_limites_nombre(crear_contacto, driver, base_url, largo, aceptado):
    """[Límites] Nombre: 1 y 51 caracteres se rechazan; 2 y 50 se aceptan."""
    nombre = "N" * largo
    crear_contacto(nombre, "8095551111", "limite@correo.com")
    formulario = FormularioPage(driver, base_url)

    if aceptado:
        assert not formulario.sigue_en_formulario()
        assert "Contacto creado correctamente." in formulario.mensajes("exito")
    else:
        assert formulario.sigue_en_formulario()
        assert "El nombre debe tener entre 2 y 50 caracteres." in formulario.mensajes("error")


@pytest.mark.limites
@pytest.mark.parametrize("largo, aceptado", [(6, False), (7, True), (15, True), (16, False)],
                         ids=["telefono_6", "telefono_7", "telefono_15", "telefono_16"])
def test_hu02_limites_telefono(crear_contacto, driver, base_url, largo, aceptado):
    """[Límites] Teléfono: 6 y 16 dígitos se rechazan; 7 y 15 se aceptan."""
    telefono = "9" * largo
    crear_contacto("Luis Pérez", telefono, "luis@correo.com")
    formulario = FormularioPage(driver, base_url)

    if aceptado:
        assert "Contacto creado correctamente." in formulario.mensajes("exito")
    else:
        assert formulario.sigue_en_formulario()
        assert "El teléfono debe tener entre 7 y 15 dígitos." in formulario.mensajes("error")
