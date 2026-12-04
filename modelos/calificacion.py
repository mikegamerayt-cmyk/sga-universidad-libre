"""Clase Calificacion (parte de Matricula por COMPOSICIÓN)."""

NOTA_MINIMA = 0.0
NOTA_MAXIMA = 5.0


class Calificacion:
    """Una nota de una actividad. Solo existe dentro de una Matricula."""

    def __init__(self, actividad: str, nota: float):
        self.__actividad = None
        self.__nota = None
        self.set_actividad(actividad)
        self.set_nota(nota)

    def get_actividad(self) -> str:
        """Retorna el nombre de la actividad."""
        return self.__actividad

    def get_nota(self) -> float:
        """Retorna la nota."""
        return self.__nota

    def set_actividad(self, actividad: str) -> None:
        """La actividad no puede estar vacía."""
        if not actividad or not actividad.strip():
            raise ValueError("El nombre de la actividad no puede estar vacío")
        self.__actividad = actividad.strip()

    def set_nota(self, nota: float) -> None:
        """La nota debe ser un número entre 0.0 y 5.0, si no lanza ValueError."""
        try:
            nota = float(nota)
        except (TypeError, ValueError) as error:
            raise ValueError(f"La nota debe ser un número: {nota}") from error
        if not NOTA_MINIMA <= nota <= NOTA_MAXIMA:
            raise ValueError(f"La nota debe estar entre {NOTA_MINIMA} y {NOTA_MAXIMA}")
        self.__nota = round(nota, 1)

    def mostrar_info(self) -> str:
        """Texto corto para los reportes."""
        return f"{self.__actividad}: {self.__nota:.1f}"
