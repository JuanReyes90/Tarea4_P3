"""
HU-04 - Editar contacto
Como usuario autenticado quiero modificar los datos de un contacto
para mantener mi directorio actualizado.
"""
import pytest

from pages.paginas import ContactosPage


@pytest.fixture
def contacto_existente(crear_contacto):
    return crear_contacto("José Ramírez", "8097778888", "jose@correo.com")


@pytest.mark.feliz
def test_hu04_editar_contacto_valido(contacto_existente):
    """[Camino feliz] Editar teléfono y correo guarda los nuevos valores."""
    formulario = contacto_existente.editar("José Ramírez")
    formulario.llenar("José Ramírez", "8299990000", "jose.nuevo@correo.com")
    lista = formulario.guardar()

    assert "Contacto actualizado correctamente." in lista.mensajes("exito")
    assert lista.datos_de("José Ramírez") == {
        "nombre": "José Ramírez", "telefono": "8299990000", "email": "jose.nuevo@correo.com",
    }


@pytest.mark.negativa
def test_hu04_editar_telefono_con_letras(contacto_existente, driver, base_url):
    """[Negativa] Un teléfono con letras se rechaza y el contacto original no cambia."""
    formulario = contacto_existente.editar("José Ramírez")
    formulario.llenar("José Ramírez", "809ABC1234", "jose@correo.com")
    formulario.guardar()

    assert formulario.sigue_en_formulario()
    assert "El teléfono solo puede contener números." in formulario.mensajes("error")

    lista = ContactosPage(driver, base_url).abrir()
    assert lista.datos_de("José Ramírez")["telefono"] == "8097778888"


@pytest.mark.negativa
def test_hu04_editar_contacto_inexistente(sesion, driver, base_url):
    """[Negativa] Editar un ID que no existe redirige a la lista con un error."""
    driver.get(f"{base_url}/contactos/99999/editar")
    lista = ContactosPage(driver, base_url)
    assert "El contacto no existe." in lista.mensajes("error")


@pytest.mark.limites
@pytest.mark.parametrize("largo, aceptado", [(50, True), (51, False)],
                         ids=["nombre_50", "nombre_51"])
def test_hu04_limite_nombre_al_editar(contacto_existente, driver, base_url, largo, aceptado):
    """[Límites] Al editar, nombre de 50 caracteres se guarda; 51 se rechaza."""
    nuevo = "E" * largo
    formulario = contacto_existente.editar("José Ramírez")
    formulario.llenar(nuevo, "8097778888", "jose@correo.com")
    formulario.guardar()

    if aceptado:
        lista = ContactosPage(driver, base_url)
        assert "Contacto actualizado correctamente." in lista.mensajes("exito")
        assert nuevo in lista.nombres()
    else:
        assert formulario.sigue_en_formulario()
        assert "El nombre debe tener entre 2 y 50 caracteres." in formulario.mensajes("error")
