"""
HU-05 - Eliminar contacto
Como usuario autenticado quiero eliminar un contacto, con confirmación previa,
para quitar de mi directorio los contactos que ya no necesito.
"""
import pytest

from pages.paginas import ContactosPage


@pytest.fixture
def dos_contactos(crear_contacto):
    crear_contacto("Rosa Fernández", "8091231234", "rosa@correo.com")
    return crear_contacto("Miguel Torres", "8094564567", "miguel@correo.com")


@pytest.mark.feliz
def test_hu05_eliminar_con_confirmacion(dos_contactos):
    """[Camino feliz] Confirmar la eliminación quita el contacto de la lista."""
    lista = dos_contactos.abrir().eliminar("Miguel Torres").confirmar()

    assert "Contacto eliminado correctamente." in lista.mensajes("exito")
    assert lista.nombres() == ["Rosa Fernández"]


@pytest.mark.negativa
def test_hu05_cancelar_eliminacion(dos_contactos):
    """[Negativa] Cancelar la eliminación mantiene el contacto en la lista."""
    lista = dos_contactos.abrir().eliminar("Miguel Torres").cancelar()

    assert "Eliminación cancelada." in lista.mensajes("info")
    assert "Miguel Torres" in lista.nombres()


@pytest.mark.negativa
def test_hu05_eliminar_inexistente(sesion, driver, base_url):
    """[Negativa] Intentar eliminar un ID que no existe muestra error."""
    driver.get(f"{base_url}/contactos/99999/eliminar")
    lista = ContactosPage(driver, base_url)
    assert "El contacto no existe." in lista.mensajes("error")


@pytest.mark.limites
def test_hu05_eliminar_ultimo_contacto(crear_contacto):
    """[Límites] Eliminar el único contacto deja la lista en 0 y muestra el mensaje de vacío."""
    lista = crear_contacto("Único Contacto", "8090000000", "unico@correo.com")
    lista = lista.abrir().eliminar("Único Contacto").confirmar()

    assert lista.nombres() == []
    assert lista.muestra_sin_resultados()
