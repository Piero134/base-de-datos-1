"""Genera 08_Carga_Datos.sql (Python 3.11, solo biblioteca estándar).

Ejecutar desde cualquier directorio: python Scripts/generar_carga_datos.py
La semilla, los identificadores y los hashes literales son estables. Las fechas
dependientes de hoy se resuelven en MySQL, nunca al generar este archivo.
"""

from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path
import random


SEMILLA = 20261210
random.seed(SEMILLA)
SALIDA = Path(__file__).with_name("08_Carga_Datos.sql")
lineas = []


class SQL(str):
    """Expresión SQL que no debe convertirse en una cadena literal."""


def literal(valor):
    if isinstance(valor, SQL):
        return str(valor)
    if valor is None:
        return "NULL"
    if isinstance(valor, (int, float)):
        return str(valor)
    return "'" + str(valor).replace("'", "''") + "'"


def escribir(texto=""):
    lineas.append(texto)


def seccion(titulo):
    escribir(f"\n-- {'=' * 61}\n--  {titulo}\n-- {'=' * 61}")


def insertar(tabla, columnas, filas):
    escribir(f"INSERT INTO {tabla} ({columnas}) VALUES\n" + ",\n".join(
        "(" + ", ".join(map(literal, fila)) + ")" for fila in filas
    ) + ";")


escribir("""-- =============================================================
--  08_Carga_Datos.sql
--  Base de datos: hotel_db | Motor: MySQL 8.0+
--  Descripción: Carga abundante y ficticia de SITEMINDER para
--               listados, historial, caja, reportes y auditoría.
--  Ejecutar: DESPUÉS de 01→07, sobre una base recién creada.
--  Generado por generar_carga_datos.py, semilla fija 20261210.
--  El SQL es autónomo: no requiere Python para ejecutarse.
--
--  Escenarios cubiertos (IDs estables):
--    A) Reserva 1 / alojamiento 1 / cuenta 1: individual en Lima,
--       servicios, daño pendiente y cuenta preliminar con abono.
--    B) Reserva 2 / cliente 71: empresa Aurora Andina, dos simples,
--       alojamientos 2 y 3, preasignación y sustitución de huésped.
--    C) Reservas 13–32: próximas llegadas confirmadas/pendientes,
--       cupos identificados y otros aún sin identificar.
--    D) Reservas 33–320: seis por sede y mes de enero a diciembre
--       de 2026; históricas finalizadas, canceladas y no-show;
--       las fechas aún futuras conservan estados de preventa.
--    E) Servicios, daños PENDIENTE/COBRADO/DISPENSADO; cuentas con
--       IGV 18 %, pagos completos, parciales y sin abonos.
--    F) Reservas 4–12: estadías activas en Ica, Arequipa y Cusco.
--    G) Reservas 321–324: salida reciente por sede, cuarto en
--       limpieza y cuenta aún por generar; próximas llegadas
--       con habitación reservada. Activos 4–13 aún sin facturar.
--    H) Reserva 3 / alojamiento 4: familiar con tres huéspedes,
--       uno ya salió; la habitación permanece ocupada.
--    I) Auditoría generada por UPDATE y DELETE reales, atribuida
--       a empleados o al sistema; no se insertan filas de auditoría.
--
--  Personas, documentos y contactos sintéticos. Los cinco nombres
--  del equipo son los solicitados para los accesos de demostración.
--  Tarifas globales por plan/tipo: el esquema no tiene id_hotel
--  en tarifa_habitacion; estos precios cubren las cuatro sedes.
--  Los históricos se insertan FINALIZADOS, como admite 06; no se
--  desactivan FK, CHECK, triggers ni eventos. Todo es transaccional.
-- =============================================================

USE hotel_db;
SET NAMES utf8mb4;
START TRANSACTION;
SET @auditoria_empleado_previo_carga = @auditoria_id_empleado;
SET @auditoria_id_empleado = 1;""")

seccion("1. CATÁLOGOS, SEDES Y PERSONAL")
insertar("ubigeo", "id_ubigeo, codigo, departamento, provincia, distrito", [
    (1, "150101", "Lima", "Lima", "Lima"),
    (2, "110101", "Ica", "Ica", "Ica"),
    (3, "040101", "Arequipa", "Arequipa", "Arequipa"),
    (4, "080101", "Cusco", "Cusco", "Cusco"),
])
ciudades = ["Lima", "Ica", "Arequipa", "Cusco"]
insertar("hotel", "id_hotel, nombre, direccion, telefono, email, id_ubigeo, activo", [
    (i, f"Hotel San Marcos {ciudad}", f"Av. Los Viajeros {100 + i * 20}, {ciudad}",
     f"0{[1, 56, 54, 84][i-1]}-40010{i:02d}", f"sede{i}@sanmarcos.example.com", i, 1)
    for i, ciudad in enumerate(ciudades, 1)
])
cargos = ["Recepcionista", "Gerente de Hotel", "Camarero/a", "Jefe de Reservas",
          "Conserje", "Cajero/a", "Administrador de Hotel"]
insertar("cargo_empleado", "id_cargo, nombre", list(enumerate(cargos, 1)))
empleados = [
    (1, 1, 7, "Piero Carlinho", "Vargas Chota", 1),
    (2, 1, 2, "Santiago de Jesús", "Rodríguez Pérez", 1),
    (3, 1, 1, "Angelo Diego", "Goitia Peves", 1),
    (4, 1, 6, "Landry", "Bardales Guadalupe", 1),
    (5, 1, 7, "Juan Diego", "Bernilla Sánchez", 1),
]
personal = [("Mariela", "Poma Acuña"), ("Fabián", "Cáceres Luyo"),
            ("Elisa", "Quispe Villena"), ("Teodoro", "Paz Molina"),
            ("Alicia", "Huamán Carranza"), ("Renato", "Linares Cusi"),
            ("Diana", "Alva Ponce"), ("Héctor", "Palomino Cieza"),
            ("Carolina", "Vilca Salas"), ("Mauricio", "Rivas Apaza"),
            ("Verónica", "Tapia Moreyra"), ("Luis Alberto", "Neyra Lazo"),
            ("Claudia", "Mamani Arce"), ("Esteban", "Paredes Tito"),
            ("Luciana", "Tello Valdivia"), ("Raúl", "Chávez Córdova"),
            ("Mónica", "Ramos Soria"), ("Óscar", "Cruz Canales"),
            ("Rosalía", "Medina Asto"), ("Daniel", "Gálvez Puma")]
for i, (nombres, apellidos) in enumerate(personal, 6):
    sede = 1 if i == 6 else 2 + (i - 7) // 7
    local = 0 if i == 6 else (i - 7) % 7
    cargo = [1, 6, 2, 3, 4, 5, 7][local]
    empleados.append((i, sede, cargo, nombres, apellidos, 1))
insertar("empleado", "id_empleado, id_hotel, id_cargo, nombres, apellidos, activo", empleados)
# Generados individualmente con mvp_app/venv/Scripts/python.exe (Python 3.11.9):
# werkzeug.security.generate_password_hash('demo1234'). Se conservan los
# literales para que regenerar el SQL sea reproducible, incluso sin Werkzeug.
hashes = [
    "scrypt:32768:8:1$1S0dRI15HTWmlOkM$8582d361464d21d3129e64dc17729f858fe9b5390e5eba5e7823444bcb90edf5a96204afa77803494e355d2120a8038d2859a483a8cfbf933bb969f2da1b4bcf",
    "scrypt:32768:8:1$hjnTZawhQN3CObTm$1f54eb085cddd2a6f44788d8787403c05d44d81144dbc64ac4fbcb1e8899116b12a6261346b690e9e8aa52143e7bf9acbc23460f7436d6efda345009741ba0f5",
    "scrypt:32768:8:1$x8jlC7CoyZKBZQik$1cf7180db7468201ff483c9f3df496c9939ecc15c551d89cd53731f8b9e65fd55e8d3f57bf7f4e672b0cb6c9ef6ad299b1a1238b985dce4c6638e88e384706c5",
    "scrypt:32768:8:1$BSv2M4RXnJOXoJK6$2db78f81c5dff2509e96270ae27d633c83cfcdd97275e756db2fc5adaa1655b7dd38af29c1c00322fc0344ccfcb74ecbb9bdcc375fe7a07a2cba386db281cd12",
    "scrypt:32768:8:1$tlIDZhuuH5JVySby$2dbb97965db869fd05d0f704ba8c798b049084f722877019bb32f31c1786fd486fa3b83831ced4368b5f85986f6b9616cb85ee39dbed5806206ac1e669fe4175",
]
escribir("-- ÚNICOS usuarios del sistema; contraseña demo1234. Hashes scrypt de Werkzeug.")
insertar("usuario", "id_empleado, username, password_hash, rol, id_hotel, activo", [
    (i, usuario, hashes[i-1], rol, sede, 1)
    for i, usuario, rol, sede in [(1, "pvargas", "ADMINISTRADOR", None),
        (2, "srodriguez", "GERENCIA", 1), (3, "agoitia", "RECEPCION", 1),
        (4, "lbardales", "CAJA", 1), (5, "jbernilla", "ADMINISTRADOR", 1)]
])
insertar("tipo_documento", "id_tipo_documento, nombre, abreviatura", [
    (1, "Documento Nacional de Identidad", "DNI"),
    (2, "Registro Único de Contribuyentes", "RUC"),
    (3, "Pasaporte", "PASAP"), (4, "Carné de Extranjería", "CE"),
])

seccion("2. PERSONAS Y CLIENTES: 120 NATURALES + 12 EMPRESAS")
insertar("persona", "id_persona, tipo, telefono, email, id_ubigeo, activo", [
    (i, "NATURAL" if i <= 120 else "JURIDICA", f"9{8000000 + i * 137:08d}",
     f"{'persona' if i <= 120 else 'empresa'}{i:03d}@example.com", (i-1) % 4 + 1, 1)
    for i in range(1, 133)
])
nombres_m = ["Julián Andrés", "Mateo", "Alonso", "Gabriel", "Bruno", "Leonardo",
             "Emilio", "Adrián", "Sebastián", "Joaquín", "Nicolás", "Iván"]
nombres_f = ["Valeria Isabel", "Camila", "Andrea", "Mariana", "Renata", "Jimena",
             "Natalia", "Fernanda", "Ximena", "Paola", "Alejandra", "Lucero"]
apellidos = ["Alarcón", "Cárdenas", "Quispe", "Cahuana", "Montoya", "Salcedo",
             "Espinoza", "Valdivia", "Huamán", "Carrasco", "Pacheco", "Arévalo",
             "Zambrano", "Chumpitaz", "Delgado", "Bellido", "Valverde", "Poma",
             "Aguirre", "Ticona", "Urbina", "Figueroa", "Cusi", "Cabanillas"]
naturales = []
for i in range(1, 121):
    genero = "M" if i % 2 else "F"
    nombre = (nombres_m if genero == "M" else nombres_f)[((i-1)//2) % 12]
    ape = f"{apellidos[(i-1) % 24]} {apellidos[(i * 7 + i // 24) % 24]}"
    tipo_doc = 3 if i % 15 == 0 else (4 if i % 17 == 0 else 1)
    documento = f"{43000000 + i * 7919:08d}" if tipo_doc == 1 else (
        f"PA{6800000+i:07d}" if tipo_doc == 3 else f"{190000000+i:09d}")
    nacionalidad = "Peruana" if tipo_doc == 1 else ["Chilena", "Colombiana", "Ecuatoriana"][i % 3]
    naturales.append((i, tipo_doc, documento, nombre, ape,
                      f"{1965 + i % 38}-{i % 12 + 1:02d}-{i % 27 + 1:02d}", genero, nacionalidad))
insertar("persona_natural", "id_persona, id_tipo_documento, numero_documento, nombres, apellidos, fecha_nacimiento, genero, nacionalidad", naturales)
empresas = ["Corporación Aurora Andina", "Logística Valle Claro", "Tecnología Killa Norte",
            "Agroexportadora Brisa del Sur", "Consultora Camino Azul", "Textiles Nevado Blanco",
            "Ingeniería Pampa Dorada", "Turismo Ruta del Colibrí", "Distribuidora Mar de Cobre",
            "Energía Horizonte Verde", "Alimentos Inti del Valle", "Servicios Puente de Luna"]
giros = ["Consultoría", "Logística", "Tecnología", "Agroexportación", "Capacitación", "Textiles",
         "Ingeniería", "Turismo", "Distribución", "Energía", "Alimentos", "Servicios generales"]
insertar("persona_juridica", "id_persona, ruc, razon_social, nombre_comercial, representante_legal, giro_negocio", [
    (121+i, f"{20680000001+i*113:011d}", nombre + " S.A.C.", nombre,
     naturales[80+i][3] + " " + naturales[80+i][4], giros[i])
    for i, nombre in enumerate(empresas)
])
insertar("cliente", "id_cliente, id_persona, observaciones", [
    (i, i if i <= 70 else i + 50,
     "Cliente frecuente; prefiere piso alto" if i == 1 else (
         "Convenio corporativo; facturación centralizada" if i > 70 else "Viaje de turismo o trabajo"))
    for i in range(1, 83)
])
escribir("-- Personas 71–120: solo huéspedes, sin fila en cliente. Clientes 71–82: empresas 121–132.")

seccion("3. HABITACIONES, PLANES Y TARIFAS COMPARTIDAS")
tipos = [(1, "Simple", 1), (2, "Doble", 2), (3, "Matrimonial", 2),
         (4, "Suite", 2), (5, "Familiar", 4)]
capacidad = {i: cap for i, _, cap in tipos}
insertar("tipo_habitacion", "id_tipo_habitacion, nombre, capacidad_base, descripcion", [
    (i, nombre, cap, f"Habitación {nombre.lower()} equipada; capacidad máxima {cap} personas")
    for i, nombre, cap in tipos
])
habitaciones = []
por_tipo = defaultdict(list)
for sede in range(1, 5):
    for local, (tipo, numero) in enumerate(
        [(1, str(101+n)) for n in range(5)] + [(2, str(201+n)) for n in range(3)] +
        [(3, str(301+n)) for n in range(3)] + [(4, str(401+n)) for n in range(2)] +
        [(5, str(501+n)) for n in range(2)], 1
    ):
        hid = (sede-1) * 15 + local
        habitaciones.append((hid, sede, tipo, "DISPONIBLE", numero, int(numero[0]),
                             f"Vista {'interior' if local % 2 else 'a la ciudad'}; baño privado"))
        por_tipo[sede, tipo].append(hid)
insertar("habitacion", "id_habitacion, id_hotel, id_tipo_habitacion, estado, numero, piso, descripcion", habitaciones)
insertar("plan_tarifa", "id_plan, nombre, descripcion, fecha_inicio, fecha_fin, es_publico, activo", [
    (1, "Tarifa Regular 2026", "Precio público de las cuatro sedes", "2026-01-01", "2026-12-31", 1, 1),
    (2, "Tarifa Temporada Alta 2026", "Vacaciones y Fiestas Patrias de julio", "2026-07-01", "2026-07-31", 1, 1),
    (3, "Tarifa Corporativa 2026", "Convenios negociados, elección explícita", "2026-01-01", "2026-12-31", 0, 1),
    (4, "Tarifa Regular Continuidad", "Respaldo público para operar también fuera de 2026",
     SQL("LEAST('2025-01-01', DATE_SUB(CURDATE(), INTERVAL 1 YEAR))"),
     SQL("GREATEST('2027-12-31', DATE_ADD(CURDATE(), INTERVAL 1 YEAR))"), 1, 1),
    (5, "Tarifa Corporativa Continuidad", "Convenio privado para fechas fuera de 2026",
     SQL("LEAST('2025-01-01', DATE_SUB(CURDATE(), INTERVAL 1 YEAR))"),
     SQL("GREATEST('2027-12-31', DATE_ADD(CURDATE(), INTERVAL 1 YEAR))"), 0, 1),
])
precios = {1: [160, 235, 265, 510, 370], 2: [210, 310, 345, 670, 485],
           3: [135, 200, 225, 430, 315], 4: [170, 245, 280, 530, 390],
           5: [145, 210, 240, 450, 330]}
insertar("tarifa_habitacion", "id_tarifa, id_plan, id_tipo_habitacion, precio_por_noche", [
    ((plan-1)*5+tipo, plan, tipo, precios[plan][tipo-1])
    for plan in range(1, 6) for tipo in range(1, 6)
])
insertar("categoria_servicio", "id_categoria, nombre", list(enumerate(
    ["RESTAURANTE", "LAVANDERIA", "TRANSPORTE", "MINIBAR", "SPA", "ESTACIONAMIENTO"], 1)))
servicios = [("Desayuno buffet", 1, 28), ("Almuerzo ejecutivo", 1, 38), ("Cena a la carta", 1, 46),
             ("Café y postre", 1, 18), ("Lavado de prenda", 2, 12), ("Planchado de camisa", 2, 10),
             ("Lavado en seco", 2, 35), ("Traslado al aeropuerto", 3, 85), ("Traslado al terminal", 3, 45),
             ("Agua mineral minibar", 4, 8), ("Snack minibar", 4, 12), ("Bebida minibar", 4, 15),
             ("Masaje relajante 60 minutos", 5, 125), ("Circuito de sauna", 5, 65),
             ("Estacionamiento por día", 6, 30)]
insertar("servicio", "id_servicio, nombre, id_categoria, precio_unitario, activo", [
    (i, nombre, categoria, precio, 1) for i, (nombre, categoria, precio) in enumerate(servicios, 1)])

# Los IDs se asignan también a históricos todavía futuros: si una estadía no
# se inserta, queda un salto de PK, sin alterar los IDs de los otros escenarios.
siguiente_detalle = 1
siguiente_cupo = 1
siguiente_alojamiento = 1
calendario_habitaciones = defaultdict(list)
calendario_huespedes = defaultdict(list)
activos_usados = set()
recepcion = {1: 3, 2: 7, 3: 14, 4: 21}
caja = {1: 4, 2: 8, 3: 15, 4: 22}


def libre(agenda, clave, entrada, salida):
    return all(salida <= ini or entrada >= fin for ini, fin in agenda[clave])


def asignar_habitacion(sede, tipo, entrada, salida):
    for hid in por_tipo[sede, tipo]:
        if libre(calendario_habitaciones, hid, entrada, salida):
            calendario_habitaciones[hid].append((entrada, salida))
            return hid
    raise ValueError(f"Sin habitación para sede {sede}, tipo {tipo}, {entrada}")


def invitados(cantidad, rango=None, preferido=None, activo=False):
    opciones = list(range(1, 121))
    random.shuffle(opciones)
    if preferido is not None:
        opciones.remove(preferido)
        opciones.insert(0, preferido)
    resultado = []
    for persona in opciones:
        if activo and persona in activos_usados:
            continue
        if rango and not libre(calendario_huespedes, persona, *rango):
            continue
        resultado.append(persona)
        if activo:
            activos_usados.add(persona)
        if rango:
            calendario_huespedes[persona].append(rango)
        if len(resultado) == cantidad:
            return resultado
    raise ValueError("No hay suficientes huéspedes sin solapamiento")


def generar_reserva(rid, sede, cliente, entrada, salida, clase, detalles, canal,
                    preferido=None, huecos=False, estado_calendario=None):
    """Cada detalle es (tipo, cantidad, ocupantes por habitación, habitaciones).

    Las habitaciones e invitados del calendario se programan sin solapamientos.
    Los bloques operativos usan habitaciones distintas, huéspedes únicos y fechas
    separadas del calendario por seis días, incluso al ejecutar en otra fecha.
    """
    global siguiente_detalle, siguiente_cupo, siguiente_alojamiento
    es_calendario = clase == "calendario"
    es_activo = clase == "activo"
    es_reciente = clase == "reciente"
    cin, cout = literal(entrada), literal(salida)
    escribir(f"\n-- Reserva {rid}: {clase}, {ciudades[sede-1]}, cliente {cliente}.")
    escribir(f"SET @auditoria_id_empleado = {recepcion[sede]};")
    escribir(f"SET @entrada = {cin};\nSET @salida = {cout};")
    if es_calendario:
        # Nunca inventar una ocupación futura finalizada. El margen evita cruces
        # físicos/personales con las estadías operativas relativas a hoy.
        if estado_calendario == "CANCELADA":
            estado = "'CANCELADA'"
        elif estado_calendario == "NO_SHOW":
            estado = "IF(@entrada < CURDATE(), 'NO_SHOW', 'CONFIRMADA')"
        else:
            estado = ("CASE WHEN @salida < DATE_SUB(CURDATE(), INTERVAL 6 DAY) THEN 'FINALIZADA' "
                      "WHEN @entrada < CURDATE() THEN 'NO_SHOW' "
                      f"ELSE '{'PENDIENTE' if rid % 4 == 0 else 'CONFIRMADA'}' END")
    else:
        estado = "'FINALIZADA'" if es_reciente else (
            "'CONFIRMADA'" if es_activo or rid <= 16 or rid % 5 not in (0, 1) else "'PENDIENTE'")
    escribir(f"SET @estado_reserva = {estado};")
    escribir("SET @plan = " + (
        "IF(YEAR(@entrada) = 2026, 3, 5);" if cliente >= 71 else "fn_plan_vigente(1, @entrada);"))
    observacion = ("Cambio de itinerario; cancelación solicitada por el cliente" if estado_calendario == "CANCELADA" else
                   "No se presentó; hospedaje prepagado no reembolsable" if estado_calendario == "NO_SHOW" else
                   "Reserva corporativa con convenio" if cliente >= 71 else "Turismo y viajes de trabajo")
    if rid == 3:
        observacion = "Salida individual: un acompañante ya salió; permanecen dos personas"
    if es_calendario:
        observacion += "; si la fecha es reciente y no hubo check-in, queda NO_SHOW"
    escribir(f"""INSERT INTO reserva (id_reserva, id_cliente, id_hotel, estado, id_empleado,
    id_cliente_contacto, canal, fecha_reserva, fecha_checkin, fecha_checkout,
    fecha_limite_pago, pagado, fecha_pago, monto_total, observaciones)
VALUES ({rid}, {cliente}, {sede}, @estado_reserva, {recepcion[sede]}, {cliente-70 if cliente >= 71 else 'NULL'},
    {literal(canal)}, LEAST(NOW(), TIMESTAMP(DATE_SUB(@entrada, INTERVAL 18 DAY), '09:00:00')), @entrada, @salida,
    IF(@estado_reserva = 'PENDIENTE', GREATEST(CURDATE(), DATE_SUB(@entrada, INTERVAL 2 DAY)),
       DATE_SUB(@entrada, INTERVAL 3 DAY)),
    IF(@estado_reserva IN ('CONFIRMADA', 'FINALIZADA', 'NO_SHOW'), 1, 0),
    IF(@estado_reserva IN ('CONFIRMADA', 'FINALIZADA', 'NO_SHOW'),
       LEAST(NOW(), TIMESTAMP(DATE_SUB(@entrada, INTERVAL 5 DAY), '12:00:00')), NULL), 0, {literal(observacion)});""")
    for tipo, cantidad, ocupantes, habitaciones_fijas in detalles:
        did = siguiente_detalle
        siguiente_detalle += 1
        escribir(f"""INSERT INTO reserva_detalle (id_detalle_reserva, id_reserva, id_tipo_habitacion,
    id_plan, cantidad_habitaciones, precio_unitario, subtotal)
VALUES ({did}, {rid}, {tipo}, @plan, {cantidad}, fn_precio_vigente({tipo}, @plan, @entrada),
    {cantidad} * fn_precio_vigente({tipo}, @plan, @entrada) * DATEDIFF(@salida, @entrada));""")
        assert ocupantes <= capacidad[tipo]
        for numero in range(cantidad):
            rango = (entrada, salida) if es_calendario else None
            personas = invitados(ocupantes, rango, preferido if numero == 0 else None,
                                  es_activo or es_reciente)
            # Recientes: personas distintas de todos los activos, y del resto
            # de recientes (las cuatro sedes comparten las mismas fechas).
            cupos = []
            for pos, persona in enumerate(personas):
                cupo = siguiente_cupo
                siguiente_cupo += 1
                cupos.append(cupo)
                preasignado = None if huecos and pos == ocupantes-1 else persona
                if rid == 2 and numero == 1:
                    preasignado = next(p for p in range(110, 121) if p != persona)
                insertar("detalle_huesped_reserva", "id_detalle_huesped, id_detalle_reserva, id_huesped, es_titular",
                         [(cupo, did, preasignado, int(pos == 0))])
            if clase == "futuro":
                continue
            aid = siguiente_alojamiento
            siguiente_alojamiento += 1
            hid = asignar_habitacion(sede, tipo, entrada, salida) if es_calendario else habitaciones_fijas[numero]
            condicion = f"EXISTS (SELECT 1 FROM reserva WHERE id_reserva = {rid} AND estado = 'FINALIZADA')" if es_calendario else "TRUE"
            fecha_in = "TIMESTAMP(@entrada, '14:00:00')" if not es_activo else "LEAST(TIMESTAMP(@entrada, '14:00:00'), NOW())"
            fecha_out = "NULL" if es_activo else "TIMESTAMP(@salida, '10:00:00')"
            escribir(f"""INSERT INTO alojamiento (id_alojamiento, id_reserva, id_detalle_reserva, id_habitacion,
    estado, id_empleado_checkin, id_empleado_checkout, fecha_checkin_real, fecha_checkout_real)
SELECT {aid}, {rid}, {did}, {hid}, '{'ACTIVO' if es_activo else 'FINALIZADO'}',
    {recepcion[sede]}, {'NULL' if es_activo else recepcion[sede]}, {fecha_in}, {fecha_out}
WHERE {condicion};""")
            for pos, (persona, cupo) in enumerate(zip(personas, cupos)):
                salida_individual = ("TIMESTAMP(DATE_SUB(CURDATE(), INTERVAL 1 DAY), '09:00:00')"
                                     if rid == 3 and pos == 2 else fecha_out)
                escribir(f"""INSERT INTO huesped_alojamiento (id_alojamiento, id_huesped, id_detalle_huesped,
    es_titular, fecha_registro, fecha_salida_real)
SELECT {aid}, {persona}, {cupo}, {int(pos == 0)}, {fecha_in}, {salida_individual}
WHERE EXISTS (SELECT 1 FROM alojamiento WHERE id_alojamiento = {aid});""")
            generar_cargos(aid, rid, sede, es_activo)


def generar_cargos(aid, rid, sede, es_activo):
    """Solo extras: hospedaje ya pagado en reserva. Totales/saldos por triggers."""
    sin_cuenta = (es_activo and aid >= 4) or rid >= 321
    # Distribución reproducible por minutos dentro del intervalo real. El módulo
    # admite incluso un check-in de hoy, sin inventar consumos futuros.
    fecha_consumo = ("TIMESTAMPADD(MINUTE, MOD(a.id_alojamiento * 137 + s.id_servicio * 59, "
                     "GREATEST(1, TIMESTAMPDIFF(MINUTE, a.fecha_checkin_real, "
                     "COALESCE(a.fecha_checkout_real, NOW())))), a.fecha_checkin_real)")
    for servicio in random.sample(range(1, 16), random.randint(2, 5)):
        cantidad = random.randint(1, 3)
        escribir(f"""INSERT INTO consumo_servicio (id_alojamiento, id_servicio, cantidad, precio_unitario, subtotal, fecha_consumo)
SELECT a.id_alojamiento, s.id_servicio, {cantidad}, s.precio_unitario, {cantidad} * s.precio_unitario, {fecha_consumo}
FROM alojamiento a CROSS JOIN servicio s WHERE a.id_alojamiento = {aid} AND s.id_servicio = {servicio};""")
    if aid % 6 == 0 or aid == 1:
        estado_danio = "PENDIENTE" if aid == 1 else ["COBRADO", "DISPENSADO", "PENDIENTE"][(aid // 6) % 3]
        if sin_cuenta and estado_danio == "COBRADO":
            estado_danio = "PENDIENTE"
        descripcion = ["Reposición de control remoto", "Limpieza especial de alfombra",
                       "Rotura de vaso del minibar", "Daño en pantalla de lámpara"][(aid // 6) % 4]
        costo = [65, 95, 25, 130][(aid // 6) % 4]
        fecha_danio = "NOW()" if es_activo else "TIMESTAMP(@salida, '10:15:00')"
        escribir(f"""INSERT INTO danio (id_alojamiento, descripcion, costo, fecha_reporte, estado)
SELECT id_alojamiento, {literal(descripcion)}, {costo},
    {fecha_danio}, '{estado_danio}'
FROM alojamiento WHERE id_alojamiento = {aid};""")
    if sin_cuenta:
        escribir("-- Sin facturar: permite continuar consumos/salidas o generar cuenta desde Caja.")
        return
    escribir("-- Cuenta preliminar si sigue ACTIVO; daños pendientes sujetos a revisión, aún sin facturar.")
    escribir(f"SET @auditoria_id_empleado = {caja[sede]};")
    fecha_cuenta = "NOW()" if es_activo else "TIMESTAMP(@salida, '11:00:00')"
    escribir(f"""INSERT INTO cuenta_cobrar (id_cuenta, id_alojamiento, fecha_generacion, subtotal, impuestos, total, saldo, estado)
SELECT {aid}, id_alojamiento, {fecha_cuenta}, 0, 0, 0, 0, 'PENDIENTE'
FROM alojamiento WHERE id_alojamiento = {aid};
INSERT INTO cuenta_cobrar_detalle (id_cuenta, concepto, cantidad, precio_unitario, subtotal)
SELECT {aid}, s.nombre, cs.cantidad, cs.precio_unitario, cs.subtotal
FROM consumo_servicio cs JOIN servicio s ON s.id_servicio = cs.id_servicio
WHERE cs.id_alojamiento = {aid};
INSERT INTO cuenta_cobrar_detalle (id_cuenta, concepto, cantidad, precio_unitario, subtotal)
SELECT {aid}, CONCAT('Cargo por daño — ', descripcion), 1, costo, costo
FROM danio WHERE id_alojamiento = {aid} AND estado = 'COBRADO';""")
    # Los tres primeros son referencias explícitas del guion; los demás varían.
    modo = {1: "parcial", 2: "total", 3: "pendiente"}.get(aid,
               "pendiente" if aid % 5 == 0 else "parcial" if aid % 5 == 1 else "total")
    metodos = ["EFECTIVO", "TARJETA", "TRANSFERENCIA", "YAPE_PLIN"]
    if modo != "pendiente":
        escribir(f"SET @auditoria_id_empleado = {caja[sede]};")
        escribir(f"""SET @total_cuenta = (SELECT total FROM cuenta_cobrar WHERE id_cuenta = {aid});
INSERT INTO pago_cuenta_cobrar (id_cuenta, monto, metodo_pago, fecha_pago, id_empleado)
SELECT {aid}, ROUND(@total_cuenta * 0.4, 2), '{metodos[(aid-1) % 4]}',
    {'NOW()' if es_activo else "TIMESTAMP(@salida, '11:10:00')"}, {caja[sede]}
WHERE @total_cuenta IS NOT NULL;""")
        if modo == "total":
            escribir(f"""SET @saldo_cuenta = (SELECT saldo FROM cuenta_cobrar WHERE id_cuenta = {aid});
INSERT INTO pago_cuenta_cobrar (id_cuenta, monto, metodo_pago, fecha_pago, id_empleado)
SELECT {aid}, @saldo_cuenta, '{metodos[aid % 4]}',
    {'NOW()' if es_activo else "TIMESTAMP(@salida, '11:20:00')"}, {caja[sede]}
WHERE @saldo_cuenta IS NOT NULL;""")
    escribir(f"SET @auditoria_id_empleado = {recepcion[sede]};")


seccion("4. ESTADÍAS ACTIVAS (RESERVAS 1–12), FECHAS RELATIVAS A HOY")
for rid in range(1, 13):
    sede = (rid-1) // 3 + 1
    base = (sede-1) * 15
    if rid == 1:
        cliente, detalles, favorito = 1, [(2, 1, 1, [6])], 1
    elif rid == 2:
        cliente, detalles, favorito = 71, [(1, 2, 1, [1, 2])], 71
    elif rid == 3:
        cliente, detalles, favorito = 3, [(5, 1, 3, [15])], 3
    else:
        tipo, ocupantes, local = [(2, 2, 6), (3, 2, 9), (5, 3, 14)][(rid-4) % 3]
        cliente, detalles, favorito = rid, [(tipo, 1, ocupantes, [base+local])], rid
    dias = 0 if rid == 12 else 3 if rid in (1, 3) else 2
    noches_futuras = 0 if rid in (5, 8) else 1 + rid % 3
    generar_reserva(rid, sede, cliente, SQL(f"DATE_SUB(CURDATE(), INTERVAL {dias} DAY)"),
                    SQL(f"DATE_ADD(CURDATE(), INTERVAL {noches_futuras} DAY)"),
                    "activo", detalles, ["DIRECTO", "WEB", "TELEFONO", "AGENCIA", "OTA"][(rid-1) % 5], favorito)

seccion("5. PRÓXIMAS LLEGADAS (RESERVAS 13–32), ALGUNOS CUPOS SIN IDENTIFICAR")
for i, rid in enumerate(range(13, 33)):
    sede = i % 4 + 1
    tipo = [4, 1, 2, 3, 5][i // 4]
    cliente = 71 + i % 12 if i % 3 == 0 else 15 + i
    dias = 1 + (i // 4) * 4
    generar_reserva(rid, sede, cliente, SQL(f"DATE_ADD(CURDATE(), INTERVAL {dias} DAY)"),
                    SQL(f"DATE_ADD(CURDATE(), INTERVAL {dias+2} DAY)"), "futuro",
                    [(tipo, 1, min(2, capacidad[tipo]), [])],
                    ["DIRECTO", "WEB", "TELEFONO", "AGENCIA", "OTA"][i % 5], huecos=i % 3 == 0)

seccion("6. CALENDARIO 2026 (RESERVAS 33–320), SEIS POR SEDE Y MES")
escribir("-- Tras la fecha de carga solo hay preventa: ingresos proyectados, no ocupación futura ficticia.")
rid = 33
for mes in range(1, 13):
    for sede in range(1, 5):
        for turno, dia in enumerate([2, 6, 10, 14, 18, 23]):
            entrada = date(2026, mes, dia)
            salida = entrada + timedelta(days=1 if turno == 0 else random.randint(1, 4))
            indice = rid - 33
            cliente = (indice % 82 + 1) if indice < 82 else random.choices(
                [1, 2, 71, 72, 73] + list(range(3, 83)), weights=[16, 8, 25, 14, 9]+[1]*80)[0]
            tipo = (turno + sede + mes) % 5 + 1
            cantidad = 2 if cliente >= 71 and tipo in (1, 2) else 1
            ocupantes = min(capacidad[tipo], 1 + int(indice % 3 != 0))
            detalles = [(tipo, cantidad, ocupantes, [])]
            if indice % 7 == 0:
                extra = tipo % 5 + 1
                detalles.append((extra, 1, min(2, capacidad[extra]), []))
            estado = "CANCELADA" if turno == 4 and mes % 2 == 0 else (
                "NO_SHOW" if turno == 5 and mes % 3 == 0 else None)
            # Primer turno de cada mes/sede siempre produce ingreso e historial
            # una vez pasado; asegura las 48 combinaciones hotel/mes de ingresos.
            generar_reserva(rid, sede, cliente, entrada, salida, "calendario", detalles,
                            ["DIRECTO", "WEB", "TELEFONO", "AGENCIA", "OTA"][indice % 5],
                            preferido=1 if sede == 1 and turno == 0 else None,
                            huecos=estado is not None and cliente >= 71, estado_calendario=estado)
            rid += 1

seccion("7. SALIDAS RECIENTES (321–324) Y ESTADOS OPERATIVOS DE HABITACIÓN")
for sede in range(1, 5):
    generar_reserva(320+sede, sede, 45+sede, SQL("DATE_SUB(CURDATE(), INTERVAL 5 DAY)"),
                    SQL("DATE_SUB(CURDATE(), INTERVAL 1 DAY)"), "reciente",
                    [(3, 1, 2, [(sede-1)*15+11])], "DIRECTO")
    # La habitación 303 acaba de quedar libre; la suite 402 está bloqueada
    # para una de las llegadas del día siguiente (reservas 13–16, tipo Suite).
    escribir(f"CALL sp_cambiar_estado_habitacion({(sede-1)*15+11}, 'LIMPIEZA');")
    escribir(f"CALL sp_cambiar_estado_habitacion({(sede-1)*15+13}, 'RESERVADA');")

seccion("8. AUDITORÍA: CORRECCIONES Y BAJAS REALES, SIN RESIDUOS")
escribir("""SET @auditoria_id_empleado = 3;
UPDATE reserva SET observaciones = CONCAT(observaciones, '; solicita almohada adicional') WHERE id_reserva = 1;
UPDATE reserva SET observaciones = CONCAT(observaciones, '; cambio de titular autorizado por la empresa') WHERE id_reserva = 2;
SET @auditoria_id_empleado = 2;
UPDATE reserva SET observaciones = CONCAT(observaciones, '; convenio revisado por gerencia') WHERE id_reserva = 2;
-- Una reserva duplicada se registra y se elimina realmente por cada sede.
-- Los IDs temporales 9001–9004 se borran; las 324 reservas de negocio quedan.
""")
for sede in range(1, 5):
    escribir(f"""SET @auditoria_id_empleado = {recepcion[sede]};
INSERT INTO reserva (id_reserva, id_cliente, id_hotel, estado, id_empleado, canal,
    fecha_checkin, fecha_checkout, fecha_limite_pago, observaciones)
VALUES ({9000+sede}, {sede}, {sede}, 'PENDIENTE', {recepcion[sede]}, 'TELEFONO',
    DATE_ADD(CURDATE(), INTERVAL 25 DAY), DATE_ADD(CURDATE(), INTERVAL 27 DAY),
    DATE_ADD(CURDATE(), INTERVAL 23 DAY), 'Registro duplicado de demostración; se elimina tras revisión');
DELETE FROM reserva WHERE id_reserva = {9000+sede};""")
escribir("""SET @auditoria_id_empleado = NULL;
UPDATE reserva SET observaciones = CONCAT(observaciones, '; recordatorio automático de llegada')
WHERE id_reserva = 13;
SET @auditoria_id_empleado = @auditoria_empleado_previo_carga;
COMMIT;

-- Conteos verificables tras la carga. Los históricos dependen de CURDATE().
SELECT 'reserva' AS tabla, COUNT(*) AS filas FROM reserva
UNION ALL SELECT 'alojamiento', COUNT(*) FROM alojamiento
UNION ALL SELECT 'huesped_alojamiento', COUNT(*) FROM huesped_alojamiento
UNION ALL SELECT 'consumo_servicio', COUNT(*) FROM consumo_servicio
UNION ALL SELECT 'cuenta_cobrar', COUNT(*) FROM cuenta_cobrar
UNION ALL SELECT 'pago_cuenta_cobrar', COUNT(*) FROM pago_cuenta_cobrar
UNION ALL SELECT 'auditoria', COUNT(*) FROM auditoria;
""")
SALIDA.write_text("\n".join(lineas).rstrip() + "\n", encoding="utf-8", newline="\n")
print(f"Generado {SALIDA.name}: {len(lineas)} bloques, 324 reservas, semilla {SEMILLA}")
