# Sistema de Gestión de Reservas y Estadías — Cadena Hotelera

Proyecto grupal — curso **Base de Datos I** (UNMSM FISI). Base de datos relacional en MySQL 8.0
(`hotel_db`) con funciones, procedimientos almacenados, vistas, triggers y roles, más una interfaz
web mínima (Flask) que la invoca directamente, sin reimplementar lógica de negocio en la
aplicación.

## Caso de negocio

Gestión de reservas y estadías para una cadena de hoteles (Hotel San Marcos: Lima, Ica, Arequipa,
Cusco): reserva → confirmación de pago → check-in → consumo de servicios / daños → salida
individual o check-out → cuenta por cobrar → pago. Detalle completo en
[`Documentacion/01_Entregable1_Diseno_BD.md`](Documentacion/01_Entregable1_Diseno_BD.md) y en
[`Especificacion_MVP.md`](Especificacion_MVP.md).

## Stack técnico

| Componente | Elección |
|---|---|
| Base de datos | MySQL 8.0+, `utf8mb4` |
| Backend | Flask 3.x (Python), organizado en blueprints por módulo |
| Conector | `mysql-connector-python` |
| Frontend | HTML + Jinja2, sin frameworks JS |
| Config | `python-dotenv` (`.env`, no versionado) |

## Mapa del repositorio

```
Scripts/             01 → 09 crean y verifican hotel_db; 10 demuestra el flujo de huéspedes
Diagramas/           Modelo conceptual, lógico, físico y diagrama de secuencia (PlantUML + PNG)
Documentacion/        Entregables formales de la directiva del curso (Fases I y II) + guion de video
Especificacion_MVP.md Casos de uso detallados del MVP y su mapeo a procedimientos/vistas
mvp_app/              Aplicación Flask (interfaz que invoca la base de datos)
```

| Si necesitas... | Ve a... |
|---|---|
| Diseño conceptual/lógico/físico y requisitos | `Documentacion/01_Entregable1_Diseno_BD.md` |
| Catálogo de funciones/procedimientos/vistas/triggers/roles y cláusulas SQL usadas | `Documentacion/02_Entregable2_Implementacion_SQL.md` |
| Guion para el video de sustentación | `Documentacion/03_Guion_Video_Demo.md` |
| Por qué no hay migración a un segundo SGBD | `Documentacion/04_Nota_Alcance_Fase3.md` |
| Auditoría UX/UI del MVP Flask (hallazgos, quick wins, plan por fases) | `Documentacion/05_Auditoria_UX_UI.md` (resumen) / [reporte interactivo](https://claude.ai/code/artifact/9de33166-8c52-4b67-93f0-2dcab3eb6783) |
| Casos de uso uno por uno (actor, flujo, SP/vista relacionado) | `Especificacion_MVP.md` |
| Checklist de pruebas end-to-end ya ejecutadas | `mvp_app/tests/test_flujo_manual.md` |
| Diagramas de navegación (pantallas, antes/después del rediseño de usabilidad) | `Diagramas/05_Flujo_Navegacion_Reservas.puml`, `06_..._Estadia.puml`, `07_..._Caja.puml` |
| Qué consulta SQL dispara cada pantalla/botón | `Documentacion/06_Mapa_Pantallas_SQL.md` |

## Puesta en marcha

### 1. Base de datos

Con un servidor MySQL 8.0+ corriendo localmente, ejecutar en orden (cliente de tu preferencia:
MySQL Workbench, `mysql` CLI, etc.):

```
Scripts/01_Creacion_Tablas.sql
Scripts/02_Reglas_Integridad.sql
Scripts/03_Funciones.sql
Scripts/04_Procedimientos.sql
Scripts/05_Vistas.sql
Scripts/06_Triggers.sql
Scripts/07_Roles_Permisos.sql   (opcional: requiere privilegios de administración)
Scripts/08_Carga_Datos.sql
Scripts/09_Consultas_MVP.sql    (opcional: solo consultas de verificación)
Scripts/10_Ejemplo_Flujo_Huespedes.sql (opcional: crea su propia reserva corporativa)
```

`08_Carga_Datos.sql` contiene una carga abundante de datos ficticios: 4 hoteles, 60 habitaciones
(15 por sede), 5 tipos de habitación, 120 personas naturales, 12 empresas, 82 clientes,
25 empleados, 5 usuarios y 15 servicios. Las 324 reservas combinan 288 del calendario de 2026
(6 por mes y sede), 12 en curso, 20 futuras y 4 con salida reciente. Las fechas de los casos
operativos se calculan desde `CURDATE()`; el estado de las reservas del calendario se adapta
al día de ejecución. Los planes y precios por tipo son compartidos por toda la cadena, como
establece el esquema: regular 2026, temporada alta de julio, corporativo y dos planes de
continuidad para las fechas relativas a hoy.

La carga incluye reservas individuales y corporativas, varias líneas y habitaciones, cupos sin
identificar, titulares, salida individual, servicios, daños pendientes/cobrados/dispensados,
cuentas con IGV del 18 %, pagos completos y parciales, y auditoría producida por cambios y bajas
reales. Los reportes de ingresos cubren las 48 combinaciones de sede y mes de 2026; el ranking
incluye clientes frecuentes con importes distintos. El historial y las estadías disponibles
dependen de la fecha de ejecución. Los contactos usan `example.com` y las identidades de clientes
y huéspedes son sintéticas.

Los alojamientos activos 4–13 todavía no tienen cuenta: permiten registrar nuevos consumos,
completar la salida y cobrar desde la aplicación. Las reservas 321–324 tienen una salida reciente
por sede y gastos sin facturar, listos para probar «Generar cuenta». Las cuentas 1, 2 y 3 muestran,
respectivamente, pago parcial, pago completo y saldo pendiente sin abonos.

El SQL generado se ejecuta por sí solo. Para regenerarlo con la misma semilla y los hashes
literales guardados, usar `Scripts/generar_carga_datos.py`; no se necesita Python para cargar
la base. Los casos e IDs vigentes para recorrer la aplicación están en
[`mvp_app/tests/test_flujo_manual.md`](mvp_app/tests/test_flujo_manual.md).

### 2. Aplicación (Windows / PowerShell)

```powershell
cd mvp_app
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env   # editar con tus credenciales reales de MySQL
python run.py
```

Abrir `http://127.0.0.1:5000/login`.

### 3. Credenciales de demo

El login es real (usuario + contraseña, `werkzeug.security` con hash `scrypt`), respaldado por la
tabla `usuario` (subtipo 1:1 de `empleado`: solo los empleados que necesitan acceso tienen fila
ahí, con su rol y su alcance ya fijos). Usuarios cargados por `08_Carga_Datos.sql`:

| username | Contraseña | Nombre | Rol | Alcance |
|---|---|---|---|---|
| `pvargas` | `demo1234` | Piero Carlinho Vargas Chota | ADMINISTRADOR | General (toda la cadena) |
| `srodriguez` | `demo1234` | Santiago de Jesús Rodríguez Pérez | GERENCIA | Hotel San Marcos Lima |
| `agoitia` | `demo1234` | Angelo Diego Goitia Peves | RECEPCION | Hotel San Marcos Lima |
| `lbardales` | `demo1234` | Landry Bardales Guadalupe | CAJA | Hotel San Marcos Lima |
| `jbernilla` | `demo1234` | Juan Diego Bernilla Sánchez | ADMINISTRADOR | Hotel San Marcos Lima |

`pvargas` tiene alcance general (`id_hotel = NULL`): puede crear hoteles nuevos (cada uno nace
con su propio usuario administrador, generado automáticamente) y gestionar cualquier hotel de
la cadena. `jbernilla` tiene el mismo rol con alcance limitado a Lima (`id_hotel = 1`). La carga
inicial crea únicamente estos cinco usuarios del equipo.

## Mapeo a los criterios de evaluación

| # | Criterio | Cómo lo cubre el proyecto |
|---|---|---|
| 1 | Logro del producto planificado | Flujo end-to-end completo (reserva → pago → check-in → consumo/daño → salida → cuenta → pago) funcionando sobre datos de demostración; ver checklist en `mvp_app/tests/test_flujo_manual.md`. |
| 2 | Aplicación de herramientas para su desarrollo | 27 tablas normalizadas con FK/CHECK/UNIQUE, 6 funciones, 19 procedimientos (incluye uno con `CURSOR`+`HANDLER`), 16 vistas (incluye 2 con funciones de ventana `RANK()`/`SUM() OVER`/`LAG()`), 29 triggers (incluye 4 de auditoría con `JSON_OBJECT`), 1 evento programado (`EVENT SCHEDULER`), 4 roles MySQL, y una interfaz Flask que los invoca explícitamente (`CALL sp_...`, `SELECT FROM vw_...`). |
| 3 | Nivel de complejidad del proyecto (alcances) | Supertype/subtype persona natural/jurídica, separación cliente/huésped, cupos sin identificar en la asignación de huéspedes (huésped no es "genérico": la incertidumbre de "quién" vive en la reserva, nunca en la ocupación real), asignación de huéspedes por habitación vs. check-in real, autodetección de tarifa por fecha con reglas de especificidad, salida individual por huésped, cuentas con abonos parciales, mantenimiento automático de reservas vencidas vía `EVENT` diario, reportes mensuales con funciones de ventana, auditoría de cambios con triggers acotada por rol (Administrador/Gerencia ven todo, Caja solo cuentas por cobrar). |
| 4 | Cumplimiento de tareas y avances por fase | Los primeros 9 scripts numerados corresponden 1:1 a las fases del curso (creación → integridad → funciones → procedimientos → vistas → triggers → roles → carga → consultas); el 10 agrega un ejemplo de huéspedes. Fase III (migración) excluida explícitamente por indicación del profesor — ver `Documentacion/04_Nota_Alcance_Fase3.md`. |
| 5 | Presentación y exposición | Guion de video en `Documentacion/03_Guion_Video_Demo.md`, calcado del diagrama de secuencia `Diagramas/04_Flujo_MVP_Secuencia.puml`. |
| 6 | Aportes, recomendaciones, experiencias | Decisiones de diseño documentadas y justificadas en `Documentacion/01_Entregable1_Diseno_BD.md` y en los comentarios de los propios scripts SQL. |
| 7 | Respuestas a consultas finales | Toda la base de datos, diagramas y documentación están versionados y organizados por tema para resolver preguntas puntuales durante la sustentación. |

## Reglas de diseño que se mantienen en todo el proyecto

- La aplicación **invoca**, no reimplementa: cálculo de IGV, disponibilidad, autodetección de
  tarifa, capacidad máxima de huéspedes y saldo de cuentas viven exclusivamente en la base de
  datos (funciones/procedimientos/triggers).
- Los errores de negocio (`SIGNAL SQLSTATE '45000'`) se muestran en la interfaz tal cual los
  redacta el procedimiento, sin reinterpretarlos.
- Todo acceso a datos desde la app usa consultas parametrizadas (`%s`), nunca concatenación de
  cadenas con datos de usuario.
