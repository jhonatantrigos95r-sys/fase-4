"""
Módulo de gestión de reservas del Sistema Integral - Software FJ.

Define la clase Reserva, que integra un cliente con un servicio y gestiona
el ciclo de vida completo: pendiente -> confirmada -> procesada / cancelada.
Cada transición de estado incluye manejo robusto de excepciones con bloques
try/except, try/except/else y try/except/finally, y todas las operaciones
quedan registradas en el archivo de logs.
"""

import uuid
from datetime import datetime
from enum import Enum

from utils.excepciones import (
    ErrorReservaInvalida,
    ErrorReservaNoEncontrada,
    ErrorCancelacionNoPermitida,
    ErrorServicioNoDisponible,
    ErrorCalculoCosto,
    ErrorParametroFaltante,
)
from utils.logger import Logger


# ---------------------------------------------------------------------------
# Enumeración de estados de la reserva
# ---------------------------------------------------------------------------

class EstadoReserva(Enum):
    """
    Enumeración que representa los estados posibles de una reserva
    a lo largo de su ciclo de vida dentro del sistema.

        PENDIENTE  : La reserva fue creada pero aún no ha sido confirmada.
        CONFIRMADA : La reserva fue aprobada y está en espera de ser procesada.
        PROCESADA  : La reserva fue ejecutada satisfactoriamente.
        CANCELADA  : La reserva fue cancelada antes o durante su confirmación.
    """
    PENDIENTE  = "Pendiente"
    CONFIRMADA = "Confirmada"
    PROCESADA  = "Procesada"
    CANCELADA  = "Cancelada"


# ---------------------------------------------------------------------------
# Clase Reserva
# ---------------------------------------------------------------------------

class Reserva:
    """
    Representa una reserva realizada por un cliente para un servicio específico
    de Software FJ.

    Gestiona el ciclo de vida completo de la reserva mediante transiciones de
    estado controladas. Cada operación de modificación de estado está protegida
    por bloques try/except que capturan y registran los errores sin detener la
    aplicación, garantizando la robustez y estabilidad del sistema.

    Atributos privados:
        __id_reserva   (str)          : Identificador único de la reserva.
        __cliente                      : Instancia del cliente que realiza la reserva.
        __servicio                     : Instancia del servicio reservado.
        __duracion_horas (float)       : Duración solicitada en horas o días.
        __estado       (EstadoReserva) : Estado actual de la reserva.
        __costo_total  (float)         : Costo calculado al confirmar la reserva.
        __fecha_reserva (datetime)     : Fecha y hora en que se creó la reserva.
        __fecha_confirmacion (datetime): Fecha y hora de confirmación (si aplica).
        __notas        (str)           : Notas o comentarios opcionales.
    """

    def __init__(self, cliente, servicio, duracion_horas: float, notas: str = ""):
        """
        Crea una nueva reserva en estado PENDIENTE.

        Parámetros:
            cliente        : Instancia de Cliente que realiza la reserva.
            servicio       : Instancia de un servicio concreto (ReservaSala,
                             AlquilerEquipo o AsesoriaProfesional).
            duracion_horas (float): Duración solicitada en horas o días.
            notas          (str)  : Observaciones opcionales para la reserva.

        Lanza:
            ErrorParametroFaltante: Si cliente o servicio son None.
            ErrorReservaInvalida  : Si la duración es negativa o cero.
        """
        if cliente is None:
            raise ErrorParametroFaltante("cliente")
        if servicio is None:
            raise ErrorParametroFaltante("servicio")
        if duracion_horas <= 0:
            raise ErrorReservaInvalida(
                "La duración de la reserva debe ser mayor a cero."
            )

        self.__id_reserva: str = str(uuid.uuid4())[:8].upper()
        self.__cliente = cliente
        self.__servicio = servicio
        self.__duracion_horas: float = duracion_horas
        self.__estado: EstadoReserva = EstadoReserva.PENDIENTE
        self.__costo_total: float = 0.0
        self.__fecha_reserva: datetime = datetime.now()
        self.__fecha_confirmacion: datetime = None
        self.__notas: str = notas

        Logger.info(
            f"Reserva creada: ID={self.__id_reserva} | "
            f"Cliente={cliente.identificacion} | "
            f"Servicio={servicio.id_servicio} | "
            f"Duracion={duracion_horas}h"
        )

    # ------------------------------------------------------------------
    # Properties de acceso
    # ------------------------------------------------------------------

    @property
    def id_reserva(self) -> str:
        """Retorna el identificador único de la reserva."""
        return self.__id_reserva

    @property
    def estado(self) -> EstadoReserva:
        """Retorna el estado actual de la reserva."""
        return self.__estado

    @property
    def costo_total(self) -> float:
        """Retorna el costo total calculado de la reserva."""
        return self.__costo_total

    @property
    def cliente(self):
        """Retorna el cliente asociado a la reserva."""
        return self.__cliente

    @property
    def servicio(self):
        """Retorna el servicio asociado a la reserva."""
        return self.__servicio

    # ------------------------------------------------------------------
    # Método de confirmación con try/except/else
    # ------------------------------------------------------------------

    def confirmar(self, impuesto: float = 0.0, descuento: float = 0.0, **kwargs) -> bool:
        """
        Confirma la reserva calculando el costo total y transicionando
        su estado de PENDIENTE a CONFIRMADA.

        Implementa el patrón try/except/else:
            - try    : Verifica disponibilidad y calcula el costo.
            - except : Captura errores de disponibilidad o cálculo y los registra.
            - else   : Si no hubo excepciones, actualiza el estado y registra el éxito.

        Parámetros:
            impuesto  (float): Porcentaje de impuesto (0 a 1).
            descuento (float): Porcentaje de descuento (0 a 1).
            **kwargs         : Parámetros adicionales pasados al cálculo de costo.

        Retorna:
            bool: True si la confirmación fue exitosa, False en caso contrario.
        """
        if self.__estado != EstadoReserva.PENDIENTE:
            mensaje = (
                f"Solo las reservas en estado PENDIENTE pueden confirmarse. "
                f"Estado actual: {self.__estado.value}."
            )
            Logger.warning(f"Intento de confirmar reserva inválida [{self.__id_reserva}]: {mensaje}")
            raise ErrorReservaInvalida(mensaje)

        try:
            # Verificar que el servicio esté disponible antes de calcular
            self.__servicio.verificar_disponibilidad()

            # Calcular el costo total incluyendo modificadores y parámetros específicos
            costo = self.__servicio.calcular_costo(
                self.__duracion_horas,
                impuesto=impuesto,
                descuento=descuento,
                **kwargs,
            )

        except ErrorServicioNoDisponible as exc:
            Logger.error(
                f"Confirmacion fallida [{self.__id_reserva}]: servicio no disponible.",
                exc,
            )
            raise

        except ErrorCalculoCosto as exc:
            Logger.error(
                f"Confirmacion fallida [{self.__id_reserva}]: error en calculo de costo.",
                exc,
            )
            raise

        except Exception as exc:
            # Captura de cualquier error inesperado para garantizar trazabilidad
            Logger.error(
                f"Confirmacion fallida [{self.__id_reserva}]: error inesperado.",
                exc,
            )
            raise ErrorReservaInvalida(
                f"Error inesperado al confirmar la reserva: {exc}"
            ) from exc

        else:
            # El bloque else solo se ejecuta si el try no lanzó ninguna excepción
            self.__costo_total = costo
            self.__estado = EstadoReserva.CONFIRMADA
            self.__fecha_confirmacion = datetime.now()
            Logger.info(
                f"Reserva confirmada: ID={self.__id_reserva} | "
                f"Costo=${self.__costo_total:,.2f}"
            )
            return True

    # ------------------------------------------------------------------
    # Método de cancelación con try/except/finally
    # ------------------------------------------------------------------

    def cancelar(self, motivo: str = "No especificado") -> bool:
        """
        Cancela la reserva si su estado lo permite (PENDIENTE o CONFIRMADA).

        Implementa el patrón try/except/finally:
            - try     : Valida el estado y ejecuta la cancelación.
            - except  : Captura y registra el error si la cancelación no es posible.
            - finally : Registra siempre el intento de cancelación, haya o no error.

        Parámetros:
            motivo (str): Razón de la cancelación para el registro en logs.

        Retorna:
            bool: True si la cancelación fue exitosa, False en caso contrario.

        Lanza:
            ErrorCancelacionNoPermitida: Si el estado no admite cancelación.
        """
        intento_registrado = False
        try:
            estados_cancelables = {EstadoReserva.PENDIENTE, EstadoReserva.CONFIRMADA}
            if self.__estado not in estados_cancelables:
                raise ErrorCancelacionNoPermitida(self.__id_reserva, self.__estado.value)

            self.__estado = EstadoReserva.CANCELADA
            intento_registrado = True

        except ErrorCancelacionNoPermitida as exc:
            Logger.error(
                f"Cancelacion no permitida [{self.__id_reserva}].",
                exc,
            )
            raise

        except Exception as exc:
            Logger.error(
                f"Error inesperado al cancelar reserva [{self.__id_reserva}].",
                exc,
            )
            raise

        finally:
            # Este bloque se ejecuta siempre, con o sin excepción
            if intento_registrado:
                Logger.info(
                    f"Reserva cancelada: ID={self.__id_reserva} | Motivo={motivo}"
                )
            else:
                Logger.warning(
                    f"Intento de cancelacion fallido para reserva [{self.__id_reserva}]."
                )

        return True

    # ------------------------------------------------------------------
    # Método de procesamiento con try/except/finally
    # ------------------------------------------------------------------

    def procesar(self) -> bool:
        """
        Procesa la reserva confirmada, transicionando su estado a PROCESADA.

        Solo las reservas en estado CONFIRMADA pueden procesarse. El método
        usa try/except/finally para garantizar que el intento quede siempre
        registrado en los logs, independientemente del resultado.

        Retorna:
            bool: True si el procesamiento fue exitoso.

        Lanza:
            ErrorReservaInvalida: Si la reserva no está en estado CONFIRMADA.
        """
        procesamiento_exitoso = False
        try:
            if self.__estado != EstadoReserva.CONFIRMADA:
                raise ErrorReservaInvalida(
                    f"Solo las reservas CONFIRMADAS pueden procesarse. "
                    f"Estado actual: {self.__estado.value}."
                )

            self.__estado = EstadoReserva.PROCESADA
            procesamiento_exitoso = True

        except ErrorReservaInvalida as exc:
            Logger.error(
                f"Procesamiento fallido [{self.__id_reserva}]: estado incorrecto.",
                exc,
            )
            raise

        finally:
            # El bloque finally garantiza el registro del intento en toda circunstancia
            if procesamiento_exitoso:
                Logger.info(
                    f"Reserva procesada exitosamente: ID={self.__id_reserva} | "
                    f"Cliente={self.__cliente.identificacion}"
                )
            else:
                Logger.warning(
                    f"Procesamiento no completado para reserva [{self.__id_reserva}]."
                )

        return True

    # ------------------------------------------------------------------
    # Representación
    # ------------------------------------------------------------------

    def describir(self) -> str:
        """
        Retorna una representación estructurada de la reserva con
        todos sus atributos relevantes.
        """
        fecha_conf = (
            self.__fecha_confirmacion.strftime("%Y-%m-%d %H:%M:%S")
            if self.__fecha_confirmacion
            else "N/A"
        )
        return (
            f"Reserva ["
            f"ID={self.__id_reserva} | "
            f"Cliente={self.__cliente.nombre} ({self.__cliente.identificacion}) | "
            f"Servicio={self.__servicio.nombre} | "
            f"Duracion={self.__duracion_horas}h | "
            f"Estado={self.__estado.value} | "
            f"Costo=${self.__costo_total:,.2f} | "
            f"Confirmacion={fecha_conf}]"
        )

    def __repr__(self) -> str:
        return self.describir()