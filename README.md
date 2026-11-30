# Sistema de gestión de un hospital

Proyecto de la materia **Métodos de desarrollo de software** (Universidad del Caribe, Ing. en Datos). Profesor: Mauricio Giles Pérez. Equipo 6.

**Integrantes:** Jonatan David Macdonal Rodas, Isai Lopez Broca, Erick Daniel Reyes Torrecilla, Jonathan Alexander Gonzalez Romero y Jose Gabriel Canche Cen.

Aplicación web que apoya la operación de un hospital en tres áreas: admisión y consulta externa, atención médica, y facturación junto con farmacia. Se diseñó con la metodología RUP y se desarrolló con SCRUM en Jira, en dos sprints de una semana.

## Contenido

- [Tecnologías](#tecnologías)
- [Instalación](#instalación)
- [Usuarios de prueba](#usuarios-de-prueba)
- [Estructura del proyecto](#estructura-del-proyecto)
- [Módulos](#módulos)
- [Permisos por rol](#permisos-por-rol)
- [Reglas de negocio implementadas](#reglas-de-negocio-implementadas)
- [Flujo completo para probar](#flujo-completo-para-probar)
- [Trazabilidad](#trazabilidad)
- [Modelo de datos](#modelo-de-datos)
- [Decisiones técnicas](#decisiones-técnicas)
- [Documentación y gestión](#documentación-y-gestión)
- [Alcance](#alcance)

## Tecnologías

- Python y Django 6.1.3
- SQLite (`db.sqlite3`, uso local; el diseño original contempla PostgreSQL)
- Django Templates y Bootstrap 5.3.3
- Git y GitHub

## Instalación

Pasos para Windows:

1. Clonar el repositorio y abrir la carpeta en VS Code.
2. Crear y activar el entorno virtual:
   ```
   python -m venv venv
   .\venv\Scripts\activate
   ```
3. Instalar dependencias (ver [requirements.txt](requirements.txt)):
   ```
   pip install -r requirements.txt
   ```
4. Crear las tablas:
   ```
   python manage.py migrate
   ```
5. Crear un superusuario:
   ```
   python manage.py createsuperuser
   ```
6. Iniciar el servidor:
   ```
   python manage.py runserver
   ```
7. Abrir `http://127.0.0.1:8000/`.

Los roles son grupos de Django (Admisión, Médico, Enfermería, Farmacéutico, Cajero, Dirección y Paciente). Se crean y se asignan a los usuarios desde `/admin/`. Para que un paciente use el portal, su usuario debe estar en el grupo Paciente y ligado a su ficha desde `/admin/` (Pacientes, campo Usuario).

## Usuarios de prueba

Solo para uso local. Las contraseñas se entregan aparte.

| Usuario | Rol |
|---|---|
| dante | Superusuario (administrador y admisión) |
| drmac | Médico |
| erick | Farmacéutico |
| isai | Cajero |
| jhon | Paciente (ligado a la ficha EXP-00001) |

## Estructura del proyecto

```
hospital-sgh/
├── hospital/        # configuración (settings.py, urls.py)
├── usuarios/        # inicio de sesión y página de inicio
├── pacientes/       # registro de pacientes
├── citas/           # agenda de citas
├── expedientes/     # expediente clínico y consultas
├── recetas/         # recetas electrónicas
├── farmacia/        # catálogo, existencias y dispensación
├── facturacion/     # cargos, facturas y pagos
├── portal/          # portal del paciente
├── templates/       # plantillas HTML (una carpeta por módulo)
├── manage.py
└── requirements.txt
```

Accesos rápidos a las carpetas: [hospital](hospital/) · [usuarios](usuarios/) · [pacientes](pacientes/) · [citas](citas/) · [expedientes](expedientes/) · [recetas](recetas/) · [farmacia](farmacia/) · [facturacion](facturacion/) · [portal](portal/) · [templates](templates/)

## Módulos

| Módulo | Qué hace | Quién lo usa | Código |
|---|---|---|---|
| `usuarios` | Inicio de sesión y página de inicio con el rol | Todos | [usuarios/](usuarios/) |
| `pacientes` | Registro de pacientes con número de expediente automático (EXP-00001) y vínculo opcional con su cuenta de usuario | Admisión | [pacientes/](pacientes/) |
| `citas` | Solicitar, confirmar y cancelar citas desde admisión | Admisión | [citas/](citas/) |
| `expedientes` | Expediente clínico con control de versión y registro de consultas | Médico | [expedientes/](expedientes/) |
| `recetas` | Emitir recetas electrónicas asociadas al expediente | Médico | [recetas/](recetas/) |
| `farmacia` | Consultar recetas, verificar existencias y dispensar | Farmacéutico | [farmacia/](farmacia/) |
| `facturacion` | Cargos, cálculo del monto, factura y registro de pagos | Cajero | [facturacion/](facturacion/) |
| `portal` | Portal del paciente: solicitar y cancelar sus citas y consultar sus facturas | Paciente | [portal/](portal/) |

Las plantillas de cada módulo están en [templates/](templates/), en una carpeta con el mismo nombre del módulo.

## Permisos por rol

| Rol | Qué puede hacer |
|---|---|
| Admisión | Registrar pacientes y administrar citas |
| Médico | Ver su agenda, abrir expedientes de pacientes con cita activa, registrar consultas y emitir recetas |
| Farmacéutico | Consultar recetas, verificar existencias y dispensar |
| Cajero | Registrar cargos, generar facturas y registrar pagos |
| Paciente | Desde el portal: ver, solicitar y cancelar solo sus propias citas, y consultar sus facturas |
| Enfermería, Dirección | Grupos creados; sin módulo propio en esta versión |

El acceso se valida en el servidor en cada vista, no solo en la interfaz.

## Reglas de negocio implementadas

- La CURP es única. También se bloquea el registro si coinciden nombre, apellido paterno y fecha de nacimiento.
- No se aceptan citas en fechas pasadas ni dos citas de un mismo médico a la misma hora.
- El paciente solo ve y administra sus propias citas, y solo ve sus propias facturas.
- Un médico solo abre el expediente de pacientes con los que tiene una cita activa.
- Si dos personas editan el mismo expediente a la vez, el sistema avisa en lugar de sobrescribir los cambios.
- La receta necesita al menos un medicamento y no puede repetirlo.
- Una receta solo puede surtirse una vez. Al dispensar se descuenta el inventario en una sola transacción.
- Si las existencias no alcanzan, la receta no se puede surtir.
- Facturación: total = subtotal − monto cubierto por la aseguradora. La factura queda pendiente hasta que los pagos cubren el total.

## Flujo completo para probar

1. Admisión registra un paciente y agenda una cita con un médico.
2. El médico abre el expediente del paciente y registra la consulta.
3. El médico emite una receta.
4. El farmacéutico revisa la receta y la dispensa.
5. El cajero genera la factura y registra el pago.
6. El paciente entra a su portal, consulta sus citas y facturas, y puede solicitar o cancelar una cita.

## Trazabilidad

Cada ticket de Jira está ligado a su requisito del documento de diseño y a su módulo.

| Ticket | Historia | Requisito | Módulo |
|---|---|---|---|
| SDGUH-1 | Inicio de sesión según el rol | RNF-01 | [usuarios](usuarios/) |
| SDGUH-2 | Registro de pacientes sin duplicados | RF-01 | [pacientes](pacientes/) |
| SDGUH-3 | Solicitar, confirmar y cancelar citas | RF-02 | [citas](citas/) |
| SDGUH-4 | Consultar y actualizar el expediente | RF-04 | [expedientes](expedientes/) |
| SDGUH-5 | Registrar diagnóstico y observaciones | RF-05 | [expedientes](expedientes/) |
| SDGUH-6 | Emitir receta electrónica | RF-06 | [recetas](recetas/) |
| SDGUH-7 | Consultar receta y verificar existencias | RF-10 | [farmacia](farmacia/) |
| SDGUH-8 | Dispensar, descontar inventario y evitar doble surtido | RF-11 | [farmacia](farmacia/) |
| SDGUH-9 | Calcular el monto a cobrar | RF-14 | [facturacion](facturacion/) |
| SDGUH-10 | Generar la factura y registrar el pago | RF-15 | [facturacion](facturacion/) |
| SDGUH-11 | Mockups en Figma de las 4 pantallas | Prototipo (4.4 del documento) | [Figma](https://www.figma.com/design/M44xuRtXpUBJFpVEjnoaMG/Hospital---Mockups) |
| SDGUH-12 | README y documentación final | n/a | este archivo |
| SDGUH-13 | Portal del paciente: solicitar y cancelar citas y consultar facturas | RF-02 y RF-19 | [portal](portal/) |

Sprint 1: del 21 al 28 de noviembre (SDGUH-1 a 6 y 11). Sprint 2: hasta el 3 de diciembre (SDGUH-7 a 10, 12 y 13).

## Modelo de datos

- Un **Paciente** tiene un **Expediente**, y el expediente tiene muchas **Consultas** (ver [expedientes/models.py](expedientes/models.py)).
- Un **Paciente** puede estar ligado a una cuenta de usuario (campo `usuario`), que es lo que le da acceso al portal (ver [pacientes/models.py](pacientes/models.py)).
- Una **Cita** une a un paciente con un médico, que es un usuario del grupo Médico. Guarda su origen (admisión o portal) (ver [citas/models.py](citas/models.py)).
- Una **Receta** pertenece a un expediente y tiene varios **DetalleReceta** con medicamento, cantidad y dosis (ver [recetas/models.py](recetas/models.py)).
- Cada **Medicamento** tiene una **Existencia** con cantidad y mínimo.
- Una receta tiene como máximo una **Dispensación**, con sus líneas. Eso impide surtirla dos veces (ver [farmacia/models.py](farmacia/models.py)).
- Una **Factura** agrupa **Cargos** y recibe **Pagos** (ver [facturacion/models.py](facturacion/models.py)).

## Decisiones técnicas

- **Monolito modular:** una sola aplicación Django dividida en módulos con una responsabilidad cada uno. Con un equipo pequeño es más simple de mantener y permite hacer operaciones atómicas entre módulos.
- **Control de versión del expediente:** el formulario guarda la versión que el usuario vio. Si al guardar la versión cambió, el sistema avisa en lugar de sobrescribir (ver [expedientes/views.py](expedientes/views.py)).
- **Dispensación atómica:** descontar el inventario, registrar la dispensación y marcar la receta como surtida ocurre en una sola transacción, con bloqueo de filas (`select_for_update`). Si algo falla, no queda nada a medias (ver [farmacia/views.py](farmacia/views.py)).
- **Acceso del médico por relación de atención:** además del rol, el médico solo abre expedientes de pacientes con quienes tiene una cita activa.
- **Portal del paciente:** el usuario se liga a la ficha del paciente y todas las consultas del portal se filtran por esa ficha, de modo que cada paciente solo ve lo suyo (ver [portal/views.py](portal/views.py)).
- **SQLite:** se usó para desarrollo local; el diseño original contempla PostgreSQL.

## Documentación y gestión

- **Diseño y requisitos:** documento RUP (modelado del negocio, requisitos, diagramas de estado, diseño del sistema y de objetos).
- **Mockups:** [Figma, archivo "Hospital - Mockups"](https://www.figma.com/design/M44xuRtXpUBJFpVEjnoaMG/Hospital---Mockups).
- **Tablero:** Jira, proyecto SDGUH. Cada commit lleva la clave del ticket, por ejemplo `SDGUH-6`.

## Alcance

- La cobertura de la aseguradora se captura a mano, sin integración directa.
- Quedan fuera de esta versión: reportes y recordatorios de cobro automáticos.