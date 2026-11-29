# Sistema de gestión de un hospital

Proyecto de la materia **Métodos de desarrollo de software** (Universidad del Caribe, Ing. en Datos). Profesor: Mauricio Giles Pérez. Equipo 6.

**Integrantes:** Jonatan David Macdonal Rodas, Isai Lopez Broca, Erick Daniel Reyes Torrecilla, Jonathan Alexander Gonzalez Romero y Jose Gabriel Canche Cen.

Aplicación web que apoya la operación de un hospital en tres áreas: admisión y consulta externa, atención médica, y facturación junto con farmacia. Se diseñó con la metodología RUP y se desarrolló con SCRUM en Jira, en dos sprints de una semana.

## Tecnologías

- Python y Django 6.1.3
- SQLite (`db.sqlite3`, uso local; el diseño original contempla PostgreSQL)
- Django Templates y Bootstrap 5.3.3
- Git y GitHub

## Instalación (Windows)

1. Clonar el repositorio y abrir la carpeta en VS Code.
2. Crear y activar el entorno virtual:
   ```
   python -m venv venv
   .\venv\Scripts\activate
   ```
3. Instalar dependencias:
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

Los roles son grupos de Django (Admisión, Médico, Enfermería, Farmacéutico, Cajero, Dirección y Paciente). Se crean y se asignan a los usuarios desde `/admin/`.

## Usuarios de prueba

Solo para uso local. Las contraseñas se entregan aparte.

| Usuario | Rol |
|---|---|
| dante | Superusuario (administrador y admisión) |
| drmac | Médico |
| erick | Farmacéutico |
| isai | Cajero |
| jhon | Paciente (ligado a la ficha EXP-00001) |

## Módulos

| App | Qué hace | Quién la usa |
|---|---|---|
| `usuarios` | Inicio de sesión y página de inicio con el rol | Todos |
| `pacientes` | Registro de pacientes con número de expediente automático (EXP-00001) | Admisión |
| `citas` | Solicitar, confirmar y cancelar citas | Admisión y paciente |
| `expedientes` | Expediente clínico con control de versión y registro de consultas | Médico |
| `recetas` | Emitir recetas electrónicas asociadas al expediente | Médico |
| `farmacia` | Consultar recetas, verificar existencias y dispensar | Farmacéutico |
| `facturacion` | Cargos, cálculo del monto, factura y registro de pagos | Cajero |

## Reglas de negocio implementadas

- La CURP es única. También se bloquea el registro si coinciden nombre, apellido paterno y fecha de nacimiento.
- No se aceptan citas en fechas pasadas ni dos citas de un mismo médico a la misma hora.
- El paciente solo ve y administra sus propias citas.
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
6. El paciente consulta sus citas desde su cuenta.

## Documentación y gestión

- Diseño y requisitos: documento RUP (modelado del negocio, requisitos, diagramas de estado, diseño del sistema y de objetos).
- Mockups: Figma, archivo "Hospital - Mockups".
- Tablero: Jira, proyecto SDGUH. Cada commit lleva la clave del ticket, por ejemplo `SDGUH-6`.

## Alcance

- La cobertura de la aseguradora se captura a mano, sin integración directa.
- Quedan fuera de esta versión: reportes y recordatorios de cobro automáticos.