# Checklist de verificación end-to-end — MVP Hotel

## Guion vigente con la carga abundante

Ejecutar `01`→`08` sobre una base recién creada y luego `09` para consultar los ejemplos.
`10` es un flujo opcional que agrega sus propios datos; los conteos de esta sección corresponden
a `08`, antes de ejecutar ese ejemplo. Las comprobaciones de interfaz siguientes quedan
pendientes de repetir con la carga nueva; las evidencias de julio se conservan más abajo.

La carga contiene 4 sedes, 60 habitaciones, 120 personas naturales, 12 empresas, 82 clientes,
25 empleados, 5 usuarios, 15 servicios y 324 reservas. Hay 288 reservas distribuidas entre
enero y diciembre de 2026, además de 12 en curso, 20 futuras y 4 con salida reciente. Las fechas
operativas se basan en `CURDATE()`, y las reservas del calendario ajustan su estado según hoy.
Los planes y precios se comparten entre las cuatro sedes porque `tarifa_habitacion` no tiene
columna de hotel. El histórico de alojamientos varía con la fecha de carga.

| Caso | Referencia después de ejecutar 08 |
|---|---|
| Estadía individual en Lima | Reserva 1, alojamiento 1, cuenta 1 con pago parcial |
| Reserva corporativa en Lima | Reserva 2, cliente 71: Corporación Aurora Andina S.A.C.; alojamientos 2 y 3 |
| Salida individual en habitación familiar | Reserva 3, alojamiento 4: tres personas, una ya salió y la habitación sigue activa |
| Estadías en otras sedes | Reservas 4–6 Ica, 7–9 Arequipa, 10–12 Cusco |
| Cuentas con estados distintos | Cuenta 1 parcial, cuenta 2 pagada y cuenta 3 pendiente sin abonos |
| Reservas futuras | IDs 13–32, con confirmadas y pendientes |
| Calendario 2026 | IDs 33–320, con seis reservas por sede y mes |
| Estadías listas para continuar el flujo | Alojamientos activos 4–13 sin cuenta; permiten nuevos consumos, salida y cobro |
| Salidas recientes listas para facturar | Reservas 321–324, una por sede, con gastos sin cuenta generada |
| Historial de cliente frecuente | Persona natural 1; consultar sus estadías en `vw_historial_estadias` |

- [ ] **Login y alcance:** probar los cinco usuarios de la tabla de credenciales del README,
      todos con `demo1234`. `pvargas` debe poder seleccionar sedes en catálogos y auditoría;
      `jbernilla` solo Lima;
      `srodriguez`, `agoitia` y `lbardales` deben respetar sus roles de Gerencia, Recepción y Caja.
- [ ] **Listado e historial:** filtrar reservas por sede, estado y canal; buscar una empresa por
      RUC y una persona por documento. Consultar el historial de la persona 1.
- [ ] **Estadías activas:** abrir el alojamiento 1 y los corporativos 2 y 3. En el alojamiento 4,
      comprobar que una salida individual ya registrada no liberó la habitación.
- [ ] **Caja:** revisar las cuentas 1, 2 y 3 y sus detalles. Verificar IGV del 18 %, pagos parciales,
      saldo cero de la cuenta pagada y los cuatro métodos de pago en el historial.
- [ ] **Generar cuenta:** con `lbardales`, comprobar que la reserva 321 de Lima está lista para
      facturar. Generar su cuenta y verificar el detalle y el IGV del 18 %. Comprobar por SQL
      los gastos sin facturar de las reservas 321–324, una por sede, antes de generar la cuenta.
- [ ] **Reportes:** con `srodriguez`, revisar los reportes de Lima. Comprobar por SQL la ocupación
      de las cuatro sedes, ingresos mensuales de enero a diciembre de 2026 y diferencias en el
      ranking de clientes. `vw_ingresos_mensuales` debe devolver 48 filas para 2026; el reporte de
      ocupación mensual refleja solo estadías iniciadas.
- [ ] **Auditoría:** con Gerencia o Administración, comprobar cambios de reserva y cuenta y
      bajas reales de registros temporales de demostración; Caja debe ver solo cuentas.
- [ ] **Nuevo flujo completo:** usar una reserva futura pendiente de Lima o crear otra, asignar
      titulares, confirmar pago como Caja y completar check-in, consumos, salida y cobro.
      Consultar los IDs de líneas y habitaciones disponibles en la propia base antes de actuar.
- [ ] **Continuar una estadía cargada:** elegir uno de los alojamientos activos 4–13, que aún no
      tienen cuenta, registrar un consumo como Recepción y completar la salida de sus huéspedes.
      Como Caja del hotel correspondiente, generar y pagar su cuenta. Para Lima se pueden usar
      `agoitia` y `lbardales` con el alojamiento 4.

## Validación de esta carga (2026-12-10)

Se ejecutaron `01`→`10` en una base aislada con MySQL 8.0.46, renombrando en memoria el esquema
y los roles de prueba. `10` se repitió dos veces. La base operativa `hotel_db` quedó intacta.
Las comprobaciones de solapes, fechas, totales, IGV, saldos, cupos, aforo y trazabilidad no
detectaron inconsistencias. Los reportes devolvieron 48 filas de ingresos y 48 de ocupación
mensual para 2026 al 10 de diciembre.

También se ejecutaron `08`→`10` con fechas de sesión simuladas `2026-01-10`, `2026-07-15` y
`2027-02-15`: en los tres casos quedaron 324 reservas y 13 alojamientos activos, con 48 filas
de ingresos para 2026, sin solapes ni diferencias de saldo. La regeneración del SQL produjo
el mismo SHA-256.

Con `test_client` de Flask se comprobaron 34 respuestas GET con estado 200, los cinco logins
con su rol y alcance correctos, la validez de los hashes y el rechazo de los cuatro usuarios
anteriores. Estas pruebas no usaron navegador; las comprobaciones visuales del guion siguen
pendientes.

## Evidencias históricas de verificaciones anteriores

Los ítems marcados a continuación describen pruebas hechas en julio de 2026 con la carga
anterior. Sus nombres, importes, planes e IDs de prueba son referencias históricas; para
recorrer la carga vigente se usa el guion anterior y no esos registros antiguos.
Los usuarios se muestran con sus equivalentes actuales del equipo según el rol; esto no
significa que se hayan repetido las pruebas históricas con las credenciales nuevas. Los
usuarios temporales mencionados en esas pruebas no forman parte de la carga inicial.

Replica el recorrido de `Diagramas/04_Flujo_MVP_Secuencia.puml`. Verificado
contra `hotel_db` real (MySQL) el 2026-07-06; los ítems de reservas/estadía se
re-verificaron el 2026-07-12 tras el rediseño de asignación de huéspedes por
tabla, de nuevo tras corregir el check-in a individual por huésped, una
tercera vez el mismo día tras exigir que el titular haga check-in primero y
retirar el alta de huéspedes desde estadía, una cuarta vez tras pasar la
confirmación de pago a ser responsabilidad exclusiva de Caja, una quinta
tras agregar filtros de búsqueda al listado de reservas y retirar la pantalla
"Reservas corporativas", una sexta el mismo día tras rediseñar el listado
de check-in como tabla plana buscable por titular, una séptima tras
bloquear también para Recepción el acceso directo a la URL de confirmación
de pago (antes solo se ocultaba el botón), una octava tras agregar
cancelar/no-show de reserva y el bloqueo general de estados finales, una
novena el mismo día tras quitar el stepper visual de pago/asignación/
check-in, una décima tras agregar el trigger de habitación única y
rediseñar "alojamientos activos" como tabla por habitación, y una
undécima tras eliminar la tabla `huesped` (rol puro sin datos propios,
reemplazado por FK directa a `persona_natural`) (ver commits de esa
fecha), una duodécima el mismo 2026-07-12 tras agregar la pantalla
      `/admin/usuarios` (alta de login para un empleado existente), y una
      decimotercera el mismo día tras dar a Recepción acceso a `/habitaciones`
      (ver estado + cambiarlo) y restringir las transiciones manuales de
      `sp_cambiar_estado_habitacion`, una decimocuarta tras rechazar
      generar cuentas por cobrar sin consumos ni daños pendientes, y una
      decimoquinta el 2026-07-13 tras corregir el bug de
      `fecha_salida_real` en `sp_agregar_huesped_alojamiento`, y una
      decimosexta el mismo día tras agregar edición (+ activar/desactivar
      donde aplica) a hoteles, tipos de habitación, categorías de
      servicio, servicios, planes tarifarios, tarifas y empleados, y una
      decimoséptima tras convertir "Agregar línea" (detalle de reserva) en
      ventana flotante, y una decimoctava tras convertir "Registrar
      consumo" y "Registrar daño" (alojamiento) en ventanas flotantes, y
      una decimonovena tras agregar editar/quitar línea de reserva, y una
      vigésima tras agregar el `EVENT` diario de reservas vencidas, los
      reportes mensuales con funciones de ventana y la analítica del
      dashboard de Gerencia, y una vigesimoprimera el mismo 2026-07-13 tras
      agregar la tabla `auditoria` (triggers sobre `reserva`/
      `cuenta_cobrar`, acotada por rol). Marcar de nuevo tras cambios
      importantes.

- [x] **Precondición:** los 9 scripts (`01`→`09`) ya estaban cargados en
      `hotel_db` (27 tablas, 19 procedimientos, 6 funciones, 16 vistas, 29
      triggers, 1 evento programado, datos de `08_Carga_Datos.sql`).
- [x] **Login:** `POST /login` con empleado + rol guarda la sesión y
      redirige según el rol (`auth.landing`).
- [x] **Disponibilidad (UC-11):** `fn_disponibilidad_tipo_habitacion` para
      Hotel Lima, tipo Simple, 2026-07-10→12 devolvió 3 habitaciones libres.
- [x] **Nueva reserva (UC-01):** `sp_registrar_reserva` + `sp_agregar_detalle_reserva`
      con plan vacío → autodetectó "Tarifa Regular 2026" y calculó
      265.00 × 1 hab. × 2 noches = 530.00 correctamente.
- [x] **Alta directa de cliente natural:** INSERT transaccional
      persona→persona_natural→cliente funcionó y el cliente apareció
      inmediatamente en el combo de `/reservas/nuevo`.
- [x] **Reserva corporativa (UC-03):** reserva para "Corporación ABC S.A.C."
      + asignación de huésped, visible luego en `vw_reservas_corporativas`
      (la vista se sigue usando por SQL directo; la pantalla web dedicada
      se retiró el 2026-07-12, reemplazada por el filtro de tipo de
      reservante en el listado).
- [x] **Filtros del listado de reservas (2026-07-12):** con reservas de
      ambos tipos de persona, filtrar por `tipo_persona=JURIDICA` mostró
      solo las de RUC; filtrar por documento/RUC parcial encontró la
      reserva correcta; filtrar por `estado` funcionó. `GET
      /reservas/corporativas` devolvió 404 (ruta eliminada). Caja siguió
      viendo solo pendientes de pago, sin el formulario de filtro.
- [x] **Asignación de huéspedes por habitación (UC-03, re-verificado
      2026-07-12):** en una línea "Doble x1" (capacidad 2), guardar la
      habitación sin marcar titular fue rechazado; con titular marcado se
      guardó `detalle_huesped_reserva` en una sola transacción. Aplica a
      reserva NATURAL, no solo JURIDICA.
- [x] **Bloqueo de línea nueva en reserva pagada (2026-07-12):**
      `sp_agregar_detalle_reserva` sobre una reserva con `pagado=1` rechazó
      con *"La reserva ya está pagada; no se pueden agregar más líneas."*
- [x] **Error de negocio propagado tal cual:** pedir 50 habitaciones Simple
      (solo hay 3 libres) mostró el mensaje SIGNAL exacto de
      `sp_agregar_detalle_reserva`: *"No hay disponibilidad suficiente de
      ese tipo de habitación en las fechas solicitadas"*. Un plan
      corporativo vigente solo en 2025 usado en una reserva 2026 mostró
      *"No existe tarifa vigente para ese tipo de habitación y plan en la
      fecha indicada"*.
- [x] **Confirmación de pago (UC-02):** `sp_confirmar_pago` cambió estado a
      CONFIRMADA; la reserva pasó a aparecer en el listado de check-in.
- [x] **Confirmación de pago es solo de Caja (UC-02, re-verificado
      2026-07-12):** con una reserva nueva sin pagar, RECEPCION no vio el
      botón "Confirmar pago" (solo un aviso de que es tarea de caja) y un
      `POST /reservas/<id>/pago` directo fue rechazado por rol; CAJA sí vio
      el botón, confirmó el pago sin errores y el redirect posterior no
      rebotó por falta de permiso (antes iba a `reservas.pago`, que
      redirige a `preasignar`, inaccesible para Caja; ahora va a
      `reservas.detalle`). El listado de CAJA mostró solo reservas
      pendientes de pago, sin el toggle "Todas" que sí tiene Recepción.
      `reservas/detalle.html` volvió al breadcrumb de texto simple (sin
      el stepper, que sigue en pago/asignación/check-in).
- [x] **Check-in (UC-04):** `sp_realizar_checkin` sobre habitación 301
      (DISPONIBLE) creó el alojamiento y el trigger `trg_alojamiento_checkin`
      la marcó OCUPADA.
- [x] **Agregar huésped (UC-04):** `sp_agregar_huesped_alojamiento` asoció
      al huésped titular sin exceder la capacidad.
- [x] **Check-in individual por huésped (UC-04, re-verificado
      2026-07-12):** con 2 huéspedes ya asignados a una habitación (uno
      titular), el check-in del primero creó el `alojamiento` con su
      `es_titular` real (no forzado a 1) y eligió la habitación física; el
      segundo se registró después con un solo clic, sin volver a elegir
      habitación. En la pantalla de asignación, el primer cupo quedó de
      solo lectura mientras el segundo seguía editable (se pudo cambiar de
      huésped sin tocar al ya registrado). Reintentar el check-in del mismo
      cupo ya registrado fue rechazado. Sin titular asignado, la pantalla
      de check-in no ofreció ningún botón para esa habitación.
- [x] **Reserva pagada salta la pantalla de pago (2026-07-12):**
      `GET /reservas/<id>/pago` sobre una reserva con `pagado=1` redirige
      directo a la asignación de huéspedes en vez de mostrar una pantalla
      de "pago confirmado" sin nada que hacer.
- [x] **El titular hace check-in primero (2026-07-12):** con titular +
      acompañante asignados, intentar el check-in del acompañante antes que
      el del titular fue rechazado tanto en la interfaz (sin botón de
      check-in visible para el acompañante) como en `checkin_post` vía POST
      directo (*"El titular de la habitación debe hacer check-in
      primero."*). Verificado visualmente con Playwright: sin el titular
      registrado, la fila del acompañante muestra el aviso en vez de un
      control; tras el check-in del titular, la tabla se ve limpia (se
      corrigió de paso un bug visual: el formulario del titular desbordaba
      la fila por falta de la clase `inline-form`, y el aviso de espera
      usaba por error el estilo de bloque `empty-state`).
- [x] **Habitación única por alojamiento activo + "alojamientos activos"
      rediseñado (UC-04b bis/UC-04d, 2026-07-12):** con un alojamiento
      `ACTIVO` ya creado para una habitación, un `INSERT` directo de un
      segundo alojamiento `ACTIVO` en la misma habitación (saltándose
      `sp_realizar_checkin`) fue rechazado por el nuevo trigger
      `trg_alojamiento_habitacion_unica` con *"Esta habitación ya tiene un
      alojamiento activo."*. `GET /estadia/activos` mostró una sola fila
      para ese alojamiento (antes una por huésped) con ambos huéspedes en
      la columna "Huéspedes" (titular primero, marcado "(titular)"),
      columnas Habitación/Tipo/Check-in/Huéspedes/Cliente pagador/botón
      "Ver alojamiento →". Verificado con `test_client` contra `hotel_db`
      real, con limpieza posterior de la reserva/alojamiento de prueba.
      **Nota (bug pre-existente, corregido el 2026-07-13 — ver más abajo):**
      al buscar huéspedes libres para la prueba se detectó que
      `sp_agregar_huesped_alojamiento` consideraba "activo en otro
      alojamiento" a un huésped que ya había hecho checkout individual
      (`fecha_salida_real` no nula) pero cuyo compañero de habitación
      todavía no se había retirado (el `alojamiento` seguía `ACTIVO` en
      conjunto) — el chequeo no filtraba por `fecha_salida_real IS NULL`.
- [x] **Eliminación de la tabla `huesped` — "huésped" pasa a ser un rol
      puro sobre `persona_natural`, sin tabla propia (UC-03/UC-04b,
      2026-07-12):** `detalle_huesped_reserva.id_huesped` y
      `huesped_alojamiento.id_huesped` ahora referencian directo a
      `persona_natural.id_persona` (FK repuntada, mismo nombre de
      columna). Se migró en vivo contra `hotel_db` real (`detalle_huesped_
      reserva`/`huesped_alojamiento` estaban en 0 filas por el borrado
      previo, así que no hubo datos que trasladar) y se actualizaron las 4
      vistas que hacían `JOIN huesped` (`vw_alojamientos_activos`,
      `vw_historial_estadias`, `vw_reservas_corporativas`,
      `vw_preasignacion_vs_checkin`) para saltar el hop intermedio.
      Verificado con `test_client`: (1) un cliente natural nuevo aparece
      YA MISMO en el selector de `preasignar.html`, sin ningún paso
      adicional (el problema original de esta sesión — "cuando creo un
      cliente no aparece como huésped" — queda resuelto de raíz, no con un
      parche); (2) "+ Huésped nuevo" (`crear_huesped_desde_formulario`)
      sigue funcionando igual; (3) el flujo completo reserva → pago →
      asignación → check-in → `vw_alojamientos_activos` →
      `vw_historial_estadias` funciona de punta a punta; (4) **el bug real
      de doble ocupación** (misma persona con dos filas de huésped
      distintas podía terminar en dos alojamientos activos a la vez, ver
      nota de la fila anterior) queda estructuralmente cerrado: se
      confirmó que un segundo check-in de la misma persona mientras sigue
      activa en otra habitación es rechazado por
      `sp_agregar_huesped_alojamiento`, ya que ahora solo puede existir un
      identificador por persona. Sin datos residuales tras la prueba.
      **Pendiente:** los diagramas `Diagramas/Diagrama de Base de Datos/
      01_Modelo_Conceptual.puml`/`02_Modelo_Logico.puml`/
      `03_Modelo_Fisico.puml` (y sus PNG) todavía muestran `huesped` como
      entidad separada — no se regeneraron en este incremento.
- [x] **Cancelar/no-show y bloqueo de estados finales (UC-01b/UC-04c,
      2026-07-12):** con una reserva `PENDIENTE`, Recepción canceló desde
      `detalle.html` (botón con diálogo de confirmación) y el estado pasó a
      `CANCELADA`; sobre esa misma reserva, `agregar_detalle`,
      `confirmar_pago`, `guardar_asignacion_linea` y `sp_realizar_checkin`
      fueron todos rechazados con el mensaje "La reserva está en un estado
      final...", y `detalle.html`/`preasignar.html`/`checkin_reserva.html`
      dejaron de mostrar sus formularios (solo un aviso). Marcar no-show
      funcionó con una reserva cuya `fecha_checkin` ya pasó y sin ningún
      check-in real; se rechazó si la fecha de check-in todavía no llegaba,
      y también se rechazó cancelar una reserva con huéspedes actualmente
      alojados (`alojamiento.estado = 'ACTIVO'`). Se verificó además que el
      trigger `trg_reserva_finalizar` pasa la reserva a `FINALIZADA`
      automáticamente en cuanto el checkout deja sin ningún alojamiento
      activo para esa reserva (probado con `sp_registrar_salida_huesped`
      sobre el único huésped). Verificado con `test_client` contra
      `hotel_db` real (con limpieza posterior de todas las reservas de
      prueba) y visualmente con Playwright (botones, diálogo de
      confirmación y mensaje final). De paso se quitó el breadcrumb/stepper
      de `reservas/detalle.html` (a pedido del usuario), que ya no
      recibía `pasos` desde `_contexto_detalle`.
- [x] **Stepper visual retirado de todas las vistas (2026-07-12):** ya no
      quedaba ningún caller de `construir_pasos_reserva` (se eliminó del
      código junto con el modo "stepper" de la macro `breadcrumb` y su CSS
      `.stepper`/`.step*`), así que `pago.html`, `preasignar.html` y
      `checkin_reserva.html` quedan sin ningún breadcrumb, igual que ya
      pasaba en `reservas/detalle.html`. Verificado con `test_client`: las
      tres pantallas responden 200 sin ningún rastro de "stepper" ni
      "breadcrumb" en el HTML; las pantallas que sí usan el breadcrumb de
      texto plano (`reservas/nuevo.html`, `caja/cuentas.html`) lo siguen
      mostrando sin cambios.
- [x] **Pago bloqueado por completo para Recepción (UC-02, 2026-07-12):**
      antes Recepción solo no veía el botón "Confirmar pago" dentro de
      `/reservas/<id>/pago` (podía igual entrar a la URL en modo lectura).
      Ahora, con una reserva sin pagar: en `detalle.html` ya no aparece
      ningún link hacia `/pago` (se reemplazó por un aviso de solo texto);
      el paso "Pago" del stepper se muestra sin link para Recepción; y
      entrar directo por URL (`GET` o `POST /reservas/<id>/pago`) redirige
      sin mostrar la pantalla, vía `requiere_rol("CAJA", "ADMINISTRADOR")`
      a nivel de ruta. Caja no se vio afectada: sigue viendo el link, la
      pantalla completa y el formulario de confirmación. Verificado con
      `test_client` contra `hotel_db` real.
- [x] **Listado de check-in como tabla plana buscable (2026-07-12):**
      `GET /estadia/checkin` ahora muestra una fila por habitación pendiente
      (no por reserva), con el titular, su documento y la reserva/reservante
      a la que pertenece; buscar "García" encontró tanto la fila cuyo
      titular se apellida García como la de un reservante con ese apellido.
      Cada fila con titular enlaza a `estadia/checkin/<id_reserva>#hab_...` y
      la página llega con esa habitación resaltada (`:target`, contorno
      dorado) gracias al ancla `id="hab_{id_detalle_reserva}_{n}"`; las
      filas sin titular enlazan en cambio a la asignación de huéspedes
      ("Falta titular →"). Verificado visualmente con Playwright.
- [x] **Alta de huéspedes retirada de estadía (2026-07-12):** `ver.html`
      (alojamiento activo) ya no muestra "Agregar huésped existente" ni
      "+ Huésped nuevo"; las rutas `POST /estadia/<id>/huespedes` y
      `POST /estadia/huesped/nuevo` fueron eliminadas.
- [x] **Un huésped no puede estar en dos estadías activas
      (UC-04b, 2026-07-12):** intentar hacer check-in de un huésped ya
      activo en otro alojamiento fue rechazado por
      `sp_agregar_huesped_alojamiento` con *"Este huésped ya está activo en
      otro alojamiento."*, revirtiendo también el `alojamiento` recién
      creado en la misma transacción (sin fila huérfana).
- [x] **Registro de personas en ventana flotante (2026-07-12):** los
      formularios de cliente nuevo y huésped nuevo abren como `<dialog>`
      (antes `<details>`) en `reservas/nuevo.html`, `reservas/preasignar.html`
      y `estadia/ver.html`; el submit real (creación de huésped) siguió
      funcionando igual.
- [x] **Consumo y daño (UC-05/06):** `sp_registrar_consumo` (2× desayuno =
      S/50) y `sp_registrar_danio` (S/45) quedaron reflejados en
      `vw_consumos_alojamiento` / el detalle del alojamiento.
- [x] **Salida individual (UC-07):** `sp_registrar_salida_huesped` con el
      único huésped finalizó automáticamente el alojamiento y el trigger
      `trg_alojamiento_checkout` puso la habitación en LIMPIEZA.
- [x] **Cuenta por cobrar (UC-09):** `sp_generar_cuenta_cobrar` calculó
      subtotal 95.00 + IGV 18% (17.10) = total 112.10, con detalle línea
      por línea (consumo + daño).
- [x] **No se genera cuenta sin gastos pendientes (2026-07-13):** de paso se
      encontró y limpió un residuo real de pruebas anteriores: el
      alojamiento #36 tenía una `cuenta_cobrar` en S/ 0.00 (sin detalle) de
      una sesión previa. Aplicado el `SIGNAL` nuevo en
      `sp_generar_cuenta_cobrar` (rechaza si `consumo_servicio` + `danio
      PENDIENTE` suman 0) contra `hotel_db` real: llamar al SP para ese
      mismo alojamiento (ya sin la cuenta vieja, sin consumos ni daños)
      dio *"Este alojamiento no tiene consumos ni daños pendientes; no hay
      nada que cobrar."*; insertando un consumo de prueba (Servicio de
      cuarto, S/25.00) el mismo alojamiento generó la cuenta correctamente
      (subtotal 25.00 + IGV 4.50 = total 29.50). `GET /caja/generar-cuenta`
      (`lbardales`, CAJA hotel 1) ya no listó el alojamiento #36 como
      candidato mientras no tuvo gastos, y mostró el estado vacío
      actualizado. Datos de prueba (consumo + cuenta) borrados al terminar,
      dejando el alojamiento #36 finalizado y sin cuenta (su estado real).
- [x] **Corrección del bug de `fecha_salida_real` en
      `sp_agregar_huesped_alojamiento` (2026-07-13):** reproducido de punta
      a punta contra `hotel_db` real con el flujo de reserva completo (no
      solo el SP aislado): reserva A → check-in de persona 1 (titular) +
      persona 2 (acompañante) en hab. 202 (Doble) → salida individual de
      persona 1 (`sp_registrar_salida_huesped`, alojamiento sigue `ACTIVO`
      por persona 2) → reserva B → check-in de persona 1 en hab. 101 (otra
      habitación). Antes del fix esto fallaba con *"Este huésped ya está
      activo en otro alojamiento."*; con el `AND ha.fecha_salida_real IS
      NULL` agregado al `EXISTS` del SP, el segundo check-in de persona 1
      funcionó correctamente. Se verificó además que la protección real
      sigue intacta: una reserva C con persona 5 de titular en hab. 203
      (Doble) y un intento de agregar ahí a persona 2 —que sigue
      *genuinamente* activa en la hab. 202, sin salida registrada— fue
      rechazado con el mismo mensaje, como corresponde. Los 3
      reserva/alojamiento de prueba y sus `huesped_alojamiento` se
      borraron al terminar y las 3 habitaciones usadas volvieron a
      `DISPONIBLE`.
- [x] **Pago de cuenta (UC-10):** pago parcial de 50.00 dejó saldo 62.10
      (estado PENDIENTE); intento de pagar 999.00 mostró el SIGNAL *"El
      monto del pago excede el saldo pendiente"*; pago final de 62.10 dejó
      saldo 0.00 y estado PAGADA (trigger `trg_cuenta_actualizar_saldo`).
- [x] **Reportes de gerencia (UC-12):** `vw_ocupacion_hotel`,
      `vw_ingresos_por_hotel`, `vw_ranking_clientes` y
      `sp_resumen_ocupacion_hotel(1)` reflejaron los datos correctamente.
- [x] **Administración (UC-13):** alta de un nuevo servicio (SPA — Masaje
      relajante) vía INSERT directo, visible de inmediato en el listado.
- [x] **Alta de usuarios por el administrador (UC-13, 2026-07-12):** con
      `pvargas` (administrador general) en `/admin/usuarios?id_hotel=1`, se
      dio login RECEPCION a un empleado sin usuario (`jsoto`) — quedó con
      `id_hotel=1` (igual al de su empleado, por el trigger de alcance) y
      pudo loguearse de inmediato. Luego, sobre el hotel 2, se creó un
      ADMINISTRADOR acotado a ese hotel (`cmendoza`, sin marcar "administrador
      general") — quedó con `id_hotel=2`, no `NULL`. Al loguearse como
      `cmendoza`, `/admin/usuarios` se mostró fijo a su propio hotel, sin
      selector de hotel ni la sección "Administradores generales" (esa
      sección, y la fila del propio `pvargas`, solo las ve el administrador
      general). Una sesión GERENCIA (`srodriguez`) intentando `GET
      /admin/usuarios` fue redirigida, igual que con el resto de rutas de
      `/admin`. Verificado end-to-end con Playwright contra `hotel_db` real
      (capturas de pantalla revisadas); usuarios de prueba borrados al
      terminar.
- [x] **Recepción ve y cambia el estado de habitaciones de su hotel
      (2026-07-12):** con `agoitia` (RECEPCION, hotel 1), el link de nav
      "Habitaciones" apunta a `/habitaciones` (no `/admin/habitaciones`,
      mismo `view_func` registrado dos veces vía `app.add_url_rule`); la
      pantalla llega fija al propio hotel, sin selector de hotel y sin el
      formulario "Nueva habitación" (`puede_crear = rol == 'ADMINISTRADOR'`).
      Cambiar la habitación 101 de `LIMPIEZA` a `DISPONIBLE` funcionó y
      quedó reflejado de inmediato en la tabla. Una sesión CAJA (`lbardales`)
      pidiendo `GET /admin/habitaciones` siguió bloqueada, sin cambios.
      Se corrigieron además las transiciones manuales de
      `sp_cambiar_estado_habitacion` (ver `Scripts/04_Procedimientos.sql`,
      aplicado en vivo contra `hotel_db`): rechaza poner `OCUPADA` a mano y
      rechaza tocar una habitación que ya está `OCUPADA` (con
      *"El estado OCUPADA solo lo controla el check-in/checkout; no se
      puede cambiar a mano."*, probado forzando el estado por UPDATE
      directo y confirmando el rechazo), rechaza "cambiar" al mismo estado
      (*"La habitación ya está en ese estado."*), y sigue permitiendo
      `DISPONIBLE ⇄ LIMPIEZA ⇄ RESERVADA` en cualquier combinación. El
      `<option>` `OCUPADA` se quitó del `<select>` del formulario y las
      habitaciones `OCUPADA` ya no muestran el formulario de cambio (solo
      un aviso de que se libera sola al hacer checkout). Verificado con
      Playwright y con llamadas directas al SP contra `hotel_db` real; la
      habitación de prueba quedó en su estado original al terminar.
- [x] **Control de acceso por rol:** una sesión GERENCIA intentando entrar a
      `/admin/hoteles` fue redirigida a `/login` con mensaje de permiso
      denegado.
- [x] **Edición completa de catálogos (UC-13, 2026-07-13):** se agregó un
      diálogo "Editar" por fila (mismo patrón `<dialog>` que cliente/huésped
      nuevo) a `hoteles` (el endpoint `hotel_editar` ya existía en el
      backend desde antes pero sin ningún botón en la pantalla que lo
      invocara — quedó conectado), `tipos-habitacion`, `categorias-servicio`,
      `servicios`, `planes-tarifa`, `tarifas` y `empleados`. Probado
      end-to-end con Playwright como `pvargas` (administrador general),
      editando y revirtiendo un valor real en cada pantalla contra
      `hotel_db`: teléfono de Hotel San Marcos Arequipa, descripción del
      tipo "Familiar", nombre de la categoría ESTACIONAMIENTO, activo del
      servicio "Servicio de cuarto (cena)" (con badge Sí/No cambiando en la
      tabla), activo del plan "Tarifa Corporativa ABC", precio de la
      tarifa Regular/Matrimonial (250.00 → 999.00 → 250.00), y activo del
      empleado Roberto Huanca Flores. También se probó que editar una
      tarifa para que choque con una combinación plan+tipo ya existente es
      rechazada con el mensaje amigable *"Ya existe una tarifa para ese
      plan y tipo de habitación."* (nueva entrada `uq_tarifa_plan_tipo` en
      `app/errors.py`, junto con 3 restricciones CHECK nuevas:
      `chk_capacidad_base`, `chk_tarifa_precio`, `chk_plan_fechas`, que ya
      existían en el schema pero no tenían mensaje traducido). No se
      agregó columna `activo` a `tipo_habitacion`, `categoria_servicio` ni
      `tarifa_habitacion` (no la tienen en el schema y no se justificaba
      un cambio de schema solo para esto): esas tres solo son editables,
      sin botón de baja. Verificado que la base quedó exactamente en su
      estado original al terminar (todas las filas de prueba comparadas
      antes/después).
- [x] **"Agregar línea" como ventana flotante (UC-01, 2026-07-13):**
      `reservas/detalle.html` reemplazó el formulario fijo bajo "Agregar
      línea" por un botón "+ Agregar línea" que abre un `<dialog>` (mismo
      patrón que "Cliente nuevo"/"Huésped nuevo"). Probado con Playwright
      contra una reserva `PENDIENTE` sin pagar creada para la prueba: el
      diálogo abre vacío, se completó y envió una línea real (Simple, 1
      habitación) que quedó reflejada en la tabla con el flash de éxito;
      un segundo intento con una cantidad exagerada (99 habitaciones) fue
      rechazado por `fn_disponibilidad_tipo_habitacion` vía
      `sp_agregar_detalle_reserva` con *"No hay disponibilidad suficiente
      de ese tipo de habitación en las fechas solicitadas"*, y el diálogo
      se reabrió solo (`data-autoopen`) con la cantidad "99" todavía
      tecleada en el campo, igual que ya pasaba con cliente/huésped nuevo.
      La reserva de prueba se borró al terminar.
- [x] **"Registrar consumo" y "Registrar daño" como ventanas flotantes
      (UC-05/06, 2026-07-13):** `estadia/ver.html` reemplazó ambos
      formularios fijos por botones "+ Registrar consumo" / "+ Registrar
      daño" que abren un `<dialog>` cada uno (mismo patrón que "Cliente
      nuevo"). Probado con Playwright contra un alojamiento `ACTIVO` real
      creado para la prueba (reserva → pago → check-in): se registró un
      consumo real (Servicio de cuarto — desayuno ×2 = S/ 50.00) y un daño
      real (S/ 45.00), ambos aparecieron de inmediato en sus tablas
      respectivas con el flash de éxito. Reserva, alojamiento, huésped,
      consumo y daño de prueba se borraron al terminar, con la habitación
      de vuelta a `DISPONIBLE`.
- [x] **Editar y quitar línea de reserva (UC-01, 2026-07-13):** nuevos
      `sp_editar_detalle_reserva`/`sp_eliminar_detalle_reserva`, aplicados
      en vivo, con botones "Editar"/"Quitar" por línea en
      `reservas/detalle.html` (ventanas flotantes, ocultas si la línea ya
      tiene check-in). Probado con Playwright + llamadas directas a los
      SP contra una reserva de prueba con 2 líneas (Simple sin huéspedes,
      Doble con 2 huéspedes pre-asignados): editar la línea sin huéspedes
      (Simple → Suite) funcionó y recalculó `monto_total` solo (vía los
      triggers `trg_reserva_detalle_monto_au`/`_ad`, ya existentes, sin
      necesidad de tocarlos); intentar reducir la otra línea a un tipo con
      menos capacidad que sus 2 huéspedes pre-asignados fue rechazado con
      *"Esta línea ya tiene huéspedes pre-asignados que no caben en la
      nueva cantidad/tipo de habitación; quita huéspedes primero."*, con
      el diálogo reabriéndose solo; quitar la línea sin huéspedes funcionó
      y `monto_total` bajó al recalcular. Se verificó por separado (con
      `pagado` forzado a 0 para aislar el chequeo) que una línea con
      check-in real rechaza tanto editar como eliminar con *"Esta línea ya
      tiene check-in registrado"* — en el flujo real de la UI esto ya
      queda cubierto de todas formas porque el check-in solo es alcanzable
      después de pagar, y una reserva pagada ya oculta los botones de
      editar/quitar en toda la pantalla. Todos los datos de prueba
      (reserva, líneas, pre-asignaciones, alojamiento, huésped) se
      borraron al terminar, con la habitación de vuelta a `DISPONIBLE`. No
      se tocó `reserva`/`alojamiento` #40, un residuo sin relación a esta
      prueba que ya existía en `hotel_db` de antes y cuyo origen no se
      pudo determinar con certeza — queda pendiente de que alguien lo
      revise o lo limpie a propósito.
- [x] **EVENT diario de reservas vencidas (UC-01b, 2026-07-13):** nuevo
      `sp_procesar_reservas_vencidas` (con `CURSOR` + `HANDLER FOR NOT
      FOUND`/`SQLEXCEPTION`, el único procedimiento del proyecto que itera
      fila por fila) y el `EVENT ev_procesar_reservas_vencidas`
      (`ON SCHEDULE EVERY 1 DAY`), aplicados en vivo contra `hotel_db`
      real. `SHOW VARIABLES LIKE 'event_scheduler'` confirmó `ON` en la
      instancia. Verificado `information_schema.EVENTS`: el evento quedó
      `ENABLED`, próxima corrida `2026-07-14 01:00`. Como esperar un día
      no es práctico para probarlo, se llamó al procedimiento a mano con 3
      reservas de prueba: una `PENDIENTE` sin pagar con `fecha_limite_pago`
      vencida (pasó a `CANCELADA`), una `CONFIRMADA` con `fecha_checkin`
      vencido y sin ningún check-in (pasó a `NO_SHOW`), y una de control
      con `fecha_limite_pago` futura (no se tocó, siguió `PENDIENTE`) — el
      procedimiento devolvió `canceladas=1, no_show=1`, coincidiendo
      exactamente. Las 3 reservas de prueba se borraron al terminar.
- [x] **Reportes mensuales con funciones de ventana + dashboard de
      Gerencia (UC-12, 2026-07-13):** nuevas `vw_ingresos_mensuales`
      (`SUM() OVER`/`LAG() OVER` sobre una subconsulta agregada por mes) y
      `vw_ocupacion_mensual` (mismo patrón, sobre estadías iniciadas por
      mes), aplicadas en vivo. Verificado con 2 reservas de prueba en
      meses distintos (mayo S/320, junio S/640, sobre datos ya existentes
      de julio S/3615): la vista devolvió acumulado 320 → 960 → 4575 y
      variación 100.0% → 464.8%, matemáticamente correcto. Nuevas
      pantallas `/reportes/ingresos-mensuales` y `/reportes/ocupacion-
      mensual`, con links de nav para Gerencia. El dashboard de Gerencia
      (`GET /`) ahora también muestra una barra de ocupación (CSS puro,
      sin librería de gráficos), el ingreso del mes actual con su
      variación (badge verde/rojo según suba o baje) y el top 3 de
      clientes de toda la cadena — verificado visualmente con Playwright
      (capturas revisadas) como `srodriguez` (GERENCIA, hotel 1). Las 2
      reservas de prueba se borraron al terminar; de paso se encontró y
      limpió un residuo propio (una reserva `PENDIENTE` sin líneas, de un
      intento fallido anterior del mismo script de prueba por un plan
      tarifario sin vigencia en esas fechas).
- [x] **Auditoría de cambios con triggers, acotada por rol (UC-14,
      2026-07-13):** nueva tabla `auditoria` (27ª tabla del esquema) +
      4 triggers (`trg_auditoria_reserva_au/_ad`,
      `trg_auditoria_cuenta_cobrar_au/_ad`) que capturan el antes/después
      completo (`JSON_OBJECT`) de cada `UPDATE`/`DELETE` sobre `reserva` y
      `cuenta_cobrar`, con `id_hotel` capturado directo por el trigger (no
      por `JOIN` posterior, que fallaría tras un `DELETE`). `id_empleado`
      se lee de `@auditoria_id_empleado`, fijada por
      `mvp_app/app/db.py:_marcar_empleado_actual` con el empleado de la
      sesión Flask antes de cada operación que muta datos. Probado
      end-to-end contra `hotel_db` real: `agoitia` (RECEPCION) canceló una
      reserva de prueba → quedó auditada con su nombre real y el diff
      `estado: PENDIENTE → CANCELADA`; `lbardales` (CAJA) registró un pago
      parcial (S/20 sobre una cuenta de S/59) → quedó auditado con su
      nombre y el diff `saldo: 59.0 → 39.0`. Como contraste, todo lo que mi
      propio script de preparación de datos hizo por conexión directa
      (fuera de la app) quedó correctamente marcado "Automático / sistema"
      (`id_empleado NULL`) — confirma que la atribución depende
      genuinamente de pasar por la sesión Flask, no de una casualidad.
      Alcance por rol verificado: Administrador general ve ambas tablas
      con selector de hotel; Gerencia (hotel 1) ve ambas tablas, fija a su
      hotel, sin selector; Caja ve *solo* `cuenta_cobrar`, sin selector de
      tabla ni ninguna fila de `reserva`; Recepción, redirigida sin acceso
      (`GET /admin/auditoria` fuera de su `requiere_rol`). Se descubrió de
      paso que `trg_cuenta_detalle_total_ai` (recalcula `cuenta_cobrar` al
      insertar detalle) también dispara el trigger de auditoría nuevo,
      generando una entrada "sin cambios detectados" cuando el recálculo
      coincide con el valor ya insertado — comportamiento correcto, no un
      bug (el `UPDATE` sí ocurrió, solo que fue un no-op). Todos los datos
      de prueba (reservas, alojamiento, cuenta, pago) y las filas de
      `auditoria` generadas se borraron al terminar, dejando la tabla
      vacía y lista para uso real.

## Cómo repetir la verificación con la carga vigente

1. `cd mvp_app`, activar el venv, `python run.py`.
2. Repetir el guion vigente del inicio desde el navegador contra
   `http://127.0.0.1:5000`, usando los usuarios y alcances actuales del README.
3. Usar IDs reales de `hotel_db` (clientes, empleados, habitaciones
   DISPONIBLES) — se pueden consultar con `SELECT` directos si hace falta.
