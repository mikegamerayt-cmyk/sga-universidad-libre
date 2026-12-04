"""Clase Estudiante (HERENCIA de Persona)."""

from modelos.persona import Persona


class Estudiante(Persona):
    """Estudiante de la universidad. Hereda id, nombre y email de Persona."""

    def __init__(self, id_persona, nombre, email, codigo, programa="", promedio=0.0):
        # pylint: disable=too-many-arguments,too-many-positional-arguments
        super().__init__(id_persona, nombre, email)
        self.__codigo = None
        self.__programa = ""
        self.__promedio = 0.0
        self.set_codigo(codigo)
        self.set_programa(programa)
        self.set_promedio(promedio)

    def get_codigo(self) -> str:
        """Retorna el código estudiantil."""
        return self.__codigo

    def get_programa(self) -> str:
        """Retorna el programa académico."""
        return self.__programa

    def get_promedio(self) -> float:
        """Retorna el promedio general."""
        return self.__promedio

    def set_codigo(self, codigo: str) -> None:
        """El código es obligatorio."""
        if not codigo or not str(codigo).strip():
            raise ValueError("El código del estudiante no puede estar vacío")
        self.__codigo = str(codigo).strip().upper()

    def set_programa(self, programa: str) -> None:
        """El programa puede quedar vacío, pero se guarda sin espacios sobrantes."""
        self.__programa = (programa or "").strip()

    def set_promedio(self, promedio: float) -> None:
        """El promedio debe estar entre 0.0 y 5.0."""
        promedio = float(promedio)
        if not 0.0 <= promedio <= 5.0:
            raise ValueError("El promedio debe estar entre 0.0 y 5.0")
        self.__promedio = round(promedio, 2)

    def get_rol(self) -> str:
        return "Estudiante"

    def mostrar_info(self) -> str:
        programa = self.__programa or "Sin programa"
        return (
            f"[ESTUDIANTE] {self.datos_basicos()} | Código: {self.__codigo}"
            f" | Programa: {programa} | Promedio: {self.__promedio:.2f}"
        )
