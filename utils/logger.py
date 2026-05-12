"""
Módulo de registro de eventos y errores - Software FJ.

Proporciona una clase Logger que escribe en un archivo de texto plano
cada operación relevante del sistema (informativa, advertencia o error),
con marca de tiempo y nivel de severidad. De esta forma se mantiene
trazabilidad completa de la actividad del sistema sin depender de
ningún motor de base de datos.
"""

import os
import traceback
from datetime import datetime


# Ruta del archivo de logs relativa al directorio del módulo
RUTA_LOG = os.path.join(os.path.dirname(__file__), "..", "sistema_fj.log")


class Logger:
    """
    Gestor de registro de eventos del Sistema Software FJ.

    Escribe entradas con formato estándar en el archivo 'sistema_fj.log'.
    Cada entrada incluye fecha y hora, nivel de severidad y el mensaje
    descriptivo del evento.

    Niveles soportados:
        INFO    - Operaciones exitosas o informativas.
        WARNING - Situaciones anómalas no críticas que no detienen la ejecución.
        ERROR   - Fallos capturados que comprometen una operación específica.
    """

    # Formato de la marca de tiempo utilizada en cada entrada del log
    FORMATO_TIMESTAMP = "%Y-%m-%d %H:%M:%S"

    @staticmethod
    def _escribir(nivel: str, mensaje: str, excepcion: Exception = None) -> None:
        """
        Método interno que construye y persiste una línea de log.

        Parámetros:
            nivel     (str)       : Severidad del evento (INFO / WARNING / ERROR).
            mensaje   (str)       : Descripción del evento a registrar.
            excepcion (Exception) : Excepción asociada al evento, opcional.
                                    Si se proporciona, se agrega el traceback completo.
        """
        timestamp = datetime.now().strftime(Logger.FORMATO_TIMESTAMP)
        linea = f"{timestamp} | {nivel:<7} | {mensaje}"

        # Si existe una excepción asociada, se adjunta el traceback para
        # facilitar el diagnóstico del problema en producción.
        if excepcion is not None:
            detalle = traceback.format_exc()
            linea += f"\n{' ' * 22}Detalle: {detalle.strip()}"

        linea += "\n"

        try:
            # Se abre el archivo en modo append para no sobreescribir entradas previas.
            with open(RUTA_LOG, "a", encoding="utf-8") as archivo:
                archivo.write(linea)
        except OSError as err_io:
            # Si el archivo de log no puede escribirse, se notifica en consola
            # sin interrumpir la ejecución del sistema principal.
            print(f"[LOGGER] Advertencia: no fue posible escribir en el log. {err_io}")

    @classmethod
    def info(cls, mensaje: str) -> None:
        """
        Registra un evento informativo que confirma la correcta ejecución
        de una operación del sistema.

        Parámetros:
            mensaje (str): Descripción de la operación realizada con éxito.
        """
        cls._escribir("INFO", mensaje)

    @classmethod
    def warning(cls, mensaje: str) -> None:
        """
        Registra una advertencia sobre una situación que no impide la
        ejecución pero que podría derivar en un error si no se atiende.

        Parámetros:
            mensaje (str): Descripción de la condición anómala detectada.
        """
        cls._escribir("WARNING", mensaje)

    @classmethod
    def error(cls, mensaje: str, excepcion: Exception = None) -> None:
        """
        Registra un error producido durante la ejecución de una operación,
        incluyendo el traceback de la excepción cuando se proporciona.

        Parámetros:
            mensaje   (str)       : Descripción del error ocurrido.
            excepcion (Exception) : Instancia de la excepción capturada.
        """
        cls._escribir("ERROR", mensaje, excepcion)

    @classmethod
    def separador(cls, titulo: str = "") -> None:
        """
        Inserta una línea separadora en el archivo de log para delimitar
        visualmente bloques de operaciones relacionadas.

        Parámetros:
            titulo (str): Etiqueta opcional que identifica el bloque.
        """
        linea_sep = f"{'=' * 60} {titulo}\n"
        try:
            with open(RUTA_LOG, "a", encoding="utf-8") as archivo:
                archivo.write(linea_sep)
        except OSError:
            pass