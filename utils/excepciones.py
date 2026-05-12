"""
Módulo de excepciones personalizadas para el Sistema Integral de Gestión
de Clientes, Servicios y Reservas - Software FJ.

Este módulo centraliza todas las excepciones del dominio de negocio,
permitiendo un manejo diferenciado y semánticamente preciso de cada
tipo de error que puede ocurrir durante la operación del sistema.
"""


class ErrorSistemaFJ(Exception):
    """
    Excepción base del sistema Software FJ.

    Toda excepción de negocio hereda de esta clase, lo que permite
    capturar cualquier error propio del dominio con un único bloque
    except cuando sea necesario, sin interceptar errores inesperados
    del intérprete de Python.
    """

    def __init__(self, mensaje: str, codigo: str = "ERR_GENERAL"):
        """
        Inicializa la excepción con un mensaje descriptivo y un código
        de error que facilita la clasificación en el archivo de logs.

        Parámetros:
            mensaje (str): Descripción legible del error ocurrido.
            codigo  (str): Identificador corto del tipo de error.
        """
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje

    def __str__(self) -> str:
        return f"[{self.codigo}] {self.mensaje}"


# ---------------------------------------------------------------------------
# Excepciones relacionadas con la entidad Cliente
# ---------------------------------------------------------------------------

class ErrorClienteInvalido(ErrorSistemaFJ):
    """
    Se lanza cuando los datos proporcionados para crear o actualizar un
    cliente no cumplen las reglas de validación del sistema (nombre vacío,
    correo con formato incorrecto, identificación duplicada, etc.).
    """

    def __init__(self, mensaje: str):
        super().__init__(mensaje, codigo="ERR_CLIENTE_INVALIDO")


class ErrorClienteNoEncontrado(ErrorSistemaFJ):
    """
    Se lanza cuando se intenta operar sobre un cliente que no existe
    en el registro interno del sistema.
    """

    def __init__(self, identificacion: str):
        mensaje = (
            f"No se encontró ningún cliente con la identificación '{identificacion}'."
        )
        super().__init__(mensaje, codigo="ERR_CLIENTE_NO_ENCONTRADO")


# ---------------------------------------------------------------------------
# Excepciones relacionadas con la entidad Servicio
# ---------------------------------------------------------------------------

class ErrorServicioInvalido(ErrorSistemaFJ):
    """
    Se lanza cuando los parámetros requeridos para configurar un servicio
    son incorrectos, como capacidad negativa, tarifa cero o nombre vacío.
    """

    def __init__(self, mensaje: str):
        super().__init__(mensaje, codigo="ERR_SERVICIO_INVALIDO")


class ErrorServicioNoDisponible(ErrorSistemaFJ):
    """
    Se lanza cuando se intenta reservar un servicio que ha sido marcado
    como no disponible o que ha agotado su capacidad en el período solicitado.
    """

    def __init__(self, nombre_servicio: str):
        mensaje = (
            f"El servicio '{nombre_servicio}' no se encuentra disponible "
            "en este momento."
        )
        super().__init__(mensaje, codigo="ERR_SERVICIO_NO_DISPONIBLE")


class ErrorServicioNoEncontrado(ErrorSistemaFJ):
    """
    Se lanza cuando se hace referencia a un servicio cuyo identificador
    no existe en el catálogo del sistema.
    """

    def __init__(self, id_servicio: str):
        mensaje = (
            f"No se encontró ningún servicio con el identificador '{id_servicio}'."
        )
        super().__init__(mensaje, codigo="ERR_SERVICIO_NO_ENCONTRADO")


# ---------------------------------------------------------------------------
# Excepciones relacionadas con la entidad Reserva
# ---------------------------------------------------------------------------

class ErrorReservaInvalida(ErrorSistemaFJ):
    """
    Se lanza cuando los datos de una nueva reserva no son coherentes,
    por ejemplo duración negativa, fecha pasada o estado de transición
    no permitido.
    """

    def __init__(self, mensaje: str):
        super().__init__(mensaje, codigo="ERR_RESERVA_INVALIDA")


class ErrorReservaNoEncontrada(ErrorSistemaFJ):
    """
    Se lanza cuando se intenta confirmar, cancelar o consultar una reserva
    cuyo identificador no existe en el sistema.
    """

    def __init__(self, id_reserva: str):
        mensaje = (
            f"No se encontró ninguna reserva con el identificador '{id_reserva}'."
        )
        super().__init__(mensaje, codigo="ERR_RESERVA_NO_ENCONTRADA")


class ErrorCancelacionNoPermitida(ErrorSistemaFJ):
    """
    Se lanza cuando se intenta cancelar una reserva que ya fue procesada
    o que se encuentra en un estado que no admite cancelación.
    """

    def __init__(self, id_reserva: str, estado_actual: str):
        mensaje = (
            f"La reserva '{id_reserva}' no puede cancelarse porque su "
            f"estado actual es '{estado_actual}'."
        )
        super().__init__(mensaje, codigo="ERR_CANCELACION_NO_PERMITIDA")


# ---------------------------------------------------------------------------
# Excepciones relacionadas con cálculos y parámetros numéricos
# ---------------------------------------------------------------------------

class ErrorCalculoCosto(ErrorSistemaFJ):
    """
    Se lanza cuando se detecta una inconsistencia aritmética durante el
    cálculo del costo de un servicio, como impuestos negativos, descuentos
    mayores al 100 % o tarifas no definidas.
    """

    def __init__(self, mensaje: str):
        super().__init__(mensaje, codigo="ERR_CALCULO_COSTO")


class ErrorParametroFaltante(ErrorSistemaFJ):
    """
    Se lanza cuando una operación obligatoria recibe un parámetro None
    o vacío que impide su ejecución correcta.
    """

    def __init__(self, nombre_parametro: str):
        mensaje = (
            f"El parámetro '{nombre_parametro}' es obligatorio y no fue "
            "proporcionado."
        )
        super().__init__(mensaje, codigo="ERR_PARAMETRO_FALTANTE")