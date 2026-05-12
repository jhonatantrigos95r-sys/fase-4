"""
Módulo de modelos base del Sistema Integral de Gestión - Software FJ.

Define la clase abstracta EntidadSistema, que establece el contrato común
para todas las entidades del dominio, y la clase concreta Cliente, que
encapsula los datos personales del cliente aplicando validaciones estrictas
en cada operación de escritura sobre sus atributos.
"""

import re
import uuid
from abc import ABC, abstractmethod
from datetime import datetime

from utils.excepciones import (
    ErrorClienteInvalido,
    ErrorParametroFaltante,
)


# ---------------------------------------------------------------------------
# Clase abstracta base
# ---------------------------------------------------------------------------

class EntidadSistema(ABC):
    """
    Clase abstracta que representa cualquier entidad gestionada por
    el sistema Software FJ.

    Establece la interfaz mínima que deben implementar todas las entidades
    del dominio: un identificador único, una marca de tiempo de creación
    y la capacidad de describirse a sí mismas de forma legible.

    Atributos protegidos:
        _id          (str)      : Identificador único UUID generado al crear la entidad.
        _fecha_creacion (datetime): Marca de tiempo del momento de instanciación.
    """

    def __init__(self):
        """
        Inicializa los atributos comunes a todas las entidades del sistema.
        El identificador se genera de forma automática mediante UUID v4 para
        garantizar unicidad sin depender de una secuencia externa.
        """
        self._id: str = str(uuid.uuid4())[:8].upper()
        self._fecha_creacion: datetime = datetime.now()

    @property
    def id(self) -> str:
        """Retorna el identificador único de la entidad (solo lectura)."""
        return self._id

    @property
    def fecha_creacion(self) -> datetime:
        """Retorna la fecha y hora de creación de la entidad (solo lectura)."""
        return self._fecha_creacion

    @abstractmethod
    def describir(self) -> str:
        """
        Retorna una representación textual estructurada de la entidad,
        pensada para su visualización en consola o registro en logs.

        Debe ser implementada obligatoriamente por cada clase concreta.
        """
        raise NotImplementedError

    def __repr__(self) -> str:
        return self.describir()


# ---------------------------------------------------------------------------
# Clase concreta Cliente
# ---------------------------------------------------------------------------

class Cliente(EntidadSistema):
    """
    Representa a un cliente registrado en el sistema Software FJ.

    Aplica encapsulación estricta sobre todos sus atributos, validando cada
    valor en el momento de asignación mediante properties con setters que
    lanzan ErrorClienteInvalido cuando los datos no cumplen las reglas
    de negocio establecidas.

    Reglas de validación:
        - El nombre completo no puede estar vacío ni superar 100 caracteres.
        - La identificación debe ser alfanumérica y tener entre 5 y 15 caracteres.
        - El correo electrónico debe tener formato válido (usuario@dominio.ext).
        - El teléfono, si se proporciona, debe contener entre 7 y 15 dígitos.

    Atributos privados:
        __nombre        (str): Nombre completo del cliente.
        __identificacion(str): Número o código de identificación único.
        __correo        (str): Dirección de correo electrónico.
        __telefono      (str): Número de contacto telefónico (opcional).
        __activo       (bool): Indica si el cliente está habilitado en el sistema.
    """

    # Expresión regular para validación básica de correo electrónico
    _PATRON_CORREO = re.compile(r"^[\w\.\+\-]+@[\w\-]+\.[a-zA-Z]{2,}$")
    # Expresión regular para validación de teléfono (solo dígitos)
    _PATRON_TELEFONO = re.compile(r"^\d{7,15}$")

    def __init__(
        self,
        nombre: str,
        identificacion: str,
        correo: str,
        telefono: str = "",
    ):
        """
        Crea una nueva instancia de Cliente con las validaciones correspondientes.

        Parámetros:
            nombre         (str): Nombre completo del cliente.
            identificacion (str): Documento o código de identificación único.
            correo         (str): Dirección de correo electrónico válida.
            telefono       (str): Número de contacto (opcional).

        Lanza:
            ErrorParametroFaltante : Si nombre, identificacion o correo son vacíos.
            ErrorClienteInvalido   : Si algún valor no cumple las reglas de validación.
        """
        super().__init__()

        # Se utilizan los setters para aprovechar las validaciones centralizadas
        self.nombre = nombre
        self.identificacion = identificacion
        self.correo = correo
        self.telefono = telefono
        self.__activo: bool = True

    # ------------------------------------------------------------------
    # Property: nombre
    # ------------------------------------------------------------------

    @property
    def nombre(self) -> str:
        """Retorna el nombre completo del cliente."""
        return self.__nombre

    @nombre.setter
    def nombre(self, valor: str) -> None:
        """
        Asigna el nombre completo del cliente tras validarlo.

        Lanza:
            ErrorParametroFaltante: Si el valor es None o cadena vacía.
            ErrorClienteInvalido  : Si el nombre supera 100 caracteres.
        """
        if not valor or not valor.strip():
            raise ErrorParametroFaltante("nombre")
        valor = valor.strip()
        if len(valor) > 100:
            raise ErrorClienteInvalido(
                "El nombre no puede superar los 100 caracteres."
            )
        self.__nombre = valor

    # ------------------------------------------------------------------
    # Property: identificacion
    # ------------------------------------------------------------------

    @property
    def identificacion(self) -> str:
        """Retorna la identificación del cliente."""
        return self.__identificacion

    @identificacion.setter
    def identificacion(self, valor: str) -> None:
        """
        Asigna la identificación del cliente tras validarla.

        Lanza:
            ErrorParametroFaltante: Si el valor es None o cadena vacía.
            ErrorClienteInvalido  : Si la identificación no es alfanumérica
                                    o no tiene entre 5 y 15 caracteres.
        """
        if not valor or not valor.strip():
            raise ErrorParametroFaltante("identificacion")
        valor = valor.strip()
        if not valor.isalnum() or not (5 <= len(valor) <= 15):
            raise ErrorClienteInvalido(
                f"La identificación '{valor}' debe ser alfanumérica y tener "
                "entre 5 y 15 caracteres."
            )
        self.__identificacion = valor

    # ------------------------------------------------------------------
    # Property: correo
    # ------------------------------------------------------------------

    @property
    def correo(self) -> str:
        """Retorna el correo electrónico del cliente."""
        return self.__correo

    @correo.setter
    def correo(self, valor: str) -> None:
        """
        Asigna el correo electrónico del cliente tras validarlo.

        Lanza:
            ErrorParametroFaltante: Si el valor es None o cadena vacía.
            ErrorClienteInvalido  : Si el formato del correo no es válido.
        """
        if not valor or not valor.strip():
            raise ErrorParametroFaltante("correo")
        valor = valor.strip().lower()
        if not Cliente._PATRON_CORREO.match(valor):
            raise ErrorClienteInvalido(
                f"El correo '{valor}' no tiene un formato válido."
            )
        self.__correo = valor

    # ------------------------------------------------------------------
    # Property: telefono
    # ------------------------------------------------------------------

    @property
    def telefono(self) -> str:
        """Retorna el número de teléfono del cliente."""
        return self.__telefono

    @telefono.setter
    def telefono(self, valor: str) -> None:
        """
        Asigna el teléfono del cliente. Si se proporciona, debe contener
        únicamente dígitos y tener entre 7 y 15 caracteres.

        Lanza:
            ErrorClienteInvalido: Si el teléfono proporcionado tiene formato inválido.
        """
        if valor:
            valor = valor.strip()
            if not Cliente._PATRON_TELEFONO.match(valor):
                raise ErrorClienteInvalido(
                    f"El teléfono '{valor}' debe contener entre 7 y 15 dígitos numéricos."
                )
        self.__telefono = valor or ""

    # ------------------------------------------------------------------
    # Property: activo (solo lectura externa)
    # ------------------------------------------------------------------

    @property
    def activo(self) -> bool:
        """Indica si el cliente se encuentra activo en el sistema."""
        return self.__activo

    def desactivar(self) -> None:
        """
        Marca al cliente como inactivo en el sistema.
        Un cliente inactivo no puede realizar nuevas reservas.
        """
        self.__activo = False

    # ------------------------------------------------------------------
    # Representación
    # ------------------------------------------------------------------

    def describir(self) -> str:
        """
        Retorna una representación estructurada del cliente con todos
        sus atributos relevantes para visualización o registro en logs.
        """
        estado = "Activo" if self.__activo else "Inactivo"
        tel = self.__telefono if self.__telefono else "No registrado"
        return (
            f"Cliente ["
            f"ID={self._id} | "
            f"Nombre={self.__nombre} | "
            f"Identificacion={self.__identificacion} | "
            f"Correo={self.__correo} | "
            f"Telefono={tel} | "
            f"Estado={estado}]"
        )