"""
Page Object Model: cada clase representa una pantalla de la aplicación
y expone las acciones que una persona haría en ella.
"""
import os
import time

from selenium.common.exceptions import StaleElementReferenceException, WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

# Pausa opcional entre acciones para que se vea bien en el video (ej: DEMO_PAUSA=0.8)
PAUSA = float(os.environ.get("DEMO_PAUSA", "0"))


class PaginaBase:
    def __init__(self, driver, base_url):
        self.driver = driver
        self.base_url = base_url
        self.espera = WebDriverWait(driver, 10)

    def pausa(self):
        if PAUSA:
            time.sleep(PAUSA)

    def escribir(self, localizador, texto):
        # Reintenta si el DOM se refrescó justo al localizar el campo
        for intento in range(3):
            try:
                campo = self.espera.until(EC.visibility_of_element_located(localizador))
                campo.clear()
                campo.send_keys(texto)
                break
            except (StaleElementReferenceException, WebDriverException):
                if intento == 2:
                    raise
                time.sleep(0.3)
        self.pausa()

    def clic(self, localizador):
        """Hace clic y espera a que cargue la nueva página (evita leer la página vieja)."""
        for intento in range(3):
            try:
                pagina_anterior = self.driver.find_element(By.TAG_NAME, "html")
                boton = self.espera.until(EC.element_to_be_clickable(localizador))
                break
            except (StaleElementReferenceException, WebDriverException):
                if intento == 2:
                    raise
                time.sleep(0.3)
        boton.click()
        self.esperar_nueva_pagina(pagina_anterior)

    def clic_elemento(self, elemento):
        pagina_anterior = self.driver.find_element(By.TAG_NAME, "html")
        elemento.click()
        self.esperar_nueva_pagina(pagina_anterior)

    def esperar_nueva_pagina(self, pagina_anterior):
        """Espera a que la página anterior desaparezca y la nueva termine de cargar."""
        def pagina_vieja_desaparecio(_driver):
            try:
                pagina_anterior.tag_name
                return False
            except WebDriverException:  # incluye StaleElementReferenceException
                return True
        self.espera.until(pagina_vieja_desaparecio)
        self.espera.until(lambda d: d.execute_script("return document.readyState") == "complete")
        self.pausa()

    def mensajes(self, tipo):
        """Devuelve los textos de las alertas de un tipo: 'error', 'exito' o 'info'."""
        return [e.text for e in self.driver.find_elements(By.CSS_SELECTOR, f".alerta-{tipo}")]

    def url_actual(self):
        return self.driver.current_url


class LoginPage(PaginaBase):
    USUARIO = (By.ID, "usuario")
    CLAVE = (By.ID, "clave")
    BOTON = (By.ID, "btn-login")

    def abrir(self):
        self.driver.get(f"{self.base_url}/login")
        self.pausa()
        return self

    def iniciar_sesion(self, usuario, clave):
        self.escribir(self.USUARIO, usuario)
        self.escribir(self.CLAVE, clave)
        self.clic(self.BOTON)

    def esta_en_login(self):
        return len(self.driver.find_elements(*self.BOTON)) == 1


class ContactosPage(PaginaBase):
    BTN_NUEVO = (By.ID, "btn-nuevo")
    BUSCAR = (By.ID, "buscar")
    BTN_BUSCAR = (By.ID, "btn-buscar")
    FILAS = (By.CSS_SELECTOR, "tr.fila-contacto")
    SIN_RESULTADOS = (By.ID, "sin-resultados")
    ERROR_BUSQUEDA = (By.ID, "error-busqueda")
    USUARIO_ACTUAL = (By.ID, "usuario-actual")

    def abrir(self):
        self.driver.get(f"{self.base_url}/contactos")
        self.pausa()
        return self

    def ir_a_nuevo(self):
        self.clic(self.BTN_NUEVO)
        return FormularioPage(self.driver, self.base_url)

    def buscar(self, texto):
        self.escribir(self.BUSCAR, texto)
        self.clic(self.BTN_BUSCAR)

    def nombres(self):
        return [f.find_element(By.CLASS_NAME, "col-nombre").text
                for f in self.driver.find_elements(*self.FILAS)]

    def fila_de(self, nombre):
        for fila in self.driver.find_elements(*self.FILAS):
            if fila.find_element(By.CLASS_NAME, "col-nombre").text == nombre:
                return fila
        raise AssertionError(f"No se encontró el contacto '{nombre}' en la tabla")

    def datos_de(self, nombre):
        fila = self.fila_de(nombre)
        return {
            "nombre": fila.find_element(By.CLASS_NAME, "col-nombre").text,
            "telefono": fila.find_element(By.CLASS_NAME, "col-telefono").text,
            "email": fila.find_element(By.CLASS_NAME, "col-email").text,
        }

    def editar(self, nombre):
        self.clic_elemento(self.fila_de(nombre).find_element(By.CLASS_NAME, "btn-editar"))
        return FormularioPage(self.driver, self.base_url)

    def eliminar(self, nombre):
        self.clic_elemento(self.fila_de(nombre).find_element(By.CLASS_NAME, "btn-eliminar"))
        return EliminarPage(self.driver, self.base_url)

    def muestra_sin_resultados(self):
        return len(self.driver.find_elements(*self.SIN_RESULTADOS)) == 1

    def error_busqueda(self):
        el = self.driver.find_elements(*self.ERROR_BUSQUEDA)
        return el[0].text if el else ""

    def usuario_logueado(self):
        return self.driver.find_element(*self.USUARIO_ACTUAL).text


class FormularioPage(PaginaBase):
    NOMBRE = (By.ID, "nombre")
    TELEFONO = (By.ID, "telefono")
    EMAIL = (By.ID, "email")
    GUARDAR = (By.ID, "btn-guardar")

    def llenar(self, nombre, telefono, email):
        self.escribir(self.NOMBRE, nombre)
        self.escribir(self.TELEFONO, telefono)
        self.escribir(self.EMAIL, email)

    def guardar(self):
        self.clic(self.GUARDAR)
        return ContactosPage(self.driver, self.base_url)

    def sigue_en_formulario(self):
        return len(self.driver.find_elements(*self.GUARDAR)) == 1


class EliminarPage(PaginaBase):
    CONFIRMAR = (By.ID, "btn-confirmar")
    CANCELAR = (By.ID, "btn-no")

    def confirmar(self):
        self.clic(self.CONFIRMAR)
        return ContactosPage(self.driver, self.base_url)

    def cancelar(self):
        self.clic(self.CANCELAR)
        return ContactosPage(self.driver, self.base_url)
