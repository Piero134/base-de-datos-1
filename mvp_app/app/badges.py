"""Etiquetas y ayudas de presentación; no realizan consultas de negocio."""

LABELS = {
    "estado_reserva": {
        "PENDIENTE": "Pendiente", "CONFIRMADA": "Confirmada",
        "CANCELADA": "Cancelada", "NO_SHOW": "No-show", "FINALIZADA": "Finalizada",
    },
    "estado_habitacion": {
        "DISPONIBLE": "Disponible", "RESERVADA": "Reservada",
        "OCUPADA": "Ocupada", "LIMPIEZA": "En limpieza",
    },
    "estado_alojamiento": {
        "ACTIVO": "Activo", "FINALIZADO": "Finalizado", "CANCELADO": "Cancelado",
    },
    "estado_cuenta": {"PENDIENTE": "Pendiente", "PAGADA": "Pagada"},
    "estado_danio": {"PENDIENTE": "Pendiente", "COBRADO": "Cobrado", "DISPENSADO": "Dispensado"},
    "rol": {
        "RECEPCION": "Recepcionista", "CAJA": "Cajero",
        "GERENCIA": "Gerente", "ADMINISTRADOR": "Administrador",
    },
    "canal": {
        "DIRECTO": "Directo", "WEB": "Web", "TELEFONO": "Teléfono",
        "AGENCIA": "Agencia", "OTA": "Agencia en línea",
    },
    "metodo_pago": {
        "EFECTIVO": "Efectivo", "TARJETA": "Tarjeta",
        "TRANSFERENCIA": "Transferencia", "YAPE_PLIN": "Yape/Plin",
    },
    "tipo_persona": {"NATURAL": "Persona natural", "JURIDICA": "Persona jurídica"},
    "operacion": {"UPDATE": "Edición", "DELETE": "Eliminación"},
}

# Conserva el resultado de las llamadas existentes sin entidad.
ESTADO_BADGE = {
    "DISPONIBLE": "badge-good", "RESERVADA": "badge-warning",
    "OCUPADA": "badge-danger", "LIMPIEZA": "badge-warning",
    "PENDIENTE": "badge-warning", "CONFIRMADA": "badge-info",
    "CANCELADA": "badge-danger", "NO_SHOW": "badge-danger",
    "FINALIZADA": "badge-good", "ACTIVO": "badge-info",
    "FINALIZADO": "badge-good", "CANCELADO": "badge-danger",
    "COBRADO": "badge-good", "DISPENSADO": "badge-neutral", "PAGADA": "badge-good",
}

BADGES_ENTIDAD = {
    "reserva": {
        "PENDIENTE": "badge-warning", "CONFIRMADA": "badge-info",
        "FINALIZADA": "badge-good", "CANCELADA": "badge-danger", "NO_SHOW": "badge-purple",
    },
    "habitacion": {
        "DISPONIBLE": "badge-good", "RESERVADA": "badge-info",
        "OCUPADA": "badge-danger", "LIMPIEZA": "badge-warning",
    },
    "alojamiento": {
        "ACTIVO": "badge-info", "FINALIZADO": "badge-good", "CANCELADO": "badge-neutral",
    },
    "cuenta": {"PENDIENTE": "badge-warning", "PAGADA": "badge-good"},
    "danio": {"PENDIENTE": "badge-warning", "COBRADO": "badge-good", "DISPENSADO": "badge-neutral"},
}


def label(valor, dominio):
    """Traduce un código a una etiqueta legible, con alternativa para catálogos."""
    if valor is None:
        return "—"
    texto = str(valor)
    return LABELS.get(dominio, {}).get(texto, texto.replace("_", " ").title())


def badge_class(estado, entidad=None):
    """Devuelve la clase semántica del estado, atendiendo a su entidad."""
    if entidad:
        nombre = str(entidad).lower().removeprefix("estado_")
        return BADGES_ENTIDAD.get(nombre, {}).get(estado, "badge-neutral")
    return ESTADO_BADGE.get(estado, "badge-neutral")


def actor_rol(rol):
    """Nombre del actor RUP que corresponde al rol de la sesión."""
    return label(rol, "rol")


def pasos_reserva(reserva):
    """Avance que puede acreditarse únicamente con el estado y el pago.

    Una reserva registrada acredita el primer paso. La finalización acredita
    también huéspedes, check-in y estadía; no permite inferir el cobro final.
    Las reservas canceladas o no-show no acreditan pasos que no ocurrieron.
    """
    if not reserva:
        return []
    estado = reserva.get("estado") if isinstance(reserva, dict) else getattr(reserva, "estado", None)
    pagado = reserva.get("pagado") if isinstance(reserva, dict) else getattr(reserva, "pagado", False)
    completados = ["reserva"]
    if pagado:
        completados.append("pago")
    if estado == "FINALIZADA":
        completados.extend(["huespedes", "checkin", "estadia"])
    return completados
