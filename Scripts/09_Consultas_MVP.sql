-- =============================================================
--  09_Consultas_MVP.sql
--  Base de datos: hotel_db
--  Motor: MySQL 8.0+
--  Descripción: Consultas SQL que usará el MVP para demostrar el
--               funcionamiento del sistema. Cada bloque indica
--               la funcionalidad que demuestra y aprovecha las
--               vistas, funciones y procedimientos ya creados.
--  Ejecutar: NOVENO (orden 9 de 9)
-- =============================================================

USE hotel_db;

-- =============================================================
-- 1. Mostrar habitaciones disponibles (estado puntual)
-- =============================================================
SELECT * FROM vw_habitaciones_disponibles
ORDER BY id_hotel, numero;

-- =============================================================
-- 1b. Disponibilidad REAL por rango de fechas (usa la función)
--     Ejemplo: simples del Hotel Lima para las próximas dos noches.
-- =============================================================
SELECT fn_disponibilidad_tipo_habitacion(1, 1, CURDATE(), DATE_ADD(CURDATE(), INTERVAL 2 DAY)) AS simples_disponibles;

-- =============================================================
-- 1c. Autodetección de plan y precio por fecha (sin indicar plan)
--     Ejemplo: tipo Doble en Fiestas Patrias 2026 debe resolver a
--     "Tarifa Temporada Alta 2026" automáticamente, no a la
--     tarifa Regular (que también cubre esa fecha pero es menos
--     específica); el plan Corporativo (es_publico=0) nunca se
--     autodetecta.
-- =============================================================
SELECT
    fn_plan_vigente(2, '2026-07-28')                    AS plan_detectado,
    fn_precio_vigente(2, fn_plan_vigente(2, '2026-07-28'), '2026-07-28') AS precio_noche;

-- =============================================================
-- 2. Reservas pendientes de pago
-- =============================================================
SELECT * FROM vw_reservas_detalle
WHERE pagado = 0 AND estado = 'PENDIENTE'
ORDER BY fecha_limite_pago;

-- =============================================================
-- 3. Habitaciones ocupadas actualmente (una fila por alojamiento
--    activo, con sus huéspedes agregados en una sola columna)
-- =============================================================
SELECT * FROM vw_alojamientos_activos
ORDER BY hotel, habitacion;

-- =============================================================
-- 4. Historial de estadías (de un huésped puntual, ej. id_huesped = 1)
-- =============================================================
SELECT * FROM vw_historial_estadias
WHERE id_huesped = 1
ORDER BY fecha_checkin_real DESC;

-- =============================================================
-- 4b. Salida individual: el alojamiento 4 (reserva 3, Lima) tiene
--     tres huéspedes; uno ya salió y los otros siguen presentes.
--     Su habitación familiar continúa ACTIVA. El ID se mantiene
--     estable en 08 aunque las fechas sean relativas a CURDATE().
-- =============================================================
SELECT CONCAT(pn.nombres, ' ', pn.apellidos) AS huesped,
       ha.es_titular, ha.fecha_registro, ha.fecha_salida_real,
       a.estado, h.numero AS habitacion, h.estado AS estado_habitacion
FROM huesped_alojamiento ha
JOIN persona_natural pn ON pn.id_persona = ha.id_huesped
JOIN alojamiento a ON a.id_alojamiento = ha.id_alojamiento
JOIN habitacion h ON h.id_habitacion = a.id_habitacion
WHERE ha.id_alojamiento = 4
ORDER BY ha.fecha_salida_real IS NULL, ha.es_titular DESC, huesped;

-- =============================================================
-- 5. Consumos por estadía (ej. alojamiento 1)
-- =============================================================
SELECT * FROM vw_consumos_alojamiento
WHERE id_alojamiento = 1
ORDER BY fecha_consumo;

-- =============================================================
-- 6. Daños registrados (pendientes de cobro)
-- =============================================================
SELECT * FROM vw_danios_pendientes
ORDER BY fecha_reporte;

-- =============================================================
-- 7. Cuenta del cliente (cuenta 1, pago parcial; 2 pagada; 3 sin abonos)
-- =============================================================
SELECT r.*
FROM vw_cuenta_cobrar_resumen r
WHERE r.id_cuenta = 1;

SELECT concepto, cantidad, precio_unitario, subtotal
FROM cuenta_cobrar_detalle
WHERE id_cuenta = 1;

-- 7b. Salidas recientes listas para facturar: una por sede (321–324).
SELECT r.id_reserva, a.id_alojamiento, h.id_hotel, h.numero,
       a.fecha_checkout_real, SUM(cs.subtotal) AS servicios_por_facturar
FROM alojamiento a
JOIN reserva r ON r.id_reserva = a.id_reserva
JOIN habitacion h ON h.id_habitacion = a.id_habitacion
JOIN consumo_servicio cs ON cs.id_alojamiento = a.id_alojamiento
LEFT JOIN cuenta_cobrar cc ON cc.id_alojamiento = a.id_alojamiento
WHERE a.estado = 'FINALIZADO' AND cc.id_cuenta IS NULL
GROUP BY r.id_reserva, a.id_alojamiento, h.id_hotel, h.numero, a.fecha_checkout_real
ORDER BY h.id_hotel;

-- =============================================================
-- 8. Ingresos por hotel (hospedaje confirmado + servicios)
-- =============================================================
SELECT * FROM vw_ingresos_por_hotel
ORDER BY ingreso_total DESC;

-- =============================================================
-- 9. Ranking de clientes (por monto total gastado)
-- =============================================================
SELECT * FROM vw_ranking_clientes
ORDER BY ranking;

-- =============================================================
-- 10. Ocupación por hotel (conteo de habitaciones por estado y tipo)
-- =============================================================
SELECT * FROM vw_ocupacion_hotel
ORDER BY id_hotel, tipo;

-- Alternativa vía procedimiento almacenado (resumen simple por hotel):
CALL sp_resumen_ocupacion_hotel(1);

-- =============================================================
-- 11. Reservas corporativas (empresas con pre-asignación de empleados)
-- =============================================================
SELECT * FROM vw_reservas_corporativas
ORDER BY id_reserva;

-- =============================================================
-- 11b. Asignación de huéspedes vs. check-in real: detecta si quien
--      efectivamente ocupó la habitación coincide con quien había
--      sido asignado en la reserva.
-- =============================================================
SELECT * FROM vw_preasignacion_vs_checkin
ORDER BY id_reserva, id_detalle_huesped;

-- =============================================================
-- 12. Check-outs pendientes (alojamientos activos cuya fecha de
--     salida planificada ya llegó o venció)
-- =============================================================
SELECT * FROM vw_checkouts_pendientes
ORDER BY checkout_planificado;

-- =============================================================
-- 13. Reportes mensuales: 12 meses de 2026 por cada una de las 4 sedes
-- =============================================================
SELECT * FROM vw_ingresos_mensuales
WHERE mes BETWEEN '2026-01' AND '2026-12'
ORDER BY id_hotel, mes;

SELECT * FROM vw_ocupacion_mensual
WHERE mes BETWEEN '2026-01' AND '2026-12'
ORDER BY id_hotel, mes;

-- =============================================================
-- 14. Auditoría real producida por los triggers de UPDATE/DELETE
-- =============================================================
SELECT au.id_auditoria, au.tabla, au.id_registro, au.id_hotel,
       au.operacion, au.fecha_cambio, e.nombres, e.apellidos,
       au.valores_antes, au.valores_despues
FROM auditoria au
LEFT JOIN empleado e ON e.id_empleado = au.id_empleado
ORDER BY au.id_auditoria DESC
LIMIT 50;

-- =============================================================
-- 15. Demostración del ciclo de negocio completo usando los
--     procedimientos almacenados (no solo SELECTs). Comentado
--     porque modifica datos; descomentar para probar en vivo.
-- =============================================================
/*
START TRANSACTION;
SET @auditoria_empleado_anterior_consulta = @auditoria_id_empleado;
SET @auditoria_id_empleado = 3; -- agoitia, Recepción Lima
SET @id_reserva = NULL;
CALL sp_registrar_reserva(2, 1, 3, NULL, 'WEB', CURDATE(), DATE_ADD(CURDATE(), INTERVAL 2 DAY), CURDATE(), 'Reserva de prueba MVP', @id_reserva);
-- p_id_plan = NULL → el plan se autodetecta según fecha_checkin (fn_plan_vigente)
CALL sp_agregar_detalle_reserva(@id_reserva, 1, NULL, 1);
SET @id_detalle_reserva = LAST_INSERT_ID();
SET @auditoria_id_empleado = 4; -- lbardales confirma el hospedaje
CALL sp_confirmar_pago(@id_reserva);
SET @auditoria_id_empleado = 3;

-- Ejemplo con plan explícito (tarifa corporativa, NO se autodetecta):
-- En lugar de la línea anterior al pago, elegir el plan corporativo
-- vigente (3 durante 2026; 5 para las fechas de continuidad).

SET @id_habitacion = (
    SELECT h.id_habitacion FROM habitacion h
    WHERE h.id_hotel = 1 AND h.id_tipo_habitacion = 1
      AND h.estado = 'DISPONIBLE'
      AND NOT EXISTS (SELECT 1 FROM alojamiento a
                      WHERE a.id_habitacion = h.id_habitacion AND a.estado = 'ACTIVO')
    ORDER BY h.id_habitacion LIMIT 1
);

-- Elegir una persona identificada que no esté actualmente hospedada.
SET @huesped_demo = (
    SELECT pn.id_persona FROM persona_natural pn
    WHERE NOT EXISTS (
        SELECT 1 FROM huesped_alojamiento ha
        JOIN alojamiento a ON a.id_alojamiento = ha.id_alojamiento
        WHERE ha.id_huesped = pn.id_persona
          AND ha.fecha_salida_real IS NULL AND a.estado = 'ACTIVO'
    )
    ORDER BY pn.id_persona LIMIT 1
);
SET @id_alojamiento = NULL;
CALL sp_realizar_checkin_con_huesped(@id_reserva, @id_detalle_reserva, @id_habitacion, 3, @huesped_demo, NULL, @id_alojamiento);
CALL sp_registrar_consumo(@id_alojamiento, 1, 1);

-- Salida individual: si hubiera más de un huésped, cada uno se
-- retira con sp_registrar_salida_huesped(); la habitación se
-- libera automáticamente cuando el ÚLTIMO huésped registra su
-- salida. Con un solo huésped, esto ya finaliza el alojamiento:
-- La precisión DATETIME es de segundos: una salida inmediata debe
-- ocurrir después del instante del check-in para respetar el trigger.
DO SLEEP(1);
CALL sp_registrar_salida_huesped(@id_alojamiento, @huesped_demo, 3);
-- Alternativa (checkout conjunto de todos los ocupantes de una sola vez):
-- CALL sp_realizar_checkout(@id_alojamiento, 3);

SET @id_cuenta = NULL;
SET @auditoria_id_empleado = 4; -- Caja genera y cobra la cuenta
CALL sp_generar_cuenta_cobrar(@id_alojamiento, @id_cuenta);
SET @saldo_cuenta = (SELECT saldo FROM cuenta_cobrar WHERE id_cuenta = @id_cuenta);
SET @auditoria_id_empleado = 4; -- lbardales, Caja Lima
CALL sp_registrar_pago_cuenta(@id_cuenta, @saldo_cuenta, 'YAPE_PLIN', 4);

SELECT * FROM vw_cuenta_cobrar_resumen WHERE id_cuenta = @id_cuenta;
-- El ejemplo no altera la carga al terminar; los IDs consumidos no se reutilizan.
ROLLBACK;
SET @auditoria_id_empleado = @auditoria_empleado_anterior_consulta;
*/
