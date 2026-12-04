"""Clase Curso (ASOCIACIÓN con Docente)."""

from modelos.docente import Docente


class Curso:
    """Un curso puede tener o no un docente asignado.

    Si el docente se elimina, el curso sigue existiendo (asociación).
    """

    def __init__(self, codigo, nombre, creditos=3, cupo_maximo=30):
        self.__codigo = None
        self.__nombre = None
        self.__creditos = 3
        self.__cupo_maximo = 30
        self.__docente = None  # asociación: puede o no tener docente
        self.set_codigo(codigo)
        self.set_nombre(nombre)
        self.set_creditos(creditos)
        self.set_cupo_maximo(cupo_maximo)

    def get_codigo(self) -> str:
        """Retorna el código del curso."""
        return self.__codigo

    def get_nombre(self) -> str:
        """Retorna el nombre del curso."""
        return self.__nombre

    def get_creditos(self) -> int:
        """Retorna los créditos."""
        return self.__creditos

    def get_cupo_maximo(self) -> int:
        """Retorna el cupo máximo."""
        return self.__cupo_maximo

    def get_docente(self):
        """Retorna el docente asignado o None."""
        return self.__docente

    def set_codigo(self, codigo: str) -> None:
        """El código es obligatorio y se guarda en mayúsculas."""
        if not codigo or not str(codigo).strip():
            raise ValueError("El código del curso no puede estar vacío")
        self.__codigo = str(codigo).strip().upper()

    def set_nombre(self, nombre: str) -> None:
        """El nombre es obligatorio."""
        if not nombre or not nombre.strip():
            raise ValueError("El nombre del curso no puede estar vacío")
        self.__nombre = nombre.strip()

    def set_creditos(self, creditos: int) -> None:
        """Los créditos deben estar entre 1 y 10."""
        creditos = int(creditos)
        if not 1 <= creditos <= 10:
            raise ValueError("Los créditos deben estar entre 1 y 10")
        self.__creditos = creditos

    def set_cupo_maximo(self, cupo_maximo: int) -> None:
        """El cupo debe ser mayor que 0."""
        cupo_maximo = int(cupo_maximo)
        if cupo_maximo <= 0:
            raise ValueError("El cupo máximo debe ser mayor que 0")
        self.__cupo_maximo = cupo_maximo

    def asignar_docente(self, docente: Docente) -> None:
        """Asigna el docente y le avisa para que guarde el curso en su lista."""
        if not isinstance(docente, Docente):
            raise TypeError("Solo se puede asignar un objeto Docente")
        if self.__docente is not None:
            self.__docente.quitar_curso(self)
        self.__docente = docente
        docente.agregar_curso(self)

    def quitar_docente(self) -> None:
        """Deja el curso sin docente (el curso sigue existiendo)."""
        if self.__docente is not None:
            self.__docente.quitar_curso(self)
        self.__docente = None

    def mostrar_info(self) -> str:
        """Texto con los datos del curso."""
        docente = self.__docente.get_nombre() if self.__docente else "Sin asignar"
        return (
            f"[CURSO] {self.__codigo} - {self.__nombre} | Créditos: {self.__creditos}"
            f" | Cupo: {self.__cupo_maximo} | Docente: {docente}"
        )
