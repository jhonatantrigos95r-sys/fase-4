"""
Módulo de servicios del Sistema Integral de Gestión - Software FJ.

Define la clase abstracta Servicio y sus tres implementaciones concretas:
    - ReservaSala      : Reserva de salas de reunión o conferencia.
    - AlquilerEquipo   : Alquiler de equipos tecnológicos.
    - AsesoriaProfesional: Asesorías especializadas con consultor asignado.

Cada servicio sobrescribe los métodos abstractos para calcular costos,
describirse y validar sus parámetros propios, demostrando polimorfismo.
Los métodos de cálculo de costo están sobrecargados mediante parámetros
opcionales para admitir variantes con impuestos y descuentos.
"""

from abc import ABC, abstractmethod

from utils.excepciones import (
    ErrorServicioInvalido,
    ErrorServicioNoDisponible,
    ErrorCalculoCosto,
    ErrorParametroFaltante,
)


# ---------------------------------------------------------------------------
# Clase abstracta Servicio
# ---------------------------------------------------------------------------

class Servicio(ABC):
    """
    Clase abstracta que define el contrato común para todos los servicios
    ofrecidos por Software FJ.

    Cada servicio concreto debe implementar los métodos abstractos y puede
    extender la funcionalidad según sus reglas de negocio específicas.

    Atributos protegidos:
        _id_servicio  (str)  : Identificador único del servicio.
        _nombre       (str)  : Nombre descriptivo del servicio.
        _tarifa_base  (float): Precio por unidad de tiempo o uso.
        _disponible   (bool) : Indica si el servicio puede reservarse.
    """

    def __init__(self, id_servicio: str, nombre: str, tarifa_base: float):
        """
        Inicializa los atributos comunes a todos los servicios.

        Parámetros:
            id_servicio (str)  : Identificador único del servicio.
            nombre      (str)  : Nombre del servicio.
            tarifa_base (float): Tarifa base en pesos colombianos por hora o unidad.

        Lanza:
            ErrorParametroFaltante: Si id_servicio o nombre están vacíos.
            ErrorServicioInvalido : Si la tarifa base es negativa o cero.
        """
        if not id_servicio or not id_servicio.strip():
            raise ErrorParametroFaltante("id_servicio")
        if not nombre or not nombre.strip():
            raise ErrorParametroFaltante("nombre")
        if tarifa_base <= 0:
            raise ErrorServicioInvalido(
                f"La tarifa base debe ser un valor positivo. Se recibió: {tarifa_base}."
            )

        self._id_servicio: str = id_servicio.strip()
        self._nombre: str = nombre.strip()
        self._tarifa_base: float = tarifa_base
        self._disponible: bool = True

    # ------------------------------------------------------------------
    # Properties de acceso
    # ------------------------------------------------------------------

    @property
    def id_servicio(self) -> str:
        """Retorna el identificador único del servicio."""
        return self._id_servicio

    @property
    def nombre(self) -> str:
        """Retorna el nombre del servicio."""
        return self._nombre

    @property
    def tarifa_base(self) -> float:
        """Retorna la tarifa base del servicio."""
        return self._tarifa_base

    @property
    def disponible(self) -> bool:
        """Indica si el servicio está disponible para ser reservado."""
        return self._disponible

    def deshabilitar(self) -> None:
        """Marca el servicio como no disponible."""
        self._disponible = False

    def habilitar(self) -> None:
        """Marca el servicio como disponible."""
        self._disponible = True

    def verificar_disponibilidad(self) -> None:
        """
        Verifica que el servicio esté disponible antes de procesarlo.

        Lanza:
            ErrorServicioNoDisponible: Si el servicio está deshabilitado.
        """
        if not self._disponible:
            raise ErrorServicioNoDisponible(self._nombre)

    # ------------------------------------------------------------------
    # Métodos abstractos que cada servicio concreto debe implementar
    # ------------------------------------------------------------------

    @abstractmethod
    def calcular_costo(self, duracion_horas: float, **kwargs) -> float:
        """
        Calcula el costo total del servicio para la duración especificada.

        Parámetros:
            duracion_horas (float): Duración de uso del servicio en horas.
            **kwargs              : Parámetros opcionales como impuesto y descuento.

        Retorna:
            float: Costo total calculado en pesos colombianos.
        """
        raise NotImplementedError

    @abstractmethod
    def describir(self) -> str:
        """
        Retorna una representación textual detallada del servicio.
        Implementación obligatoria en cada clase concreta.
        """
        raise NotImplementedError

    @abstractmethod
    def validar_parametros(self, duracion_horas: float) -> None:
        """
        Valida los parámetros específicos antes de procesar la reserva.

        Parámetros:
            duracion_horas (float): Duración que se desea validar.

        Lanza:
            ErrorServicioInvalido: Si los parámetros no son válidos para el servicio.
        """
        raise NotImplementedError

    # ------------------------------------------------------------------
    # Método auxiliar compartido para el cálculo con impuesto y descuento
    # ------------------------------------------------------------------

    def _aplicar_modificadores(
        self,
        costo_base: float,
        impuesto: float = 0.0,
        descuento: float = 0.0,
    ) -> float:
        """
        Aplica impuesto y descuento sobre un costo base calculado.

        Parámetros:
            costo_base (float): Valor antes de aplicar modificadores.
            impuesto   (float): Porcentaje de impuesto en formato decimal (p. ej. 0.19).
            descuento  (float): Porcentaje de descuento en formato decimal (p. ej. 0.10).

        Retorna:
            float: Costo final con modificadores aplicados.

        Lanza:
            ErrorCalculoCosto: Si el impuesto o descuento están fuera del rango [0, 1].
        """
        if not (0.0 <= impuesto <= 1.0):
            raise ErrorCalculoCosto(
                f"El impuesto debe estar entre 0 y 1 (0% a 100%). "
                f"Se recibió: {impuesto}."
            )
        if not (0.0 <= descuento <= 1.0):
            raise ErrorCalculoCosto(
                f"El descuento debe estar entre 0 y 1 (0% a 100%). "
                f"Se recibió: {descuento}."
            )

        costo_con_impuesto = costo_base * (1 + impuesto)
        costo_final = costo_con_impuesto * (1 - descuento)
        return round(costo_final, 2)

    def __repr__(self) -> str:
        return self.describir()


# ---------------------------------------------------------------------------
# Servicio 1: Reserva de Sala
# ---------------------------------------------------------------------------

class ReservaSala(Servicio):
    """
    Servicio de reserva de salas de reunión o conferencia de Software FJ.

    La tarifa base se cobra por hora. El costo escala linealmente con la
    duración y el número de personas. Las salas tienen una capacidad máxima
    que no puede superarse durante la validación.

    Atributos adicionales:
        __capacidad_maxima (int): Número máximo de personas permitidas en la sala.
        __nombre_sala      (str): Nombre o código identificador de la sala física.
    """

    # Duración máxima permitida para una reserva de sala en horas
    DURACION_MAXIMA_HORAS: float = 12.0

    def __init__(
        self,
        id_servicio: str,
        nombre: str,
        tarifa_base: float,
        capacidad_maxima: int,
        nombre_sala: str,
    ):
        """
        Crea una nueva instancia de ReservaSala.

        Parámetros:
            id_servicio      (str)  : Identificador del servicio.
            nombre           (str)  : Nombre descriptivo del servicio de sala.
            tarifa_base      (float): Costo por hora de uso.
            capacidad_maxima (int)  : Máximo de personas admitidas en la sala.
            nombre_sala      (str)  : Nombre o código de la sala física.

        Lanza:
            ErrorServicioInvalido: Si la capacidad máxima es menor o igual a cero.
            ErrorParametroFaltante: Si nombre_sala está vacío.
        """
        super().__init__(id_servicio, nombre, tarifa_base)

        if capacidad_maxima <= 0:
            raise ErrorServicioInvalido(
                "La capacidad máxima de la sala debe ser un entero positivo."
            )
        if not nombre_sala or not nombre_sala.strip():
            raise ErrorParametroFaltante("nombre_sala")

        self.__capacidad_maxima: int = capacidad_maxima
        self.__nombre_sala: str = nombre_sala.strip()

    @property
    def capacidad_maxima(self) -> int:
        """Retorna la capacidad máxima de personas de la sala."""
        return self.__capacidad_maxima

    def calcular_costo(
        self,
        duracion_horas: float,
        impuesto: float = 0.0,
        descuento: float = 0.0,
        num_personas: int = 1,
    ) -> float:
        """
        Calcula el costo de la reserva de sala.

        Versión base    : tarifa_base * duracion_horas
        Con impuesto    : resultado base * (1 + impuesto)
        Con descuento   : resultado anterior * (1 - descuento)
        Con num_personas: no incrementa el costo, pero se valida contra capacidad.

        Parámetros:
            duracion_horas (float): Horas de uso de la sala.
            impuesto       (float): Porcentaje de IVA u otro impuesto (0 a 1).
            descuento      (float): Porcentaje de descuento aplicable (0 a 1).
            num_personas   (int)  : Número de personas que usarán la sala.

        Retorna:
            float: Costo total en pesos colombianos.

        Lanza:
            ErrorServicioInvalido: Si num_personas supera la capacidad máxima.
            ErrorCalculoCosto    : Si los modificadores están fuera de rango.
        """
        self.validar_parametros(duracion_horas)

        if num_personas > self.__capacidad_maxima:
            raise ErrorServicioInvalido(
                f"El número de personas ({num_personas}) supera la capacidad "
                f"máxima de la sala '{self.__nombre_sala}' ({self.__capacidad_maxima})."
            )

        costo_base = self._tarifa_base * duracion_horas
        return self._aplicar_modificadores(costo_base, impuesto, descuento)

    def validar_parametros(self, duracion_horas: float) -> None:
        """
        Valida que la duración de la reserva de sala sea coherente.

        Lanza:
            ErrorServicioInvalido: Si la duración es negativa, cero o supera el máximo.
        """
        if duracion_horas <= 0:
            raise ErrorServicioInvalido(
                "La duración de la reserva de sala debe ser mayor a cero horas."
            )
        if duracion_horas > self.DURACION_MAXIMA_HORAS:
            raise ErrorServicioInvalido(
                f"La duración máxima permitida para la reserva de sala es "
                f"{self.DURACION_MAXIMA_HORAS} horas. Se solicitaron {duracion_horas} horas."
            )

    def describir(self) -> str:
        estado = "Disponible" if self._disponible else "No disponible"
        return (
            f"ReservaSala ["
            f"ID={self._id_servicio} | "
            f"Sala={self.__nombre_sala} | "
            f"Capacidad={self.__capacidad_maxima} personas | "
            f"Tarifa=${self._tarifa_base:,.0f}/hora | "
            f"Estado={estado}]"
        )


# ---------------------------------------------------------------------------
# Servicio 2: Alquiler de Equipo
# ---------------------------------------------------------------------------

class AlquilerEquipo(Servicio):
    """
    Servicio de alquiler de equipos tecnológicos de Software FJ.

    La tarifa base se cobra por día de alquiler. Se valida que el equipo
    no supere un período máximo de préstamo y que el número de unidades
    solicitadas esté disponible en el inventario.

    Atributos adicionales:
        __tipo_equipo      (str): Categoría del equipo (portátil, proyector, etc.).
        __unidades_stock   (int): Unidades disponibles para alquiler.
    """

    # Duración máxima de alquiler en días
    DURACION_MAXIMA_DIAS: float = 30.0

    def __init__(
        self,
        id_servicio: str,
        nombre: str,
        tarifa_base: float,
        tipo_equipo: str,
        unidades_stock: int,
    ):
        """
        Crea una nueva instancia de AlquilerEquipo.

        Parámetros:
            id_servicio    (str)  : Identificador del servicio.
            nombre         (str)  : Nombre descriptivo del servicio.
            tarifa_base    (float): Costo por día de alquiler.
            tipo_equipo    (str)  : Categoría del equipo disponible.
            unidades_stock (int)  : Número de unidades en inventario.

        Lanza:
            ErrorServicioInvalido : Si unidades_stock es negativo.
            ErrorParametroFaltante: Si tipo_equipo está vacío.
        """
        super().__init__(id_servicio, nombre, tarifa_base)

        if not tipo_equipo or not tipo_equipo.strip():
            raise ErrorParametroFaltante("tipo_equipo")
        if unidades_stock < 0:
            raise ErrorServicioInvalido(
                "El stock de unidades no puede ser negativo."
            )

        self.__tipo_equipo: str = tipo_equipo.strip()
        self.__unidades_stock: int = unidades_stock

    @property
    def unidades_stock(self) -> int:
        """Retorna las unidades disponibles en inventario."""
        return self.__unidades_stock

    def calcular_costo(
        self,
        duracion_horas: float,
        impuesto: float = 0.0,
        descuento: float = 0.0,
        unidades: int = 1,
    ) -> float:
        """
        Calcula el costo del alquiler de equipo.

        El parámetro duracion_horas se interpreta aquí como días de alquiler
        para mantener coherencia con la interfaz abstracta del servicio.

        Parámetros:
            duracion_horas (float): Días de alquiler (la unidad es días en este servicio).
            impuesto       (float): Porcentaje de impuesto (0 a 1).
            descuento      (float): Porcentaje de descuento (0 a 1).
            unidades       (int)  : Número de unidades a alquilar.

        Retorna:
            float: Costo total en pesos colombianos.

        Lanza:
            ErrorServicioInvalido: Si se solicitan más unidades que el stock disponible.
            ErrorCalculoCosto    : Si los modificadores están fuera de rango.
        """
        self.validar_parametros(duracion_horas)

        if unidades <= 0:
            raise ErrorServicioInvalido(
                "El número de unidades a alquilar debe ser mayor a cero."
            )
        if unidades > self.__unidades_stock:
            raise ErrorServicioInvalido(
                f"Se solicitaron {unidades} unidades de '{self.__tipo_equipo}', "
                f"pero solo hay {self.__unidades_stock} disponibles en stock."
            )

        costo_base = self._tarifa_base * duracion_horas * unidades
        return self._aplicar_modificadores(costo_base, impuesto, descuento)

    def validar_parametros(self, duracion_horas: float) -> None:
        """
        Valida que el período de alquiler sea positivo y no supere el máximo.

        Lanza:
            ErrorServicioInvalido: Si la duración es inválida.
        """
        if duracion_horas <= 0:
            raise ErrorServicioInvalido(
                "La duración del alquiler debe ser mayor a cero días."
            )
        if duracion_horas > self.DURACION_MAXIMA_DIAS:
            raise ErrorServicioInvalido(
                f"El período máximo de alquiler es {self.DURACION_MAXIMA_DIAS} días. "
                f"Se solicitaron {duracion_horas} días."
            )

    def describir(self) -> str:
        estado = "Disponible" if self._disponible else "No disponible"
        return (
            f"AlquilerEquipo ["
            f"ID={self._id_servicio} | "
            f"Tipo={self.__tipo_equipo} | "
            f"Stock={self.__unidades_stock} unidades | "
            f"Tarifa=${self._tarifa_base:,.0f}/dia | "
            f"Estado={estado}]"
        )


# ---------------------------------------------------------------------------
# Servicio 3: Asesoría Profesional
# ---------------------------------------------------------------------------

class AsesoriaProfesional(Servicio):
    """
    Servicio de asesoría especializada ofrecida por consultores de Software FJ.

    La tarifa base se cobra por hora de consultoría. Cada asesoría tiene
    un consultor asignado y un área de especialización. La duración mínima
    es de media hora y la máxima de ocho horas por sesión.

    Atributos adicionales:
        __consultor       (str): Nombre del consultor asignado.
        __area_especialidad(str): Área temática de la asesoría.
    """

    DURACION_MINIMA_HORAS: float = 0.5
    DURACION_MAXIMA_HORAS: float = 8.0

    def __init__(
        self,
        id_servicio: str,
        nombre: str,
        tarifa_base: float,
        consultor: str,
        area_especialidad: str,
    ):
        """
        Crea una nueva instancia de AsesoriaProfesional.

        Parámetros:
            id_servicio       (str)  : Identificador del servicio.
            nombre            (str)  : Nombre descriptivo del servicio.
            tarifa_base       (float): Tarifa por hora de asesoría.
            consultor         (str)  : Nombre del consultor asignado.
            area_especialidad (str)  : Especialidad cubierta por la asesoría.

        Lanza:
            ErrorParametroFaltante: Si consultor o area_especialidad están vacíos.
        """
        super().__init__(id_servicio, nombre, tarifa_base)

        if not consultor or not consultor.strip():
            raise ErrorParametroFaltante("consultor")
        if not area_especialidad or not area_especialidad.strip():
            raise ErrorParametroFaltante("area_especialidad")

        self.__consultor: str = consultor.strip()
        self.__area_especialidad: str = area_especialidad.strip()

    @property
    def consultor(self) -> str:
        """Retorna el nombre del consultor responsable de la asesoría."""
        return self.__consultor

    def calcular_costo(
        self,
        duracion_horas: float,
        impuesto: float = 0.0,
        descuento: float = 0.0,
        es_urgente: bool = False,
    ) -> float:
        """
        Calcula el costo de la asesoría profesional.

        Si la asesoría es urgente (solicitada con menos de 24 horas de
        anticipación), se aplica un recargo del 25% sobre el costo base
        antes de calcular impuesto y descuento.

        Parámetros:
            duracion_horas (float): Horas de consultoría solicitadas.
            impuesto       (float): Porcentaje de impuesto (0 a 1).
            descuento      (float): Porcentaje de descuento (0 a 1).
            es_urgente     (bool) : Indica si la solicitud es urgente.

        Retorna:
            float: Costo total en pesos colombianos.

        Lanza:
            ErrorCalculoCosto: Si los modificadores están fuera de rango.
        """
        self.validar_parametros(duracion_horas)

        costo_base = self._tarifa_base * duracion_horas

        # Recargo del 25% por solicitud urgente
        if es_urgente:
            costo_base *= 1.25

        return self._aplicar_modificadores(costo_base, impuesto, descuento)

    def validar_parametros(self, duracion_horas: float) -> None:
        """
        Valida que la duración de la asesoría esté dentro de los límites permitidos.

        Lanza:
            ErrorServicioInvalido: Si la duración no está en el rango permitido.
        """
        if duracion_horas < self.DURACION_MINIMA_HORAS:
            raise ErrorServicioInvalido(
                f"La asesoría debe tener una duración mínima de "
                f"{self.DURACION_MINIMA_HORAS} horas."
            )
        if duracion_horas > self.DURACION_MAXIMA_HORAS:
            raise ErrorServicioInvalido(
                f"La duración máxima de una sesión de asesoría es "
                f"{self.DURACION_MAXIMA_HORAS} horas. Se solicitaron {duracion_horas} horas."
            )

    def describir(self) -> str:
        estado = "Disponible" if self._disponible else "No disponible"
        return (
            f"AsesoriaProfesional ["
            f"ID={self._id_servicio} | "
            f"Consultor={self.__consultor} | "
            f"Especialidad={self.__area_especialidad} | "
            f"Tarifa=${self._tarifa_base:,.0f}/hora | "
            f"Estado={estado}]"
        )