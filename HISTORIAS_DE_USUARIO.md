# Historias de usuario – Directorio de Contactos

> Este archivo es solo la **fuente para copiar** al tablero de Jira o Azure DevOps.
> La tarea exige que las historias estén documentadas en el tablero, no en el repositorio.

Épica: **Pruebas automatizadas del Directorio de Contactos**

---

## HU-01 · Inicio de sesión
**Como** usuario registrado
**quiero** iniciar sesión con mi usuario y contraseña
**para** acceder a mi directorio de contactos de forma segura.

**Criterios de aceptación**
1. Dado que ingreso usuario `admin` y contraseña `Admin123`, cuando presiono "Entrar", entonces accedo a la lista de contactos y veo "Bienvenido, admin.".
2. El nombre del usuario conectado se muestra en la barra superior.
3. Un usuario de hasta 20 caracteres es aceptado para validarse contra la base de datos.

**Criterios de rechazo**
1. Si la contraseña es incorrecta, se muestra "Usuario o contraseña incorrectos." y permanezco en el login.
2. Si dejo usuario o contraseña vacíos, se muestra "Usuario y contraseña son obligatorios.".
3. Si el usuario tiene más de 20 caracteres, se muestra "El usuario no puede superar 20 caracteres.".
4. Si intento entrar a `/contactos` sin iniciar sesión, soy redirigido al login con "Debe iniciar sesión para continuar.".

**Casos de prueba (Selenium):** `tests/test_hu01_login.py`
| Tipo | Prueba |
|---|---|
| Camino feliz | test_hu01_login_exitoso |
| Negativa | test_hu01_login_clave_incorrecta, test_hu01_acceso_sin_login |
| Límites | test_hu01_login_campos_vacios, test_hu01_login_largo_usuario (20 / 21) |

---

## HU-02 · Crear contacto
**Como** usuario autenticado
**quiero** registrar un contacto con nombre, teléfono y correo
**para** tenerlo guardado en mi directorio.

**Criterios de aceptación**
1. Con datos válidos, al presionar "Guardar" se muestra "Contacto creado correctamente." y el contacto aparece en la lista.
2. El nombre se acepta con 2 a 50 caracteres.
3. El teléfono se acepta solo con números, de 7 a 15 dígitos.
4. El correo se acepta con formato válido (texto@dominio.ext), máximo 100 caracteres.

**Criterios de rechazo**
1. Si algún campo está vacío, se muestra el mensaje "… es obligatorio." de ese campo y no se guarda.
2. Si el nombre tiene 1 o más de 50 caracteres, se muestra "El nombre debe tener entre 2 y 50 caracteres.".
3. Si el teléfono tiene menos de 7 o más de 15 dígitos, se muestra "El teléfono debe tener entre 7 y 15 dígitos.".
4. Si el correo no tiene formato válido, se muestra "El correo no tiene un formato válido.".

**Casos de prueba (Selenium):** `tests/test_hu02_crear_contacto.py`
| Tipo | Prueba |
|---|---|
| Camino feliz | test_hu02_crear_contacto_valido |
| Negativa | test_hu02_crear_contacto_campos_vacios, test_hu02_crear_contacto_email_invalido |
| Límites | test_hu02_limites_nombre (1 / 2 / 50 / 51), test_hu02_limites_telefono (6 / 7 / 15 / 16) |

---

## HU-03 · Consultar y buscar contactos
**Como** usuario autenticado
**quiero** ver la lista de mis contactos y buscarlos por nombre
**para** encontrar rápidamente la información que necesito.

**Criterios de aceptación**
1. La lista muestra todos los contactos ordenados alfabéticamente por nombre.
2. Al buscar un texto, solo se muestran los contactos cuyo nombre lo contiene.
3. Se permite un texto de búsqueda de hasta 50 caracteres.

**Criterios de rechazo**
1. Si la búsqueda no coincide con ningún contacto, se muestra "No se encontraron contactos.".
2. Si no hay contactos registrados, se muestra "No se encontraron contactos.".
3. Si el texto de búsqueda supera 50 caracteres, se muestra "La búsqueda no puede superar 50 caracteres.".

**Casos de prueba (Selenium):** `tests/test_hu03_consultar_contactos.py`
| Tipo | Prueba |
|---|---|
| Camino feliz | test_hu03_listar_contactos, test_hu03_buscar_por_nombre |
| Negativa | test_hu03_buscar_inexistente |
| Límites | test_hu03_lista_vacia, test_hu03_limite_texto_busqueda (50 / 51) |

---

## HU-04 · Editar contacto
**Como** usuario autenticado
**quiero** modificar los datos de un contacto
**para** mantener mi directorio actualizado.

**Criterios de aceptación**
1. Al presionar "Editar", el formulario se abre con los datos actuales del contacto.
2. Con datos válidos, al guardar se muestra "Contacto actualizado correctamente." y la lista refleja los nuevos datos.
3. Se aplican las mismas reglas de validación que al crear (nombre de 2 a 50 caracteres).

**Criterios de rechazo**
1. Si el teléfono contiene letras, se muestra "El teléfono solo puede contener números." y el contacto conserva sus datos originales.
2. Si el nombre supera 50 caracteres, se muestra "El nombre debe tener entre 2 y 50 caracteres.".
3. Si se intenta editar un contacto que no existe, se muestra "El contacto no existe.".

**Casos de prueba (Selenium):** `tests/test_hu04_editar_contacto.py`
| Tipo | Prueba |
|---|---|
| Camino feliz | test_hu04_editar_contacto_valido |
| Negativa | test_hu04_editar_telefono_con_letras, test_hu04_editar_contacto_inexistente |
| Límites | test_hu04_limite_nombre_al_editar (50 / 51) |

---

## HU-05 · Eliminar contacto
**Como** usuario autenticado
**quiero** eliminar un contacto con confirmación previa
**para** quitar los contactos que ya no necesito sin borrarlos por error.

**Criterios de aceptación**
1. Al presionar "Eliminar" se muestra una pantalla de confirmación con el nombre del contacto.
2. Al confirmar, se muestra "Contacto eliminado correctamente." y el contacto desaparece de la lista.
3. Al eliminar el último contacto, la lista queda vacía y muestra "No se encontraron contactos.".

**Criterios de rechazo**
1. Si cancelo la confirmación, se muestra "Eliminación cancelada." y el contacto sigue en la lista.
2. Si se intenta eliminar un contacto que no existe, se muestra "El contacto no existe.".

**Casos de prueba (Selenium):** `tests/test_hu05_eliminar_contacto.py`
| Tipo | Prueba |
|---|---|
| Camino feliz | test_hu05_eliminar_con_confirmacion |
| Negativa | test_hu05_cancelar_eliminacion, test_hu05_eliminar_inexistente |
| Límites | test_hu05_eliminar_ultimo_contacto |
