"""
HU-03 - Consultar y buscar contactos
Como usuario autenticado quiero ver la lista de mis contactos y buscarlos por nombre
para encontrar rápidamente la información que necesito.
"""
import pytest


@pytest.fixture
def tres_contactos(crear_contacto):
    crear_contacto("Carlos Rodríguez", "8091112222", "carlos@correo.com")
    crear_contacto("María López", "8293334444", "maria@correo.com")
    return crear_contacto("Carla Santos", "8495556666", "carla@correo.com")


@pytest.mark.feliz
def test_hu03_listar_contactos(tres_contactos):
    """[Camino feliz] La lista muestra todos los contactos ordenados por nombre."""
    lista = tres_contactos.abrir()
    assert lista.nombres() == ["Carla Santos", "Carlos Rodríguez", "María López"]


@pytest.mark.feliz
def test_hu03_buscar_por_nombre(tres_contactos):
    """[Camino feliz] Buscar 'Carl' muestra solo los contactos que coinciden."""
    lista = tres_contactos.abrir()
    lista.buscar("Carl")
    assert lista.nombres() == ["Carla Santos", "Carlos Rodríguez"]


@pytest.mark.negativa
def test_hu03_buscar_inexistente(tres_contactos):
    """[Negativa] Buscar un nombre que no existe muestra 'No se encontraron contactos'."""
    lista = tres_contactos.abrir()
    lista.buscar("Zacarías")
    assert lista.nombres() == []
    assert lista.muestra_sin_resultados()


@pytest.mark.limites
def test_hu03_lista_vacia(sesion):
    """[Límites] Con 0 contactos registrados la lista muestra el mensaje de vacío."""
    lista = sesion.abrir()
    assert lista.nombres() == []
    assert lista.muestra_sin_resultados()


@pytest.mark.limites
@pytest.mark.parametrize("largo, permitido", [(50, True), (51, False)],
                         ids=["busqueda_50", "busqueda_51"])
def test_hu03_limite_texto_busqueda(tres_contactos, largo, permitido):
    """[Límites] Búsqueda de 50 caracteres se permite; 51 muestra error."""
    lista = tres_contactos.abrir()
    lista.buscar("b" * largo)

    if permitido:
        assert lista.error_busqueda() == ""
        assert lista.muestra_sin_resultados()
    else:
        assert lista.error_busqueda() == "La búsqueda no puede superar 50 caracteres."
