"""Clase Matricula: une Estudiante con Curso (muchos a muchos).

Tiene una COMPOSICIÓN con Calificacion: las calificaciones se crean
dentro de la matrícula y desaparecen con ella.
"""

from modelos.estudiante import Estudiante
from modelos.calificacion import Calificacion


class Matricula:
    """Vínculo entre un estudiante y un curso, con sus notas."""

    def __init__(self, estudiante: Estudiante, curso, id_matricula=None):
        if not isinstance(estudiante, Estudiante):
            raise TypeError("La matrícula necesita un objeto Estudiante")
        if curso is None:
            raise ValueError("La matrícula necesita un curso")
        self.__id_matricula = id_matricula  # lo asigna MySQL (AUTO_INCREMENT)
        self.__estudiante = estudiante
        self.__curso = curso  # objeto Curso (o su código, para pruebas simples)
        self.__calificaciones = []  # composición: nacen y mueren con la matrícula

    def get_id(self):
        """Id que viene de la base de datos (None si no se ha guardado)."""
        return self.__id_matricula

    def set_id(self, id_matricula: int) -> None:
        """Lo usa el repositorio después de insertar en MySQL."""
        self.__id_matricula = id_matricula

    def get_estudiante(self) -> Estudiante:
        """Retorna el estudiante matriculado."""
        return self.__estudiante

    def get_curso(self):
        """Retorna el curso."""
        return self.__curso

    def get_codigo_curso(self) -> str:
        """Funciona tanto si se guardó el objeto Curso como si se guardó el código."""
        if isinstance(self.__curso, str):
            return self.__curso
        return self.__curso.get_codigo()

    def get_calificaciones(self) -> tuple:
        """Tupla (solo lectura): desde afuera no se puede modificar la lista."""
        return tuple(self.__calificaciones)

    def agregar_calificacion(self, actividad: str, nota: float) -> Calificacion:
        """La matrícula CREA la calificación (composición)."""
        calificacion = Calificacion(actividad, nota)
        self.__calificaciones.append(calificacion)
        return calificacion

    def promedio(self) -> float:
        """Promedio simple de las notas. Si no hay notas retorna 0.0."""
        if not self.__calificaciones:
            return 0.0
        total = sum(cal.get_nota() for cal in self.__calificaciones)
        return round(total / len(self.__calificaciones), 2)

    def mostrar_info(self) -> str:
        """Texto con el detalle de la matrícula."""
        notas = ", ".join(c.mostrar_info() for c in self.__calificaciones) or "Sin notas"
        return (
            f"[MATRÍCULA] {self.__estudiante.get_nombre()} -> {self.get_codigo_curso()}"
            f" | Notas: {notas} | Promedio: {self.promedio():.2f}"
        )
