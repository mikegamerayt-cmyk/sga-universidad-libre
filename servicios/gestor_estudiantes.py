"""GestorEstudiantes: AGREGACIÓN de estudiantes (1 gestor → * estudiantes)."""

from modelos.estudiante import Estudiante


class GestorEstudiantes:
    """Administra la lista de estudiantes.

    Los estudiantes existen aunque el gestor desaparezca (agregación).
    Si recibe un repositorio, también guarda los cambios en MySQL.
    """

    def __init__(self, repositorio=None):
        self.__estudiantes = []  # agrega objetos Estudiante
        self.__repositorio = repositorio

    def cargar(self) -> None:
        """Trae los estudiantes guardados en la base de datos."""
        if self.__repositorio is not None:
            self.__estudiantes = self.__repositorio.listar_todos()

    def registrar(self, estudiante: Estudiante) -> None:
        """Agrega un estudiante si no existe otro con la misma identificación."""
        if not isinstance(estudiante, Estudiante):
            raise TypeError("Solo se pueden registrar objetos Estudiante")
        if self.buscar(estudiante.get_id()) is not None:
            raise ValueError(f"Ya existe un estudiante con ID {estudiante.get_id()}")
        if self.__repositorio is not None:
            self.__repositorio.guardar(estudiante)  # primero en la BD, luego en memoria
        self.__estudiantes.append(estudiante)

    def buscar(self, id_estudiante: str):
        """Retorna el estudiante o None."""
        for estudiante in self.__estudiantes:
            if estudiante.get_id() == str(id_estudiante).strip():
                return estudiante
        return None

    def listar(self) -> list:
        """Copia de la lista ordenada por nombre."""
        return sorted(self.__estudiantes, key=lambda e: e.get_nombre())

    def eliminar(self, id_estudiante: str) -> bool:
        """Quita al estudiante. Retorna False si no existía."""
        estudiante = self.buscar(id_estudiante)
        if estudiante is None:
            return False
        if self.__repositorio is not None:
            self.__repositorio.eliminar(estudiante.get_id())
        self.__estudiantes.remove(estudiante)
        return True

    def cantidad(self) -> int:
        """Número de estudiantes registrados."""
        return len(self.__estudiantes)

    def por_id(self) -> dict:
        """Diccionario {id: Estudiante} que usan los repositorios para reconstruir."""
        return {e.get_id(): e for e in self.__estudiantes}
